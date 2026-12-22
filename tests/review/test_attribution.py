"""Only credit current evidence, retaining the provenance of prior decisions."""
import sys

from cases import ReviewCase, SCRIPTS, write

sys.path.insert(0, str(SCRIPTS))
from evidence import ReviewInputs, content_hash, digest, evaluate
from settle import settle


class Attribution(ReviewCase):
    def test_absent_specialist_cannot_originate_a_finding(self):
        domains = ("code", "seams", "tests", "errors", "docs", "ux")
        self.scope("--files", "app.py", lenses=domains)
        for lens in domains:
            with self.subTest(lens=lens):
                self.findings(missing=[lens], blockers=[self.issue(source=lens)])
                self.assertIn(lens, self.settle("--ballot", reject=True))
        for mode in ("--preview", "--finalize"):
            self.assertIn("F1", self.settle(mode, reject=True))
        self.assertFalse((self.d / "verdict.json").exists())

    def test_missing_sources_are_checked_across_synthesis(self):
        self.contract("--files", "app.py", lenses=("code", "ux"))
        note = self.issue("N1", "ux")
        del note["action"]
        for section in ("notes", "discoveries"):
            with self.subTest(section=section):
                self.findings(missing=["ux"], **{section: [note]})
                self.assertIn("N1", self.settle("--preview", reject=True))
        row = {"status": "unmet", "sources": ["ux"], "evidence": "The required action is hidden"}
        self.findings(missing=["ux"], coverage={"R1": row})
        self.assertIn("R1", self.settle("--preview", reject=True))
        # The workflow can establish the violation directly without an expert credit.
        self.findings(missing=["ux"], coverage={"R1": dict(row, sources=[])})
        self.assertEqual(self.settle("--preview")["open"][0]["sources"], ["contract"])

    def test_report_alone_cannot_prove_participation(self):
        self.scope("--files", "app.py", lenses=("ux",))
        issue = self.issue(source="ux")
        for status in (None, "not_run", "failed", "insufficient_evidence"):
            with self.subTest(status=status):
                outcomes = {"ux": {"status": status, "reason": "unavailable"}} if status else {}
                self.findings(blockers=[issue], lens_outcomes=outcomes)
                self.assertIn("ux", self.settle("--ballot", reject=True))
        self.findings(blockers=[issue])
        self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])
        (self.d / "ux.json").unlink()
        self.assertIn("ux", self.settle("--ballot", reject=True))

    def test_independent_reproduction_does_not_clear_missing_review(self):
        self.scope("--files", "app.py", lenses=("code", "ux"))
        self.findings(missing=["ux"], blockers=[dict(self.issue(), sources=["code", "ux"])])
        self.assertIn("ux", self.settle("--preview", reject=True))
        self.findings(missing=["ux"], blockers=[self.issue(source="synthesis")])
        ballot = self.settle("--ballot")
        self.assertEqual(ballot["eligible"], ["F1"])
        for slot in (1, 2):
            self.vote(slot, ballot["ballot"], f"voter-{slot}")
        result = self.settle("--finalize")
        self.assertEqual(result["findings"][0]["sources"], ["synthesis"])
        self.assertEqual(result["missing_lenses"], ["ux"])
        self.assertEqual(result["verdict"], "needs_evidence")

    def test_only_actual_prior_sources_can_be_retained_without_a_new_report(self):
        self.scope("--files", "app.py", lenses=("ux",))
        self.findings(blockers=[self.issue(source="ux")])
        self.settle("--finalize")
        self.scope("--files", "app.py", "--prior", self.next_dir(), lenses=("code", "docs"))
        self.findings(missing=["docs"], blockers=[self.issue(source="docs")])
        self.assertIn("docs", self.settle("--preview", reject=True))
        self.findings(missing=["ux"], blockers=[self.issue(source="ux")])
        self.assertEqual(self.settle("--preview")["missing_lenses"], ["ux"])
        self.findings(missing=["ux"], blockers=[self.issue(source="synthesis")])
        result = self.settle("--finalize")
        self.assertEqual(result["open"][0]["sources"], ["ux", "synthesis"])
        self.assertEqual(result["missing_lenses"], ["ux"])
        self.assertEqual(result, self.settle("--verify"))

    def test_replay_preserves_an_older_seal_without_allowing_a_new_false_credit(self):
        self.scope("--files", "app.py", lenses=("ux",))
        self.findings(missing=["ux"], blockers=[self.issue(source="ux")])
        inputs = ReviewInputs(self.d)
        archived = evaluate(inputs, replay=True)
        write(self.d / "review.md", "Earlier review with missing UX evidence")
        archived["artifacts"] = {**inputs.hashes, "review.md": content_hash((self.d / "review.md").read_bytes())}
        archived["sealed"] = True
        archived["receipt_hash"] = digest(archived)
        write(self.d / "verdict.json", archived)
        self.assertEqual(self.settle("--verify"), archived)
        self.settle("--preview", reject=True)
        current = self.scope("--files", "app.py", "--prior", self.next_dir())
        self.assertEqual(current["prior_sources"], {"F1": ["ux"]})
        self.findings(missing=["ux"], resolved={"F1": "fixed"}, blockers=[self.issue("F2", "ux")])
        self.assertIn("F2", self.settle("--ballot", reject=True))

    def test_old_caller_decision_before_or_after_verifier_registration(self):
        ids = {"candidate": "assigned", "acceptance_id": "current"}
        for ballot, schema in ((None, None), (2, None), (3, None), (4, None), (4, 2), (4, 3)):
            for when in ("before", "after"):
                with self.subTest(ballot=ballot, schema=schema, when=when):
                    self.d = self.root / f"caller-{ballot}-{schema}-{when}"
                    self.d.mkdir()
                    scope = dict(ids, lenses=["ux"], requirements=["R1"], round=1)
                    scope["pass"] = 1
                    if ballot:
                        scope["ballot_version"] = ballot
                    if schema:
                        scope.update(review_schema=schema, risks={})
                    write(self.d / "scope.json", scope)
                    write(self.d / "changeset.json", ids)
                    self.findings(missing=["ux"], blockers=[self.issue(source="ux")])
                    verifier = self.d / "verification.json"
                    if when == "before":
                        write(verifier, dict(ids, verifier="qa"))
                    original = evaluate(ReviewInputs(self.d), replay=True)
                    self.vote(1, original["ballot"], "challenger", real=True, belongs=False)
                    archived = evaluate(ReviewInputs(self.d), replay=True)
                    path = self.d / "verdict.json"
                    write(path, dict(reversed(archived.items())))
                    if when == "after":
                        write(verifier, dict(ids, verifier="qa"))
                    self.assertEqual(settle(self.d), archived)
                    if ballot is not None:
                        vote = archived["challenges"]["F1"][0]
                        for field in ("real", "belongs"):
                            vote[field] = int(vote[field])
                            write(path, archived)
                            with self.assertRaisesRegex(ValueError, "ux"):
                                settle(self.d)
                            vote[field] = bool(vote[field])
                        write(path, archived)
                    # Even a historical replay must exclude a voter who also verified.
                    write(verifier, dict(ids, verifier="challenger"))
                    with self.assertRaisesRegex(ValueError, "ux"):
                        settle(self.d)

    def test_local_replay_rejects_numeric_votes_even_with_an_updated_receipt(self):
        self.scope("--files", "app.py", lenses=("ux",))
        self.findings(blockers=[self.issue(source="ux")])
        ballot = self.settle("--ballot")["ballot"]
        self.vote(1, ballot, "challenger", real=True, belongs=False)
        result = self.settle("--finalize")
        result["challenges"]["F1"][0]["real"] = 1
        del result["receipt_hash"]
        result["receipt_hash"] = digest(result)
        write(self.d / "verdict.json", result)
        self.assertIn("archived evidence", self.settle("--verify", reject=True))
        prior = self.next_dir()
        self.assertIn("archived evidence", self.scope("--files", "app.py", "--prior", prior, reject=True))

    def test_caller_can_replay_only_the_exact_collected_decision(self):
        self.d.mkdir()
        ids = {"candidate": "assigned", "acceptance_id": "current"}
        write(self.d / "scope.json", dict(ids, ballot_version=4, review_schema=3, lenses=["ux"],
                                         requirements=["R1"], risks={}))
        write(self.d / "changeset.json", ids)
        self.findings(missing=["ux"], blockers=[self.issue(source="ux")])
        archived = evaluate(ReviewInputs(self.d), replay=True)
        write(self.d / "verdict.json", archived)
        self.assertEqual(settle(self.d), archived)
        self.settle("--ballot", reject=True)
        self.settle("--preview", reject=True)
        write(self.d / "verdict.json", dict(archived, verdict="passed"))
        with self.assertRaisesRegex(ValueError, "ux"):
            settle(self.d)

    def test_old_caller_cannot_invent_prior_credit_for_a_new_id(self):
        self.d.mkdir()
        ids = {"candidate": "assigned", "acceptance_id": "current"}
        write(self.d / "changeset.json", ids)
        for version in ({}, {"review_schema": 2}):
            scope = dict(ids, ballot_version=4, lenses=["ux"], requirements=["R1"], risks={}, **version)
            write(self.d / "scope.json", scope)
            self.findings(missing=["ux"], blockers=[self.issue(source="synthesis")])
            self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])
            self.assertEqual(self.settle("--preview")["missing_lenses"], ["ux"])
            self.findings(missing=["ux"], blockers=[self.issue(source="ux")])
            self.assertRegex(self.settle("--ballot", reject=True), "F1.*ux")
            for prior, previous in (
                ([], None), ([], ["F1"]), ([], {"F1": ["ux"]}),
                ([" F1"], {"F1": ["ux"]}), (["F1"], {"F1": [" ux "]}),
                (["F1"], {"F1": ["ux\ufeff"]}), (["F1"], {"F1": ["ux\t"]}),
            ):
                with self.subTest(version=version, prior=prior, prior_sources=previous):
                    write(self.d / "scope.json", dict(scope, prior=prior, prior_sources=previous))
                    self.assertRegex(self.settle("--ballot", reject=True), "prior|historical attribution")
            write(self.d / "scope.json", dict(scope, prior=["F1"], prior_sources={"F1": ["ux"]}))
            self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])
