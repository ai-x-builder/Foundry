from cases import ReviewCase, read, write


class Targets(ReviewCase):
    def test_worktree_covers_partial_index_new_and_deleted(self):
        self.git("add", "app.py")
        write(self.repo / "app.py", "print(0)")
        write(self.repo / "路径 with space.txt", "hi")
        (self.repo / "other.txt").unlink()
        status = self.git("status", "--porcelain")
        self.scope()
        paths = read(self.d / "changeset.json")["files"]
        self.assertEqual(set(paths), {"app.py", "路径 with space.txt", "other.txt"})
        self.assertIsNotNone(paths["app.py"][1])
        self.assertEqual(paths["other.txt"][0], "absent")
        self.findings()
        result = self.settle("--finalize")
        self.assertFalse(result["contract_reviewed"])
        self.assertEqual(result["verdict"], "passed")
        self.assertEqual(status, self.git("status", "--porcelain"))
        self.assertEqual(self.git("show", ":app.py"), "print(1)")
        self.git("add", "app.py")
        self.settle(reject=True)

    def test_branch_excludes_dirty_files_and_detects_head_movement(self):
        self.git("commit", "-am", "change")
        write(self.repo / "other.txt", "unrelated")
        write(self.repo / "new.txt", "untracked")
        self.scope("--base", "base", "--head", "topic")
        data = read(self.d / "changeset.json")
        self.assertEqual(set(data["files"]), {"app.py"})
        self.assertEqual(data["target"]["base"], self.start)
        self.findings()
        write(self.repo / "app.py", "print(2)")
        self.assertEqual(self.settle()["verdict"], "passed")
        self.git("commit", "-am", "another")
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "verdict.json").exists())

    def test_refuses_missing_base_or_empty_first_review(self):
        self.scope("--head", "topic", reject=True)
        self.scope("--base", "nonexistent", "--head", "HEAD", reject=True)
        write(self.repo / "app.py", "print(0)")
        self.scope(reject=True)

    def test_root_and_single_commit(self):
        self.scope("--commit", self.start)
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), {"app.py", "other.txt"})
        self.git("commit", "-am", "patch")
        self.next_dir()
        head = self.git("rev-parse", "HEAD")
        self.scope("--commit", head)
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), {"app.py"})

    def test_worktree_with_branch_base(self):
        self.git("commit", "-am", "patch")
        write(self.repo / "other.txt", "also working")
        self.scope("--base", "base")
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), {"app.py", "other.txt"})

    def test_skill_files_without_git_and_directory_membership(self):
        project = self.root / "collection"
        (project / "example").mkdir(parents=True)
        write(project / "example/SKILL.md", "one")
        self.scope("--files", "example", lenses=("docs",), repo=project)
        self.findings()
        write(project / "other", "unrelated")
        self.assertEqual(self.settle()["verdict"], "passed")
        write(project / "example/notes.md", "new")
        self.settle(reject=True)

    def test_no_output_in_project_or_replacement(self):
        self.scope("--files", "../request.md", reject=True)
        self.scope("--files", ".git/HEAD", reject=True)
        self.scope()
        self.scope(reject=True)
        self.d = self.repo / "review"
        self.scope(reject=True)
        self.assertFalse(self.d.exists())

    def test_untracked_drift_and_scope_tampering(self):
        self.scope()
        self.findings()
        write(self.repo / "new.py", "print(3)")
        self.settle(reject=True)
        (self.repo / "new.py").unlink()
        data = read(self.d / "scope.json")
        data["implementers"] = ["someone-else"]
        write(self.d / "scope.json", data)
        self.settle(reject=True)

    def test_changeset_tampering(self):
        self.scope()
        self.findings()
        write(self.d / "changeset.json", {"files": {}})
        self.settle(reject=True)

    def test_partial_file_selection_cannot_drop_a_missing_file(self):
        self.scope("--files", "app.py", "missing.py", reject=True)

    def test_subdirectory_target_cannot_write_inside_the_checkout(self):
        sub = self.repo / "module"
        sub.mkdir()
        write(sub / "app.py", "pass")
        self.d = self.repo / "artifacts"
        self.scope("--files", "app.py", repo=sub, reject=True)
        self.assertFalse(self.d.exists())

    def test_file_becomes_directory(self):
        (self.repo / "other.txt").unlink()
        (self.repo / "other.txt").mkdir()
        write(self.repo / "other.txt/child", "user data")
        self.scope()
        paths = read(self.d / "changeset.json")["files"]
        self.assertIn("other.txt", paths)
        self.assertIn("other.txt/child", paths)

    def test_shallow_boundary_is_not_a_root_commit(self):
        self.git("commit", "-am", "change")
        clone = self.root / "shallow"
        self.git("-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1",
                 self.repo.as_uri(), str(clone))
        self.scope("--commit", "HEAD", repo=clone, reject=True)

    def test_partial_clone_does_not_fetch_objects(self):
        self.git("config", "uploadpack.allowFilter", "true")
        clone = self.root / "partial"
        self.git("-c", "protocol.file.allow=always", "clone", "-q", "--filter=tree:0", "--no-checkout",
                 self.repo.as_uri(), str(clone))
        objects = clone / ".git/objects/pack"
        original = sorted(objects.iterdir())
        self.scope("--commit", "HEAD", repo=clone, reject=True)
        self.assertEqual(sorted(objects.iterdir()), original)


class TargetIsolation(ReviewCase):
    def test_documented_diff_reads_raw_commits_without_writing_git_notes(self):
        import subprocess
        import sys
        from cases import ROOT, SCRIPTS

        self.git("config", "diff.fixture.textconv", "wc -c")
        self.git("config", "diff.fixture.cachetextconv", "true")
        write(self.repo / ".gitattributes", "app.py diff=fixture")
        self.git("add", ".gitattributes", "app.py")
        self.git("commit", "-qm", "configure conversion")
        write(self.repo / "app.py", "print(2)")
        self.git("config", "diff.ignoreSubmodules", "all")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.start},child")
        self.git("add", "app.py")
        self.git("commit", "-qm", "second")
        self.scope("--base", "HEAD~1", "--head", "HEAD")
        guide = (ROOT / "references/scope.md").read_text(encoding="utf-8")
        self.assertIn("git diff --no-ext-diff --no-textconv --ignore-submodules=none <base-sha> <head-sha> --", guide)
        source = guide.split("<<'PYTHON'\n", 1)[1].split("\nPYTHON\n", 1)[0]
        trace = self.repo / "trace.log"
        output = subprocess.check_output(
            [sys.executable, "-B", "-I", "-", SCRIPTS, self.d], cwd=self.repo,
            input=source, text=True, env=dict(self.env, GIT_TRACE=str(trace), GIT_DIR="foreign"))
        self.assertIn("-print(1)\n+print(2)", output)
        self.assertIn("Subproject commit " + self.start, output)
        self.assertFalse(trace.exists())
        self.assertFalse(self.git("for-each-ref", "--format=%(refname)", "refs/notes/textconv"))
        # Confirm the fixture actually triggers the unsafe conversion.
        self.assertNotIn("+print(2)", self.git("diff", "HEAD~1", "HEAD", "--"))
        self.assertIn("refs/notes/textconv/fixture", self.git("for-each-ref", "--format=%(refname)"))

    def test_external_filter_never_writes_during_scan(self):
        write(self.repo / ".gitattributes", "app.py filter=record")
        self.git("config", "filter.record.clean", "tee audit-copy.txt")
        marker = self.repo / "audit-copy.txt"
        self.assertFalse(marker.exists())
        self.scope(reject=True)
        self.assertFalse(marker.exists())
        self.assertFalse((self.d / "scope.json").exists())
        self.scope("--files", "app.py")
        self.findings()
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertFalse(marker.exists())

    def test_filter_enabled_after_freeze_is_not_executed(self):
        write(self.repo / ".gitattributes", "app.py filter=record")
        self.scope()
        self.findings()
        self.git("config", "filter.record.clean", "tee audit-copy.txt")
        self.settle("--finalize", reject=True)
        self.assertFalse((self.repo / "audit-copy.txt").exists())

    def test_inherited_git_dir_cannot_redirect_explicit_project(self):
        import subprocess
        other = self.root / "other"
        other.mkdir()
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=other, env=self.env, text=True).strip()
        git("init", "-q", "-b", "outside")
        write(other / "foreign.py", "pass")
        git("add", "foreign.py")
        git("-c", "user.name=Tester", "-c", "user.email=external@example.invalid", "commit", "-qm", "other")
        self.assertNotEqual(git("rev-parse", "HEAD"), self.start)
        self.env["GIT_DIR"] = str(other / ".git")
        self.scope("--commit", "HEAD")
        changes = read(self.d / "changeset.json")
        self.assertEqual(changes["target"]["head"], self.start)
        self.assertNotIn("foreign.py", changes["files"])
        self.findings()
        self.settle("--finalize")
        del self.env["GIT_DIR"]
        self.assertEqual(self.settle()["verdict"], "passed")

    def test_inherited_index_does_not_change_staging(self):
        self.git("add", "app.py")
        write(self.repo / "app.py", "print(0)")
        self.env["GIT_INDEX_FILE"] = str(self.root / "not-the-index")
        self.scope()
        contents = read(self.d / "changeset.json")["files"]
        self.assertEqual(list(contents), ["app.py"])
        self.assertIsNotNone(contents["app.py"][1])
        self.assertFalse((self.root / "not-the-index").exists())

    def test_ambiguous_reference_requires_qualification(self):
        self.git("commit", "-am", "first")
        self.git("tag", "topic")
        self.git("config", "core.warnAmbiguousRefs", "false")
        write(self.repo / "other.txt", "second")
        self.git("commit", "-am", "second")
        for args in (("--base", "base", "--head", "topic"), ("--commit", "topic"),
                     ("--base", "topic"), ("--commit", "topic~1")):
            with self.subTest(args=args):
                self.scope(*args, reject=True)
                self.assertFalse(self.d.exists())
        self.scope("--base", "base", "--head", "refs/heads/topic")
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), {"app.py", "other.txt"})
        self.next_dir()
        self.scope("--commit", "refs/tags/topic")
        self.assertEqual(set(read(self.d / "changeset.json")["files"]), {"app.py"})

    def test_ambiguity_created_after_review_blocks_finalization(self):
        self.git("commit", "-am", "visible")
        self.scope("--base", "base", "--head", "topic")
        self.findings()
        self.git("tag", "topic")
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "verdict.json").exists())

    def test_explicit_empty_references_do_not_fall_back(self):
        for opt in (("--commit", ""), ("--head", ""), ("--base", ""),
                    ("--base", "base", "--head", ""), ("--base", " \t"), ("--commit", " ")):
            with self.subTest(opt=opt):
                self.scope(*opt, reject=True)
                self.assertFalse(self.d.exists())
        self.scope()
        self.assertEqual(read(self.d / "changeset.json")["target"]["mode"], "working")

    def test_switching_head_branch_cannot_reuse_a_pinned_range(self):
        self.git("commit", "-am", "first")
        self.scope("--base", "base", "--head", "HEAD")
        self.findings()
        self.settle("--finalize")
        prior = self.next_dir()
        self.git("checkout", "-qb", "another-task")
        self.scope("--base", "base", "--head", "HEAD", "--prior", prior, reject=True)

    def test_private_directory_is_not_silently_assumed(self):
        import os
        if os.name != "posix":
            self.skipTest("POSIX permission check")
        self.d.mkdir()
        self.d.chmod(0o755)
        self.scope(reject=True)
        self.assertEqual(len(list(self.d.iterdir())), 0)
        self.d.chmod(0o700)
        self.scope()

    def test_unrelated_clean_configuration_does_not_block_worktree(self):
        self.git("config", "filter.unused.clean", "tee audit-copy.txt")
        self.scope()
        self.assertIn("app.py", read(self.d / "changeset.json")["files"])
        self.assertFalse((self.repo / "audit-copy.txt").exists())

    def test_tag_cannot_silently_replace_a_frozen_branch(self):
        self.git("commit", "-am", "first")
        self.scope("--base", "base", "--head", "topic")
        self.findings()
        self.git("branch", "-m", "renamed")
        self.git("tag", "topic")
        self.settle("--finalize", reject=True)

    def test_same_short_name_cannot_change_namespace_on_continuation(self):
        self.git("commit", "-am", "first")
        self.scope("--base", "base", "--head", "topic")
        self.findings()
        self.settle("--finalize")
        self.git("branch", "-m", "renamed")
        self.git("tag", "topic")
        self.scope("--prior", self.next_dir(), "--base", "base", "--head", "topic", reject=True)

    def test_trace_settings_cannot_write_to_review_target(self):
        path = self.repo / "trace.txt"
        self.env.update(GIT_TRACE2_EVENT=str(path),GIT_TRACE=str(self.repo / "general.log"))
        self.scope()
        self.assertFalse(path.exists())
        self.assertFalse((self.repo / "general.log").exists())
        self.env.pop("GIT_TRACE2_EVENT")
        self.env.pop("GIT_TRACE")
        global_config = self.root / "fixture.gitconfig"
        write(global_config, f'[trace2]\n    eventTarget = {path}')
        self.env["GIT_CONFIG_GLOBAL"] = str(global_config)
        self.next_dir()
        self.scope()
        self.assertFalse(path.exists())

    def test_separate_git_metadata_directory_is_protected(self):
        import subprocess
        external = self.root / "metadata"
        project = self.root / "relinked"
        subprocess.run(["git","init","-q","--separate-git-dir",external,project],
                       cwd=self.root,env=self.env,check=True)
        write(project/"example","fixture")
        self.d = external / "report"
        self.scope("--files","example",repo=project,reject=True)
        self.assertFalse(self.d.exists())
        self.d = self.root / "outside-all"
        self.scope("--files","example",repo=project)
