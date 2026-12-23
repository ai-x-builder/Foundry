"""Run the portable Feature and Review CLIs. Role reports use synthetic test identities."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests/review"))
from cases import ReviewCase, read, write


class FeatureCase(ReviewCase):
    feature = ROOT / "plugins/feature"
    review = ROOT / "plugins/review"

    def setUp(self):
        super().setUp()
        self.scripts = self.review / "scripts"
        self.run_dir = self.root / "task"
        self.starting = self.root / "baseline.md"
        self.product = self.root / "PRODUCT.md"
        self.tech = self.root / "TECH.md"
        self.change = self.root / "implementation.md"
        self.qa = self.root / "verification.json"
        write(self.starting, self.start + " with app.py pending")
        write(self.product, "R1 The command prints 1.")
        write(self.tech, "Print 1 in app.py and check the actual CLI. R1")
        write(self.change, "author changed app.py, checked CLI")
        self.script = self.feature / "scripts/checkpoint.py"
        guide = self.feature / "skills/feature-workflow/references/review.md"
        self.options = guide.read_text(encoding="utf-8").split("```text\n")[1].split("```")[0].split()

    def flow(self, *args, reject=False, receipt=None):
        path = self.run_dir / "state.json"
        before = path.read_bytes() if path.is_file() else None
        p = subprocess.run([sys.executable, "-B", self.script, self.run_dir, *args],
                           cwd=self.repo, env=self.env, capture_output=True, text=True,
                           input=json.dumps(receipt) if receipt is not None else "", timeout=15)
        if reject:
            self.assertNotEqual(p.returncode, 0, f"unexpected success: {args}")
            self.assertNotIn("Traceback", p.stderr)
            self.assertEqual(before, path.read_bytes() if path.is_file() else None)
            return p.stderr
        self.assertEqual(p.returncode, 0, f"{args}: {p.stderr}")
        return json.loads(p.stdout)

    def init(self, *extra):
        return self.flow("init", "--repo", self.repo, "--source", self.source,
                         "--baseline", self.starting, *extra)

    def specifications(self, *extra, product_args=(), items=("R1",)):
        state = self.flow("product", self.product, "--items", *items, *product_args)
        return self.flow("tech", self.tech, "--product-version", state["product_version"],
                         "--items", *items, "--checks", "cli", *extra)

    def freeze(self, *extra):
        if not extra:
            extra = ("--skip-simplify", "literal only")
        task = self.flow("freeze", "--implementation", self.change, "--files", "app.py",
                         "--watch", "other.txt", *extra)
        self.assignment = Path(task["assignment"])
        self.frozen = read(self.assignment)
        self.assertEqual(task["phase"], "checking")
        return task

    def start_feature(self, *extra, flags=()):
        self.init(*extra)
        self.specifications(*flags)
        self.flow("begin", "--by", "author")
        return self.freeze()

    def verify_runtime(self, *, verifier="qa", **kwargs):
        result = subprocess.run([sys.executable, "-B", "app.py"], cwd=self.repo,
                                capture_output=True, text=True, env=self.env, check=True)
        passed = result.stdout == "1\n"
        actual = f"python app.py returned {result.returncode}, output {result.stdout.strip()}"
        coverage = {"R1": {"status": "met" if passed else "unmet", "evidence": actual}}
        if not passed:
            coverage["R1"]["action"] = "correct"
        report = dict(candidate=self.frozen["candidate"], acceptance_id=self.frozen["acceptance_id"],
                      verifier=verifier, coverage=coverage,
                      checks={"workspace": {"status": "passed", "evidence": "fixture intact"},
                              "cli": {"status": "passed" if passed else "failed", "evidence": actual}})
        report.update(kwargs)
        write(self.qa, report)
        return report

    def review_round(self, *extra, prior=False, send_assignment=True, send_original=True,
                     lenses=("code",), items=("R1",), **report):
        values = {"<domains>": lenses, "<ids>": items, "<original>": [self.source],
                  "<assignment>": [self.assignment], "<implementer>": ["author"]}
        options = [arg for token in self.options for arg in values.get(token, [token])]
        self.assertEqual(options[:len(lenses) + 1], ["--lenses", *lenses])
        args = options[len(lenses) + 1:] + list(extra)
        for path, include in ((self.assignment, send_assignment), (self.source, send_original)):
            if not include:
                index = args.index(path)
                del args[index - 1:index + 1]
        if prior:
            previous = self.d
            self.d = self.root / ("follow-up-" + self.frozen["acceptance_id"])
            args += ["--prior", previous]
            self.qa = self.d.with_suffix(".verification.json")
        self.scope(*args, lenses=lenses)
        self.findings(**report)
        receipt = self.settle("--finalize")
        self.assertEqual(receipt, self.settle("--verify"))
        return receipt

    def join(self, receipt, reject=False):
        return self.flow("settle", "--verification", self.qa, "--review", self.d,
                         receipt=receipt, reject=reject)


class Gates(FeatureCase):
    def test_both_approvals_apply_to_exact_revisions(self):
        self.init("--approval", "both")
        order = self.flow("product", self.product, "--items", "R1")
        self.assertEqual(order["phase"], "approve_product")
        self.flow("begin", "--by", "author", reject=True)
        note = self.root / "approval.md"
        write(note, "User explicitly approved P1")
        self.flow("approve", order["approval_key"], "--evidence", note)
        args = ("tech", self.tech, "--items", "R1", "--checks", "cli", "--product-version")
        self.flow(*args, "wrong", reject=True)
        plan = self.flow(*args, order["product_version"])
        self.assertEqual(plan["phase"], "approve_tech")
        self.flow("approve", plan["approval_key"], "--evidence", note, reject=True)
        note2 = self.root / "approval-2.md"
        write(note2, "User approved T1")
        self.flow("approve", plan["approval_key"], "--evidence", note2)
        write(self.product, "R1 print 2")
        self.assertIn("product", self.flow("status")["changed_inputs"])
        self.flow("begin", "--by", "author", reject=True)
        self.flow("reopen", "tech", "--reason", "adjust", reject=True)
        self.flow("reopen", "product", "--reason", "update R1")
        next_order = self.flow("product", self.product, "--items", "R1")
        self.assertNotEqual(order["product_version"], next_order["product_version"])
        self.flow("approve", order["approval_key"], "--evidence", note, reject=True)

    def test_tech_only_revision_preserves_product_and_checks(self):
        self.init()
        state = self.specifications("--ux", "--second")
        self.flow("reopen", "tech", "--reason", "change strategy")
        write(self.tech, "updated T2 against same R1")
        args = ("tech", self.tech, "--product-version", state["product_version"], "--checks", "extra")
        self.flow(*args, "--items", "B1", reject=True)
        updated = self.flow(*args, "--items", "R1")
        self.assertEqual(updated["product_version"], state["product_version"])
        self.assertNotEqual(updated["tech_version"], state["tech_version"])
        self.assertTrue(updated["ux"] and updated["second"])
        self.assertCountEqual(updated["checks"], ["cli", "workspace", "extra"])

    def test_outside_workspace_only_and_no_unsafe_paths(self):
        self.run_dir = self.repo / "task"
        self.init_rejected()
        self.assertFalse(self.run_dir.exists())
        self.run_dir = self.root / "private"
        self.init()
        self.init_rejected()
        self.specifications()
        self.flow("begin", "--by", "author")
        (self.repo / "link").symlink_to(self.root / "TECH.md")
        for name in ["../TECH.md", "link", ".git/index", str(self.tech), "."]:
            with self.subTest(name=name):
                self.flow("freeze", "--files", name, "--implementation", self.change,
                          "--skip-simplify", "no new states", reject=True)

    def init_rejected(self):
        self.flow("init", "--repo", self.repo, "--source", self.source, "--baseline", self.starting,
                  reject=True)


class Delivery(FeatureCase):
    def test_same_source_through_a_directory_alias(self):
        self.start_feature()
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        self.source = alias / self.source.name
        self.verify_runtime()
        self.assertEqual(self.join(self.review_round())["phase"], "passed")

    def test_documented_verification_record_and_simplifier_independence(self):
        self.init()
        self.specifications()
        self.flow("begin", "--by", "author")
        assessment = self.root / "assessment.md"
        write(assessment, "no redundant state")
        self.flow("freeze", "--implementation", self.change, "--files", "app.py",
                  "--simplifier", "author", "--assessment", assessment, reject=True)
        self.freeze("--simplifier", "reader", "--assessment", assessment)
        receipt = self.review_round()
        self.verify_runtime(verifier="reader")
        self.assertIn("independent", self.join(receipt, reject=True))
        guide = self.feature / "references/verification.md"
        example = json.loads(guide.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0])
        example.update(candidate=self.frozen["candidate"], acceptance_id=self.frozen["acceptance_id"])
        write(self.qa, example)
        self.assertEqual(self.join(receipt)["phase"], "passed")
        write(assessment, "changed")
        self.assertIn("reports", self.flow("status")["changed_inputs"])

    def test_approved_deferral_must_match_both_reports(self):
        self.init()
        self.specifications(items=("R1", "R2"), product_args=("--defer", "R2", "other", "decision"))
        self.flow("begin", "--by", "author")
        self.freeze()
        rows = {"R1": {"status": "met", "evidence": "output 1"},
                "R2": {"status": "deferred", "owner": "other", "authorization": "decision",
                       "evidence": "next rollout"}}
        receipt = self.review_round("--defer", "R2", items=("R1", "R2"), coverage=rows)
        self.verify_runtime(coverage={**rows, "R2": dict(rows["R2"], owner="different")})
        self.assertIn("deferral", self.join(receipt, reject=True))
        self.verify_runtime(coverage=rows)
        self.assertEqual(self.join(receipt)["phase"], "passed")

    def test_review_finding_survives_technical_revision(self):
        self.start_feature()
        self.verify_runtime()
        coverage = {"R1": {"status": "unmet", "action": "replan", "sources": ["code"],
                           "evidence": "wrong entry point"}}
        first = self.join(self.review_round(coverage=coverage))
        self.assertEqual(first["phase"], "needs_replan")
        self.flow("reopen", "candidate", "--reason", "try to skip", reject=True)
        self.flow("reopen", "tech", "--reason", "different entry point")
        write(self.tech, "R1 apply at app entry")
        revised = self.flow("tech", self.tech, "--product-version", first["product_version"],
                            "--items", "R1", "--checks", "cli")
        self.assertEqual(revised["used"], 0)
        self.assertEqual(self.flow("begin", "--by", "author")["used"], 1)
        write(self.repo / "app.py", "print(int('1'))")
        self.freeze()
        receipt = self.review_round(prior=True, resolved={"contract/R1": "checked the right CLI"})
        self.verify_runtime()
        self.assertEqual(self.join(receipt)["phase"], "passed")

    def test_changed_dependency_preserves_approved_specs_but_needs_new_review(self):
        original = self.start_feature()
        self.verify_runtime()
        self.join(self.review_round())
        write(self.repo / "other.txt", "updated fixture")
        self.flow("reopen", "evidence", "--reason", "dependency changed", reject=True)
        self.flow("reopen", "candidate", "--reason", "verified new test input")
        self.flow("begin", "--by", "author")
        state = self.freeze()
        self.assertNotEqual(original["scope"]["candidate"], state["scope"]["candidate"])
        self.assertEqual(original["tech_version"], state["tech_version"])
        previous = self.d
        self.d = self.root / "unrelated"
        self.verify_runtime()
        self.assertIn("prior Review", self.join(self.review_round(), reject=True))
        self.d = previous
        receipt = self.review_round(prior=True)
        self.verify_runtime()
        self.assertEqual(self.join(receipt)["phase"], "passed")

    def test_live_pass_requires_matching_proof_and_detects_drift(self):
        write(self.repo / "notes", "preexisting user draft")
        self.git("add", "notes")
        write(self.repo / "notes", "user revision")
        original_index = self.git("diff", "--cached")
        self.start_feature()
        self.verify_runtime()
        receipt = self.review_round()
        self.assertNotEqual(self.frozen["candidate"], receipt["candidate"])
        self.assertEqual(self.join(receipt)["phase"], "passed")
        self.assertFalse(self.flow("status")["delivery_current"])
        self.assertTrue(self.flow("status", "--live", receipt=self.settle("--verify"))["delivery_current"])
        self.assertEqual(self.git("diff", "--cached"), original_index)
        self.assertEqual((self.repo / "notes").read_text().strip(), "user revision")
        for file in (self.tech, self.product, self.starting, self.source, self.change, self.qa,
                     self.d / "review.md", self.repo / "app.py", self.repo / "other.txt"):
            with self.subTest(path=str(file)):
                content = file.read_bytes()
                write(file, "changed")
                self.assertFalse(self.flow("status", "--live", receipt=receipt)["delivery_current"])
                file.write_bytes(content)
        self.assertTrue(self.flow("status", "--live", receipt=receipt)["delivery_current"])

    def test_reject_reused_proof_preview_and_role_collisions(self):
        self.start_feature()
        receipt = self.review_round()
        self.verify_runtime()
        self.join(dict(receipt, sealed=False), reject=True)
        for verifier in ("author", "lead", "code-reviewer", "qa "):
            self.verify_runtime(verifier=verifier)
            self.join(receipt, reject=True)
        self.verify_runtime()
        first = self.frozen
        state = self.flow("reopen", "evidence", "--reason", "repeat proof")
        self.frozen = state["scope"]
        self.assertEqual(first["candidate"], self.frozen["candidate"])
        self.assertNotEqual(first["acceptance_id"], self.frozen["acceptance_id"])
        self.assertIn("mismatch", self.join(receipt, reject=True))
        self.verify_runtime()
        self.assertIn("assignment", self.join(receipt, reject=True))

    def test_ux_and_independent_assessment_required_when_assigned(self):
        self.start_feature(flags=("--ux", "--second"))
        self.verify_runtime()
        self.assertIn("UX", self.join(self.review_round(), reject=True))
        self.d = self.root / "two"
        self.assertIn("second", self.join(self.review_round(lenses=("code", "ux")), reject=True))
        self.d = self.root / "three"
        receipt = self.review_round("--independent-acceptance", lenses=("code", "ux"))
        self.assertEqual(self.join(receipt)["phase"], "passed")

    def test_wrong_review_target_or_mode_cannot_pass(self):
        self.start_feature()
        self.verify_runtime()
        self.assertIn("omitted", self.join(self.review_round("--files", "other.txt"), reject=True))
        self.d = self.root / "two"
        self.assertIn("quality", self.join(self.review_round(lenses=()), reject=True))
        self.d = self.root / "three"
        self.assertIn("assignment", self.join(self.review_round(send_assignment=False), reject=True))
        self.d = self.root / "four"
        self.assertIn("original", self.join(self.review_round(send_original=False), reject=True))

    def test_runtime_failure_repair_resumption_and_final_pass(self):
        write(self.repo / "app.py", "print(2)")
        self.start_feature("--max-reworks", "1")
        self.verify_runtime()
        self.assertEqual(self.join(self.review_round())["phase"], "needs_fix")
        for _ in range(2):
            self.assertEqual(self.flow("begin", "--by", "author")["used"], 1)
        write(self.repo / "app.py", "print(1)")
        self.freeze()
        second = self.review_round(prior=True)
        self.verify_runtime()
        state = self.join(second)
        self.assertEqual((state["phase"], state["used"]), ("passed", 1))

    def test_zero_repairs_cannot_be_reset_by_replanning(self):
        write(self.repo / "app.py", "print(2)")
        self.start_feature("--max-reworks", "0")
        self.verify_runtime()
        self.assertEqual(self.join(self.review_round())["phase"], "limit")
        self.flow("reopen", "tech", "--reason", "different plan")
        self.flow("tech", self.tech, "--product-version", self.frozen["product_version"],
                  "--items", "R1", "--checks", "cli")
        self.assertIn("limit", self.flow("begin", "--by", "author", reject=True))

    def test_gap_closes_only_with_proof_without_charge(self):
        self.start_feature("--max-reworks", "0")
        receipt = self.review_round()
        self.verify_runtime(gaps={"G1": "missing observation"})
        self.assertEqual(self.join(receipt)["phase"], "needs_evidence")
        for closed in (False, True):
            state = self.flow("reopen", "evidence", "--reason", "device available")
            self.assignment = Path(state["assignment"])
            self.frozen = state["scope"]
            receipt = self.review_round(prior=True)
            self.verify_runtime(resolved={"G1": "tested button"} if closed else {})
            result = self.join(receipt)
            self.assertEqual(result["phase"], "passed" if closed else "needs_evidence")
            self.assertEqual(result["used"], 0)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--installed":
        FeatureCase.feature, FeatureCase.review = map(Path, sys.argv[2:4])
        del sys.argv[1:4]
    unittest.main()
