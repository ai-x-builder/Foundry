"""Acceptance owned by the workflow, with or without independent evidence."""
from cases import ReviewCase, write


class Workflow(ReviewCase):
    def test_acceptance_requires_a_scope_and_cannot_silently_add_a_domain(self):
        self.scope(lenses=(), reject=True)
        self.scope("--independent-acceptance", reject=True)
        self.contract("--risk", "schema", "code", lenses=(), reject=True)
        self.contract("--risk", "schema", "contract", reject=True)
        self.contract(lenses=("contract",), reject=True)
        self.assertFalse(self.d.exists())

    def test_domain_review_does_not_implicitly_request_an_assessor(self):
        scope = self.contract("--files", "app.py")
        self.assertEqual(scope["lenses"], ["code"])
        self.assertFalse(scope["independent_acceptance"])
        self.assertFalse(scope["acceptance_only"])
        self.findings()
        self.assertEqual(self.settle()["verdict"], "passed")
        self.settle("--submit", "contract", "--by", "other", "--candidate", scope["candidate"],
                    "--acceptance-id", scope["acceptance_id"], reject=True)
        self.findings(lens_outcomes={"code": {"status": "completed"}, "contract": {"status": "completed"}})
        self.settle("--preview", reject=True)
        self.findings(reviewers={"code": "code-reviewer", "contract": "other"})
        self.settle("--preview", reject=True)

    def test_quality_review_cannot_claim_acceptance_or_bypass_the_ballot(self):
        self.scope("--files", "app.py")
        self.findings(acceptance_outcome={"status": "completed"})
        self.settle("--preview", reject=True)
        self.findings(blockers=[self.issue(source="contract")])
        self.settle("--ballot", reject=True)

    def test_workflow_checks_are_mandatory_even_with_a_complete_second_opinion(self):
        self.contract("--files", "app.py", "--independent-acceptance", lenses=())
        data = self.findings()
        for status in (None, "not_run", "failed", "insufficient_evidence"):
            with self.subTest(status=status):
                if status:
                    data["acceptance_outcome"] = {"status": status, "reason": "missing control"}
                else:
                    del data["acceptance_outcome"]
                write(self.d / "findings.json", data)
                verdict = self.settle("--preview")
                self.assertEqual(verdict["verdict"], "needs_evidence")
                self.assertEqual(verdict["missing_lenses"], [])
                self.assertFalse(verdict["contract_reviewed"])
                self.assertEqual(verdict["contract_left"][0]["status"], "unverified")
                self.assertEqual(verdict["acceptance_outcome"]["status"], status or "insufficient_evidence")
        self.findings(acceptance_outcome={"status": "failed"})
        self.settle(reject=True)
        self.findings(acceptance_outcome={"status": "met"})
        self.settle(reject=True)

    def test_workflow_cannot_certify_own_delivery_or_count_the_same_reviewer_twice(self):
        self.contract("--files", "app.py", "--by", "author", "--independent-acceptance")
        self.findings(synthesizer=" author ")
        result = self.settle("--preview")
        self.assertEqual(result["verdict"], "needs_evidence")
        self.assertFalse(result["contract_reviewed"])
        for reviewer in ("lead", "code-reviewer", "author"):
            with self.subTest(reviewer=reviewer):
                self.findings(reviewers={"contract": reviewer, "code": "code-reviewer"})
                self.bind("contract", reviewer)
                self.settle("--ballot", reject=True)

    def test_assessor_cannot_vote_and_a_changed_assessment_invalidates_votes(self):
        self.contract("--files", "app.py", "--independent-acceptance")
        self.findings(blockers=[self.issue()])
        ballot = self.settle("--ballot")["ballot"]
        self.vote(1, ballot, "contract-reviewer")
        self.vote(2, ballot, "one")
        self.assertEqual(self.settle()["verdict"], "needs_fix")
        self.vote(3, ballot, "two")
        self.assertEqual(self.settle()["verdict"], "passed")
        write(self.d / "contract.md", "Independent reviewer rechecked the required output")
        self.bind("contract", "contract-reviewer")
        verdict = self.settle()
        self.assertFalse(verdict["voters"])
        self.assertEqual(verdict["verdict"], "needs_fix")

    def test_acceptance_only_continuation_rechecks_all_rows_and_retains_delegation(self):
        write(self.source, "R1 print 1\nR2 other file unchanged")
        args = ("--files", "app.py", "other.txt", "--items", "R1", "R2", "--source", self.source)
        self.scope(*args, "--independent-acceptance", lenses=())
        self.findings(coverage={"R1": {"status": "unmet", "evidence": "no output"},
                                "R2": {"status": "met", "evidence": "other.txt intact"}})
        verdict = self.settle("--finalize")
        self.assertEqual(verdict["required_lenses"], [])
        self.assertEqual(verdict["verdict"], "needs_fix")
        prior = self.next_dir()
        second = self.scope(*args, "--prior", prior, lenses=())
        self.assertTrue(second["independent_acceptance"])
        self.assertEqual(second["lenses"], [])
        closure = {"contract/R1": "actual output is now 1"}
        self.findings(coverage={"R1": {"status": "met", "evidence": "prints 1"}}, resolved=closure)
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.findings(resolved=closure, missing=["contract"])
        self.assertEqual(self.settle()["verdict"], "needs_evidence")
        self.findings(resolved=closure)
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertTrue(self.settle("--verify")["contract_reviewed"])

    def test_follow_up_can_expand_to_domain_review_but_never_discard_it(self):
        self.contract("--files", "app.py", lenses=())
        self.findings()
        self.settle("--finalize")
        full = self.contract("--files", "app.py", "--prior", self.next_dir(), lenses=("docs",))
        self.assertCountEqual(full["lenses"], ["docs", "code"])
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        prior = self.d
        self.d = self.root / "three"
        self.contract("--files", "app.py", "--prior", prior, lenses=(), reject=True)


class CallerScope(ReviewCase):
    """An external owner may serialize assignments without running scope.py."""
    def setUp(self):
        super().setUp()
        self.d.mkdir()
        ids = {"candidate": "assigned", "acceptance_id": "delivery-1"}
        self.spec = dict(ids, review_schema=3, ballot_version=4, requirements=["R1", "R10"],
                         acceptance_only=True, lenses=[], risks={})
        write(self.d / "changeset.json", ids)
        write(self.d / "scope.json", self.spec)

    def test_only_exact_frozen_deferrals_are_authorized(self):
        self.findings(coverage={
            "R1": {"status": "deferred", "authorization": "stage 2", "owner": "operator", "evidence": "later"},
            "R10": {"status": "met", "evidence": "preserved"},
        })
        for ids in ("R10", {"R1": False}, ["R10"], ["R1", "unknown"], ["R1", "R1"]):
            with self.subTest(deferred=ids):
                write(self.d / "scope.json", dict(self.spec, deferred=ids))
                self.settle("--preview", reject=True)
        write(self.d / "scope.json", dict(self.spec, deferred=["R1"]))
        self.assertEqual(self.settle("--preview")["verdict"], "passed")

    def test_only_inherited_ids_keep_vote_protection(self):
        base = dict(self.spec, lenses=["code"], acceptance_only=False)
        write(self.d / "scope.json", base)
        self.findings(blockers=[self.issue("F1", "contract")])
        for fields in (dict(prior=["F10"], protected="F10"), dict(prior=["F1"], protected={"F1": False}),
                       dict(prior=["F10"], protected=["F1"]), dict(prior="F10", protected=["F1"])):
            with self.subTest(fields=fields):
                write(self.d / "scope.json", dict(base, **fields))
                self.settle("--ballot", reject=True)
        write(self.d / "scope.json", dict(base, prior=["F1"], protected=["F1"]))
        self.findings(blockers=[self.issue("F1", "contract"), self.issue("F10")])
        self.assertEqual(self.settle("--ballot")["eligible"], ["F10"])

    def test_prior_sources_cannot_be_omitted_or_stripped_before_voting(self):
        scope = dict(self.spec, prior=["F1"], prior_sources={"F1": ["contract", "code"]},
                     lenses=["code"], acceptance_only=False)
        write(self.d / "scope.json", scope)
        self.findings()
        self.settle("--preview", reject=True)
        self.findings(blockers=[self.issue()])
        self.settle("--ballot", reject=True)
        self.findings(blockers=[self.issue(source="contract")])
        self.assertEqual(self.settle("--ballot")["eligible"], [])
        self.assertEqual(self.settle("--preview")["verdict"], "needs_fix")
        write(self.d / "scope.json", dict(scope, protected=[]))
        self.settle("--ballot", reject=True)
        write(self.d / "scope.json", dict(scope, protected=["F1"]))
        self.findings(resolved={"F1": "verified on the current version"})
        self.assertEqual(self.settle("--preview")["verdict"], "passed")

    def test_caller_must_separate_gaps_from_open_findings(self):
        self.findings(resolved={"F1": "checked output"})
        for gaps in (["F1"], {"F1": "same ID"}, {"gap/1": ""}):
            write(self.d / "scope.json", dict(self.spec, prior=["F1"], prior_gaps=gaps))
            self.settle("--preview", reject=True)

    def test_assignments_need_distinct_reviewers(self):
        write(self.d / "scope.json", dict(self.spec, lenses=["code", "errors"], acceptance_only=False))
        self.findings(reviewers={"code": "reader", "errors": " reader "})
        for lens in ("code", "errors"):
            self.bind(lens, "reader")
        self.settle("--preview", reject=True)
