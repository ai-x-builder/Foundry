import subprocess

from cases import ReviewCase, read, write


class WorktreeFlags(ReviewCase):
    def prepare_sparse_checkout(self):
        for directory in ("inside", "outside"):
            (self.repo / directory).mkdir()
            write(self.repo / directory / "lib.py", "source")
        self.git("add", "inside", "outside")
        self.git("commit", "-qm", "sparse files")
        self.git("sparse-checkout", "init", "--cone")
        self.git("sparse-checkout", "set", "inside")
        self.assertIn("S outside/lib.py", self.git("ls-files", "-v"))
        self.assertFalse((self.repo / "outside/lib.py").exists())
        probe = subprocess.run(["git", "sparse-checkout", "check-rules", "-z"], cwd=self.repo,
                               env=self.env, input=b"app.py\0", capture_output=True)
        if probe.returncode:
            self.assertIn("cannot verify skip-worktree", self.scope(reject=True))
            self.assertFalse(self.d.exists())
            self.skipTest("Git cannot check sparse rules. Verified refusal to create a scope.")
        self.assertEqual(probe.stdout, b"app.py\0")

    def test_hidden_edits_cannot_be_omitted_and_filters_do_not_run(self):
        write(self.repo / "new.py", "print(2)")
        write(self.repo / ".gitattributes", "app.py filter=record")
        index = self.repo / ".git/index"
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.d = self.root / flag
                self.git("update-index", "--" + flag, "app.py")
                self.git("config", "filter.record.clean", "tee converted")
                before = index.read_bytes()
                try:
                    error = self.scope(reject=True)
                    self.assertEqual(index.read_bytes(), before)
                    self.assertFalse((self.repo / "converted").exists())
                finally:
                    self.git("config", "--unset", "filter.record.clean")
                    self.git("update-index", "--no-" + flag, "app.py")
                self.assertIn(flag, error)
                self.assertIn("app.py", error)
                self.assertFalse(self.d.exists())

    def test_changed_flagged_file_invalidates_a_seal(self):
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.d = self.root / flag
                self.git("update-index", "--" + flag, "other.txt")
                index = self.repo / ".git/index"
                before = index.read_bytes()
                self.scope()
                self.assertEqual(list(read(self.d / "changeset.json")["files"]), ["app.py"])
                self.findings()
                self.assertEqual(self.settle("--finalize")["verdict"], "passed")
                try:
                    write(self.repo / "other.txt", "changed")
                    self.assertIn(flag, self.settle("--verify", reject=True))
                    (self.repo / "other.txt").unlink()
                    self.assertIn(flag, self.settle("--verify", reject=True))
                    self.assertEqual(index.read_bytes(), before)
                finally:
                    write(self.repo / "other.txt", "keep")
                    self.git("update-index", "--no-" + flag, "other.txt")

    def test_normal_sparse_absence_is_not_a_local_deletion(self):
        self.prepare_sparse_checkout()
        index = self.repo / ".git/index"
        before = index.read_bytes()
        self.scope()
        self.assertEqual(list(read(self.d / "changeset.json")["files"]), ["app.py"])
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertEqual(index.read_bytes(), before)

    def test_sparse_checkout_does_not_excuse_a_hidden_deletion_inside_the_rules(self):
        self.prepare_sparse_checkout()
        self.scope()
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        (self.repo / "inside/lib.py").unlink()
        self.git("update-index", "--skip-worktree", "inside/lib.py")
        index = self.repo / ".git/index"
        before = index.read_bytes()
        self.assertIn("inside/lib.py", self.settle("--verify", reject=True))
        self.next_dir()
        self.assertIn("inside/lib.py", self.scope(reject=True))
        self.assertEqual(index.read_bytes(), before)

    def test_missing_sparse_rules_refuse_a_new_scope_and_invalidate_a_seal(self):
        self.prepare_sparse_checkout()
        self.scope()
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        index = self.repo / ".git/index"
        before = index.read_bytes()
        (self.repo / ".git/info/sparse-checkout").unlink()
        self.assertIn("cannot verify skip-worktree", self.settle("--verify", reject=True))
        self.next_dir()
        self.assertIn("cannot verify skip-worktree", self.scope(reject=True))
        self.assertFalse(self.d.exists())
        self.assertEqual(index.read_bytes(), before)

    def test_non_worktree_targets_still_available(self):
        self.git("update-index", "--assume-unchanged", "app.py")
        self.scope("--files", "app.py")
        self.next_dir()
        self.scope("--commit", self.start)

    def test_hidden_change_in_checked_out_submodule(self):
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q",
                 str(self.repo), "child")
        self.git("commit", "-qm", "link child")
        self.git("-C", "child", "update-index", "--assume-unchanged", "app.py")
        write(self.repo / "child/app.py", "modified")
        self.assertIn("assume-unchanged", self.scope(reject=True))

    def test_unmerged_entries_still_block_review(self):
        self.git("commit", "-qam", "topic")
        self.git("checkout", "-q", "base")
        write(self.repo / "app.py", "print(3)")
        self.git("commit", "-qam", "base change")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "topic")
        self.assertIn("unmerged paths", self.scope(reject=True))
