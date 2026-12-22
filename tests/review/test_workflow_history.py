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


class RetiredReviewer(ReviewCase):
    def archive(self, *, risks=None, **report):
        """Reconstruct the sealed 0.5.0 shape without enabling its reviewer in a new round."""
        import sys
        sys.path.insert(0, str(self.scripts))
        from evidence import ReviewInputs, content_hash, digest, evaluate

        scope = self.scope("--files", "app.py")
        scope.update(lenses=["ux"], risks=risks or {})
        del scope["acceptance_id"]
        scope["acceptance_id"] = digest([str(self.d), scope])
        write(self.d / "scope.json", scope)
        self.findings(**report)
        self.settle("--ballot", reject=True)
        self.settle("--finalize", reject=True)
        inputs = ReviewInputs(self.d)
        receipt = evaluate(inputs, replay=True)
        write(self.d / "review.md", "0.5.0 archived review")
        receipt["artifacts"] = {**inputs.hashes, "review.md": content_hash((self.d / "review.md").read_bytes())}
        receipt["sealed"] = True
        receipt["receipt_hash"] = digest(receipt)
        write(self.d / "verdict.json", receipt)
        self.assertEqual(self.settle("--verify"), receipt)
        return self.next_dir()

    def test_cannot_select_retired_reviewer_or_file_new_ux_findings(self):
        self.scope("--files", "app.py", lenses=("ux",), reject=True)
        self.scope("--files", "app.py", "--risk", "lifecycle", "ux", reject=True)
        self.scope("--files", "app.py")
        for issue in (self.issue(source="ux"), dict(self.issue(), category="ux")):
            self.findings(blockers=[issue])
            self.settle("--ballot", reject=True)

    def test_old_source_and_open_id_survive_without_a_new_assignment(self):
        prior = self.archive(blockers=[dict(self.issue(source="ux"), category="ux")])
        current = self.scope("--files", "app.py", "--prior", prior)
        self.assertEqual(current["lenses"], ["code"])
        self.assertEqual(current["prior"], ["F1"])
        self.findings()
        self.settle("--preview", reject=True)
        self.findings(blockers=[self.issue()])
        result = self.settle("--finalize")
        self.assertEqual(result["open"][0]["sources"], ["ux", "code"])
        self.assertEqual(result["required_lenses"], ["code"])
        self.assertEqual(result, self.settle("--verify"))
        write(prior / "ux.md", "changed evidence")
        self.settle("--verify", reject=True)

    def test_incomplete_check_keeps_a_gap_and_requires_a_new_risk_owner(self):
        prior = self.archive(risks={"integration": "ux"}, missing=["ux"])
        args = ("--files", "app.py", "--prior", prior)
        self.assertIn("--risk integration", self.scope(*args, reject=True))
        current = self.scope(*args, "--risk", "integration", "seams")
        self.assertCountEqual(current["lenses"], ["code", "seams"])
        gap, = current["prior_gaps"]
        proof = {"integration": {"status": "checked", "invariant": "A save persists the edit",
                                 "probe": "Save and reopen", "evidence": "The reopened value matches"}}
        self.findings(risk_coverage=proof)
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.findings(risk_coverage=proof, resolved={gap: "Replayed the original failed-save scenario"})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
