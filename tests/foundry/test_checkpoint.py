"""Exercise the parent CLI from a disposable project, including installed packages."""
import contextlib
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2] / "plugins/foundry"
A = "bugfix:bugfix-workflow"
B = "feature:feature-workflow"


def write(path, data):
    if not isinstance(data, str):
        data = json.dumps(data)
    path.write_text(data + "\n", encoding="utf-8")
    return path


class Parent(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="foundry-parent-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "project"
        self.repo.mkdir()
        self.run_dir = self.root / "run"
        self.source = write(self.root / "request.md", "One order per retry and an ordered list")
        self.baseline = write(self.root / "baseline.md", "Original application and user notes backed up")
        self.plan = dict(requirements=["R1", "R2", "R3", "J1"], tasks=[
            dict(id="A", owner=A, outcome="Fix retry", items=["R1", "R2"], requires=[]),
            dict(id="B", owner=B, outcome="List IDs", items=["R3"], requires=[])],
            joint=[dict(id="J1", tasks=["A", "B"], check="List exactly the retried order")])
        self.number = 0

    def file(self, value):
        self.number += 1
        return write(self.root / f"record-{self.number}.json", value)

    def cli(self, *args, reject=False):
        state = self.run_dir / "state.json"
        before = state.read_bytes() if state.exists() else None
        cmd = [sys.executable, "-B", PACKAGE / "scripts/checkpoint.py", self.run_dir, *args]
        result = subprocess.run(cmd, cwd=self.repo, capture_output=True, text=True, timeout=15)
        if reject:
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("Cannot advance parent", result.stderr)
            self.assertEqual(before, state.read_bytes() if state.exists() else None)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def init(self, plan=None, reject=False, reports=()):
        extra = [arg for path in reports for arg in ("--report", path)]
        return self.cli("init", "--repo", self.repo, "--plan", self.file(plan or self.plan),
                        "--baseline", self.baseline, "--source", self.source,
                        "--coordinator", "lead", *extra, reject=reject)

    def start(self, key, *extra, reject=False):
        return self.cli("start", key, "--resume", f"{key}/progress.md", *extra, reject=reject)

    def result(self, key):
        row = self.cli("status")["tasks"][key]
        return dict(task=key, attempt=row["attempt"], owner=A if key == "A" else B, status="completed",
                    evidence=f"verified {key}", files=[key + ".py"], authors=["dev-" + key])

    def complete(self, key):
        self.start(key)
        write(self.repo / (key + ".py"), "print(1)")
        return self.cli("finish", key, self.file(self.result(key)))

    def freeze(self):
        self.init()
        self.complete("A")
        self.complete("B")
        return self.cli("freeze", "--watch", "fixture.txt")["frozen"]["round"]

    def report(self, key, token, status="passed", author="qa", artifacts=None):
        fields = dict(id=key, round=token, status=status)
        if key == "J1":
            fields.update(by=author)
        else:
            fields.update(owner=A if key == "A" else B, items=["R1", "R2"] if key == "A" else ["R3"])
        proof = self.file(dict(fields, observation="Recorded final result", artifacts=artifacts or []))
        return dict(fields, evidence="Replay of " + key, proof=str(proof))

    def test_plan_ownership_and_cycles(self):
        for patch in ({"requires": ["B"]}, {"requires": ["X"]}, {"id": "B"},
                      {"items": ["R1"]}, {"items": ["R1", "R2", "J1"]},
                      {"owner": "foundry:foundry-workflow"}):
            plan = copy.deepcopy(self.plan)
            plan["tasks"][0].update(patch)
            plan["tasks"][1]["requires"] = ["A"]
            self.init(plan, reject=True)
        self.plan["joint"][0]["tasks"] = ["A"]
        self.init(reject=True)
        self.plan["joint"][0]["tasks"] = ["A", "X"]
        self.init(reject=True)

    def test_replan_keeps_investigations_separate_and_pins_all_revisions(self):
        trace, count, followup = [self.file(value) for value in ("Retry trace", "Counts", "New finding")]
        self.init(reject=True, reports=[write(self.repo / "trace.txt", "local")])
        initial = self.init(reports=[trace, count])
        self.assertEqual(self.cli("next")["reports"], [str(trace), str(count)])
        plan = copy.deepcopy(self.plan)
        plan["tasks"][1]["requires"] = ["A"]
        path = self.file(plan)
        self.cli("replan", "--plan", path, "--reason", "Listing needs retry IDs",
                 "--report", self.run_dir / "state.json", reject=True)
        self.cli("replan", "--plan", path, "--reason", "Listing needs retry IDs", "--report", followup)
        state = self.cli("status")
        self.assertEqual(state["plan_file"], str(path))
        self.assertEqual(state["ready"], ["A"])
        view = self.cli("next")
        self.assertEqual(view["sources"], [str(self.source)])
        self.assertEqual(view["reports"], [str(trace), str(count), str(followup)])
        self.assertEqual(view["reports"], state["reports"])
        for record in (trace, followup, Path(initial["plan_file"])):
            original = record.read_bytes()
            write(record, "changed")
            self.assertEqual(self.cli("next")["changed_inputs"], [str(record)])
            self.cli("replan", "--plan", self.file(self.plan), "--reason", "Changed inputs", reject=True)
            record.write_bytes(original)

    def test_legacy_parent_can_take_new_reports_without_restarting(self):
        initial = self.init()
        # Older v1 runs predate the separate investigation report list.
        path = self.run_dir / "state.json"
        state = json.loads(path.read_bytes())
        del state["reports"]
        write(path, state)
        self.assertEqual(self.cli("next")["reports"], [])
        plan = copy.deepcopy(self.plan)
        plan["tasks"][1]["requires"] = ["A"]
        report = self.file("Listing consumes retry IDs")
        view = self.cli("replan", "--plan", self.file(plan), "--reason", "New dependency",
                        "--report", report)
        self.assertEqual(view["reports"], [str(report)])
        self.assertEqual(view["baseline"], initial["baseline"])
        self.assertEqual(view["ready"], ["A"])

    def test_replan_preserves_results_when_item_and_dependency_order_changes(self):
        self.plan["tasks"].extend([
            dict(id="C", owner=B, outcome="Compare IDs", items=["R1"], requires=["A", "B"]),
            dict(id="D", owner=B, outcome="Summarize comparison", items=["R1"], requires=["C"])])
        self.init()
        for key in "ABCD":
            original = self.complete(key)
        self.plan["tasks"][0]["items"].reverse()
        self.plan["tasks"][2]["requires"].reverse()
        self.cli("replan", "--plan", self.file(self.plan), "--reason", "Reorder IDs")
        self.assertEqual(self.cli("status")["tasks"], original["tasks"])
        self.assertEqual(self.cli("next")["phase"], "ready_to_freeze")

    def test_replan_rechecks_only_the_new_recipient_of_a_shared_item(self):
        self.init()
        self.complete("A")
        original = self.complete("B")["tasks"]
        self.plan["tasks"][1]["items"].append("R2")
        self.cli("replan", "--plan", self.file(self.plan), "--reason", "Listing also covers R2")
        state = self.cli("status")
        self.assertEqual(state["tasks"]["A"], original["A"])
        self.assertEqual(state["tasks"]["B"]["resume"], original["B"]["resume"])
        self.assertEqual(state["ready"], ["B"])
        self.assertCountEqual(self.cli("next")["assignment"]["items"], ["R2", "R3"])
        self.cli("freeze", reject=True)

    def test_replan_retains_each_unresolved_observation_through_partial_rounds(self):
        issues = {"A": "failed", "J1": "blocked"}

        def revise(token, requires):
            self.plan["tasks"][1]["requires"] = requires
            view = self.cli("replan", "--plan", self.file(self.plan), "--drained", token,
                            "--reason", "Revise listing prerequisite")
            self.assertEqual(view["prior_issues"], issues)
            self.complete("B")

        first = self.batch(3)["round"]
        self.cli("collect", self.report("A", first, "failed")["proof"],
                 self.report("J1", first, "blocked")["proof"])
        revise(first, ["A"])
        second = self.cli("freeze", "--slots", "3")["round"]
        self.cli("collect", self.report("B", second)["proof"])
        revise(second, [])
        self.assertEqual(self.cli("next")["prior_issues"], issues)
        self.assertEqual(self.cli("inspect")["prior_issues"], issues)
        view = self.cli("freeze", "--slots", "3")
        for key, remaining in (("J1", {"A": "failed"}), ("A", {})):
            self.cli("collect", self.report(key, view["round"])["proof"])
            view = self.cli("freeze", "--slots", "3", "--reason", "Refresh evidence",
                            "--drained", view["round"])
            self.assertEqual(view["prior_issues"], remaining)

    def test_replan_preserves_started_ids_and_joint_obligations(self):
        initial = self.init()
        replacement = copy.deepcopy(self.plan)
        replacement["tasks"][1]["id"] = "C"
        replacement["joint"][0]["tasks"] = ["A", "C"]
        path = self.file(replacement)
        current = self.start("A")
        self.cli("replan", "--plan", path, "--reason", "Replace listing task", reject=True)
        paused = self.cli("pause", "A", "--attempt", current["tasks"]["A"]["attempt"],
                          "--reason", "Need trace")
        self.cli("replan", "--plan", initial["plan_file"], "--reason", "Reuse", reject=True)
        self.cli("replan", "--plan", path, "--reason", " ", reject=True)
        dropped, changed, demoted, weaker, cycle = [copy.deepcopy(replacement) for _ in range(5)]
        dropped["tasks"][0]["id"] = dropped["joint"][0]["tasks"][0] = "D"
        changed["requirements"].remove("R2")
        changed["tasks"][0]["items"].remove("R2")
        demoted["joint"] = []
        demoted["tasks"][1]["items"].append("J1")
        weaker["joint"][0]["check"] = "Listing returns"
        cycle["tasks"][0]["requires"] = ["C"]
        cycle["tasks"][1]["requires"] = ["A"]
        for plan in (dropped, changed, demoted, weaker, cycle):
            self.cli("replan", "--plan", self.file(plan), "--reason", "Reassign", reject=True)
        self.cli("replan", "--plan", path, "--reason", "Replace unstarted listing task")
        state = self.cli("status")
        self.assertEqual(set(state["tasks"]), {"A", "C"})
        self.assertEqual(state["tasks"]["A"], paused["tasks"]["A"])
        self.assertEqual(state["ready"], ["C"])

    def test_replan_reassesses_transitive_dependents_and_keeps_sibling(self):
        self.plan["tasks"].extend([
            dict(id="C", owner=B, outcome="Check retry IDs", items=["R1"], requires=["A"]),
            dict(id="D", owner=B, outcome="Compare IDs", items=["R1"], requires=["C"])])
        self.init()
        for key in "ABCD":
            original = self.complete(key)
        plan = copy.deepcopy(self.plan)
        plan["tasks"][0]["owner"] = "investigate:investigate-tech"
        self.cli("replan", "--plan", self.file(plan), "--reason", "Read-only transfer", reject=True)
        plan["tasks"][0]["owner"] = B
        self.cli("replan", "--plan", self.file(plan), "--reason", "New behavior confirmed")
        state = self.cli("status")
        self.assertEqual(state["ready"], ["A"])
        self.assertEqual(state["tasks"]["B"], original["tasks"]["B"])
        for key in "ACD":
            self.assertEqual(state["tasks"][key]["status"], "pending")
            self.assertEqual(state["tasks"][key]["resume"], original["tasks"][key]["resume"])
        self.assertEqual(self.cli("next")["assignment"]["owner"], B)
        self.cli("start", "A", "--resume", "fresh", reject=True)
        # An unbound repair may move to Feature, but its writers and paths must follow.
        self.start("A")
        carried = dict(self.result("A"), owner=B, authors=["dev-A", "dev-B"])
        self.cli("finish", "A", self.file(dict(carried, authors=["dev-B"])), reject=True)
        self.cli("finish", "A", self.file(dict(carried, files=[])), reject=True)
        self.assertEqual(self.cli("finish", "A", self.file(carried))["ready"], ["C"])

    def test_replan_cannot_discard_writes_or_replace_the_review_anchor(self):
        self.init()
        self.start("A")
        write(self.repo / "A.py", "print(2)")
        review = self.root / "review"
        review.mkdir()
        original = dict(self.result("A"), review_dir=str(review))
        self.cli("finish", "A", self.file(original))
        self.complete("B")
        token = self.cli("freeze", "--slots", "2")["round"]
        self.cli("collect", self.report("A", token)["proof"], reject=True)
        self.plan["tasks"][0]["owner"] = "investigate:investigate-tech"
        cmd = ("replan", "--plan", self.file(self.plan), "--reason", "Trace instead")
        self.cli(*cmd, "--drained", token, reject=True)
        self.cli("reopen", "A", "--reason", "Check trace", "--drained", token)
        self.cli(*cmd, reject=True)
        self.plan["tasks"][0]["owner"] = A
        self.plan["tasks"][0]["outcome"] = "Check the repaired output"
        self.cli("replan", "--plan", self.file(self.plan), "--reason", "Clarify")
        attempt = self.start("A")["tasks"]["A"]["attempt"]
        complete = ("complete", "A", "--attempt", attempt, "--evidence", "Rechecked")
        self.cli(*complete, reject=True)
        self.cli(*complete, "--files", "A.py", "--by", "dev-A", reject=True)
        self.cli(*complete, "--files", "A.py", "--by", "dev-A", "--review-dir", self.root, reject=True)
        self.cli(*complete, "--files", "A.py", "--by", "dev-A", "--review-dir", review)
        new = self.cli("freeze", "--slots", "2")["round"]
        self.cli("collect", self.report("A", new)["proof"], reject=True)
        self.cli("finalize", reject=True)

    def test_replan_requires_drain_and_invalidates_previous_proofs(self):
        token = self.batch(2)["round"]
        old = self.report("B", token)["proof"]
        self.cli("collect", old)
        previous = self.cli("status")
        plan = copy.deepcopy(self.plan)
        plan["tasks"][1]["requires"] = ["A"]
        cmd = ("replan", "--plan", self.file(plan), "--reason", "Listing needs retry output")
        self.cli(*cmd, reject=True)
        self.cli(*cmd, "--drained", "wrong", reject=True)
        target = self.repo / "B.py"
        original = target.read_bytes()
        write(target, "changed since freeze")
        self.cli(*cmd, "--drained", token, reject=True)
        target.write_bytes(original)
        self.cli(*cmd, "--drained", token)
        state = self.cli("status")
        event = state["history"][-1]
        for key in ("plan", "plan_file", "tasks"):
            self.assertEqual(event[key], previous[key])
        self.assertEqual(event["previous_round"], previous["frozen"])
        self.assertIsNone(state["frozen"])
        self.assertEqual(state["ready"], ["B"])
        for key in ("authors", "paths", "baseline"):
            self.assertEqual(state[key], previous[key])
        self.complete("B")
        new = self.cli("freeze", "--slots", "3")
        self.assertNotEqual(new["round"], token)
        self.assertEqual(new["dispatch"]["launch"], ["A", "B", "J1"])
        self.cli("collect", old, reject=True)

    def test_serial_dependencies_interruption_and_attempt_identity(self):
        self.plan["tasks"][1]["requires"] = ["A"]
        self.assertEqual(self.init()["ready"], ["A"])
        self.start("B", reject=True)
        first = self.start("A")
        self.assertEqual(first["ready"], [])
        self.init(reject=True)
        self.start("B", reject=True)
        self.start("A", reject=True)
        self.assertEqual(self.cli("status"), first)
        old = self.result("A")
        self.cli("pause", "A", "--attempt", old["attempt"], "--reason", "trace missing")
        self.start("B", reject=True)
        self.start("A", reject=True)
        self.start("A", "--reason", "trace supplied")
        self.cli("finish", "A", self.file(old), reject=True)
        ready = self.cli("finish", "A", self.file(self.result("A")))
        self.assertEqual(ready["ready"], ["B"])
        self.start("A", reject=True)
        self.complete("B")
        self.cli("freeze")
        state = self.cli("reopen", "A", "--reason", "new counterexample")
        self.assertEqual(state["ready"], ["A"])
        self.assertEqual(state["tasks"]["B"]["resume"], "B/progress.md")
        self.assertEqual(state["tasks"]["B"]["status"], "pending")

    def test_blocked_child_leaves_independent_work_available(self):
        self.init()
        current = self.start("A")
        token = current["tasks"]["A"]["attempt"]
        self.cli("pause", "A", "--attempt", "stale", "--reason", "missing", reject=True)
        state = self.cli("pause", "A", "--attempt", token, "--reason", "missing skill")
        self.assertEqual(state["ready"], ["B"])
        self.assertEqual(self.complete("B")["phase"], "blocked")
        self.cli("freeze", reject=True)
        self.start("A", "--reason", "available")
        result = self.result("A")
        for bad in (dict(status="blocked"), dict(owner=B), dict(authors=[]), dict(files=["../draft"])):
            self.cli("finish", "A", self.file(dict(result, **bad)), reject=True)
        self.cli("finish", "A", self.file(result))
        self.assertEqual(self.cli("status")["phase"], "ready_to_freeze")

    def test_joint_acceptance_requires_this_round_independence_and_full_coverage(self):
        token = self.freeze()
        for invalid in (self.report("J1", "old"), self.report("J1", token, author="dev-A"),
                        self.report("J1", token, author="lead"), self.report("X", token),
                        self.report("A", token, "preview"), dict(self.report("A", token), items=["R2"]),
                        dict(self.report("A", token), proof=str(self.root / "missing"))):
            self.cli("record", self.file(invalid), reject=True)
        for key in ["A", "B"]:
            report = self.file(self.report(key, token))
            state = self.cli("record", report)
            self.cli("record", report, reject=True)
        self.assertEqual(state["pending_checks"], ["J1"])
        self.assertEqual(state["phase"], "checking")
        failure = self.report("J1", token, "failed")
        state = self.cli("record", self.file(failure))
        self.assertEqual(state["phase"], "needs_fix")
        state = self.cli("reopen", "A", "--reason", "wrong key after retry")
        self.assertEqual(state["tasks"]["B"]["status"], "done")
        self.assertIsNone(state["frozen"])
        self.assertEqual(state["history"][-1]["previous_round"]["checks"]["J1"]["status"], "failed")

    def test_old_proof_rejected_and_input_changes_withhold_delivery(self):
        token = self.freeze()
        old = self.report("J1", token)
        self.cli("record", self.file(self.report("J1", token, "blocked")))
        self.cli("freeze", reject=True)
        new = self.cli("freeze", "--reason", "device available")["frozen"]["round"]
        self.assertNotEqual(new, token)
        self.cli("record", self.file(dict(old, round=new)), reject=True)
        native = self.file("sealed child verdict")
        for key in ("A", "B"):
            self.cli("record", self.file(self.report(key, new, artifacts=[str(native)])))
        report = self.report("J1", new)
        final = self.file(report)
        self.assertEqual(self.cli("record", final)["phase"], "evidence_complete")
        for path in [self.repo / "A.py", self.source, self.baseline, final, Path(report["proof"]), native]:
            original = path.read_bytes()
            write(path, "changed")
            self.assertEqual(self.cli("status")["phase"], "stale")
            path.write_bytes(original)
        self.assertEqual(self.cli("status")["phase"], "evidence_complete")
        write(self.repo / "fixture.txt", "new input")
        self.assertEqual(self.cli("status")["changed_inputs"], ["fixture.txt"])
        self.cli("freeze", "--reason", "drift", reject=True)
        self.cli("reopen", "A", "--reason", "fixture change")

    def test_recover_missing_results_without_losing_active_attempt(self):
        self.init()
        state = self.complete("A")
        active = self.start("B")
        Path(next(iter(state["tasks"]["A"]["records"]))).unlink()
        self.cli("finish", "B", self.file(self.result("B")), reject=True)
        self.cli("pause", "B", "--attempt", active["tasks"]["B"]["attempt"], "--reason", "lost proof")
        self.start("B", "--reason", "retry", reject=True)
        self.assertEqual(self.cli("reopen", "A", "--reason", "recover summary")["ready"], ["A"])

    def test_recover_two_missing_summaries_without_restarting_the_parent(self):
        self.freeze()
        for row in self.cli("status")["tasks"].values():
            Path(next(iter(row["records"]))).unlink()
        first = self.cli("reopen", "B", "--reason", "recover B")
        self.assertEqual(first["phase"], "stale")
        self.start("B", reject=True)
        both = self.cli("reopen", "A", "--reason", "recover A")
        self.assertEqual(both["ready"], ["A", "B"])
        self.cli("start", "B", "--resume", "new-run", reject=True)

    def test_independent_tasks_without_a_joint_check_still_need_both_confirmations(self):
        self.plan["requirements"].remove("J1")
        self.plan["joint"] = []
        token = self.freeze()
        a = self.report("A", token)
        self.assertEqual(self.cli("record", self.file(a))["pending_checks"], ["B"])
        b = self.report("B", token)
        self.cli("record", self.file(dict(b, proof=a["proof"])), reject=True)
        self.assertEqual(self.cli("record", self.file(b))["phase"], "evidence_complete")

    def test_documented_plan_and_final_evidence(self):
        guide = "\n".join((PACKAGE / "references" / name).read_text(encoding="utf-8")
                          for name in ("checkpoint.md", "replay.md", "records.md"))
        plan, proof, result, owner, joint = [
            json.loads(block.split("```")[0]) for block in guide.split("```json\n")[1:]
        ]
        self.init(plan)
        first = self.start("A")
        result["attempt"] = first["tasks"]["A"]["attempt"]
        write(self.repo / "editor.py", "print(1)")
        self.cli("finish", "A", self.file(result))
        self.complete("B")
        token = self.cli("freeze", "--watch", "settings.json")["frozen"]["round"]
        owner["round"] = joint["round"] = proof["round"] = token
        proof["artifacts"] = [str(self.file("one post"))]
        joint["proof"] = str(self.file(proof))
        owner["proof"] = self.report("A", token)["proof"]
        for report in (owner, self.report("B", token), joint):
            state = self.cli("record", self.file(report))
        self.assertEqual(state["phase"], "evidence_complete")

    def test_private_records_and_input_recovery(self):
        self.run_dir = self.repo / "forbidden"
        self.init(reject=True)
        self.assertFalse(self.run_dir.exists())
        self.run_dir = self.root / "private"
        self.run_dir.mkdir(mode=0o700)
        if os.name == "posix":
            self.run_dir.chmod(0o755)
            self.init(reject=True)
            self.run_dir.chmod(0o700)
        self.init()
        self.source.unlink()
        self.start("A", reject=True)
        self.assertEqual(self.cli("status")["phase"], "stale")

    def test_handoff_preview_interrupt_and_dependency_recovery(self):
        self.plan["tasks"][1]["requires"] = ["A"]
        self.init()
        preview = self.cli("next")
        self.assertIsNone(preview["assignment"]["attempt"])
        self.assertNotIn("history", preview)
        self.assertEqual(preview["sources"], [str(self.source)])
        self.assertEqual(preview["assignment"]["joint"], self.plan["joint"])
        self.cli("handoff", "B", "--resume", "b", reject=True)
        active = self.cli("handoff", "A", "--resume", "a")
        self.assertEqual(active["action"], "start")
        self.assertEqual(dict(active, action="resume"), self.cli("next"))
        self.cli("handoff", "B", "--resume", "b", reject=True)
        self.cli("complete", "A", "--attempt", "wrong", "--evidence", "x", reject=True)
        file = write(self.repo / "a.py", "print(1)")
        self.cli("complete", "A", "--attempt", active["assignment"]["attempt"],
                 "--files", "a.py", "--by", "author", "--evidence", "repair accepted")
        self.assertEqual(self.cli("next")["assignment"]["prerequisites"]["A"]["authors"], ["author"])
        write(file, "changed")
        self.assertEqual(self.cli("inspect")["tasks"]["A"]["changed_since_finish"], ["a.py"])
        self.source.unlink()
        self.assertNotIn("assignment", self.cli("next"))

    def test_atomic_collection_and_live_finalization(self):
        token = self.freeze()
        a, b, joint = [self.report(key, token)["proof"] for key in ("A", "B", "J1")]
        self.cli("collect", a, a, reject=True)
        self.cli("collect", a, self.report("J1", token, author="dev-A")["proof"], reject=True)
        self.assertEqual(self.cli("inspect")["pending_checks"], ["A", "B", "J1"])
        self.cli("collect", a, b)
        self.cli("finalize", reject=True)
        self.cli("collect", joint)
        final = self.cli("finalize")
        self.assertEqual(final["phase"], "evidence_complete")
        self.assertEqual(final["checks"]["J1"]["by"], "qa")
        self.assertNotIn("history", final)
        write(self.repo / "A.py", "changed")
        self.cli("finalize", reject=True)
        self.assertEqual(self.cli("inspect")["phase"], "stale")

    def batch(self, slots):
        self.init()
        self.complete("A")
        self.complete("B")
        return self.cli("freeze", "--slots", str(slots))

    def test_bounded_dispatch_refills_once_without_polling_or_double_assignment(self):
        batch = self.batch(2)
        token = batch["round"]
        self.assertEqual(batch["dispatch"]["launch"], ["A", "B"])
        self.assertEqual(batch["dispatch"]["queued"], ["J1"])
        self.assertEqual(batch["tasks"]["B"]["items"], ["R3"])
        self.assertEqual(set(batch["dispatch"]["excluded"]), {"lead", "dev-A", "dev-B"})
        path = self.run_dir / "state.json"
        initial = path.read_bytes()
        for command in ("next", "inspect", "next"):
            view = self.cli(command)["dispatch"]
            self.assertEqual(view["action"], "wait")
            self.assertEqual(view["launch"], [])
            self.assertEqual(view["waiting"], ["A", "B"])
        self.assertEqual(path.read_bytes(), initial)
        a, b, joint = [self.report(k, token)["proof"] for k in ("A", "B", "J1")]
        self.cli("collect", a, joint, reject=True)
        ready = self.cli("collect", b)["dispatch"]
        self.assertEqual(ready["launch"], ["J1"])
        self.assertEqual(ready["waiting"], ["A"])
        self.cli("collect", b, reject=True)
        self.cli("collect", self.report("J1", token, author="dev-B")["proof"], reject=True)
        self.assertEqual(self.cli("collect", joint)["dispatch"]["waiting"], ["A"])
        self.cli("finalize", reject=True)
        self.cli("collect", a)
        self.assertEqual(self.cli("finalize")["phase"], "evidence_complete")

    def test_failure_stops_new_checks_and_requires_drain_on_the_same_round(self):
        batch = self.batch(2)
        token = batch["round"]
        row = self.cli("collect", self.report("A", token, "failed")["proof"])
        self.assertEqual(row["phase"], "needs_fix")
        self.assertEqual(row["dispatch"]["action"], "drain")
        self.assertEqual(row["dispatch"]["waiting"], ["B"])
        self.assertEqual(row["dispatch"]["launch"], [])
        self.cli("reopen", "A", "--reason", "repair", reject=True)
        self.cli("freeze", "--reason", "recheck", "--drained", "wrong", reject=True)
        state = self.cli("reopen", "A", "--reason", "repair", "--drained", token)
        self.assertEqual(state["ready"], ["A"])
        self.complete("A")
        new = self.cli("freeze", "--slots", "3")
        self.assertNotEqual(new["round"], token)
        self.assertEqual(new["dispatch"]["launch"], ["A", "B", "J1"])
        self.cli("collect", self.report("B", token)["proof"], reject=True)

    def test_one_slot_stale_and_blocked_work_cannot_free_a_slot_for_more_checks(self):
        token = self.batch(1)["round"]
        self.cli("freeze", "--slots", "0", "--reason", "invalid", "--drained", token, reject=True)
        report = self.file(self.report("A", token))
        self.assertEqual(self.cli("record", report)["dispatch"]["launch"], ["B"])
        write(self.repo / "A.py", "changed")
        self.assertEqual(self.cli("next")["dispatch"]["action"], "drain")
        self.cli("collect", self.report("B", token)["proof"], reject=True)
        write(self.repo / "A.py", "print(1)")
        result = self.cli("record", self.file(self.report("B", token, "blocked")))
        self.assertEqual(result["dispatch"]["action"], "blocked")
        self.assertFalse(result["dispatch"]["launch"])
        self.cli("finalize", reject=True)

    def test_independent_probes_can_read_the_same_frozen_version_concurrently(self):
        self.init()
        script = write(self.repo / "probe.py", "print('ready')")
        for key in ("A", "B"):
            attempt = self.start(key)["tasks"][key]["attempt"]
            self.cli("complete", key, "--attempt", attempt, "--evidence", "checked",
                     "--probe", script, "ready")
        batch = self.cli("freeze", "--slots", "2", "--watch", "probe.py")
        path = self.run_dir / "state.json"
        before = path.read_bytes()

        def probe(key):
            return subprocess.Popen([sys.executable, "-B", PACKAGE / "scripts/probe.py",
                                     self.run_dir, key, "--script", script],
                                    cwd=self.repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        # Hold the writer lock during the reads. Both readers must use atomic snapshots.
        with contextlib.ExitStack() as resources:
            if os.name == "posix":
                import fcntl
                fd = os.open(self.run_dir, os.O_RDONLY)
                resources.callback(os.close, fd)
                fcntl.flock(fd, fcntl.LOCK_EX)
            readers = [resources.enter_context(probe(k)) for k in batch["dispatch"]["launch"]]
            artifacts = []
            for reader in readers:
                out, err = reader.communicate(timeout=15)
                self.assertEqual(reader.returncode, 0, err)
                result = json.loads(out)
                self.assertEqual(result["round"], batch["round"])
                self.assertTrue(result["matched"])
                artifacts.append(result["artifact"])
        self.assertEqual(len(set(artifacts)), 2)
        self.assertEqual(path.read_bytes(), before)

    def test_collection_checks_observed_bytes_and_retains_failures(self):
        token = self.freeze()
        artifact = self.file("changed since verification")
        observation = json.loads(Path(self.report("A", token)["proof"]).read_bytes())
        stale = dict(observation, artifacts=[str(artifact)], artifact_hashes={str(artifact): "stale"})
        self.cli("collect", self.file(stale), reject=True)
        self.cli("collect", self.report("J1", token, status="failed")["proof"])
        self.cli("finalize", reject=True)
        self.assertEqual(self.cli("inspect")["phase"], "needs_fix")
        self.cli("reopen", "A", "--reason", "J1 returned the wrong ID")
        self.assertEqual(self.cli("next")["prior_issues"], {"J1": "failed"})

    def test_probe_runs_only_pinned_files_in_disposable_copy(self):
        self.init()
        probe = write(self.repo / "probe.py", "from pathlib import Path\n"
                      "Path('scratch').touch()\nprint(Path('A.py').read_text().strip())")
        attempt = self.start("A")["tasks"]["A"]["attempt"]
        write(self.repo / "A.py", "one")
        self.cli("complete", "A", "--attempt", attempt, "--by", "worker", "--files", "A.py",
                 "--evidence", "checked", "--probe", probe, "one")
        self.complete("B")
        token = self.cli("--brief", "freeze", "--watch", "probe.py")["round"]
        cmd = [sys.executable, "-B", PACKAGE / "scripts/probe.py", self.run_dir, "A", "--script"]
        result = subprocess.run([*cmd, probe], cwd=self.repo, capture_output=True, timeout=15, check=True)
        replay = json.loads(result.stdout)
        self.assertEqual(replay["round"], token)
        self.assertTrue(replay["matched"])
        self.assertEqual(json.loads(Path(replay["artifact"]).read_bytes())["stdout"], "one\n")
        self.assertFalse((self.repo / "scratch").exists())
        for other in (self.file("print('one')"), write(probe, "print('unexpected')")):
            refused = subprocess.run([*cmd, other], cwd=self.repo, capture_output=True, timeout=15)
            self.assertEqual(refused.returncode, 1)

    def test_native_directory_alone_cannot_sign_off_a_child(self):
        self.init()
        review = self.root / "empty-review"
        review.mkdir()
        start = self.start("A")
        self.cli("complete", "A", "--attempt", start["tasks"]["A"]["attempt"],
                 "--review-dir", review, "--evidence", "unverified")
        self.complete("B")
        token = self.cli("freeze")["frozen"]["round"]
        empty = json.loads(Path(self.report("A", token)["proof"]).read_bytes())
        empty["native"] = dict(review_dir=str(review))
        self.cli("collect", self.file(empty), reject=True)
        self.assertIn("A", self.cli("inspect")["pending_checks"])

    def test_external_probe_preserves_frozen_absence_and_reports_mismatch(self):
        self.init()
        a = self.start("A")
        script = write(self.root / "absent.py", "print('one')")
        other = write(self.root / "different.py", "print('two')")
        self.cli("complete", "A", "--attempt", a["tasks"]["A"]["attempt"],
                 "--evidence", "checked", "--probe", script, "one", "--probe", other, "one")
        self.complete("B")
        token = self.cli("freeze", "--watch", "absent.py")["frozen"]["round"]
        cmd = [sys.executable, "-B", PACKAGE / "scripts/probe.py", self.run_dir, "A", "--script"]
        first = subprocess.run([*cmd, script], cwd=self.repo, capture_output=True, timeout=15)
        self.assertEqual(first.returncode, 1)
        self.assertIn(b"conflicts", first.stderr)
        second = subprocess.run([*cmd, other], cwd=self.repo, capture_output=True, timeout=15)
        self.assertEqual(second.returncode, 1)
        output = json.loads(second.stdout)
        self.assertFalse(output["matched"])
        self.cli("record", self.file(self.report("A", token, artifacts=[output["artifact"]])), reject=True)


if __name__ == "__main__":
    if "--installed" in sys.argv:
        index = sys.argv.index("--installed")
        PACKAGE = Path(sys.argv[index + 1]).resolve(strict=True)
        del sys.argv[index:index + 2]
    unittest.main()
