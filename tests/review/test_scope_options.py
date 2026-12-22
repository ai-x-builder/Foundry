"""Exercise the read-only scope picker before a review directory exists."""
import json
import subprocess
import sys

from cases import ReviewCase, write


class ScopeOptions(ReviewCase):
    def options(self, repo=None, reject=False):
        result = subprocess.run(
            [sys.executable, "-B", self.scripts / "scope_options.py", "--repo", repo or self.repo],
            cwd=self.root, env=self.env, capture_output=True, text=True)
        if reject:
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(result.stderr.strip())
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_counts_paths_once_without_updating_the_checkout(self):
        self.git("add", "app.py")
        write(self.repo / "app.py", "print(0)")  # Cancels the index change in a net diff.
        (self.repo / "other.txt").unlink()
        (self.repo / "new").mkdir()
        write(self.repo / "new/a b", "one")
        write(self.repo / "new/c\nd", "two")
        write(self.repo / ".git/info/exclude", "private")
        write(self.repo / "private", "ignored")
        index = self.repo / ".git/index"
        before = index.read_bytes()
        trace = self.repo / "trace.log"
        self.env.update(GIT_DIR="foreign", GIT_INDEX_FILE="other", GIT_TRACE=str(trace))
        options = self.options()
        self.assertEqual(options["branch"], "topic")
        self.assertEqual(options["head"], self.start)
        self.assertEqual(options["working_files"], 4)
        self.assertEqual(index.read_bytes(), before)
        self.assertFalse(trace.exists())

    def test_default_branches_then_recent_commits_with_bounded_results(self):
        timestamp = int(self.git("show", "-s", "--format=%ct"))
        self.env["GIT_COMMITTER_DATE"] = f"@{timestamp + 1} +0000"
        self.git("commit", "-qam", "recent")
        recent = self.git("rev-parse", "HEAD")
        self.git("branch", "z-recent")
        write(self.repo / "app.py", "print(2)")
        self.git("commit", "-qam", "latest")
        for remote in ("fork", "origin"):
            ref = f"refs/remotes/{remote}/release"
            self.git("update-ref", ref, self.start)
            self.git("symbolic-ref", f"refs/remotes/{remote}/HEAD", ref)
        options = self.options()
        self.assertEqual(options["working_files"], 0)
        self.assertEqual([(b["ref"], b["tip"]) for b in options["bases"]], [
            ("refs/remotes/origin/release", self.start),
            ("refs/remotes/fork/release", self.start),
            ("refs/heads/z-recent", recent),
        ])

    def test_detached_head_skips_aliases_tags_empty_ranges_and_unrelated_history(self):
        self.git("commit", "-qam", "change")
        self.git("branch", "empty")
        self.git("commit", "-qm", "no change", "--allow-empty")
        self.git("checkout", "-q", "--detach")
        self.git("symbolic-ref", "refs/heads/alias", "refs/heads/base")
        self.git("tag", "base", self.start)
        other = self.git("commit-tree", "HEAD~2^{tree}", "-m", "unrelated")
        self.git("branch", "unrelated", other)
        options = self.options()
        self.assertIsNone(options["branch"])
        self.assertEqual(options["head"], self.git("rev-parse", "HEAD"))
        self.assertEqual([b["ref"] for b in options["bases"]], ["refs/heads/base"])

    def test_filter_cannot_run_or_suppress_a_committed_choice(self):
        self.git("commit", "-qam", "change")
        write(self.repo / "app.py", "print(2)")
        write(self.repo / ".git/info/attributes", "app.py filter=record")
        self.git("config", "filter.record.clean", "tee converted")
        options = self.options()
        self.assertFalse((self.repo / "converted").exists())
        self.assertIsNone(options["working_files"])
        self.assertTrue(options["working_error"])
        self.assertEqual([b["ref"] for b in options["bases"]], ["refs/heads/base"])

    def test_unborn_branch_has_no_head_based_choices(self):
        self.git("checkout", "-q", "--orphan", "unborn")
        options = self.options()
        self.assertEqual(options["branch"], "unborn")
        self.assertIsNone(options["head"])
        self.assertIsNone(options["working_files"])
        self.assertEqual(options["bases"], [])

    def test_rejects_non_checkout_and_subdirectory(self):
        self.options(self.root, reject=True)
        subdir = self.repo / "module"
        subdir.mkdir()
        self.options(subdir, reject=True)
