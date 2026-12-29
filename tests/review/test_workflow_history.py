"""Verify and continue sealed reviews when review roles change."""
import hashlib
import json

from cases import ReviewCase, read, write


class WorkflowHistory(ReviewCase):
    def old_assignment(self, **fields):
        # Recreate the 0.4.2 assignment with this fixture's paths and file hashes.
        scope = self.contract("--files", "app.py")
        scope.update(review_schema=2, lenses=["code", "contract"])
        scope.update(fields)
        for key in ("acceptance_only", "independent_acceptance", "acceptance_id"):
            scope.pop(key, None)
        payload = json.dumps([str(self.d), scope], sort_keys=True, ensure_ascii=False)
        scope["acceptance_id"] = hashlib.sha256(payload.encode()).hexdigest()
        write(self.d / "scope.json", scope)

    def replay(self, archived):
        self.assertEqual(archived["review_schema"], 2)
        self.assertNotIn("acceptance_outcome", archived)
        self.assertEqual(self.settle("--verify"), archived)
        return self.next_dir()

    def test_add_responsiveness_on_followup_without_rewriting_the_legacy_risk(self):
        self.old_assignment(risks={"integration": "code"})
        row = {"status": "checked", "invariant": "Adapter returns a value",
               "probe": "Read saved output", "evidence": "Output restored"}
        self.findings(risk_coverage={"integration": row})
        archived = self.settle("--finalize")
        self.assertEqual(archived["risk_coverage"], {"integration": dict(row, lens="code")})
        prior = self.replay(archived)
        current = self.contract("--files", "app.py", "--prior", prior, "--risk", "responsiveness", "code")
        self.assertEqual(current["risks"], {"responsiveness": "code"})
        self.findings()
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        self.assertEqual(read(prior / "verdict.json"), archived)

    def test_protected_finding_survives_replay_without_protecting_new_claims(self):
        self.old_assignment()
        protected = dict(self.issue(), sources=["code", "contract"])
        self.findings(blockers=[protected, self.issue("F2")])
        ballot = self.settle("--ballot")
        self.assertEqual(ballot["eligible"], ["F2"])
        for slot in (1, 2, 3):
            self.vote(slot, ballot["ballot"], f"voter-{slot}", name="F2", real=slot == 3, belongs=True)
        archived = self.settle("--finalize")
        self.assertEqual(archived["open"], [protected])
        self.assertEqual(archived["demoted"], [{"id": "F2", "against": 2, "disposition": "disproved"}])

        prior = self.replay(archived)
        current = self.contract("--files", "app.py", "--prior", prior / "review.md")
        self.assertEqual(current["review_schema"], 3)
        self.assertEqual(current["lenses"], ["code"])
        self.assertTrue(current["independent_acceptance"])
        self.assertEqual(current["previous"]["receipt_hash"], archived["receipt_hash"])
        self.assertEqual(current["protected"], ["F1"])
        self.findings(blockers=[self.issue()])
        self.settle("--ballot", reject=True)
        self.findings(blockers=[protected, self.issue("F3", "contract")])
        self.settle("--ballot", reject=True)
        self.findings(blockers=[protected, self.issue("F3")])
        self.assertEqual(self.settle("--ballot")["eligible"], ["F3"])
        closure = {"F1": "Replayed the repaired output path."}
        report = self.findings(resolved=closure)
        (self.d / "contract.md").write_bytes((prior / "contract.md").read_bytes())
        self.bind("contract", report["reviewers"]["contract"])
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        self.findings(resolved=closure)
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertTrue(self.settle("--verify")["sealed"])
        self.assertEqual(read(prior / "verdict.json"), archived)

    def test_missing_assessor_still_requires_independent_evidence(self):
        self.old_assignment(lenses=["contract"], risks={"parsing": "contract"})
        self.findings(missing=["contract"])
        archived = self.settle("--finalize")
        self.assertEqual(archived["missing_lenses"], ["contract"])
        self.assertEqual(archived["required_lenses"], ["code", "contract"])
        # A retired risk owner must be explicitly reassigned to a domain.
        prior = self.replay(archived)
        self.assertIn("--risk parsing", self.contract("--files", "app.py", "--prior", prior, reject=True))
        current = self.contract("--files", "app.py", "--prior", prior, "--risk", "parsing", "code")
        self.assertEqual(current["risks"], {"parsing": "code"})
        self.assertEqual(current["lenses"], ["code"])
        self.assertTrue(current["independent_acceptance"])

        check = {"parsing": {"status": "checked", "invariant": "numeric output",
                             "probe": "parse stdout", "evidence": "parsed 1"}}
        self.findings(missing=["contract"], risk_coverage=check)
        incomplete = self.settle("--preview")
        self.assertEqual(incomplete["verdict"], "needs_evidence")
        self.assertFalse(incomplete["contract_reviewed"])
        self.assertEqual(incomplete["contract_left"][0]["status"], "unverified")
        self.findings(risk_coverage=check)
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertTrue(self.settle("--verify")["contract_reviewed"])


class UXReviewer(ReviewCase):
    def test_followup_routes_by_source_independently_of_ux_category(self):
        for category, source, expected in (
            ("ux", "code", ["code"]),
            ("ux", "synthesis", ["code"]),
            ("behavior", "ux", ["code", "ux"]),
        ):
            with self.subTest(category=category, source=source):
                self.d = self.root / source
                self.scope("--files", "app.py", lenses=("code", "ux"))
                self.findings(blockers=[dict(self.issue(source=source), category=category)])
                first = self.settle("--finalize")
                self.assertEqual(first["required_lenses"], expected)
                prior = self.d
                self.d = self.root / f"{source}-followup"
                second = self.scope("--files", "app.py", "--prior", prior)
                self.assertEqual(second["lenses"], expected)
                self.assertEqual(second["prior_sources"], {"F1": [source]})

        # A coordinator can still request UX explicitly for a code finding.
        self.d = self.root / "explicit-ux"
        explicit = self.scope("--files", "app.py", "--prior", self.root / "code", lenses=("code", "ux"))
        self.assertEqual(explicit["lenses"], ["code", "ux"])

    def test_missing_ux_alone_requires_fresh_evidence_even_without_risks_or_findings(self):
        self.scope("--files", "app.py", lenses=("ux",))
        self.findings(missing=["ux"])
        first = self.settle("--finalize")
        self.assertEqual(first["verdict"], "needs_evidence")
        self.assertEqual(first["required_lenses"], ["code", "ux"])
        self.assertFalse(first["risk_coverage"])
        self.assertFalse(first["open"])

        current = self.scope("--files", "app.py", "--prior", self.next_dir())
        self.assertEqual(current["lenses"], ["code", "ux"])
        self.findings(missing=["ux"])
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        self.findings()
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "passed")
        self.assertEqual(result, self.settle("--verify"))

    def test_reject_unknown_roles_and_categories_and_unassigned_ux_sources(self):
        self.scope("--files", "app.py", lenses=("unknown",), reject=True)
        self.scope("--files", "app.py", "--risk", "lifecycle", "unknown", reject=True)
        self.scope("--files", "app.py")
        for issue in (self.issue(source="ux"), dict(self.issue(), category="unknown")):
            self.findings(blockers=[issue])
            self.settle("--ballot", reject=True)

    def test_open_ux_finding_retains_attribution_and_requires_a_fresh_review(self):
        # Earlier previews used the same schema 3 UX assignment and receipt.
        self.scope("--files", "app.py", lenses=("ux",))
        issue = dict(self.issue(source="ux"), category="ux")
        self.findings(blockers=[issue])
        self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])
        archived = self.settle("--finalize")
        self.assertEqual(archived["open"], [issue])
        self.assertEqual(self.settle("--verify"), archived)

        prior = self.next_dir()
        current = self.scope("--files", "app.py", "--prior", prior)
        self.assertCountEqual(current["lenses"], ["code", "ux"])
        self.assertEqual(current["prior"], ["F1"])
        self.findings()
        self.settle("--preview", reject=True)
        self.findings(blockers=[self.issue()])
        result = self.settle("--finalize")
        self.assertEqual(result["open"][0]["sources"], ["ux", "code"])
        self.assertCountEqual(result["required_lenses"], ["code", "ux"])
        self.assertEqual(result, self.settle("--verify"))
        write(prior / "ux.md", "changed evidence")
        self.settle("--verify", reject=True)

    def test_incomplete_ux_review_retains_risk_until_rechecked(self):
        self.scope("--files", "app.py", "--risk", "lifecycle", "ux")
        self.findings(missing=["ux"])
        first = self.settle("--finalize")
        self.assertEqual(first["missing_lenses"], ["ux"])
        self.assertEqual(first["verdict"], "needs_evidence")

        current = self.scope("--files", "app.py", "--prior", self.next_dir())
        self.assertCountEqual(current["lenses"], ["code", "ux"])
        self.assertEqual(current["risks"], {"lifecycle": "ux"})
        self.assertFalse(current["prior_gaps"])
        self.findings()
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        proof = {"lifecycle": {"status": "checked", "invariant": "Draft survives interruption",
                               "probe": "Background and resume", "evidence": "Draft text still visible"}}
        self.findings(risk_coverage=proof)
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertTrue(self.settle("--verify")["sealed"])

    def test_ux_gap_recorded_by_an_earlier_version_still_needs_explicit_closure(self):
        self.scope("--files", "app.py")
        self.findings(gaps=["Recheck unfinished ux review from round 1: reviewer unavailable"])
        archived = self.settle("--finalize")
        current = self.scope("--files", "app.py", "--prior", self.next_dir(), lenses=("ux",))
        self.assertEqual(current["prior_gaps"], archived["pending_gaps"])
        gap, = current["prior_gaps"]
        self.findings()
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        self.findings(resolved={gap: "Replayed the original failed-save scenario"})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
