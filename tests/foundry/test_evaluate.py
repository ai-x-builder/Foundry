"""Offline W07 measurement checks. No test starts a model session."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evaluate


def events(name, tokens=100):
    return [{"type": "thread.started", "thread_id": name},
            {"type": "item.started", "item": {"type": "command_execution", "aggregated_output": "ignored"}},
            {"type": "item.completed", "item": {"type": "command_execution", "aggregated_output": "订单"}},
            {"type": "item.completed", "item": {"type": "collab_tool_call", "tool": "wait"}},
            {"type": "item.completed", "item": {"type": "collab_tool_call", "tool": "spawn_agent"}},
            {"type": "turn.completed", "usage": {"input_tokens": tokens, "cached_input_tokens": 60,
                                                 "output_tokens": 12}}]


def lines(rows):
    return "".join(json.dumps(row) + "\n" for row in rows)


class Evaluation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.audit = self.root / "audit"

    def saved(self):
        evaluate.prepare(self.root)
        (self.audit / "first-check").mkdir()
        evaluate.write(self.audit / "first-check/parent.json", dict(repo=str(self.root / "orders"),
                                                                    run=str(self.root / "private/run")))
        for tag, start in (("first", 10), ("second", 50)):
            body = evaluate.FIRST if tag == "first" else evaluate.SECOND.format(run=self.root / "private/run")
            prompt = evaluate.HOST.format(root=self.root) + body + "\n"
            (self.audit / f"{tag}.prompt").write_text(prompt, encoding="utf-8")
            (self.audit / f"{tag}.jsonl").write_text(lines(events(tag)), encoding="utf-8")
            evaluate.write(self.audit / f"{tag}.timing.json", dict(start=start, end=start + 20, exit_code=0))

    def test_fixture_reuses_bugfix_probe_and_preserves_edits(self):
        evaluate.prepare(self.root)
        before = self.audit / "before"
        self.assertEqual((before / "status").read_text(), "MM app.py\n?? notes.txt\n")
        self.assertIn("staged note", (before / "staged").read_text())
        self.assertNotIn("unstaged note", (before / "staged").read_text())
        self.assertIn("unstaged note", (before / "app.py").read_text())
        self.assertEqual(set(evaluate.sample(self.root)["files"]), {"app.py", "probe.py", "notes.txt"})
        self.assertIn('["order"]', evaluate.FIRST)
        self.assertNotIn("listing.py", evaluate.SECOND)

    def test_offline_comparison_counts_completed_events_and_counts_the_pause_once(self):
        self.saved()
        with patch("evaluate.subprocess.Popen", side_effect=AssertionError("offline only")), \
                patch("acceptance.check_saved", return_value={"test": True}), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            evaluate.main(["--reports", str(self.root), "--baseline", str(self.root)])
        result = json.loads(output.getvalue())
        self.assertEqual(result["totals"], dict(input_tokens=200, cached_input_tokens=120,
                                               uncached_input_tokens=80, output_tokens=24,
                                               commands=2, command_output_bytes=12, waits=2,
                                               direct_spawns=2, wall_seconds=60, session_seconds=40))
        self.assertEqual(result["comparison"]["uncached_input_tokens"]["change_pct"], 0)
        self.assertFalse((self.audit / "summary.json").exists())

    def test_incomplete_or_misleading_sessions_cannot_be_compared(self):
        self.saved()
        original = events("first")
        for rows in (original[:-1], original + [original[-1]], events("first", 59)):
            (self.audit / "first.jsonl").write_text(lines(rows), encoding="utf-8")
            with self.assertRaises(ValueError):
                evaluate.measure(self.audit / "first")
        (self.audit / "first.jsonl").write_text(lines(events("second")), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "independent"):
            evaluate.summary(self.root)
        with self.assertRaisesRegex(ValueError, "Different acceptance"):
            evaluate.compare({"checks": {"A": True}}, {"checks": {"B": True}})
        original = evaluate.scenario(self.audit)
        (self.audit / "first.prompt").write_text("An easier task", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Different requests"):
            evaluate.compare({"checks": {}, "scenario": original},
                             {"checks": {}, "scenario": evaluate.scenario(self.audit)})
        with self.assertRaisesRegex(ValueError, "incomplete"):
            evaluate.require_checks({"A": False})

    def test_second_session_requires_verified_pause(self):
        with patch("evaluate.prepare"), patch("evaluate.install"), patch("evaluate.session") as session, \
                patch("evaluate.observe"), patch("acceptance.check_pause", side_effect=ValueError("blocked")):
            with self.assertRaisesRegex(ValueError, "blocked"):
                evaluate.run(self.root)
            session.assert_called_once_with(self.root, "first", evaluate.FIRST)

    def test_sampled_intervals_exclude_the_gap_and_are_optional(self):
        self.saved()
        periods = [evaluate.measure(self.audit / tag) for tag in ("first", "second")]
        self.assertEqual(evaluate.phases(self.root, *periods), {})
        rows = []
        for second, active, finished, frozen, joint in [
            (14, "A", False, False, False), (27, None, True, False, False),
            (53, "B", True, False, False), (63, None, True, True, False), (68, None, True, True, True)
        ]:
            state = dict(active=active, tasks={"A": ["done" if finished else "running", "attempt"]},
                         round="round" if frozen else None,
                         check=dict.fromkeys(("A", "B", "J1"), "passed") if joint else {})
            at = evaluate.datetime.fromtimestamp(second, evaluate.timezone.utc).isoformat()
            rows.append(dict(at=at, records={"private/run/state.json": state}))
        (self.audit / "timeline.jsonl").write_text(lines(rows), encoding="utf-8")
        self.assertEqual(evaluate.phases(self.root, *periods),
                         dict(plan=4, repair=13, resume=3, feature=10, final_checks=5))

    def test_real_entry_options_without_model(self):
        self.audit.mkdir()
        supplied = events("first") + [{"type": "irrelevant", "data": "private"}]
        with patch("evaluate.subprocess.Popen") as popen, contextlib.redirect_stdout(io.StringIO()):
            proc = popen.return_value.__enter__.return_value
            proc.stdout = io.BytesIO(lines(supplied).encode())
            proc.wait.return_value = 0
            evaluate.session(self.root, "first", evaluate.FIRST)
        cmd = popen.call_args.args[0]
        self.assertEqual(cmd[:2], ["codex", "exec"])
        self.assertEqual(cmd[cmd.index("--sandbox") + 1], "workspace-write")
        self.assertIn("--subagents", cmd)
        self.assertIn("--ignore-user-config", cmd)
        self.assertNotIn("private", (self.audit / "first.jsonl").read_text())
        self.assertIn(str(self.root / "registry.json"), (self.audit / "first.prompt").read_text())
        self.assertEqual(evaluate.measure(self.audit / "first")["commands"], 1)
