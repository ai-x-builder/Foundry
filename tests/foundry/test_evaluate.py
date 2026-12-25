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

    def test_matched_request_applies_to_both_sessions(self):
        parent = self.root / "private/run"
        parent.mkdir(parents=True)
        with patch("evaluate.prepare"), patch("evaluate.install") as install, \
                patch("evaluate.session") as session, patch("evaluate.observe"), \
                patch("acceptance.check_pause", return_value=parent), \
                patch("acceptance.check_final", return_value={"passed": True}):
            evaluate.run(self.root, matched=True)
            install.assert_called_once_with(self.root, True)
            self.assertEqual(session.call_count, 2)
            first, second = (call.args[2] for call in session.call_args_list)
            self.assertEqual(first, evaluate.FIRST + evaluate.MATCHED)
            self.assertEqual(second, evaluate.SECOND.format(run=parent) + evaluate.MATCHED)
        with self.assertRaisesRegex(ValueError, "Different acceptance"):
            evaluate.compare(dict(checks={}, review_profile="matched-v1"),
                             dict(checks={}, review_profile="default"))

    def test_matched_profile_needs_both_prompts_and_a_compatible_baseline(self):
        self.saved()
        evaluate.write(self.audit / "client.json", dict(review_profile="matched-v1"))
        for name in ("first", "second"):
            with self.assertRaisesRegex(ValueError, f"Missing matched review instructions in {name}"):
                evaluate.summary(self.root)
            with (self.audit / f"{name}.prompt").open("a", encoding="utf-8") as f:
                f.write(evaluate.MATCHED + "\n")
        with patch("acceptance.check_saved", return_value={"mock": True}), \
                patch("evaluate.run", side_effect=AssertionError("incompatible run started")):
            self.assertEqual(evaluate.summary(self.root)["review_profile"], "matched-v1")
            with self.assertRaisesRegex(SystemExit, "Different acceptance criteria"):
                evaluate.main(["--baseline", str(self.root)])
            (self.audit / "second.timing.json").unlink()
            with self.assertRaisesRegex(ValueError, "Missing second session timing"):
                evaluate.summary(self.root)

    def test_unfinished_wait_has_no_duration(self):
        self.audit.mkdir()
        incoming = events("first")
        incoming[3]["type"] = "item.started"
        incoming[3]["item"]["id"] = "interrupted"
        with patch("evaluate.subprocess.Popen") as popen, contextlib.redirect_stdout(io.StringIO()):
            proc = popen.return_value.__enter__.return_value
            proc.stdout = io.BytesIO(lines(incoming).encode())
            proc.wait.return_value = 0
            evaluate.session(self.root, "first", evaluate.FIRST)
        self.assertNotIn("wait_seconds", evaluate.measure(self.audit / "first"))

    def test_wait_duration_requires_matching_start_and_omits_agent_payloads(self):
        self.audit.mkdir()
        incoming = events("first")
        wait = incoming[3]["item"]
        wait.update(id="9", agents_states={"sensitive": "text"}, prompt="private")
        incoming.insert(3, {"type": "item.started", "item": wait})
        with patch("evaluate.subprocess.Popen") as popen, contextlib.redirect_stdout(io.StringIO()), \
                patch("evaluate.time.monotonic", side_effect=(17, 25.5)):
            proc = popen.return_value.__enter__.return_value
            proc.stdout = io.BytesIO(lines(incoming).encode())
            proc.wait.return_value = 0
            evaluate.session(self.root, "first", evaluate.FIRST)
        actual = (self.audit / "first.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("sensitive", actual)
        self.assertNotIn("private", actual)
        measured = evaluate.measure(self.audit / "first")
        self.assertEqual(measured["wait_seconds"], 8.5)
        self.assertEqual(measured["waits"], 1)
        (self.audit / "first.jsonl").write_text(actual.replace('8.5', '-3.5'), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid wait duration"):
            evaluate.measure(self.audit / "first")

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
