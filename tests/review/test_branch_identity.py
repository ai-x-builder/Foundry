from cases import ReviewCase, SCRIPTS, read, write


class BranchIdentity(ReviewCase):
    def setUp(self):
        super().setUp()
        self.git("commit", "-qam", "first")
        write(self.repo / "other.txt", "second")
        self.git("commit", "-qam", "second")

    def seal_range(self, base, head):
        self.scope("--base", base, "--head", head)
        self.findings()
        return self.settle("--finalize")

    def test_relative_range_cannot_follow_a_different_branch(self):
        self.git("branch", "another")
        ranges = [("base", "HEAD~0"), ("base", "HEAD^0"), ("base", "@~0"),
                  ("base", "HEAD~1"), ("HEAD~1", "topic")]
        for index, (base, head) in enumerate(ranges):
            with self.subTest(base=base, head=head):
                self.git("checkout", "-q", "topic")
                self.d = self.root / f"round-{index}"
                self.seal_range(base, head)
                self.git("checkout", "-q", "another")
                self.assertIn("switched branches", self.settle("--verify", reject=True))
                prior = self.next_dir()
                error = self.scope("--base", base, "--head", head, "--prior", prior, reject=True)
                self.assertIn("branch changed", error)

    def test_relative_head_accepts_descendants_only_on_original_branch(self):
        self.seal_range("base", "HEAD~0")
        prior = self.next_dir()
        self.git("checkout", "-qb", "another")
        write(self.repo / "other.txt", "fix")
        self.git("commit", "-qam", "fix")
        args = ("--base", "base", "--head", "HEAD~0", "--prior", prior)
        self.assertIn("branch changed", self.scope(*args, reject=True))
        self.git("checkout", "-q", "topic")
        self.git("merge", "-q", "--ff-only", "another")
        self.assertEqual(self.scope(*args)["round"], 2)

    def test_pinned_range_does_not_depend_on_checked_out_branch(self):
        head = self.git("rev-parse", "HEAD")
        first = self.seal_range(self.start, head)
        self.git("checkout", "-q", "base")
        self.assertEqual(self.settle("--verify"), first)
        self.assertEqual(self.scope("--base", self.start, "--head", head,
                                    "--prior", self.next_dir())["round"], 2)

    def test_same_named_branch_must_still_descend_from_prior_commit(self):
        self.seal_range("base", "topic")
        prior = self.next_dir()
        self.git("checkout", "-q", "base")
        self.git("branch", "-f", "topic", "topic~1")
        error = self.scope("--base", "base", "--head", "topic", "--prior", prior, reject=True)
        self.assertIn("--is-ancestor", error)

    def test_history_missing_checkout_identity_cannot_be_verified_or_reused(self):
        import sys
        sys.path.insert(0, str(SCRIPTS))
        from evidence import ReviewInputs, content_hash, digest, evaluate

        # Emulate an older, otherwise internally consistent seal for HEAD~0.
        args = ("--base", "base", "--head", "HEAD~0")
        spec = self.scope(*args)
        changes = read(self.d / "changeset.json")
        spec["selector"].pop("head_branch", None)
        changes["target"].pop("head_branch", None)
        spec["candidate"] = spec["changeset_hash"] = digest(changes)
        spec.pop("acceptance_id")
        spec["acceptance_id"] = digest([str(self.d), spec])
        write(self.d / "scope.json", spec)
        write(self.d / "changeset.json", changes)
        self.findings()
        snapshot = ReviewInputs(self.d)
        result = evaluate(snapshot)
        write(self.d / "review.md", "legacy review")
        result["artifacts"] = {**snapshot.hashes, "review.md": content_hash((self.d / "review.md").read_bytes())}
        result["sealed"] = True
        result["receipt_hash"] = digest(result)
        write(self.d / "verdict.json", result)
        self.assertIn("no frozen branch", self.settle("--verify", reject=True))
        self.assertIn("no frozen branch", self.scope(*args, "--prior", self.next_dir(), reject=True))
