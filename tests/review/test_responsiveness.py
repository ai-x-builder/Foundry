"""Test screening separately from the judgment made by the code reviewer."""
import json
import subprocess
import sys
import unittest

from cases import ReviewCase, SCRIPTS, read, write
from photo_fixture import CASES, pair

sys.path.insert(0, str(SCRIPTS))
from responsiveness import leads


class CandidateChecks(unittest.TestCase):
    def test_masking_preserves_physical_lines(self):
        for newline in ("\n", "\r\n", "\r"):
            for header in ("\f", "// page\f", "/* page\f */"):
                with self.subTest(newline=newline, header=header):
                    old = newline.join([header, "int n = 0;", "dispatch_sync(q, old);"])
                    self.assertEqual(list(leads("Job.c", "", old)), [(3, "wait")])
                    self.assertEqual(list(leads("Job.c", old, old.replace("0", "1"))), [])
                    new = old + newline + "dispatch_sync(q, job);"
                    self.assertEqual(list(leads("Job.c", old, new)), [(4, "wait")])

    def test_repeated_lines_do_not_hide_the_actual_edits(self):
        unit = "start();\nqueue.wait();\nflush();\nend();\n"
        for count in (49, 50, 1000):
            with self.subTest(count=count):
                old = unit * count
                new = "setup();\n" + old
                self.assertEqual(list(leads("Jobs.ts", old, new)), [])
                new += "other.wait();\n"
                self.assertEqual(list(leads("Jobs.ts", old, new)), [(4 * count + 2, "wait")])
                mid = count // 4
                for remaining in (count - mid, count - mid - 1):
                    new = "setup();\n" + unit * mid + "other.wait();\n" + unit * remaining + "finish();\n"
                    self.assertEqual(list(leads("Jobs.ts", old, new)), [(4 * mid + 2, "wait")])

    def test_mixed_edits_in_repeated_code_do_not_report_unchanged_waits(self):
        unit = "start();\nqueue.wait();\nflush();\nend();\n"
        for count in (49, 50, 1000):
            old = unit * count
            for change in ("start();\nend();", "end();\nflush();"):
                with self.subTest(count=count, change=change):
                    edited = unit.replace("flush();\nend();", change)
                    new = "setup();\n" + edited + unit * (count - 1) + "finish();\n"
                    self.assertEqual(list(leads("Jobs.ts", old, new)), [])
                    new = ("setup();\n" + unit * 12 + edited + "other.wait();\n"
                           + unit * (count - 13) + "finish();\n")
                    self.assertEqual(list(leads("Jobs.ts", old, new)), [(54, "wait")])

    def test_only_changed_sites_are_leads_in_the_photo_grid(self):
        # Some safe and unsafe paths deliberately have the same hint. See
        # responsiveness.md for the independent review and control cases.
        expected = {
            "online": [(28, "sync-option")], "offline": [(28, "sync-option")],
            "fix": [], "selector": [], "background": [(30, "sync-option")],
            "async": [(29, "network-option")], "overwrite": [(28, "sync-option")],
            "other_options": [(28, "sync-option")], "caller": [(18, "trace-caller")],
            "join": [(18, "trace-caller"), (23, "wait")], "missing": [(22, "trace-caller")],
            "unknown_executor": [(20, "sync-option")],
        }
        self.assertEqual(expected.keys(), CASES.keys())
        for name, sites in expected.items():
            with self.subTest(case=name):
                self.assertEqual(list(leads("Grid.m", *pair(name))), sites)

    def test_trigger_sites_and_non_calls(self):
        for path, line, check in (
            ("List.swift", "options.isSynchronous = shouldBlock", "sync-option"),
            ("List.swift", "manager.requestImage(for: asset, options: options)", "photo-request"),
            ("List.m", "[manager requestImageDataAndOrientationForAsset:asset options:options", "photo-request"),
            ("List.m", "[options setSynchronous:YES];", "sync-option"),
            ("List.m", "dispatch_group_wait(group, timeout);", "wait"),
            ("List.swift", "queue.sync { work() }", "wait"),
            ("List.m", "dispatch_sync(queue, work);", "wait"),
            ("List.m", "- (void)requestImage:(id)asset { dispatch_semaphore_wait(s, t); }", "wait"),
            ("List.m", "[NSData dataWithContentsOfURL:url];", "sync-io"),
            ("List.swift", "let bytes = try Data(contentsOf: url)", "sync-io"),
            ("handler.ts", "const data = fs.readFileSync(path)", "sync-io"),
            ("Adapter.kt", "runBlocking { work() }", "wait"),
        ):
            with self.subTest(line=line):
                self.assertEqual(list(leads(path, "", line)), [(1, check)])

        for line in ("options.synchronous == YES", "[options setSynchronous:NO];",
                     "options.isSynchronous = false", "options.synchronous = 0; // no wait",
                     "func load() { options.isSynchronous = false }",
                     "@selector(requestImageForAsset:options:)", "#selector(manager.requestImage(for:))",
                     "let action = queue.sync", 'let example = "queue.wait()"', "let dispatch_sync = 1",
                     "/* request\n options.synchronous = true\n */", "// dispatch_semaphore_wait(s, t);",
                     "- (void)setSynchronous:(BOOL)flag;", "- (void)performChangesAndWait:(id)tx;",
                     "- (void)requestImageForAsset:(id)asset;", "func requestImage(for item: Item) {}"):
            with self.subTest(line=line):
                self.assertEqual(list(leads("List.mm", "", line)), [])

    def test_follow_calls_in_sensitive_blocks_only(self):
        for prefix in ("@MainActor\nfunc show() {", "DispatchQueue.main.async {"):
            old = prefix + "\n}\nfunc other() {\n}"
            new = prefix + "\n  oldHelper()\n}\nfunc other() {\n  oldHelper()\n}"
            self.assertEqual(list(leads("Grid.swift", old, new)), [(prefix.count("\n") + 2, "trace-caller")])
        old = "- (void)viewDidLoad {\n  dispatch_async(dispatch_get_main_queue(), ^{\n  });\n}"
        self.assertEqual(list(leads("Grid.m", old, old[:-1] + "  [self load];\n}")), [(4, "trace-caller")])


class Survey(ReviewCase):
    def screen(self, *args, reject=False):
        result = subprocess.run([sys.executable, "-B", self.scripts / "responsiveness.py",
                                 "--repo", self.repo, *args],
                                cwd=self.root, env=self.env, capture_output=True, text=True)
        if reject:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_followup_rejects_a_branch_switch_even_at_the_same_commit(self):
        self.scope()
        self.findings()
        self.settle("--finalize")
        args = ("--prior", self.next_dir())
        self.git("checkout", "-qb", "other")
        write(self.repo / "Other.swift", "queue.wait()")
        self.scope(*args, reject=True)
        self.screen(*args, reject=True)

    def test_commit_followup_requires_a_descendant(self):
        self.git("commit", "-qam", "reviewed")
        self.scope("--commit", "HEAD")
        self.findings()
        self.settle("--finalize")
        args = ("--commit", "HEAD", "--prior", self.next_dir())
        self.git("checkout", "-q", "base")
        write(self.repo / "List.swift", "queue.wait()")
        self.git("add", "List.swift")
        self.git("commit", "-qm", "new wait")
        self.scope(*args, reject=True)
        self.screen(*args, reject=True)

        self.git("checkout", "-q", "topic")
        self.git("cherry-pick", "base")
        screen = self.screen(*args)
        self.assertEqual(screen["candidate"], self.scope(*args)["candidate"])
        self.assertEqual(screen["candidates"], [
            {"file": "List.swift", "version": "head", "line": 1, "check": "wait"}])

    def test_explicit_file_cannot_use_git_metadata_as_its_root(self):
        self.repo = self.repo / ".git"
        write(self.repo / "List.swift", "queue.wait()")
        args = ("--files", "List.swift")
        self.scope(*args, reject=True)
        self.screen(*args, reject=True)

    def test_keep_versions_separate_and_do_not_touch_index_or_follow_links(self):
        name = "Photo Grid.m"
        before, after = pair("online")
        write(self.repo / name, before)
        self.git("add", name)
        self.git("commit", "-qm", "grid")
        write(self.repo / name, after)
        self.git("add", name)
        write(self.repo / name, before)
        write(self.repo / "load.ts", "fs.readFileSync(path)")
        write(self.repo / "notes.md", "queue.wait()")
        (self.repo / "link.m").symlink_to(self.repo / name)
        (self.repo / "binary.swift").write_bytes(b"\0dispatch_sync(q, f);")
        write(self.repo / "scope.py", "raise RuntimeError('wrong module')")
        trace = self.repo / "trace"
        self.env.update(GIT_DIR="foreign", GIT_TRACE=str(trace), PYTHONPATH=str(self.repo))
        index = self.repo / ".git/index"
        original = index.read_bytes()
        data = self.screen()
        self.assertEqual(data["candidates"], [
            {"file": name, "version": "index", "line": 28, "check": "sync-option"},
            {"file": "load.ts", "version": "working", "line": 1, "check": "sync-io"}])
        self.assertEqual([s["file"] for s in data["skipped"]], ["binary.swift"])
        self.assertFalse(self.d.exists() or trace.exists())
        self.assertEqual(index.read_bytes(), original)
        self.assertEqual(data["candidate"], self.scope("--risk", "responsiveness", "code")["candidate"])

    def test_mixed_diff_ignores_context_overrides_and_keeps_scratch_outside_repo(self):
        name = "Job.ts"
        write(self.repo / name, "first();\nqueue.wait();\nlast();")
        self.git("add", name)
        self.git("commit", "-qm", "existing wait")
        write(self.repo / name, "setup();\nqueue.wait();\nother.wait();\nfinish();")
        self.env.update(GIT_DIFF_OPTS="-u3", TMPDIR=str(self.repo))
        self.screen(reject=True)
        scratch = self.root / "scratch"
        scratch.mkdir()
        self.env["TMPDIR"] = str(scratch)
        self.assertEqual(self.screen()["candidates"], [
            {"file": name, "version": "working", "line": 3, "check": "wait"}])
        self.assertEqual(list(scratch.iterdir()), [])

    def test_range_uses_selected_commits_and_combined_target_keeps_all_edits(self):
        name = "Grid.m"
        before, after = pair("caller")
        write(self.repo / name, before)
        self.git("add", name)
        self.git("commit", "-qm", "helper")
        base = self.git("rev-parse", "HEAD")
        write(self.repo / name, after)
        self.git("commit", "-qam", "caller")
        write(self.repo / name, after + "dispatch_sync(queue, work);")
        self.git("add", name)
        write(self.repo / name, after + "dispatch_group_wait(group, timeout);")
        selected = self.screen("--base", base, "--head", "HEAD")
        self.assertEqual(selected["candidates"], [
            {"file": name, "line": 18, "version": "head", "check": "trace-caller"}])
        self.assertEqual(self.screen("--commit", "HEAD")["candidates"], selected["candidates"])
        self.assertEqual([c["version"] for c in self.screen("--base", base)["candidates"]],
                         ["head", "index", "working"])
        self.assertEqual(self.scope("--base", base, "--head", "HEAD")["candidate"], selected["candidate"])

    def test_explicit_files_and_an_untracked_replacement(self):
        name = "List.swift"
        write(self.repo / name, "let value = 0")
        self.git("add", name)
        self.git("commit", "-qm", "initial")
        base = self.git("rev-parse", "HEAD")
        self.git("rm", "--cached", name)
        write(self.repo / name, "q.sync { read() }")
        expected = [{"file": name, "version": "working", "line": 1, "check": "wait"}]
        exclude = self.repo / ".git/info/exclude"
        for args in ((), ("--base", base)):
            if args:
                self.git("commit", "-qm", "stop tracking")
                self.next_dir()
            with self.subTest(args=args):
                write(exclude, "")
                visible = self.screen(*args)
                self.assertEqual(visible["candidates"], expected)
                write(exclude, name)
                ignored = self.screen(*args)
                self.assertEqual(ignored["candidates"], [])
                self.assertNotEqual(ignored["candidate"], visible["candidate"])
                self.assertEqual(self.scope(*args)["candidate"], ignored["candidate"])
                self.assertEqual(read(self.d / "changeset.json")["files"][name][0], "absent")
                self.assertEqual(self.screen("--files", name)["candidates"], expected)
        write(self.repo / "unrelated.swift", "q.wait()")
        self.assertEqual(self.screen("--files", name)["candidates"], expected)
        self.screen("--files", "../outside.swift", reject=True)
        self.screen("--files", "missing.swift", reject=True)

    def test_screen_uses_the_index_at_selection_even_if_the_file_is_staged_later(self):
        import io
        from unittest.mock import patch
        import responsiveness

        name = "List.swift"
        write(self.repo / name, "let value = 0")
        self.git("add", name)
        staged = self.git("rev-parse", ":" + name)
        write(self.repo / name, "let value = 0\nq.wait()")
        original = responsiveness.select_target

        def stage_after_selection(*args, **kwargs):
            selected = original(*args, **kwargs)
            self.git("add", name)
            return selected

        output = io.StringIO()
        with patch.object(responsiveness, "select_target", stage_after_selection), \
                patch.object(sys, "argv", ["responsiveness.py", "--repo", str(self.repo)]), \
                patch.object(sys, "stdout", output):
            responsiveness.main()
        self.git("update-index", "--cacheinfo", "100644", staged, name)
        result = json.loads(output.getvalue())
        self.assertEqual(result["candidate"], self.scope()["candidate"])
        self.assertEqual(result["candidates"], [
            {"file": name, "version": "working", "line": 2, "check": "wait"}])

    def test_reject_mixed_index_reads_even_when_the_original_entry_returns(self):
        from unittest.mock import patch
        import scope

        name = "List.swift"
        write(self.repo / name, "let value = 0")
        self.git("add", name)
        staged = self.git("rev-parse", ":" + name)
        write(self.repo / name, "let value = 0\nq.wait()")
        original = scope.raw_paths

        def interleave(repo, *args):
            result = original(repo, *args)
            if "--cached" in args:
                self.git("add", name)
            elif args == ("diff",):
                self.git("update-index", "--cacheinfo", "100644", staged, name)
            return result

        with patch.object(scope, "raw_paths", interleave):
            with self.assertRaisesRegex(ValueError, "index changed"):
                scope.snapshot(self.repo, {"mode": "working", "base_ref": None})
        self.assertEqual(self.git("rev-parse", ":" + name), staged)
        self.assertEqual(self.screen()["candidates"], [
            {"file": name, "version": "working", "line": 2, "check": "wait"}])

    def test_followup_can_recheck_the_removal_of_the_only_selected_file(self):
        path = self.repo / "List.swift"
        write(path, "q.sync { read() }")
        self.scope("--files", path.name, "--risk", "responsiveness", "code")
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "needs_evidence")
        path.unlink()
        args = ("--files", path.name, "--prior", self.next_dir())
        result = self.screen(*args)
        self.assertEqual(result["candidates"], [])
        followup = self.scope(*args)
        self.assertEqual(followup["candidate"], result["candidate"])
        self.assertEqual(followup["risks"], {"responsiveness": "code"})
