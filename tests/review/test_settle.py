from cases import ReviewCase, read, write


class Challenges(ReviewCase):
    def setUp(self):
        super().setUp()
        self.scope("--by", "author")

    def ballot(self, **fields):
        self.findings(blockers=[self.issue()], **fields)
        return self.settle("--ballot")["ballot"]

    def test_single_valid_vote_and_missing_votes_cannot_demote(self):
        ballot = self.ballot()
        self.vote(1, ballot, "a")
        result = self.settle()
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(len(result["warnings"]), 2)
        self.assertFalse(result["demoted"])

    def test_reject_implementers_experts_synthesizer_and_duplicate_voters(self):
        ballot = self.ballot()
        for excluded in ("lead", " author ", "code-reviewer"):
            self.vote(1, ballot, excluded)
            self.vote(2, ballot, "one")
            self.vote(3, ballot, " one ")
            result = self.settle()
            self.assertEqual(result["voters"], ["one"])
            self.assertEqual(result["verdict"], "needs_fix")

    def test_inconclusive_mixed_rejections_become_a_note(self):
        ballot = self.ballot()
        self.vote(1, ballot, "a")
        self.vote(2, ballot, "b", real=True)
        self.vote(3, ballot, "c", real=True, belongs=True)
        result = self.settle()
        self.assertEqual(result["demoted"][0]["disposition"], "note")
        self.assertFalse(result["discoveries"])
        self.assertEqual(result["verdict"], "passed")

    def test_discovery_survives_demotion(self):
        ballot = self.ballot()
        for n in (1, 2):
            self.vote(n, ballot, str(n), real=True)
        result = self.settle("--finalize")
        self.assertEqual(result["demoted"][0]["disposition"], "discovery")
        self.assertIn("app.py:1", result["discoveries"][0])
        self.assertIn("app.py:1", (self.d / "review.md").read_text())

    def test_majority_cannot_remove_a_gap(self):
        ballot = self.ballot(gaps=["unavailable environment"])
        for n in (1, 2):
            self.vote(n, ballot, str(n))
        result = self.settle()
        self.assertEqual(result["demoted"][0]["disposition"], "disproved")
        self.assertEqual(result["verdict"], "needs_evidence")

    def test_ballot_expires_if_lens_or_findings_change(self):
        ballot = self.ballot()
        for n in (1, 2):
            self.vote(n, ballot, str(n))
        self.assertEqual(self.settle()["verdict"], "passed")
        write(self.d / "code.md", "new proof")
        self.assertIn("code", self.settle(reject=True))
        self.bind("code", "code-reviewer")
        changed = self.settle()
        self.assertEqual(changed["verdict"], "needs_fix")
        self.assertFalse(changed["voters"])
        self.findings(blockers=[self.issue(action="ask")])
        self.assertEqual(self.settle()["verdict"], "blocked")

    def test_valid_expert_resubmission_also_expires_votes(self):
        ballot = self.ballot()
        for n in (1, 2):
            self.vote(n, ballot, str(n))
        self.assertEqual(self.settle()["verdict"], "passed")
        spec = read(self.d / "scope.json")
        (self.d / "code.json").rename(self.root / "old.json")
        write(self.d / "code.md", "fresh evidence")
        self.settle("--submit", "code", "--by", "code-reviewer", "--candidate", spec["candidate"],
                    "--acceptance-id", spec["acceptance_id"])
        result = self.settle()
        self.assertFalse(result["missing_lenses"])
        self.assertNotEqual(result["ballot"], ballot)
        self.assertEqual(sum("stale ballot" in w for w in result["warnings"]), 2)
        self.assertEqual([b["id"] for b in result["open"]], ["F1"])
        for n in (1, 2):
            self.vote(n, result["ballot"], str(n))
        self.assertEqual(self.settle()["verdict"], "passed")

    def test_invalid_votes_are_not_counted(self):
        ballot = self.ballot(participants=["other"])
        self.vote(1, ballot, "other")
        self.vote(2, ballot, "b", real="false")
        self.vote(3, "expired", "c")
        verdict = self.settle()
        self.assertFalse(verdict["voters"])
        self.assertEqual(verdict["verdict"], "needs_fix")

    def test_contract_failure_is_not_eligible_for_demotion(self):
        self.next_dir()
        self.contract()
        self.findings(coverage={"R1": {"status": "unmet", "evidence": "missing output"}},
                      blockers=[self.issue("F1", "code")])
        ballot = self.settle("--ballot")
        self.assertEqual(ballot["eligible"], ["F1"])
        for slot in (1, 2, 3):
            self.vote(slot, ballot["ballot"], f"v{slot}")
        result = self.settle()
        self.assertEqual([item["id"] for item in result["open"]], ["contract/R1"])
        self.assertEqual(result["verdict"], "needs_fix")

    def test_demotion_recomputes_action_from_remaining(self):
        self.findings(blockers=[self.issue(action="ask"), self.issue("F2", action="replan")])
        ballot = self.settle("--ballot")["ballot"]
        self.assertEqual(self.settle()["verdict"], "blocked")
        self.vote(1, ballot, "a")
        self.vote(2, ballot, "b")
        self.assertEqual(self.settle()["verdict"], "needs_replan")

    def test_preserve_edited_markdown(self):
        self.findings()
        self.settle("--finalize")
        write(self.d / "review.md", "handwritten")
        self.settle("--finalize", reject=True)
        self.settle(reject=True)
        self.assertEqual((self.d / "review.md").read_text().strip(), "handwritten")

    def test_malformed_and_reserved_ids_are_refused(self):
        for issue in (self.issue("verify/cli"), self.issue("contract/R1"), self.issue(source=" tests ")):
            self.findings(blockers=[issue])
            self.settle(reject=True)
        self.findings(blockers=[self.issue(), self.issue()])
        self.settle(reject=True)
        duplicate = read(self.d / "findings.json")
        self.assertEqual(len(duplicate["blockers"]), 2)

    def test_review_shows_all_votes_for_upheld_blocker(self):
        ballot = self.ballot()
        for n in (1, 2, 3):
            self.vote(n, ballot, f"v{n}", real=True, belongs=True)
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(len(result["challenges"]["F1"]), 3)
        self.assertIn("支持 3", (self.d / "review.md").read_text())

    def test_report_retains_mixed_note_evidence(self):
        ballot = self.ballot()
        self.vote(1, ballot, "a")
        self.vote(2, ballot, "b", real=True)
        result = self.settle("--finalize")
        self.assertIn("app.py:1", result["notes"][0])
        report = (self.d / "review.md").read_text()
        self.assertIn("app.py:1", report)
        self.assertIn("反对 2", report)


class VoteBoundaries(ReviewCase):
    def start_ballot(self, *issues):
        self.scope()
        self.findings(blockers=issues or [self.issue()])
        return self.settle("--ballot")["ballot"]

    def test_conflicting_votes_do_not_depend_on_file_order(self):
        ballot = self.start_ballot()
        self.vote(3, ballot, "b")
        for opposite in (False, True):
            self.vote(1, ballot, " a ", real=opposite, belongs=True)
            self.vote(2, ballot, "a", real=not opposite, belongs=True)
            verdict = self.settle()
            self.assertEqual(verdict["verdict"], "needs_fix")
            self.assertEqual([v["reviewer"] for v in verdict["challenges"]["F1"]], ["b"])
            self.assertTrue(any("conflict" in warning for warning in verdict["warnings"]))

    def test_dispute_on_one_item_does_not_erase_another_vote(self):
        ballot = self.start_ballot(self.issue(), self.issue("F2"))
        for i, name in enumerate(["a", " a", "b"], 1):
            write(self.d / f"verify-{i}.json", {"ballot": ballot, "reviewer": name, "votes": [
                {"id": "F1", "real": i == 1, "belongs": True, "reason": "F1 observation"},
                {"id": "F2", "real": False, "belongs": False, "reason": "F2 check"}]})
        verdict = self.settle()
        self.assertEqual([f["id"] for f in verdict["open"]], ["F1"])
        self.assertEqual([f["id"] for f in verdict["demoted"]], ["F2"])

    def test_registered_verifier_cannot_demote(self):
        initial = self.start_ballot()
        spec = read(self.d / "scope.json")
        verifier = {k: spec[k] for k in ("candidate", "acceptance_id")}
        for name in ("verification.json", "verification-result.json"):
            path = self.d / name
            write(path, dict(verifier, verifier=" qa "))
            ballot = self.settle("--ballot")["ballot"]
            self.assertNotEqual(ballot, initial)
            for n, who in enumerate(["qa", "second", "third"], 1):
                self.vote(n, ballot, who, real=n == 3, belongs=True)
            result = self.settle()
            self.assertNotIn("qa", result["voters"])
            self.assertEqual(result["voters"], ["second", "third"])
            self.assertEqual(result["verdict"], "needs_fix")
            write(path, dict(verifier, verifier="qa", acceptance_id="old"))
            self.settle(reject=True)
            path.unlink()

    def test_role_receipt_removal_or_replacement_never_revives_a_rejected_vote(self):
        self.start_ballot()
        scope = read(self.d / "scope.json")
        identity = {k: scope[k] for k in ("candidate", "acceptance_id")}
        for name in ("shape.json", "verification.json", "verification-result.json"):
            with self.subTest(name=name):
                role = "reviewer" if name == "shape.json" else "verifier"
                path = self.d / name
                write(path, {**identity, role: "qa"})
                ballot = self.settle("--ballot")["ballot"]
                self.vote(1, ballot, "qa")
                self.vote(2, ballot, "other")
                self.vote(3, ballot, "third", real=True, belongs=True)
                self.assertEqual(self.settle()["voters"], ["other", "third"])
                write(path, {**identity, role: "replacement"})
                self.assertEqual(self.settle()["voters"], [])
                path.unlink()
                result = self.settle()
                self.assertNotEqual(result["ballot"], ballot)
                self.assertFalse(result["voters"])
                self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(self.settle("--finalize")["verdict"], "needs_fix")
        self.assertEqual(self.settle("--verify")["open"][0]["id"], "F1")

    def test_nonfinite_vote_cannot_demote_or_leave_a_false_pass(self):
        ballot = self.start_ballot()
        self.vote(1, ballot, "one")
        self.vote(2, ballot, "two")
        self.vote(3, ballot, "three", real=True, belongs=True)
        path = self.d / "verify-1.json"
        vote = path.read_text()
        for value in ("NaN", "Infinity", "-Infinity", "1e9999"):
            write(path, vote.replace('"reason":', '"confidence": ' + value + ', "reason":'))
            trial = self.settle()
            self.assertEqual(trial["verdict"], "needs_fix")
            self.assertNotIn("one", trial["voters"])
            self.assertTrue(trial["warnings"])
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertNotIn("**passed**", (self.d / "review.md").read_text())

    def test_no_phantom_disposition_even_at_ballot_time(self):
        self.scope()
        self.findings(resolved={"F99": "fixed"})
        self.settle("--ballot", reject=True)
        self.settle("--finalize", reject=True)

    def test_demoting_cannot_mask_a_double_disposition(self):
        import sys

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        from evidence import ReviewInputs, ballot_digest

        self.start_ballot()
        self.settle("--finalize")
        self.scope("--prior", self.next_dir())
        report = self.findings(blockers=[self.issue()], resolved={"F1": "fixed"})
        self.settle("--ballot", reject=True)
        # Even matching votes from a prior client cannot turn contradictory
        # synthesis into a valid closure after demotion.
        ballot = ballot_digest(ReviewInputs(self.d), report, [])
        for i in (1, 2):
            self.vote(i, ballot, f"v-{i}")
        self.assertIn("open finding", self.settle("--finalize", reject=True))

    def test_submitted_but_omitted_specialist_cannot_vote(self):
        self.scope(lenses=("code","tests"))
        report=self.findings(blockers=[self.issue()])
        specialist=report["reviewers"].pop("tests")
        report["gaps"]=["incomplete tests review"]
        write(self.d/"findings.json",report)
        ballot=self.settle("--ballot")["ballot"]
        self.vote(1,ballot,specialist)
        self.vote(2,ballot,"b")
        self.vote(3,ballot,"c",real=True,belongs=True)
        result=self.settle("--finalize")
        self.assertNotIn(specialist,result["voters"])
        self.assertEqual(result["verdict"],"needs_fix")
        self.assertEqual(result["missing_lenses"],["tests"])

    def test_unaccepted_expert_still_binds_ballot_and_prior(self):
        self.scope("--files", "app.py", lenses=("code", "tests"))
        self.findings(blockers=[self.issue()], reviewers={"code": "code-reviewer"})
        ballot = self.settle("--ballot")["ballot"]
        self.vote(1, ballot, "tests-reviewer")
        self.vote(2, ballot, "second")
        self.assertEqual(self.settle()["voters"], ["second"])
        (self.d / "tests.json").rename(self.root / "withdrawn.json")
        result = self.settle("--finalize")
        self.assertNotEqual(result["ballot"], ballot)
        self.assertFalse(result["voters"])
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(self.scope("--files", "app.py", "--prior", self.next_dir())["prior"], ["F1"])

    def test_unpaired_surrogates_in_a_vote_cannot_break_valid_votes(self):
        ballot = self.start_ballot()
        for slot in range(1,4):
            self.vote(slot,ballot,str(slot),real=slot==3,belongs=True)
        path=self.d/"verify-1.json"
        path.write_text(path.read_text().replace("measured on baseline",r"\ud800"))
        verdict=self.settle("--finalize")
        self.assertNotIn("1",verdict["voters"])
        self.assertEqual(verdict["verdict"],"needs_fix")
