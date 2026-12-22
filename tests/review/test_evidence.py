from cases import ReviewCase, read, write


class Evidence(ReviewCase):
    def test_no_phantom_contract_when_reviewing_code_only(self):
        self.scope()
        self.findings()
        result = self.settle("--finalize")
        self.assertFalse(result["contract_reviewed"])
        self.assertIn("未进行需求验收", (self.d / "review.md").read_text())
        self.assertEqual(result, self.settle("--finalize"))

    def test_explicit_criteria_need_sources_and_a_review(self):
        self.scope("--items", "R1", reject=True)
        self.scope("--source", self.source, reject=True)
        self.scope(lenses=("contract",), reject=True)
        self.assertTrue(self.contract("--independent-acceptance")["independent_acceptance"])
        self.findings(missing=("contract",))
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.findings(coverage={})
        self.assertEqual(self.settle()["verdict"], "needs_evidence")

    def test_changed_source_or_borrowed_evidence(self):
        self.contract()
        report = self.findings()
        write(self.source, "R1: output 2")
        self.settle("--finalize", reject=True)
        self.next_dir()
        self.contract()
        self.findings()
        write(self.d / "findings.json", report)
        self.settle(reject=True)

    def test_only_authorized_deferral(self):
        row = {"R1": {"status": "deferred", "authorization": "approved part 2", "evidence": "brief",
                      "owner": "release team"}}
        self.contract()
        self.findings(coverage=row)
        self.settle(reject=True)
        self.next_dir()
        self.contract("--defer", "R1")
        self.findings(coverage=row)
        self.assertEqual(self.settle()["verdict"], "passed")
        del row["R1"]["authorization"]
        self.findings(coverage=row)
        self.settle(reject=True)

    def test_reviewers_cannot_review_own_change(self):
        self.scope("--by", "alice", "--by", "bob")
        self.findings(reviewers={"code": " alice "})
        self.settle(reject=True)

    def test_unreadable_report_and_duplicates(self):
        self.scope()
        self.findings()
        write(self.d / "code.md", " ")
        self.assertEqual(self.settle()["missing_lenses"], ["code"])
        write(self.d / "findings.json", '{"gaps":[],"gaps":[]}')
        self.settle(reject=True)

    def test_caller_owned_contract_cannot_be_replaced_or_bypassed(self):
        self.d.mkdir()
        write(self.d / "scope.json", {"candidate": "owned-by-caller", "acceptance_id": "caller-scope",
                                       "lenses": ["code"], "requirements": [], "round": 1, "pass": 1})
        self.findings()
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "review.md").exists())

    def test_dropping_origin_cannot_bypass_scope_checks(self):
        self.contract()
        self.findings()
        self.settle("--finalize")
        spec = read(self.d / "scope.json")
        spec.pop("origin")
        write(self.d / "scope.json", spec)
        write(self.repo / "app.py", "print(0)")
        self.settle(reject=True)
        self.settle("--ballot", reject=True)

    def test_blank_source_is_not_an_acceptance_contract(self):
        write(self.source, "  \t\n")
        self.contract(reject=True)
        self.assertFalse(self.d.exists())

    def test_unicode_blank_and_binary_contract_sources(self):
        self.source.write_bytes(("\ufeff" + "\u3000" * 400000 + "\u00a0\t\r\n").encode())
        self.contract(reject=True)
        self.source.write_bytes(b"\x89PNG\r\n\x1a\n")
        self.assertEqual(self.contract()["requirements"], ["R1"])

    def test_bom_only_expert_is_not_a_report(self):
        self.contract("--independent-acceptance")
        self.findings()
        for data in ("\ufeff", "\ufeff\u3000\t\u00a0\n"):
            write(self.d / "contract.md", data)
            result = self.settle()
            self.assertEqual(result["missing_lenses"], ["contract"])
            self.assertEqual(result["verdict"], "needs_evidence")
        write(self.d / "contract.md", "\ufeff验收已按原始要求核对")
        self.bind("contract", "contract-reviewer")
        self.assertEqual(self.settle()["verdict"], "passed")


class ExpertBoundary(ReviewCase):
    def delegated(self, version, **fields):
        self.d = self.root / f"delegated-{version}"
        self.d.mkdir()
        ids = {"candidate": "A", "acceptance_id": "current"}
        write(self.d / "scope.json", {**ids, "lenses": ["code"], "requirements": ["R1"],
                                      "pass": 1, "round": 1, "ballot_version": version})
        write(self.d / "changeset.json", ids)
        self.findings(blockers=[self.issue()], **fields)
        return ids

    def test_delegated_changeset_required_at_every_entry_point(self):
        for version in (3, 4):
            ids = self.delegated(version)
            submit = ("--submit", "code", "--by", "code-reviewer",
                      "--candidate", ids["candidate"], "--acceptance-id", ids["acceptance_id"])
            (self.d / "code.json").unlink()
            self.settle(*submit)
            ballot = self.settle("--ballot")["ballot"]
            self.vote(1, ballot, "one")
            self.vote(2, ballot, "two")
            self.assertEqual(self.settle("--preview")["verdict"], "passed")
            manifest = self.d / "changeset.json"
            for key in ("acceptance_id", "candidate", None):
                with self.subTest(version=version, key=key):
                    if key:
                        write(manifest, {**ids, key: "wrong"})
                    else:
                        manifest.unlink()
                    for args in (submit, ("--ballot",), ("--preview",), ()):
                        self.assertIn("changeset", self.settle(*args, reject=True))

    def test_delegated_verifier_receipts_track_eligibility(self):
        ids = self.delegated(4, participants=["reserved"])
        initial = self.settle("--ballot")["ballot"]
        receipt = self.d / "verification.json"
        write(receipt, dict(ids, verifier="reserved"))
        self.assertEqual(initial, self.settle("--ballot")["ballot"])
        write(receipt, dict(ids, verifier="qa"))
        ballot = self.settle("--ballot")["ballot"]
        self.assertNotEqual(initial, ballot)
        self.vote(1, ballot, "qa")
        self.vote(2, ballot, "second")
        self.assertEqual(self.settle()["voters"], ["second"])
        result = self.d / "verification-result.json"
        write(result, dict(ids, verifier="qa", verdict="passed"))
        self.assertEqual(self.settle()["voters"], ["second"])
        result.unlink()
        receipt.unlink()
        self.assertFalse(self.settle()["voters"])

    def test_caller_can_recheck_v3_without_reusing_uncollected_votes(self):
        import sys
        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        from evidence import ReviewInputs, evaluate
        from settle import settle

        self.delegated(3)
        old = evaluate(ReviewInputs(self.d), archived_v3=True)["ballot"]
        for slot in (1, 2):
            self.vote(slot, old, str(slot))
        original = evaluate(ReviewInputs(self.d), archived_v3=True)
        self.assertEqual(original["verdict"], "passed")
        self.assertEqual(settle(self.d)["verdict"], "needs_fix")
        write(self.d / "verdict.json", original)
        self.assertEqual(settle(self.d), original)
        self.assertNotEqual(settle(self.d, prepare=True)["ballot"], old)
        self.assertEqual(self.settle("--preview")["verdict"], "needs_fix")

    def test_late_verifier_must_be_independent_of_collected_votes(self):
        import sys
        from cases import SCRIPTS
        sys.path.insert(0, str(SCRIPTS))
        from settle import settle

        ids = self.delegated(4)
        ballot = self.settle("--ballot")["ballot"]
        for slot in (1, 2):
            self.vote(slot, ballot, str(slot))
        recorded = settle(self.d)
        self.assertEqual(recorded["verdict"], "passed")
        write(self.d / "verdict.json", recorded)
        write(self.d / "verification.json", dict(ids, verifier="independent"))
        self.assertEqual(settle(self.d), recorded)
        self.assertNotEqual(settle(self.d, prepare=True)["ballot"], ballot)
        self.assertEqual(self.settle("--preview")["verdict"], "needs_fix")
        write(self.d / "verification.json", dict(ids, verifier="1"))
        self.assertNotEqual(settle(self.d), recorded)
        self.assertEqual(settle(self.d)["verdict"], "needs_fix")
        write(self.d / "verification.json", dict(ids, verifier="independent"))
        self.vote(2, ballot, "2", real=True, belongs=True)
        self.assertNotEqual(settle(self.d), recorded)

    def test_other_task_markdown_is_not_current_evidence(self):
        old = self.scope()
        self.findings()
        previous = self.next_dir()
        write(self.repo / "app.py", "print(2)")
        current = self.scope()
        self.assertNotEqual(old["candidate"], current["candidate"])
        self.findings()
        report = self.d / "code.md"
        report.write_bytes((previous / "code.md").read_bytes())
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        if (previous / "code.json").exists():
            (self.d / "code.json").write_bytes((previous / "code.json").read_bytes())
            self.assertEqual(self.settle()["verdict"], "needs_evidence")

    def test_changed_line_endings_do_not_renew_evidence(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        write(self.repo / "app.py", "print(2)")
        self.scope("--prior", prior)
        self.findings()
        body = (prior / "code.md").read_bytes()
        (self.d / "code.md").write_bytes(body.replace(b"\n", b"\r\n"))
        self.bind("code", "code-reviewer")
        result = self.settle()
        self.assertEqual(result["missing_lenses"], ["code"])
        self.assertIn("Prior report reused", result["gaps"][0])

    def test_expert_is_bound_to_the_declared_lens_and_identity(self):
        self.scope(lenses=("code", "tests"))
        self.findings()
        report = read(self.d / "findings.json")
        report["reviewers"]["code"] = "another"
        write(self.d / "findings.json", report)
        self.assertEqual(self.settle()["missing_lenses"], ["code"])

    def test_invisible_report_cannot_supply_evidence(self):
        spec = self.scope()
        self.findings()
        write(self.d / "code.md", "\n\ufeff\t")
        (self.d / "code.json").unlink()
        self.settle("--submit", "code", "--by", "code-reviewer", "--candidate", spec["candidate"],
                    "--acceptance-id", spec["acceptance_id"], reject=True)
        self.bind("code", "code-reviewer")
        self.assertEqual(self.settle()["missing_lenses"], ["code"])

    def test_explicit_expert_submission_binds_assignment_and_content(self):
        spec = self.scope("--by", "author")
        args = ["--submit", "code", "--by", "code-reviewer", "--candidate", spec["candidate"],
                "--acceptance-id", spec["acceptance_id"]]
        self.findings()
        receipt = self.d / "code.json"
        expected = read(receipt)
        receipt.unlink()
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.settle(*args[:-1], "another-round", reject=True)
        self.settle(*args[:3], "author", *args[4:], reject=True)
        self.assertFalse(receipt.exists())
        self.assertEqual(self.settle(*args), expected)
        self.assertEqual(self.settle(*args), expected)
        self.assertEqual(read(receipt), expected)
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.settle(*args, reject=True)

    def test_normalized_prior_text_cannot_receive_a_fresh_attestation(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        original = self.next_dir()
        spec = self.scope("--prior", original)
        (self.d / "code.md").write_bytes(b"\xef\xbb\xbf" + (original / "code.md").read_bytes().replace(b"\n", b"\r\n"))
        self.settle("--submit", "code", "--by", "alice", "--candidate", spec["candidate"],
                    "--acceptance-id", spec["acceptance_id"], reject=True)
        self.assertFalse((self.d / "code.json").exists())

    def test_wrong_or_missing_receipt_blocks_only_affected_lens(self):
        self.scope(lenses=("code","tests"))
        self.findings()
        receipt = self.d / "tests.json"
        original = read(receipt)
        for field in ("candidate", "acceptance_id", "lens", "reviewer", "report_sha256"):
            write(receipt, {**original, field: "wrong"})
            result = self.settle()
            self.assertEqual(result["missing_lenses"], ["tests"])
            self.assertEqual(result["verdict"], "needs_evidence")
        receipt.unlink()
        self.assertEqual(self.settle()["missing_lenses"], ["tests"])

    def test_full_duplicate_key_fixture_has_no_other_failure(self):
        self.scope()
        self.findings()
        path = self.d / "findings.json"
        original = path.read_text()
        self.assertEqual(self.settle()["verdict"], "passed")
        write(path, '{"gaps": ["unresolved"],' + original[1:])
        self.assertIn("duplicate field", self.settle(reject=True))

    def test_contract_reviewed_is_not_just_a_request_flag(self):
        self.contract("--independent-acceptance")
        self.findings(missing=["contract"], coverage={})
        result = self.settle()
        self.assertTrue(result["contract_requested"])
        self.assertFalse(result["contract_reviewed"])
        self.assertEqual(result["verdict"], "needs_evidence")

    def test_format_characters_only_do_not_complete_a_review(self):
        spec = self.scope()
        self.findings()
        write(self.d / "code.md", "\u200b\u2060\u200c\ufeff")
        (self.d / "code.json").unlink()
        self.settle("--submit", "code", "--candidate", spec["candidate"],
                    "--acceptance-id", spec["acceptance_id"], "--by", "reader", reject=True)
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
