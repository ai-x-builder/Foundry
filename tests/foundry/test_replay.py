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

    def checkpoint(self, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, "-B", SCRIPTS / "checkpoint.py", self.parent, *args],
            cwd=self.repo, env=self.env, timeout=15))

    def parent_round(self, owner="bugfix", author="author", file="app.py", saved=True, add_file=False,
                     reverse=False):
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
                result["review_dir"] = str(self.d)
                if owner == "feature":
                    result["feature_run"] = str(self.run_dir)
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
