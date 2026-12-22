from cases import ReviewCase, read, write


class LocationIdentity(ReviewCase):
    def test_project_alias_before_and_after_output_directory_creation(self):
        alias = self.root / "REPO"
        self.d = alias / "new" / "output"
        if not alias.exists():
            # On case-sensitive volumes a distinct sibling is a legitimate destination.
            self.scope("--files", "app.py")
            self.assertTrue((self.d / "scope.json").is_file())
            self.assertFalse((self.repo / "new").exists())
            return
        self.assertTrue(alias.samefile(self.repo))
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    self.d = alias / "existing"
                    self.d.mkdir(parents=True, mode=0o700)
                self.assertIn("external review directory", self.scope("--files", "app.py", reject=True))
                if existing:
                    self.assertEqual(list(self.d.iterdir()), [])
                else:
                    self.assertFalse((self.repo / "new").exists())

    def test_git_alias_as_explicit_path_and_directory_member(self):
        alias = self.repo / ".GIT"
        if alias.exists():
            self.assertTrue(alias.samefile(self.repo / ".git"))
            for i, name in enumerate((".GIT", ".GiT/config")):
                with self.subTest(name=name):
                    self.d = self.root / f"explicit-{i}"
                    self.assertIn("relative project path", self.scope("--files", name, reject=True))
                    self.assertFalse(self.d.exists())
            self.d = self.root / "metadata-root"
            self.assertIn("outside Git metadata", self.scope("--files", "config", repo=alias, reject=True))
        else:
            alias.mkdir()
            write(alias / "config", "ordinary project file")
            self.scope("--files", ".GIT/config")
            self.assertIn(".GIT/config", read(self.d / "changeset.json")["files"])

        self.d = self.root / "nested-review"
        nested = self.repo / "nested"
        (nested / ".GiT").mkdir(parents=True)
        write(nested / ".GiT" / "config", "fixture")
        write(nested / "visible", "fixture")
        self.scope("--files", "nested")
        expected = {"nested/visible"}
        if not (nested / ".git").exists():
            expected.add("nested/.GiT/config")
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), expected)

    def test_external_and_shared_metadata_aliases(self):
        if not (self.root / "REPO").exists():
            self.skipTest("requires a case-insensitive volume")
        project = self.root / "separate"
        self.git("init", "-q", "--separate-git-dir", self.root / "metadata", project)
        write(project / "app.py", "fixture")
        linked = self.root / "linked"
        self.git("worktree", "add", "-q", "--detach", linked)
        for repo, metadata in ((project, self.root / "METADATA"),
                               (linked, self.root / "REPO" / ".GIT"),
                               (linked, self.repo / ".git" / "worktrees" / "LINKED")):
            with self.subTest(metadata=metadata):
                self.assertTrue(metadata.is_dir())
                self.d = metadata / "new" / "output"
                error = self.scope("--files", "app.py", repo=repo, reject=True)
                self.assertIn("outside Git metadata", error)
                self.assertFalse(self.d.parent.exists())
