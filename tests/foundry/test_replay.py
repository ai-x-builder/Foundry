"""Use isolated Review and Feature rounds with the actual native CLIs."""
import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

# Both suites have test_checkpoint.py. Load the reusable Feature fixture by path.
ROOT = Path(__file__).resolve().parents[2]
fixture = runpy.run_path(str(ROOT / "tests/feature/test_checkpoint.py"))
read, write = fixture["read"], fixture["write"]
SCRIPTS = ROOT / "plugins/foundry/scripts"
REVIEW = ROOT / "plugins/review/skills/review-workflow/SKILL.md"
FEATURE = ROOT / "plugins/feature/skills/feature-workflow/SKILL.md"


class NativeReplay(fixture["FeatureCase"]):
    def setUp(self):
        super().setUp()
        self.parent = self.root / "parent"
        self.registry = self.root / "registry.json"
        write(self.registry, {"review:review-workflow": str(REVIEW),
                              "feature:feature-workflow": str(FEATURE)})
        self.log = self.root / "replay.log"
        write(self.log, "Independent probe returned 1")

    def checkpoint(self, *args, reject=False):
        path = self.parent / "state.json"
        before = path.read_bytes() if path.exists() else None
        result = subprocess.run([sys.executable, "-B", SCRIPTS / "checkpoint.py", self.parent, *args],
                                cwd=self.repo, env=self.env, capture_output=True, text=True, timeout=15)
        if reject:
            self.assertEqual(result.returncode, 1, result)
            self.assertIn("Cannot advance parent", result.stderr)
            self.assertEqual(path.read_bytes() if path.exists() else None, before)
            return result.stderr
        self.assertEqual(result.returncode, 0, result)
        return json.loads(result.stdout)

    def parent_round(self, owner="bugfix", author="author", file="app.py", saved=True, add_file=False,
                     reverse=False, suffix=""):
        plan = self.root / "plan.json"
        tasks = [dict(id="A", owner=f"{owner}:{owner}-workflow", outcome="Output 1", items=["R1"]),
                 dict(id="B", owner="investigate:investigate-tech", outcome="Trace", items=["R2"])]
        if add_file:
            tasks[1].update(owner="feature:feature-workflow", outcome="List IDs")
        if reverse:
            tasks.reverse()
        write(plan, dict(requirements=["R1", "R2"], tasks=[dict(t, requires=[]) for t in tasks], joint=[]))
        self.checkpoint("init", "--plan", plan, "--coordinator", "coordinator", "--repo", self.repo,
                        "--baseline", self.starting, "--source", self.source)
        for task in tasks:
            key = task["id"]
            state = self.checkpoint("start", key, "--resume", f"{key}.md")
            result = dict(task=key, owner=task["owner"], attempt=state["tasks"][key]["attempt"],
                          authors=[author] if key == "A" else [], files=[file] if key == "A" else [],
                          status="completed", evidence="Child report")
            if saved and key == "A":
                result["review_dir"] = str(self.d) + suffix
                if owner == "feature":
                    result["feature_run"] = str(self.run_dir) + suffix
            if key == "B" and add_file:
                write(self.repo / "listing.py", "print(2)")
                result.update(files=["listing.py"], authors=["other"])
            path = self.root / f"{key}.json"
            write(path, result)
            self.checkpoint("finish", key, path)
        return self.checkpoint("freeze", "--watch", "other.txt")["frozen"]["round"]

    def replay(self, *args, reject=False):
        before = set(self.parent.iterdir())
        result = subprocess.run([sys.executable, "-B", SCRIPTS / "replay.py", self.parent, "A",
                                 "--artifact", self.log, "--observation", "Independent check", *args],
                                capture_output=True, text=True, cwd=self.repo, env=self.env, timeout=30)
        if reject:
            self.assertEqual(result.returncode, 1, result)
            self.assertIn("Cannot replay", result.stderr)
            self.assertEqual(before, set(self.parent.iterdir()))
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(json.loads(result.stdout)["proof"])

    def repair(self, independent=True, passed=True):
        flags = ["--independent-acceptance"] if independent else []
        self.contract("--files", "app.py", "--by", "author", *flags)
        self.findings(gaps=[] if passed else ["unverified runtime"])
        return self.settle("--finalize")

    def test_repair_replay_collect_and_staleness(self):
        verdict = self.repair()
        token = self.parent_round()
        self.replay("--registry", self.registry, "--review-dir", self.root, reject=True)
        self.log = self.root / "observation.json"
        for bad in (dict(id="B"), dict(round="prior"), dict(status="failed"),
                    dict(matched=False, exit_code=0), dict(matched=True, exit_code=1)):
            write(self.log, bad)
            self.replay("--registry", self.registry, reject=True)
        write(self.log, dict(round=token, id="A", status="passed", observed=1))
        proof = self.replay("--registry", self.registry)
        observation = read(proof)
        self.assertEqual(observation["round"], token)
        self.assertEqual(observation["native"]["receipt_hash"], verdict["receipt_hash"])
        self.assertIn(str(self.d / "contract.json"), observation["artifacts"])
        self.assertNotEqual(proof, self.replay("--review-skill", REVIEW))
        self.checkpoint("collect", proof)
        write(self.log, "changed")
        self.assertEqual(self.checkpoint("status")["phase"], "stale")

    def test_feature_must_remain_live(self):
        self.start_feature()
        self.verify_runtime()
        self.join(self.review_app())
        self.parent_round("feature", saved=False)
        paths = ("--review-dir", self.d, "--feature-run", self.run_dir)
        proof = self.replay("--review-skill", REVIEW, "--feature-skill", FEATURE, *paths)
        self.assertTrue(read(proof)["native"]["delivery_current"])
        self.assertIn(str(self.qa), read(proof)["artifacts"])
        self.checkpoint("collect", proof)
        write(self.qa, "modified verification")
        self.assertEqual(self.checkpoint("inspect")["phase"], "stale")
        self.replay("--registry", self.registry, *paths, reject=True)

    def test_replan_preserves_native_repair_review_through_finalization(self):
        verdict = self.repair()
        previous = self.parent_round()
        plan = read(self.root / "plan.json")
        plan["tasks"][0]["outcome"] = "Check that the command still prints 1"
        revised = self.root / "revised.json"
        write(revised, plan)
        self.checkpoint("replan", "--plan", revised, "--reason", "Clarify expected CLI output")
        task = self.checkpoint("handoff", "A", "--resume", "A.md")["assignment"]
        self.checkpoint("complete", "A", "--attempt", task["attempt"], "--files", "app.py",
                        "--by", "author", "--review-dir", self.d, "--evidence", "Rechecked output")
        token = self.checkpoint("freeze", "--slots", "2")["round"]
        self.assertNotEqual(token, previous)
        plain = self.root / "plain.json"
        write(plain, dict(id="A", owner=task["owner"], items=task["items"], round=token,
                          status="passed", observation="Output 1"))
        self.assertIn("native", self.checkpoint("collect", plain, reject=True))
        proof = self.replay("--registry", self.registry)
        self.assertEqual(read(proof)["native"]["receipt_hash"], verdict["receipt_hash"])
        trace = self.root / "trace.json"
        write(trace, dict(id="B", owner="investigate:investigate-tech", items=["R2"], round=token,
                          status="passed", observation="Traced the command"))
        self.checkpoint("collect", proof, trace)
        self.assertEqual(self.checkpoint("finalize")["phase"], "evidence_complete")

    def test_legacy_feature_directory_spelling_survives_refreeze(self):
        self.start_feature()
        self.verify_runtime()
        self.join(self.review_app())
        self.parent_round("feature", suffix="/")
        self.checkpoint("collect", self.replay("--registry", self.registry))
        # Older finish reports kept the spelling from the child, unlike native replay.
        parent = self.parent / "state.json"
        old = read(parent)
        for field in ("review_dir", "feature_run"):
            old["tasks"]["A"]["result"][field] += "/"
        write(parent, old)
        self.checkpoint("freeze", "--reason", "Refresh Feature evidence")
        self.checkpoint("reopen", "A", "--reason", "Confirm previous work")
        job = self.checkpoint("handoff", "A", "--resume", "A.md")["assignment"]
        self.checkpoint("complete", "A", "--attempt", job["attempt"], "--files", "app.py",
                        "--by", "author", "--review-dir", self.d, "--feature-run", self.run_dir,
                        "--evidence", "Same assignment")
        self.checkpoint("freeze")
        self.checkpoint("collect", self.replay("--registry", self.registry))

    def test_handoff_preflights_roots_and_allows_sealed_review_successor(self):
        self.repair()
        original = self.d
        self.parent_round()
        self.checkpoint("collect", self.replay("--registry", self.registry))
        self.checkpoint("reopen", "A", "--reason", "Refine implementation")
        cmd = ("handoff", "A", "--resume", "A.md", "--files", "app.py")
        self.assertIn("settings.py outside", self.checkpoint(*cmd, "settings.py", reject=True))
        job = self.checkpoint(*cmd)["assignment"]
        args = ("complete", "A", "--attempt", job["attempt"], "--files", "app.py",
                "--by", "author", "--evidence", "Rechecked", "--review-dir")
        self.d = self.root / "unrelated"
        self.repair()
        self.assertIn("continuation", self.checkpoint(*args, self.d, reject=True))
        self.d = self.root / "linked"
        self.contract("--prior", original, "--files", "app.py")
        self.findings()
        self.settle("--finalize")
        self.checkpoint(*args, self.d)
        self.checkpoint("freeze")
        self.checkpoint("collect", self.replay("--registry", self.registry))
        self.checkpoint("freeze", "--reason", "Check both historical references")

    def test_replay_only_binding_survives_reopen_and_accepts_a_continuation(self):
        self.repair()
        anchor = self.d
        self.parent_round(saved=False)
        self.checkpoint("collect", self.replay("--registry", self.registry, "--review-dir", anchor))
        self.checkpoint("reopen", "A", "--reason", "Check the original output again")
        job = self.checkpoint("handoff", "A", "--resume", "A.md")["assignment"]
        self.checkpoint("complete", "A", "--attempt", job["attempt"], "--files", "app.py",
                        "--by", "author", "--evidence", "Verified again")
        token = self.checkpoint("freeze", "--slots", "2")["round"]
        plain = self.root / "plain.json"
        write(plain, dict(id="A", owner=job["owner"], items=job["items"], round=token,
                          status="passed", observation="Output 1"))
        self.assertIn("native", self.checkpoint("collect", plain, reject=True))
        self.d = self.root / "continued"
        self.contract("--prior", anchor, "--files", "app.py")
        self.findings()
        self.settle("--finalize")
        proof = self.replay("--registry", self.registry, "--review-dir", self.d)
        self.assertEqual(read(proof)["native"]["review_anchor"], str(anchor))
        self.checkpoint("collect", proof)

    def test_replan_keeps_started_feature_ids_and_repair_count(self):
        plan = self.root / "plan.json"
        a = dict(id="A", owner="bugfix:bugfix-workflow", outcome="Repair output", items=["R1"], requires=[])
        b = dict(id="B", owner="feature:feature-workflow", outcome="List IDs", items=["R2", "R3"], requires=[])
        assignments = dict(requirements=["R1", "R2", "R3"], tasks=[a, b], joint=[])
        write(plan, assignments)
        write(self.source, "R1 print 1. R2 preserve order. R3 list IDs.")
        write(self.product, "R2 preserve order. R3 list IDs.")
        write(self.tech, "R2, R3 list IDs in order and check the CLI.")
        self.checkpoint("init", "--plan", plan, "--coordinator", "coordinator", "--repo", self.repo,
                        "--baseline", self.starting, "--source", self.source)
        job = self.checkpoint("handoff", "B", "--resume", "B.md")["assignment"]
        self.init("--used", "1", "--max-reworks", "2")
        self.flow("product", self.product, "--items", *job["items"])
        self.checkpoint("pause", "B", "--attempt", job["attempt"], "--reason", "Revisit ordering")

        a["items"].append("R2")
        b["items"] = ["R3"]
        revised = self.root / "revised.json"
        write(revised, assignments)
        self.checkpoint("replan", "--plan", revised, "--reason", "Transfer ordering", reject=True)
        b["items"] = ["R2", "R3"]
        write(revised, assignments)
        self.checkpoint("replan", "--plan", revised, "--reason", "Share ordering")
        self.assertEqual(self.checkpoint("next")["assignment"]["items"], ["R1", "R2"])
        resumed = self.checkpoint("handoff", "B", "--resume", "B.md", "--reason", "Shared R2")
        self.flow("reopen", "product", "--reason", "Revisit ordering")
        self.assertIn("retain original IDs", self.flow("product", self.product, "--items", "R3", reject=True))
        state = self.specifications(items=resumed["assignment"]["items"])
        self.assertEqual(state["requirements"], ["R2", "R3"])
        self.assertEqual((state["used"], state["max_reworks"]), (1, 2))
        self.assertFalse(state["deferred"])

    def test_only_an_in_flight_check_can_create_native_proof(self):
        self.repair()
        self.parent_round(reverse=True)
        batch = self.checkpoint("freeze", "--slots", "1", "--reason", "serial replay")
        self.assertEqual(batch["dispatch"]["launch"], ["B"])
        self.assertIn("not in flight", self.replay("--registry", self.registry, reject=True))
        proof = self.root / "trace.json"
        write(proof, dict(id="B", owner="investigate:investigate-tech", items=["R2"],
                          round=batch["round"], status="passed", observation="Current trace"))
        self.assertEqual(self.checkpoint("collect", proof)["dispatch"]["launch"], ["A"])
        self.checkpoint("collect", self.replay("--registry", self.registry))
        self.assertIn("not in flight", self.replay("--registry", self.registry, reject=True))

    def test_working_tree_refresh_keeps_the_assignment_and_pins_each_prior_round(self):
        self.contract("--by", "author", "--independent-acceptance")
        self.findings()
        self.settle("--finalize")
        anchor = self.d
        self.parent_round(add_file=True)
        original = read(self.parent / "state.json")["tasks"]["A"]
        self.replay("--registry", self.registry, reject=True)

        # An unrelated current pass with matching files, IDs and authors cannot replace A.
        self.d = self.root / "unrelated"
        self.contract("--by", "author", "--independent-acceptance")
        self.findings()
        self.settle("--finalize")
        self.assertIn("continuation", self.replay("--registry", self.registry, "--review-dir", self.d,
                                                  reject=True))

        previous = anchor
        for name in ("refresh", "last"):
            self.d = self.root / name
            scope = self.contract("--prior", previous)
            self.assertTrue(scope["independent_acceptance"])
            self.findings()
            self.settle("--finalize")
            previous = self.d
        proof = self.replay("--registry", self.registry, "--review-dir", self.d)
        observation = read(proof)
        self.assertEqual(observation["native"]["review_anchor"], str(anchor))
        self.assertEqual(observation["native"]["review_dir"], str(self.d))
        for folder in (anchor, self.root / "refresh", self.d):
            for item in ("verdict.json", "scope.json", "contract.md"):
                self.assertIn(str(folder / item), observation["artifact_hashes"])
        receipt = self.root / "refresh/verdict.json"
        preserved = receipt.read_bytes()
        write(receipt, dict(read(receipt), receipt_hash="changed"))
        self.replay("--registry", self.registry, "--review-dir", self.d, reject=True)
        receipt.write_bytes(preserved)
        self.checkpoint("collect", proof)
        self.assertEqual(read(self.parent / "state.json")["tasks"]["A"], original)
        write(anchor / "review.md", "changed history")
        self.assertEqual(self.checkpoint("status")["phase"], "stale")

    def test_seal_alone_never_suffices(self):
        self.assertFalse(self.repair(independent=False)["independent_acceptance"])
        self.parent_round()
        self.assertIn("second independent", self.replay("--registry", self.registry, reject=True))

    def test_verified_failure_must_not_pass(self):
        self.assertNotEqual(self.repair(passed=False)["verdict"], "passed")
        self.parent_round()
        self.assertIn("quality and acceptance", self.replay("--registry", self.registry, reject=True))

    def test_review_must_cover_files_and_authors(self):
        self.repair()
        self.parent_round(author="different")
        self.assertIn("authors", self.replay("--registry", self.registry, reject=True))
        self.parent = self.root / "other"
        self.parent_round(file="other.txt")
        self.assertIn("other.txt", self.replay("--registry", self.registry, reject=True))

    def test_only_host_selected_tools_can_run(self):
        self.repair()
        self.parent_round()
        marker = self.root / "ran-project-code"
        command = f"from pathlib import Path\nPath({str(marker)!r}).touch()"
        write(self.repo / "settle.py", command)
        self.replay("--review-skill", self.repo / "settle.py", reject=True)
        write(self.repo / "registry.json", read(self.registry))
        self.replay("--registry", self.repo / "registry.json", reject=True)
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--installed"]:
        foundry, feature, review = (Path(p).resolve(strict=True) for p in sys.argv[2:5])
        SCRIPTS = foundry / "scripts"
        NativeReplay.feature, NativeReplay.review = feature, review
        REVIEW = review / "skills/review-workflow/SKILL.md"
        FEATURE = feature / "skills/feature-workflow/SKILL.md"
        del sys.argv[1:5]
    unittest.main()
