"""Run the review workflow against small, isolated file selections."""
from cases import ReviewCase, write


class ReviewPolicy(ReviewCase):
    def test_risk_owner_survives_an_unrelated_blocker_and_a_full_recheck(self):
        self.contract("--files", "app.py", "--risk", "schema", "seams")
        self.findings(blockers=[self.issue()])
        verdict = self.settle("--finalize")
        self.assertEqual(verdict["verdict"], "needs_fix")
        self.assertIn("seams", verdict["required_lenses"])
        self.contract("--files", "app.py", "--prior", self.next_dir())
        check = {"status": "checked", "invariant": "read v1", "probe": "old input", "evidence": "loaded"}
        self.findings(resolved={"F1": "the value is visible"}, risk_coverage={"schema": check})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        prior = self.d
        self.d = self.root / "third"
        write(self.source, "R1 now requires rollback")
        scope = self.contract("--files", "app.py", "--prior", prior)
        self.assertEqual(scope["risks"], {"schema": "seams"})
        self.findings()
        self.assertEqual(self.settle()["verdict"], "needs_evidence")

    def test_contract_cannot_be_cleared_by_a_missing_assessor(self):
        self.contract("--files", "app.py", "--independent-acceptance")
        self.findings(missing=["contract"])
        result = self.settle("--finalize")
        self.assertFalse(result["contract_reviewed"])
        self.assertEqual(result["contract_left"][0]["status"], "unverified")
        self.assertNotIn("R1 · met", (self.d / "review.md").read_text())

    def test_unverified_row_and_incomplete_contract_review_have_different_scope(self):
        write(self.source, "R1 export rows\nR2 match the sample header")
        self.scope("--files", "app.py", "--items", "R1", "R2", "--source", self.source,
                   "--independent-acceptance", lenses=())
        rows = {"R1": {"status": "met", "evidence": "read back two rows"},
                "R2": {"status": "unverified", "evidence": "no sample header supplied"}}
        self.findings(coverage=rows)
        inspection = self.settle("--preview")
        self.assertEqual(inspection["verdict"], "needs_evidence")
        self.assertEqual(inspection["missing_lenses"], [])
        self.assertEqual(inspection["contract_left"], [dict(rows["R2"], id="R2")])

        # A mandatory comparison the reviewer could not perform leaves the
        # assignment incomplete even with the very same report and receipt.
        outcome = {"status": "insufficient_evidence", "reason": "required comparison unavailable"}
        self.findings(coverage=rows, lens_outcomes={"contract": outcome})
        incomplete = self.settle("--finalize")
        self.assertEqual(incomplete["verdict"], "needs_evidence")
        self.assertEqual(incomplete["missing_lenses"], ["contract"])
        self.assertEqual({item["id"]: item["status"] for item in incomplete["contract_left"]},
                         {"R1": "unverified", "R2": "unverified"})
        self.assertEqual(incomplete, self.settle("--verify"))

    def test_errors_outcome_distinguishes_tool_interruption_from_observed_product_failure(self):
        self.scope("--files", "app.py", lenses=("errors",))
        for status, reason in (("failed", "runner terminated"),
                               ("insufficient_evidence", "no isolated runtime")):
            self.findings(lens_outcomes={"errors": {"status": status, "reason": reason}})
            result = self.settle("--preview")
            self.assertEqual(result["lens_outcomes"]["errors"], {"status": status, "reason": reason})
            self.assertEqual(result["verdict"], "needs_evidence")
            self.assertFalse(result["open"])
        issue = dict(self.issue(source="errors"), category="behavior", claim="Save closes the app",
                     evidence="Save exits on the candidate only", impact="The edit is lost")
        self.findings(blockers=[issue])
        result = self.settle("--preview")
        self.assertEqual(result["lens_outcomes"]["errors"]["status"], "completed")
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(result["open"], [issue])

    def test_risk_routes_need_one_known_owner_each(self):
        for args in (("unknown", "code"), ("schema", "unknown"),
                     ("schema", "code", "--risk", "schema", "seams")):
            with self.subTest(route=args):
                self.scope("--files", "app.py", "--risk", *args, reject=True)
                self.assertFalse(self.d.exists())

    def test_an_omitted_risk_assessment_is_not_an_explicit_empty_assessment(self):
        self.scope("--files", "app.py")
        report = self.findings()
        self.assertEqual(self.settle()["verdict"], "passed")
        del report["risk_coverage"]
        write(self.d / "findings.json", report)
        self.assertEqual(self.settle()["verdict"], "needs_evidence")

    def test_risks_need_fresh_evidence_on_continuation(self):
        scope = self.scope("--files", "app.py", "--risk", "schema", "seams", "--risk", "parsing", "code")
        self.assertEqual(scope["review_schema"], 3)
        self.assertEqual(scope["risks"], {"schema": "seams", "parsing": "code"})
        self.assertCountEqual(scope["lenses"], ["code", "seams"])
        self.findings(risk_coverage={"schema": {"status": "unverified", "evidence": "no v1 fixture"}})
        first = self.settle("--finalize")
        self.assertEqual(first["verdict"], "needs_evidence")
        self.assertFalse(first["missing_lenses"])
        for risk in scope["risks"]:
            self.assertEqual(first["risk_coverage"][risk]["status"], "unverified")

        second = self.scope("--files", "app.py", "--prior", self.next_dir())
        self.assertEqual(second["risks"], scope["risks"])
        self.assertIn("seams", second["lenses"])
        self.findings()
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        checks = {
            "schema": {"status": "checked", "invariant": "v1 records remain readable",
                       "probe": "load record without kind", "evidence": "legacy value preserved"},
            "parsing": {"status": "checked", "invariant": "bad input is rejected",
                        "probe": "truncate the record", "evidence": "invalid input error"},
        }
        self.findings(risk_coverage=checks)
        sealed = self.settle("--finalize")
        self.assertEqual(sealed["verdict"], "passed")
        self.assertEqual(sealed, self.settle("--verify"))
        self.assertIn("legacy value preserved", (self.d / "review.md").read_text())

    def test_checked_risk_needs_a_probe_and_a_completed_owner(self):
        self.scope("--files", "app.py", "--risk", "schema", "seams")
        row = {"status": "checked", "invariant": "old records readable", "evidence": "no data loss"}
        self.findings(risk_coverage={"schema": row})
        self.settle("--ballot", reject=True)
        row["probe"] = "replay v1"
        self.findings(risk_coverage={"schema": dict(row, lens="code")})
        self.settle("--ballot", reject=True)
        self.findings(risk_coverage={"schema": row})
        (self.d / "seams.json").unlink()
        result = self.settle()
        self.assertEqual(result["missing_lenses"], ["seams"])
        self.assertEqual(result["risk_coverage"]["schema"]["status"], "unverified")
        self.assertEqual(result["verdict"], "needs_evidence")

    def test_a_receipt_cannot_clear_incomplete_execution(self):
        self.scope("--files", "app.py", lenses=("code", "tests", "errors", "seams", "docs"))
        outcomes = {
            "code": {"status": "completed"},
            "tests": {"status": "failed", "reason": "runner stopped"},
            "errors": {"status": "not_run", "reason": "no slot"},
            "seams": {"status": "insufficient_evidence", "reason": "adapter unavailable"},
            # docs produced a receipt but the coordinator never recorded its outcome.
        }
        self.findings(lens_outcomes=outcomes, blockers=[self.issue()])
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertCountEqual(result["missing_lenses"], ["tests", "errors", "seams", "docs"])
        for lens, row in outcomes.items():
            self.assertEqual(result["lens_outcomes"][lens]["status"], row["status"])
        self.assertIn("adapter unavailable", (self.d / "review.md").read_text())
        next_scope = self.scope("--files", "app.py", "--prior", self.next_dir())
        self.assertCountEqual(next_scope["lenses"], ["code", *result["missing_lenses"]])

    def test_unknown_or_unexplained_outcomes_are_invalid(self):
        self.scope("--files", "app.py")
        for outcome in ({"status": "almost", "reason": "out of time"}, {"status": "failed"},
                        {"status": "not_run"}, {"status": "insufficient_evidence"}):
            with self.subTest(outcome=outcome):
                self.findings(lens_outcomes={"code": outcome})
                self.settle("--preview", reject=True)
        self.findings(lens_outcomes={})
        self.assertEqual(self.settle()["verdict"], "needs_evidence")

    def test_contract_left_distinguishes_missing_unmet_and_authorized_work(self):
        write(self.source, "R1 print 1\nR2 preserve text\nR3 support old readers\nR4 ship UI\nR5 document")
        self.scope("--files", "app.py", "--items", "R1", "R2", "R3", "R4", "R5",
                   "--source", self.source, "--defer", "R4")
        coverage = {
            "R1": {"status": "met", "evidence": "printed 1"},
            "R2": {"status": "unmet", "evidence": "text lost", "action": "correct", "sources": ["code"]},
            "R3": {"status": "unverified", "evidence": "reader unavailable"},
            "R4": {"status": "deferred", "evidence": "UI scheduled", "authorization": "approved part 2"},
        }
        self.findings(coverage=coverage)
        self.settle("--preview", reject=True)
        coverage["R4"]["owner"] = "UI team"
        self.findings(coverage=coverage)
        self.assertEqual(self.settle("--ballot")["eligible"], [])
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "needs_fix")
        left = {item["id"]: item for item in result["contract_left"]}
        self.assertEqual({key: item["status"] for key, item in left.items()},
                         {"R2": "unmet", "R3": "unverified", "R4": "deferred", "R5": "unverified"})
        self.assertTrue(left["R5"]["evidence"])
        self.assertEqual(left["R4"]["authorization"], "approved part 2")
        self.assertEqual(left["R4"]["owner"], "UI team")

        self.scope("--files", "app.py", "--items", "R1", "R2", "R3", "R4", "R5",
                   "--source", self.source, "--defer", "R4", "--prior", self.next_dir())
        for key, proof in (("R2", "text preserved"), ("R3", "v1 reads result"), ("R5", "README updated")):
            coverage[key] = {"status": "met", "evidence": proof}
        self.findings(coverage=coverage, resolved={"contract/R2": "text round trip now passes"})
        followup = self.settle("--finalize")
        self.assertEqual(followup["verdict"], "passed")
        self.assertEqual(followup["contract_left"], [left["R4"]])
        self.assertIn("UI team", (self.d / "review.md").read_text())

    def test_ballot_binds_the_finding_and_preserves_it_after_demotion(self):
        self.scope("--files", "app.py")
        issue = self.issue()
        self.findings(blockers=[issue])
        ballot = self.settle("--ballot")["ballot"]
        for slot in (1, 2):
            self.vote(slot, ballot, f"v{slot}")
        issue["impact"] = "existing clients receive an empty value"
        self.findings(blockers=[issue])
        changed = self.settle()
        self.assertNotEqual(changed["ballot"], ballot)
        self.assertEqual(changed["findings"], [dict(issue, disposition="blocking")])
        for slot in (1, 2):
            self.vote(slot, changed["ballot"], f"v{slot}")
        result = self.settle("--finalize")
        self.assertEqual(result["findings"], [dict(issue, disposition="disproved")])
        self.assertEqual(result["verdict"], "passed")
        self.assertFalse(result["contract_requested"])
        self.assertEqual(result["contract_left"], [])

    def test_demotion_cannot_clear_unexamined_siblings(self):
        self.scope("--files", "app.py", "other.txt")
        finding = dict(self.issue(), causal_class={
            "invariant": "all exports use the same default", "mechanism": "manual copies",
            "method": "enumerate exported defaults", "affected": ["app.py:1"],
            "clean": [], "remaining": ["other.txt:1"],
        })
        self.findings(blockers=[finding])
        ballot = self.settle("--ballot")["ballot"]
        for slot in (1, 2):
            self.vote(slot, ballot, f"v{slot}", real=True, belongs=False)
        result = self.settle("--finalize")
        self.assertEqual(result["findings"], [dict(finding, disposition="discovery")])
        self.assertEqual(result["verdict"], "needs_evidence")
        self.assertTrue(result["pending_gaps"])
        self.assertIn("other.txt:1", (self.d / "review.md").read_text())
        self.assertEqual(result, self.settle("--verify"))
        self.scope("--files", "app.py", "other.txt", "--prior", self.next_dir())
        self.findings()
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        gap, = result["pending_gaps"]
        self.findings(resolved={gap: "other.txt:1 is an independent default"})
        self.assertEqual(self.settle()["verdict"], "passed")
