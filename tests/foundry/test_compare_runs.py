"""Offline coverage for paired comparisons and invalid cohorts."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import compare_runs


def save(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


class PairedRuns(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.runs = {}
        summaries = patch("evaluate.summary", side_effect=self.runs.__getitem__)
        summaries.start()
        self.addCleanup(summaries.stop)

    def side(self, label, seconds, candidate):
        root = self.root / label
        audit = root / "audit"
        audit.mkdir(parents=True)
        self.client(audit)
        save(audit / "version.json", {"plugins/foundry/plugin.json": ("b" if candidate else "a") * 64})
        self.runs[root] = dict(first={"session": label + "-a"}, second={"session": label + "-b"},
                              checks={"clean_pause": True}, review_profile="matched-v1", scenario="same",
                              totals=dict(wall_seconds=seconds, waits=0, uncached_input_tokens=seconds * 3),
                              sampled_seconds={"feature": seconds / 2})
        return root

    def client(self, audit, **changes):
        client = dict(codex="codex-test", settings=["--ephemeral"], plugins={"foundry": "0.5.0"},
                      review_profile="matched-v1")
        client.update(changes)
        save(audit / "client.json", client)

    def pair(self, label, old=20, new=10):
        return self.side(label + "-old", old, False), self.side(label + "-new", new, True)

    def report(self, *pairs, code=0):
        args = [arg for old, new in pairs for arg in ("--pair", str(old), str(new))]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(compare_runs.main(args), code)
        result = json.loads(out.getvalue())
        self.assertEqual(result["requested"], len(pairs))
        if code:
            self.assertIsNone(result["aggregate"])
        return result

    def test_medians_ranges_and_paired_directions(self):
        first = self.pair("first")
        result = self.report(first, self.pair("second", 25, 25), self.pair("third", 50, 55))
        self.assertEqual(result["compared"], 3)
        self.assertEqual(result["pairs"][0]["change_pct"]["wall_seconds"], -50)
        stats = result["aggregate"]["totals"]["wall_seconds"]
        self.assertEqual(stats["baseline"], dict(min=20, median=25, max=50))
        self.assertEqual(stats["candidate"], dict(min=10, median=25, max=55))
        self.assertEqual((stats["decreases"], stats["ties"], stats["increases"]), (1, 1, 1))
        self.assertEqual(stats["change_of_medians_pct"], 0)
        self.assertIsNone(result["aggregate"]["totals"]["waits"]["change_of_medians_pct"])
        self.assertEqual(result["aggregate"]["sampled_seconds"]["feature"]["baseline"]["median"], 12.5)

    def test_no_aggregate_when_either_side_failed(self):
        failed = self.pair("failed")
        self.runs[failed[1]]["checks"]["clean_pause"] = False
        result = self.report(self.pair("one"), failed, self.pair("last"), code=1)
        self.assertEqual(result["compared"], 2)
        self.assertEqual(len(result["pairs"]), 3)
        self.assertIn("candidate", result["pairs"][1]["errors"][0])
        self.assertIn("baseline", result["pairs"][1])

    def test_missing_stages_and_wait_times_are_never_imputed(self):
        first = self.pair("first")
        self.runs[first[0]]["sampled_seconds"] = {}
        self.runs[first[1]]["totals"]["wait_seconds"] = 1
        report = self.report(first, self.pair("second"))
        self.assertEqual(report["aggregate"]["sampled_seconds"]["feature"], {"measured_pairs": 1})
        self.assertEqual(report["aggregate"]["totals"]["wait_seconds"], {"measured_pairs": 0})

    def test_repeated_sessions_and_different_workloads(self):
        old, new = self.pair("original")
        duplicate = self.pair("duplicate")
        self.runs[duplicate[0]]["second"] = self.runs[new]["first"]
        self.report((old, new), duplicate, code=1)
        for field, value in (("scenario", "other"), ("review_profile", "default")):
            other = self.pair(field)
            for side in other:
                self.runs[side][field] = value
            self.report((old, new), other, code=1)
        self.runs[new]["scenario"] = "changed"
        self.report((old, new), code=1)

    def test_client_and_plugin_snapshots(self):
        reference = self.pair("original")
        for key, value in (("codex", "another-cli"), ("settings", ["--no-subagents"]),
                           ("review_profile", "default"), ("plugins", {"foundry": "0.6.0"})):
            pair = self.pair(key)
            self.client(pair[1] / "audit", **{key: value})
            self.report(reference, pair, code=1)
        changed = self.pair("changed")
        path = changed[0] / "audit/version.json"
        save(path, {"plugins/foundry/plugin.json": "c" * 64})
        self.report(reference, changed, code=1)
        path.unlink()
        self.report(changed, code=1)


if __name__ == "__main__":
    unittest.main()
