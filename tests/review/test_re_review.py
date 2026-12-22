from cases import ReviewCase, read, write


class Continuation(ReviewCase):
    def test_missing_lens_open_sources_and_owners_survive(self):
        spec = self.scope("--by", "alice", lenses=("errors", "tests", "docs"))
        self.findings(missing=("tests",), blockers=[self.issue(source="errors")])
        first = self.settle("--finalize")
        self.assertEqual(first["verdict"], "needs_fix")
        prior = self.next_dir()
        write(self.repo / "app.py", "print(2)")
        second = self.scope("--prior", prior / "review.md", "--by", "bob", lenses=("seams",))
        self.assertCountEqual(second["lenses"], ["code", "tests", "errors", "seams"])
        self.assertCountEqual(second["implementers"], ["alice", "bob"])
        self.assertNotEqual(second["acceptance_id"], spec["acceptance_id"])
        self.assertEqual(second["prior"], ["F1"])
        self.assertEqual(read(self.d / "changeset.json")["delta"], ["app.py"])
        self.findings()
        self.settle(reject=True)
        self.findings(resolved={"F1": "confirmed new behavior"})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertEqual(read(prior / "verdict.json"), first)

    def test_same_candidate_needs_fresh_receipts(self):
        first = self.scope()
        old = self.findings(missing=("code",))
        self.settle("--finalize")
        second = self.scope("--prior", self.next_dir())
        self.assertEqual(first["candidate"], second["candidate"])
        self.assertNotEqual(first["acceptance_id"], second["acceptance_id"])
        write(self.d / "findings.json", old)
        self.settle(reject=True)

    def test_old_report_edits_before_and_during_continuation(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        original = (prior / "review.md").read_bytes()
        write(prior / "review.md", "edited")
        self.scope("--prior", prior, reject=True)
        (prior / "review.md").write_bytes(original)
        self.scope("--prior", prior)
        self.findings()
        write(prior / "findings.json", {})
        self.settle("--finalize", reject=True)

    def test_cannot_drop_or_silently_reuse_contract(self):
        self.contract(lenses=("code", "seams"))
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        self.scope("--prior", prior, reject=True)
        write(self.source, "R1 now requires a new result")
        second = self.contract("--prior", prior)
        self.assertIn("seams", second["lenses"])
        self.assertTrue(read(self.d / "changeset.json")["full_recheck"])

    def test_reverse_ancestry_and_unrelated_target_are_refused(self):
        self.git("commit", "-am", "first")
        self.scope("--base", "base", "--head", "topic")
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        self.scope("--prior", prior, "--base", "base", "--head", self.start, reject=True)
        self.scope("--prior", prior, "--commit", "HEAD", reject=True)

    def test_committed_correction_delta_and_vote_exclusion(self):
        self.git("commit", "-am", "first")
        self.scope("--base", "base", "--head", "HEAD")
        self.findings(blockers=[self.issue()])
        ballot = self.settle("--ballot")["ballot"]
        self.settle("--finalize")
        prior = self.next_dir()
        write(self.repo / "other.txt", "fixed")
        self.git("commit", "-am", "second")
        self.scope("--prior", prior, "--base", "base", "--head", "HEAD")
        self.assertEqual(read(self.d / "changeset.json")["delta"], ["other.txt"])
        self.findings(blockers=[self.issue()])
        self.vote(1, ballot, "a")
        self.vote(2, ballot, "b")
        self.assertEqual(self.settle()["verdict"], "needs_fix")

    def test_undeclared_duplicate_closure_and_prior_missing(self):
        self.scope("--prior", self.root / "missing", reject=True)
        self.scope()
        self.findings(blockers=[self.issue()], resolved={"F1": "already addressed"})
        self.settle(reject=True)

    def test_once_uncommitted_edits_are_retained_after_commit(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        write(self.repo / "other.txt", "additional change")
        self.git("commit", "-am", "both")
        self.scope("--prior", prior)
        changes = read(self.d / "changeset.json")
        self.assertEqual(changes["target"]["base"], self.start)
        self.assertEqual(set(changes["files"]), {"app.py", "other.txt"})
        self.assertIn("other.txt", changes["delta"])

    def test_commit_review_includes_intermediate_commits(self):
        self.git("commit", "-am", "first")
        self.scope("--commit", "HEAD")
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        write(self.repo / "new.py", "print(2)")
        self.git("add", "new.py")
        self.git("commit", "-qm", "intermediate")
        write(self.repo / "app.py", "print(3)")
        self.git("commit", "-am", "last")
        self.scope("--prior", prior, "--commit", "HEAD")
        changes = read(self.d / "changeset.json")
        self.assertEqual(set(changes["delta"]), {"app.py", "new.py"})
        self.assertEqual(changes["target"]["base"], self.start)
        self.findings()
        self.assertEqual(self.settle()["verdict"], "passed")

    def test_unresolved_evidence_gap_survives_fix_and_requires_proof(self):
        self.scope(lenses=("code", "errors"))
        self.findings(blockers=[self.issue()], gaps=["device unavailable"])
        initial = self.settle("--finalize")
        prior = self.next_dir()
        spec = self.scope("--prior", prior)
        self.assertIn("errors", spec["lenses"])
        self.assertEqual(spec["prior_gaps"], initial["pending_gaps"])
        self.findings(resolved={"F1": "fixed"})
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        key = next(iter(spec["prior_gaps"]))
        self.findings(resolved={"F1": "fixed", key: "device test executed"})
        self.assertEqual(self.settle()["verdict"], "passed")

    def test_ordinary_findings_cannot_be_exempted_from_votes_on_follow_up(self):
        self.contract()
        self.findings(blockers=[self.issue()])
        self.settle("--finalize")
        self.contract("--prior", self.next_dir())
        self.findings(blockers=[dict(self.issue(), sources=["code", "contract"])])
        self.settle("--ballot", reject=True)
        self.findings(blockers=[self.issue()])
        self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])

    def test_unmet_requirement_retains_specialist(self):
        self.contract(lenses=("code", "tests"))
        self.findings(coverage={"R1": {"status": "unmet", "evidence": "missing test", "sources": ["tests"]}})
        verdict = self.settle("--finalize")
        self.assertEqual(verdict["open"][0]["sources"], ["contract", "tests"])
        prior = self.next_dir()
        second = self.contract("--prior", prior)
        self.assertIn("tests", second["lenses"])

    def test_local_deletion_cannot_hide_an_intermediate_commit(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        path = self.repo / "regression.py"
        write(path, "print(3)")
        self.git("add", "regression.py")
        self.git("commit", "-qm", "additional file")
        path.unlink()
        self.scope("--prior", prior)
        data = read(self.d / "changeset.json")
        self.assertIn("regression.py", data["files"])
        self.assertIn("regression.py", data["delta"])
        self.assertEqual(data["files"]["regression.py"][0], "absent")

    def test_open_sources_survive_more_than_one_correction(self):
        self.scope(lenses=("code", "tests"))
        self.findings(blockers=[self.issue(source="tests")])
        self.settle("--finalize")
        self.scope("--prior", self.next_dir())
        self.findings(blockers=[self.issue(source="code")])
        second = self.settle("--finalize")
        self.assertCountEqual(second["open"][0]["sources"], ["code", "tests"])
        prior = self.d
        self.d = self.root / "third"
        spec = self.scope("--prior", prior)
        self.assertIn("tests", spec["lenses"])
        self.findings(resolved={"F1": "assertion now detects the bug"})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")

    def test_prior_expert_text_is_not_a_fresh_review(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        write(self.repo / "app.py", "print(42)")
        self.scope("--prior", prior)
        self.findings()
        (self.d / "code.md").write_bytes((prior / "code.md").read_bytes())
        self.bind("code", "code-reviewer")
        result = self.settle()
        self.assertEqual(result["verdict"], "needs_evidence")
        self.assertIn("code", result["missing_lenses"])
        self.assertIn("Prior report reused", result["gaps"][0])
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")

    def test_whole_review_history_remains_bound(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        first = self.next_dir()
        self.scope("--prior", first)
        self.findings()
        self.settle("--finalize")
        previous = self.d
        self.d = self.root / "third"
        self.scope("--prior", previous)
        self.findings()
        write(first / "code.md", "changed after two rounds")
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "review.md").exists())
        self.d = self.root / "new"
        self.scope("--prior", previous, reject=True)

    def test_an_old_summary_does_not_count_as_a_new_expert_report(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        self.scope("--prior", prior)
        self.findings()
        (self.d / "code.md").write_bytes((prior / "review.md").read_bytes())
        self.bind("code", "code-reviewer")
        result = self.settle()
        self.assertEqual(result["missing_lenses"], ["code"])
        self.assertIn("Prior report reused", result["gaps"][0])

    def test_closed_issue_does_not_accumulate_unrelated_sources_on_reopening(self):
        self.scope(lenses=("tests", "code"))
        self.findings(blockers=[self.issue(source="tests")])
        self.settle("--finalize")
        self.scope("--prior", self.next_dir())
        self.findings(resolved={"F1": "test repaired"})
        self.settle("--finalize")
        before = self.d
        self.d = self.root / "third"
        self.scope("--prior", before)
        self.findings(blockers=[self.issue(source="code")])
        self.settle("--finalize")
        before = self.d
        self.d = self.root / "fourth"
        latest = self.scope("--prior", before)
        self.assertNotIn("tests", latest["lenses"])


class ArchiveBoundary(ReviewCase):
    def test_legacy_v4_findings_can_be_sealed_verified_and_carried_forward(self):
        import json
        import hashlib

        scope = self.scope("--files", "app.py")
        for field in ("review_schema", "risks", "acceptance_id"):
            del scope[field]
        payload = json.dumps([str(self.d), scope], sort_keys=True, ensure_ascii=False).encode()
        scope["acceptance_id"] = hashlib.sha256(payload).hexdigest()
        write(self.d / "scope.json", scope)
        old = {"id": "gap/partial-save", "sources": ["code"], "action": "correct",
               "locations": ["app.py:1"], "evidence": "partial write"}
        self.findings(blockers=[old], notes=["Earlier free-form note"])
        first = self.settle("--finalize")
        self.assertNotIn("review_schema", first)
        self.assertEqual(first["notes"], ["Earlier free-form note"])
        self.assertEqual(self.settle("--verify"), first)
        prior = self.next_dir()
        current = self.scope("--files", "app.py", "--prior", prior)
        self.assertEqual(current["review_schema"], 3)
        self.findings(blockers=[self.issue(name=old["id"])])
        self.assertEqual(self.settle("--finalize")["open"][0]["id"], old["id"])
        self.assertEqual(self.settle("--verify")["verdict"], "needs_fix")

    def test_old_ballots_replay_only_for_archived_v3_decisions(self):
        import sys
        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        from evidence import ReviewInputs, content_hash, digest, evaluate

        for archived in (False, True):
            with self.subTest(archived=archived):
                self.d = self.root / f"legacy-{archived}"
                spec = self.scope("--files", "app.py")
                spec["ballot_version"] = 3
                del spec["review_schema"], spec["risks"]
                spec.pop("acceptance_id")
                spec["acceptance_id"] = digest([str(self.d), spec])
                write(self.d / "scope.json", spec)
                report = self.findings(blockers=[self.issue()])
                inputs = ReviewInputs(self.d)
                # Construct the original ballot independently of the new algorithm.
                old = digest([spec, report, {"code": inputs.hashes["code.md"],
                                            "code.json": inputs.hashes["code.json"]}])
                for slot in (1, 2):
                    self.vote(slot, old, str(slot))
                if archived:
                    inputs = ReviewInputs(self.d)
                    receipt = evaluate(inputs, archived_v3=True)
                    self.assertEqual(receipt["verdict"], "passed")
                    write(self.d / "review.md", "v3 report")
                    receipt["artifacts"] = {**inputs.hashes,
                                            "review.md": content_hash((self.d / "review.md").read_bytes())}
                    receipt["sealed"] = True
                    receipt["receipt_hash"] = digest(receipt)
                    write(self.d / "verdict.json", receipt)
                else:
                    self.assertNotEqual(self.settle("--ballot")["ballot"], old)
                    receipt = self.settle("--finalize")
                    self.assertEqual(receipt["verdict"], "needs_fix")
                    self.assertFalse(receipt["voters"])
                self.assertEqual(self.settle("--verify"), receipt)
                prior = self.d
                self.d = self.root / f"current-{archived}"
                current = self.scope("--files", "app.py", "--prior", prior)
                self.assertEqual(current["ballot_version"], 4)
                self.assertEqual(current["prior"], [] if archived else ["F1"])

    def test_truncated_expert_body_seals_as_a_gap_and_stays_bound(self):
        for signed in (False, True):
            with self.subTest(signed=signed):
                self.d = self.root / f"round-{signed}"
                self.scope("--files", "app.py", lenses=("code", "tests"))
                self.findings(missing=() if signed else ("tests",))
                broken = self.d / "tests.md"
                broken.write_bytes("测试".encode()[:-1])
                if signed:
                    self.bind("tests", "tests-reviewer")
                preview = self.settle("--preview")
                self.assertEqual(preview["missing_lenses"], ["tests"])
                self.assertEqual(preview["verdict"], "needs_evidence")
                self.assertIn("UTF-8", preview["gaps"][0])
                sealed = self.settle("--finalize")
                self.assertEqual(sealed["verdict"], "needs_evidence")
                self.assertEqual(sealed, self.settle("--verify"))
                prior = self.d
                self.d = self.root / f"next-{signed}"
                current = self.scope("--files", "app.py", "--prior", prior)
                self.assertIn("tests", current["lenses"])
                self.findings()
                self.assertEqual(self.settle()["verdict"], "passed")
                broken.write_bytes(b"\xff")
                self.assertIn("sealed evidence", self.settle(reject=True))
                self.d = prior
                self.assertIn("sealed evidence", self.settle("--verify", reject=True))

    def test_missing_receipt_cannot_turn_verification_into_preview(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        (self.d / "verdict.json").unlink()
        self.settle(reject=True)
        write(self.d / "review.md", "changed")
        self.settle(reject=True)

    def test_late_votes_cannot_enter_history(self):
        self.scope()
        self.findings(blockers=[self.issue()])
        ballot = self.settle("--ballot")["ballot"]
        self.vote(1, ballot, "one")
        self.assertEqual(self.settle("--finalize")["verdict"], "needs_fix")
        self.vote(2, ballot, "two")
        self.vote(3, ballot, "three")
        self.settle(reject=True)
        self.scope("--prior", self.next_dir(), reject=True)

    def test_new_file_for_missing_lens_cannot_rewrite_history(self):
        self.scope(lenses=("code","tests"))
        self.findings(missing=("tests",))
        self.settle("--finalize")
        write(self.d / "tests.md", "late submission")
        self.scope("--prior", self.next_dir(), reject=True)

    def test_vote_changed_between_evaluation_and_seal(self):
        import sys
        from unittest.mock import patch

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        import settle
        self.scope()
        self.findings(blockers=[self.issue()])
        ballot = self.settle("--ballot")["ballot"]
        for n in (1, 2, 3):
            self.vote(n, ballot, str(n), real=n == 3, belongs=True)
        result = settle.settle(self.d)
        self.assertEqual(result["verdict"], "passed")
        original = settle.write_once
        def change_after_markdown(path, data):
            output = original(path, data)
            if path.name == "review.md":
                self.vote(2, ballot, "2", real=True, belongs=True)
            return output
        with patch.object(settle, "write_once", change_after_markdown), self.assertRaises(ValueError):
            settle.finalize(self.d, result)
        self.assertFalse((self.d / "verdict.json").exists())
        self.assertFalse((self.d / "review.md").exists())
        self.assertEqual(self.settle("--finalize")["verdict"], "needs_fix")

    def test_switching_named_heads_is_not_a_continuation(self):
        self.git("commit","-am","branch one")
        self.scope("--base","base","--head","topic")
        self.findings()
        self.settle("--finalize")
        self.git("checkout","-qb","other-task")
        write(self.repo / "other.txt","changed")
        self.git("commit","-am","new task")
        self.scope("--prior",self.next_dir(),"--base","base","--head","other-task",reject=True)

    def test_deferral_change_reopens_original_lenses(self):
        self.contract("--defer","R1",lenses=("code","tests"))
        self.findings(coverage={"R1":{"status":"deferred","evidence":"part 2","authorization":"approved",
                                      "owner":"part 2"}})
        self.settle("--finalize")
        spec=self.contract("--prior", self.next_dir())
        self.assertIn("tests",spec["lenses"])
        self.assertTrue(read(self.d / "changeset.json")["full_recheck"])

    def test_preview_is_not_verification_and_missing_outputs_cannot_be_certified(self):
        self.scope()
        self.findings()
        self.assertFalse(self.settle("--preview")["sealed"])
        self.assertFalse(self.settle()["sealed"])
        self.settle("--verify", reject=True)
        record = self.settle("--finalize")
        self.assertTrue(record["sealed"])
        self.assertEqual(record, self.settle("--verify"))
        self.assertEqual(record, self.settle())
        report, verdict = self.d / "review.md", self.d / "verdict.json"
        saved = report.read_bytes(), verdict.read_bytes()
        for absent in ((report,), (verdict,), (report,verdict)):
            for path in absent:
                path.unlink()
            self.settle("--verify", reject=True)
            self.assertTrue(all(not path.exists() for path in absent))
            report.write_bytes(saved[0])
            verdict.write_bytes(saved[1])
        write(self.repo / "app.py", "print(99)")
        self.settle("--verify", reject=True)

    def test_late_expert_write_cannot_commit_a_stale_pass(self):
        import sys
        from unittest.mock import patch

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        import settle
        self.scope(lenses=("tests",))
        self.findings()
        result = settle.settle(self.d)
        original = settle.write_once
        def late(path, data):
            owned = original(path, data)
            if path.name == "review.md":
                write(self.d / "tests.md", "")
            return owned
        with patch.object(settle, "write_once", late), self.assertRaises(ValueError):
            settle.finalize(self.d, result)
        self.assertFalse((self.d / "review.md").exists())
        self.assertFalse((self.d / "verdict.json").exists())
        prior = self.next_dir()
        self.scope("--prior", prior, reject=True)

    def test_invalid_json_never_leaves_an_early_summary(self):
        self.scope()
        self.findings()
        path = self.d / "findings.json"
        write(path, dict(read(path), score=float("nan")))
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "review.md").exists())
        self.assertFalse((self.d / "verdict.json").exists())
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")

    def test_history_rejects_even_internally_hashed_mixed_vote_snapshot(self):
        import hashlib
        import json
        self.scope()
        self.findings(blockers=[self.issue()])
        ballot = self.settle("--ballot")["ballot"]
        for slot in (1,2,3):
            self.vote(slot, ballot, str(slot), real=slot==3, belongs=True)
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "passed")
        # Recreate the former on-disk race: earlier decisions, later valid input hashes.
        self.vote(2, ballot, "2", real=True, belongs=True)
        result["artifacts"]["verify-2.json"] = hashlib.sha256((self.d / "verify-2.json").read_bytes()).hexdigest()
        result.pop("receipt_hash")
        result["receipt_hash"] = hashlib.sha256(json.dumps(result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        write(self.d / "verdict.json",result)
        self.assertEqual(self.settle("--preview")["verdict"], "needs_fix")
        self.assertIn("archived evidence", self.settle("--verify", reject=True))
        self.assertIn("archived evidence", self.scope("--prior",self.next_dir(),reject=True))

    def test_branch_switch_behind_head_is_detected(self):
        self.git("commit", "-am", "change")
        self.scope("--base","base","--head","HEAD")
        self.findings()
        self.git("checkout","-qb","another-task")
        self.settle("--finalize", reject=True)

    def test_failure_after_report_publish_rolls_back_only_own_files(self):
        import sys
        from unittest.mock import patch

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        import settle

        self.scope()
        self.findings()
        original = settle.write_once

        def fail_receipt(path, data):
            if path.name == "verdict.json":
                raise OSError("fixture receipt unavailable")
            return original(path, data)

        with patch.object(settle, "write_once", fail_receipt), self.assertRaises(OSError):
            settle.finalize(self.d)
        self.assertFalse((self.d / "review.md").exists())
        self.assertFalse((self.d / "verdict.json").exists())
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")

    def test_late_runtime_receipt_is_rejected_by_both_readers(self):
        spec = self.scope()
        self.findings()
        self.settle("--finalize")
        write(self.d / "verification-result.json",
              {"candidate": spec["candidate"], "acceptance_id": spec["acceptance_id"], "verifier": "qa"})
        self.settle("--verify", reject=True)
        self.scope("--prior", self.next_dir(), reject=True)

    def test_two_publishers_cannot_roll_back_the_others_report(self):
        import sys
        from unittest.mock import patch

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        import settle

        self.scope()
        self.findings()
        first = settle.write_once
        attempts = []

        def concurrent(path, data):
            if path.name == "verdict.json":
                # The second process tries to finish while only review.md is present.
                attempts.append(self.settle("--finalize",reject=True))
            return first(path,data)

        with patch.object(settle, "write_once", concurrent):
            primary = settle.finalize(self.d)
        self.assertEqual(len(attempts),1)
        self.assertEqual(primary,self.settle("--verify"))
        self.assertEqual(primary,self.settle("--finalize"))

    def test_unqualified_legacy_target_cannot_be_reinterpreted(self):
        import sys

        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        from evidence import ReviewInputs, content_hash, digest, evaluate

        self.git("commit", "-am", "one")
        spec = self.scope("--base", "refs/heads/base", "--head", "topic")
        # Reconstruct a legacy archive from typed evidence. It contains the old
        # SHA but no record of whether topic denoted a branch or a tag.
        changes = read(self.d / "changeset.json")
        changes["target"].pop("references")
        spec["selector"].pop("references")
        spec["ballot_version"] = 2
        del spec["review_schema"], spec["risks"]
        spec["candidate"] = spec["changeset_hash"] = digest(changes)
        spec.pop("acceptance_id")
        spec["acceptance_id"] = digest([str(self.d), spec])
        write(self.d / "scope.json", spec)
        write(self.d / "changeset.json", changes)
        self.findings()
        snapshot = ReviewInputs(self.d)
        verdict = evaluate(snapshot)
        write(self.d / "review.md", "first review")
        verdict["artifacts"] = {**snapshot.hashes, "review.md": content_hash((self.d / "review.md").read_bytes())}
        verdict["receipt_hash"] = digest(verdict)
        write(self.d / "verdict.json", verdict)
        self.git("branch", "-m", "renamed")
        self.git("tag", "topic")
        self.assertIn("frozen namespace", self.settle("--verify", reject=True))
        prior = self.next_dir()
        msg = self.scope("--prior", prior, "--base", "refs/heads/base", "--head", "topic", reject=True)
        self.assertIn("frozen namespace", msg)
