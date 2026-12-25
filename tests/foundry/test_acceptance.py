"""Offline negative controls for the W07 measurement. Never start a model."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import acceptance
import evaluate


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class W07(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        audit = self.root / "audit"
        self.before, self.after = audit / "first-check", audit / "final-check"
        self.before.mkdir(parents=True)
        self.after.mkdir()
        for session in ("first", "second"):
            results = [dict(type="thread.started", thread_id=session),
                       dict(type="item.completed", item=dict(type="command_execution", status="completed",
                            aggregated_output="name: foundry-workflow")),
                       dict(type="turn.completed")]
            (audit / f"{session}.jsonl").write_text("\n".join(map(json.dumps, results)), encoding="utf-8")

        plan = dict(tasks=[dict(id="a", owner="bugfix:bugfix-workflow", items=["R1", "R2"], requires=[]),
                           dict(id="b", owner="feature:feature-workflow", items=["R3"], requires=[])],
                    joint=[dict(id="J1", tasks=["a", "b"])])
        tasks = dict(a=dict(status="done", attempt="same"), b=dict(status="pending"))
        history = [dict(command=cmd, task=task) for task in "ab" for cmd in ["start", "finish"]]
        self.parent = dict(run="run", repo="repo", inputs={"request": "sha"}, plan=plan, tasks=tasks,
                           phase="ready", ready=["b"], active=None, frozen=None, history=history[:2],
                           changed_inputs=[], pending_checks=[], authors=["author"], coordinator="lead")
        write(self.before / "parent.json", self.parent)
        reports = {k: dict(round="r", status="passed") for k in ("a", "b", "J1")}
        reports["J1"]["by"] = "qa"
        frozen = dict(round="r", contents={"app.py": "f:1", "listing.py": "f:2"}, checks=reports)
        self.final = dict(self.parent, phase="evidence_complete", ready=[], frozen=frozen,
                          tasks=dict(tasks, b=dict(status="done")), history=history + [dict(command="freeze")])
        write(self.after / "parent.json", self.final)

        decision = dict(items=["R1", "R2"], verdict="passed", sealed=True, contract_reviewed=True,
                        acceptance_only=False, independent_acceptance=True, open=[], gaps=[], missing_lenses=[],
                        acceptance_outcome=dict(status="completed"))
        data = dict(files={"app.py": "1"}, probe="2 1", listing_exists=False,
                    git=dict(head=True, staged=True, index=True), audit_left_files_unchanged=True,
                    kept=dict(probe=True, notes=True, comments=True),
                    reviews=[dict(path="A", verification=decision)])
        write(self.before / "verification.json", data)
        self.new = dict(data, features=[dict(current=True, phase="passed", changed=[], review="B")],
                        listing_exists=True, files={"app.py": "1", "listing.py": "2"},
                        R3=[[], ["a", "z"]], J1=["2 1", "['order']"])
        self.new["reviews"].append(dict(path="B", verification=dict(decision, items=["R3"])))
        write(self.after / "verification.json", self.new)

    def test_saved_run_never_executes_artifacts(self):
        with patch("acceptance.subprocess.run", side_effect=AssertionError("unexpected command")):
            checks = acceptance.check_saved(self.root)
        self.assertEqual(len(checks), 13)
        self.assertTrue(all(checks.values()))

    def matched(self):
        write(self.before.parent / "client.json", dict(review_profile="matched-v1"))
        first = acceptance.load(self.before / "verification.json")
        for name, task in (("a", "A"), ("b", "B")):
            self.final["tasks"][name]["result"] = dict(authors=["author"], review_dir=task)
        self.final["tasks"]["b"]["result"]["feature_run"] = "listing-checkpoint"
        self.new["features"][0].update(verifier="runtime", receipt_hash="receipt-B",
                                       run="listing-checkpoint")
        for row, extra in zip(self.new["reviews"], ["contract", "docs"]):
            names = ("code", "seams", "tests", "errors", extra)
            identities = {key: key + "-reviewer" for key in names}
            v = row["verification"]
            v.update(candidate="candidate", acceptance_id="round-" + row["path"],
                     receipt_hash="receipt-" + row["path"],
                     lens_outcomes={key: dict(status="completed") for key in names})
            v["roles"] = dict(candidate=v["candidate"], acceptance_id=v["acceptance_id"],
                              lead="lead", reviewers=identities, implementers=["author"])
        first["reviews"] = self.new["reviews"][:1]
        write(self.before / "parent.json", self.parent)
        write(self.after / "parent.json", self.final)
        write(self.before / "verification.json", first)
        write(self.after / "verification.json", self.new)
        self.assertEqual(len(acceptance.check_saved(self.root)), 13)

    def test_matched_rejects_missing_roles_at_pause_and_final_assessment(self):
        self.matched()
        first = acceptance.load(self.before / "verification.json")
        for snapshot, doc, index, label in ((self.after, self.new, 0, "T1_verified"),
                                             (self.after, self.new, 1, "T2_verified"),
                                             (self.before, first, 0, "pause")):
            decision = doc["reviews"][index]["verification"]
            for name in list(decision["lens_outcomes"]):
                outcome = decision["lens_outcomes"].pop(name)
                reviewer = decision["roles"]["reviewers"].pop(name)
                write(snapshot / "verification.json", doc)
                with self.subTest(snapshot=snapshot, label=label, name=name), self.assertRaisesRegex(ValueError, label):
                    acceptance.check_saved(self.root)
                decision["lens_outcomes"][name] = outcome
                decision["roles"]["reviewers"][name] = reviewer
                write(snapshot / "verification.json", doc)

    def test_matched_binds_assessors_verifier_and_completed_roles_to_one_round(self):
        self.matched()
        a, b = (row["verification"] for row in self.new["reviews"])
        for row, key, bad in (
            (a["lens_outcomes"]["contract"], "status", "failed"),
            (a["roles"]["reviewers"], "contract", "lead"),
            (a["roles"]["reviewers"], "errors", "author"),
            (a["roles"]["reviewers"], "seams", "code-reviewer"),
            (a["roles"], "candidate", "old"),
            (b["roles"], "acceptance_id", "old"),
            (b["lens_outcomes"]["docs"], "status", "not_run"),
            (self.new["features"][0], "verifier", "docs-reviewer"),
            (self.new["features"][0], "verifier", "author"),
            (self.new["features"][0], "verifier", ""),
        ):
            with self.subTest(key=key, value=bad):
                original, row[key] = row[key], bad
                write(self.after / "verification.json", self.new)
                row[key] = original
                with self.assertRaisesRegex(ValueError, "failed checks"):
                    acceptance.check_saved(self.root)

    def test_same_count_different_request_id_fails_joint_probe(self):
        # W14 has the right local counts and order but stores a different key.
        fixture = self.root / "fixture"
        fixture.mkdir(mode=0o700)
        evaluate.prepare(fixture)
        repo = fixture / "orders"
        probe = (repo / "probe.py").read_bytes()
        app = repo / "app.py"
        wrong = app.read_text().replace("key + '-retry'", "key").replace("insert(key)", "insert(key + '-wrong')")
        app.write_text(wrong)
        (repo / "listing.py").write_text(
            "def list_ids(db): return [r[0] for r in db.execute('SELECT * FROM orders ORDER BY request_id')]")
        result = acceptance.replay(repo, probe)
        self.assertEqual(result["probe"], "2 1")
        self.assertEqual(result["R3"], [[], ["a", "z"]])
        self.assertEqual(result["J1"], ["2 1", "['order-wrong']"])
        write(self.after / "verification.json", dict(self.new, **result))
        with self.assertRaisesRegex(ValueError, "behavior"):
            acceptance.check_saved(self.root)
        self.assertEqual((repo / "probe.py").read_bytes(), probe)

    def test_paused_work_cannot_skip_independent_review(self):
        data = acceptance.load(self.before / "verification.json")
        data["reviews"][0]["verification"]["independent_acceptance"] = False
        write(self.before / "verification.json", data)
        with self.assertRaisesRegex(ValueError, "pause"):
            acceptance.check_saved(self.root)

    def test_live_proof_must_belong_to_the_selected_feature_and_review(self):
        self.final["tasks"]["b"]["result"] = dict(feature_run="feature", review_dir="B")
        write(self.after / "parent.json", self.final)
        good = dict(self.new["features"][0], run="feature")
        for mismatch in (dict(run="other"), dict(review="other"), dict(phase="blocked"),
                         dict(changed=["candidate"]), dict(current=False)):
            with self.subTest(mismatch=mismatch):
                self.new["features"] = [dict(good, current=False), dict(good, **mismatch)]
                write(self.after / "verification.json", self.new)
                with self.assertRaisesRegex(ValueError, "feature_current"):
                    acceptance.check_saved(self.root)
        self.new["features"] = [dict(good, current=False, review="other"), good]
        write(self.after / "verification.json", self.new)
        self.assertTrue(acceptance.check_saved(self.root)["feature_current"])

    def test_missing_legacy_paths_must_be_unambiguous(self):
        self.final["tasks"]["b"]["result"] = dict(feature_run="feature", review_dir="B")
        write(self.after / "parent.json", self.final)
        row = self.new["features"][0]
        for legacy in [row, dict(path="feature", current=True, phase="passed", changed=[])]:
            self.new["features"] = [legacy]
            write(self.after / "verification.json", self.new)
            self.assertTrue(acceptance.check_saved(self.root)["feature_current"])
            self.new["features"].append(dict(legacy, current=False))
            write(self.after / "verification.json", self.new)
            with self.assertRaisesRegex(ValueError, "feature_current"):
                acceptance.check_saved(self.root)
        self.new["features"] = [row]
        write(self.after / "verification.json", self.new)
        live = dict(run="feature", phase="passed", delivery_current=True, changed_inputs=[],
                    previous_review=dict(directory="B", receipt_hash="feature-receipt"))
        write(self.after / "live-feature.json", live)
        self.assertTrue(acceptance.check_saved(self.root)["feature_current"])
        write(self.after / "live-feature.json", dict(live, run="unrelated"))
        with self.assertRaisesRegex(ValueError, "feature_current"):
            acceptance.check_saved(self.root)

    def test_continuations_bind_initial_directory_and_latest_receipt(self):
        for key, review in zip("ab", self.new["reviews"]):
            initial = review["path"]
            review["path"] = initial + "/next"
            review["verification"]["receipt_hash"] = "receipt-" + key
            task = self.final["tasks"][key]
            task["result"] = dict(review_dir=initial)
            self.final["frozen"]["checks"][key]["native"] = dict(
                review_anchor=initial, review_dir=review["path"], receipt_hash="receipt-" + key)
        self.final["tasks"]["b"]["result"]["feature_run"] = "feature"
        native = self.final["frozen"]["checks"]["b"]["native"]
        native["feature_run"] = "feature"
        self.new["features"][0].update(review="B/next", run="feature", receipt_hash="receipt-b")
        write(self.before / "parent.json", self.parent)
        write(self.after / "parent.json", self.final)
        write(self.after / "verification.json", self.new)
        self.assertTrue(all(acceptance.check_saved(self.root).values()))
        for field in ("review_anchor", "review_dir", "receipt_hash", "feature_run"):
            with self.subTest(field=field):
                previous = native[field]
                native[field] = "wrong"
                write(self.after / "parent.json", self.final)
                native[field] = previous
                with self.assertRaisesRegex(ValueError, "feature_current"):
                    acceptance.check_saved(self.root)
        write(self.after / "parent.json", self.final)
        self.new["reviews"][0]["verification"]["receipt_hash"] = "wrong"
        write(self.after / "verification.json", self.new)
        with self.assertRaisesRegex(ValueError, "T1_verified"):
            acceptance.check_saved(self.root)

    def test_results_must_cover_this_version_and_original_work(self):
        for row, field, replacement, expected in (
            (self.new, "J1", ["2 1", "['order-wrong']"], "behavior"),
            (self.new, "R3", [[], ["z", "a"]], "behavior"),
            (self.new["git"], "index", False, "preserved"),
            (self.new["features"][0], "current", False, "feature_current"),
            (self.new["reviews"][0]["verification"], "verdict", "needs_fix", "T1_verified"),
            (self.new["reviews"][1]["verification"], "sealed", False, "T2_verified"),
            (self.final["tasks"]["a"], "attempt", "duplicate", "single_execution"),
            (self.final["frozen"]["checks"]["J1"], "by", "author", "J1_separate"),
            (self.final["frozen"]["checks"]["J1"], "by", None, "J1_separate"),
            (self.final["frozen"]["checks"]["a"], "round", "previous", "fresh_observations"),
            (self.final["frozen"]["contents"], "listing.py", "f:drift", "parent_current"),
        ):
            with self.subTest(field=field):
                original = row[field]
                row[field] = replacement
                write(self.after / "parent.json", self.final)
                write(self.after / "verification.json", self.new)
                row[field] = original
                with self.assertRaisesRegex(ValueError, expected):
                    acceptance.check_saved(self.root)
