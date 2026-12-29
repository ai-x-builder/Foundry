"""Exercise the documented handoff from either the source or an installed Review plugin."""
import ast
import hashlib
import json
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from string import Template

from cases import ROOT, ReviewCase, read, write
from photo_fixture import pair


class ReviewEntrypoints(ReviewCase):
    package = ROOT

    def setUp(self):
        super().setUp()
        self.scripts = self.package / "scripts"
        self.skills = self.package / "skills"
        self.d = self.root / "review with spaces"
        guide = (self.package / "references/specialist.md").read_text(encoding="utf-8")
        guide += (self.package / "references/scope.md").read_text(encoding="utf-8")
        self.examples = re.findall(r"```sh\n(.*?)\n```", guide, re.DOTALL)
        coordinator = (self.skills / "review-workflow/SKILL.md").read_text(encoding="utf-8")
        self.routes = dict(re.findall(r"\| `(\w+)` \| \[`review:([\w-]+)`\]", coordinator))
        lenses = ("code", "seams", "tests", "errors", "docs", "ux")
        self.assertEqual(self.routes, {lens: f"review-{lens}" for lens in lenses})

    def example(self, match, lens, **fields):
        # Use the published argument list without running it through a shell.
        example, = [e for e in self.examples if match in e]
        variables = dict(R=self.package, D=self.d, REPO=self.repo, ORDER=self.source,
                         REASON="focused fixture", LENS=lens, **fields)
        # Substitute before splitting so an unquoted round path with spaces fails.
        command = Template(example.replace("\\\n", " ")).substitute(variables)
        argv = shlex.split(command)
        self.assertEqual(Path(argv[3]), self.d)
        self.assertEqual(argv[:2], ["python3", "-B"])
        self.assertEqual(Path(argv[2]), self.scripts / ("settle.py" if "--submit" in argv else "scope.py"))
        data = subprocess.check_output([sys.executable, *argv[1:]], cwd=self.repo, env=self.env, text=True)
        return json.loads(data)

    def submit(self, lens, scope):
        name = self.routes[lens]
        skill = (self.skills / name / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(f"lens `{lens}`", skill)
        self.assertIn(f"`{lens}.md`", skill)
        self.assertIn(f"`{lens}.json`", skill)
        reviewer = f"fixture-{name}"
        body = f"{name} inspected {scope['candidate']} under {scope['acceptance_id']}\n".encode()
        (self.d / f"{lens}.md").write_bytes(body)
        record = self.example("--submit", lens, REVIEWER=reviewer, CANDIDATE=scope["candidate"],
                              ACCEPTANCE_ID=scope["acceptance_id"])
        self.assertEqual(record, {"lens": lens, "reviewer": reviewer, "candidate": scope["candidate"],
                                  "acceptance_id": scope["acceptance_id"],
                                  "report_sha256": hashlib.sha256(body).hexdigest()})
        self.assertEqual(read(self.d / f"{lens}.json"), record)
        return reviewer

    def test_first_inspection_uses_the_loaded_plugin_and_isolates_git(self):
        guide = (self.package / "references/scope.md").read_text(encoding="utf-8")
        entry = self.skills / "review-tests/SKILL.md"
        command = guide.split("R=$(", 1)[1].split(")\n", 1)[0]
        argv = [Template(part).substitute(ENTRY=entry) for part in shlex.split(command)]
        self.assertEqual(argv[:3], ["python3", "-B", "-I"])
        resolved = subprocess.check_output([sys.executable, *argv[1:]], cwd=self.repo,
                                           env=self.env, text=True).strip()
        self.assertEqual(Path(resolved), self.package)
        survey = guide.split("<<'SURVEY'\n", 1)[1].split("\nSURVEY\n", 1)[0]
        write(self.repo / "scope.py", "raise RuntimeError('wrong module')")
        trace = self.repo / "trace.log"
        env = dict(self.env, GIT_DIR="foreign", GIT_TRACE=str(trace), PYTHONPATH=str(self.repo))
        result = subprocess.check_output([sys.executable, "-B", "-I", "-", self.scripts, self.repo],
                                         input=survey, text=True, cwd=self.repo, env=env)
        snapshot = ast.literal_eval(result)
        self.assertEqual(snapshot["target"]["head"], self.start)
        self.assertCountEqual(snapshot["files"], ["app.py", "scope.py"])
        self.assertFalse(trace.exists())

    def test_each_standalone_specialist_owns_only_one_report_and_receipt(self):
        write(self.source, "R1: print 1\nR2: keep other.txt")
        for lens, name in self.routes.items():
            with self.subTest(skill=name):
                self.d = self.root / "single lens" / name
                scope = self.example('--lenses "$LENS"', lens)
                self.assertEqual(scope["lenses"], [lens])
                self.assertEqual(scope["requirements"], [])
                self.submit(lens, scope)
                self.assertCountEqual([p.name for p in self.d.iterdir()],
                                      ["scope.json", "changeset.json", f"{lens}.md", f"{lens}.json"])

    def test_responsiveness_screen_and_documented_trace_through_settlement(self):
        before, after = pair("online")
        grid = self.repo / "Grid.m"
        grid.write_text(before, encoding="utf-8")
        self.git("add", "Grid.m")
        self.git("commit", "-qm", "grid")
        grid.write_text(after, encoding="utf-8")
        guide = (self.package / "references/responsiveness.md").read_text(encoding="utf-8")
        command = guide.split("```sh\n", 1)[1].split("\n```", 1)[0]
        argv = shlex.split(Template(command).substitute(R=self.package, REPO=self.repo))
        self.assertEqual(argv[:3], ["python3", "-B", str(self.scripts / "responsiveness.py")])
        survey = json.loads(subprocess.check_output([sys.executable, *argv[1:]], cwd=self.root, env=self.env))
        self.assertEqual(survey["candidates"], [
            {"file": "Grid.m", "line": 28, "version": "working", "check": "sync-option"}])
        self.assertFalse(self.d.exists())
        scope = self.scope("--risk", "responsiveness", "code")
        self.assertEqual(scope["candidate"], survey["candidate"])
        guide = (self.skills / "review-workflow/references/verdict.md").read_text(encoding="utf-8")
        example = guide.split("### Responsiveness evidence", 1)[1].split("```json\n", 1)[1]
        coverage = json.loads(example.split("\n```", 1)[0])
        finding = dict(self.issue(), claim="Cell configuration waits for the image",
                       locations=["Grid.m:18", "Grid.m:28-33"], impact="Scrolling can stall on a cold request",
                       evidence="Grid.m:28 enables synchronous delivery. Restore NO and test a delayed response.")
        self.findings(risk_coverage=coverage, blockers=[finding])
        ballot = self.settle("--ballot")
        for slot in (1, 2, 3):
            self.vote(slot, ballot["ballot"], f"challenger-{slot}", real=True, belongs=True)
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "needs_fix")
        self.assertEqual(result["risk_coverage"]["responsiveness"], dict(coverage["responsiveness"], lens="code"))
        self.assertEqual(self.settle("--verify"), result)

    def test_scope_menu_to_committed_or_combined_review(self):
        self.git("commit", "-qam", "patch")
        write(self.repo / "other.txt", "unrelated local edit")
        base = "refs/remotes/origin/main"
        # Identical tip trees on divergent branches still have a nonempty merge-base diff.
        tip = self.git("commit-tree", "HEAD^{tree}", "-p", self.start, "-m", "parallel patch")
        self.git("update-ref", base, tip)
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", base)
        self.git("branch", "origin/main", self.start)  # A short display name is ambiguous.
        example, = [e for e in self.examples if "scope_options.py" in e]
        argv = shlex.split(Template(example).substitute(R=self.package, REPO=self.repo))
        self.assertEqual(argv[:3], ["python3", "-B", str(self.scripts / "scope_options.py")])
        menu = json.loads(subprocess.check_output([sys.executable, *argv[1:]], cwd=self.root, env=self.env))
        self.assertEqual(menu["working_files"], 1)
        choice = menu["bases"][0]
        self.assertEqual(choice, {"ref": base, "tip": tip})
        self.assertFalse(self.d.exists())

        # Exercise both documented selectors with the full ref behind the display name.
        guide = (self.package / "references/scope.md").read_text(encoding="utf-8")
        for label, files in (("Compare against a base branch", ["app.py"]),
                             ("Branch explicitly including local edits", ["app.py", "other.txt"])):
            with self.subTest(label=label):
                self.d = self.root / label
                row, = [line for line in guide.splitlines() if line.startswith(f"| {label} |")]
                args = shlex.split(row.split("`")[1])
                self.assertEqual(args[:2], ["--base", choice["ref"]])
                self.scope(*args)
                changes = read(self.d / "changeset.json")
                self.assertEqual(changes["target"]["base"], self.start)
                self.assertEqual(changes["target"]["head"], menu["head"])
                self.assertCountEqual(changes["files"], files)

    def test_submission_cannot_switch_lenses_or_reuse_a_standalone_assignment(self):
        original = self.scope(lenses=("tests",))
        self.submit("tests", original)
        prior = self.next_dir()
        current = self.scope(lenses=("tests",))
        self.assertEqual(current["candidate"], original["candidate"])
        self.assertNotEqual(current["acceptance_id"], original["acceptance_id"])
        (self.d / "tests.md").write_bytes((prior / "tests.md").read_bytes())
        args = ["--by", f"fixture-{self.routes['tests']}", "--candidate", current["candidate"], "--acceptance-id"]
        self.assertIn("acceptance scope", self.settle("--submit", "tests", *args,
                                                     original["acceptance_id"], reject=True))
        write(self.d / "errors.md", "unassigned")
        self.assertIn("selects this lens", self.settle("--submit", "errors", *args,
                                                      current["acceptance_id"], reject=True))
        self.assertFalse((self.d / "tests.json").exists())
        self.assertFalse((self.d / "errors.json").exists())

    def test_workflow_collects_all_domains_checks_delivery_seals_and_continues(self):
        scope = self.contract("--by", "author", "--risk", "parsing", "code",
                              lenses=tuple(self.routes))
        self.assertEqual(scope["origin"], "review-workflow")
        self.assertEqual(scope["ballot_version"], 4)
        self.assertCountEqual(scope["lenses"], self.routes)
        original = {name: (self.d / name).read_bytes() for name in ("scope.json", "changeset.json")}
        reviewers = {lens: self.submit(lens, scope) for lens in scope["lenses"]}
        for name, data in original.items():
            self.assertEqual((self.d / name).read_bytes(), data)
        summary = {key: scope[key] for key in ("candidate", "acceptance_id")}
        write(self.d / "findings.json", dict(summary, reviewers=reviewers, synthesizer="lead",
              lens_outcomes={lens: {"status": "completed"} for lens in reviewers},
              acceptance_outcome={"status": "completed"},
              risk_coverage={"parsing": {"status": "checked", "invariant": "numeric output",
                                        "probe": "parse the output", "evidence": "parsed 1"}},
              blockers=[self.issue(source="errors")], gaps=[],
              coverage={"R1": {"status": "met", "evidence": "fixture prints 1"}}))
        ballot = self.settle("--ballot")
        self.assertEqual(ballot["eligible"], ["F1"])
        for slot in (1, 2, 3):
            self.vote(slot, ballot["ballot"], f"challenger-{slot}", real=True, belongs=slot != 3)
        sealed = self.settle("--finalize")
        self.assertFalse(sealed["missing_lenses"])
        self.assertFalse(sealed["warnings"])
        self.assertEqual(len(sealed["challenges"]["F1"]), 3)
        self.assertEqual(sealed["verdict"], "needs_fix")
        self.assertEqual(sealed["risk_coverage"]["parsing"]["lens"], "code")
        self.assertEqual(sealed["findings"][0]["disposition"], "blocking")
        self.assertEqual(sealed["contract_left"], [])
        self.assertEqual(self.settle("--verify"), sealed)
        self.assertTrue(all(f"{lens}.json" in sealed["artifacts"] for lens in reviewers))
        prior = self.next_dir()
        write(self.repo / "app.py", "print(int('1'))")
        followup = self.contract("--prior", prior / "review.md")
        self.assertCountEqual(followup["lenses"], ["code", "errors"])
        self.assertEqual(followup["prior"], ["F1"])
        self.assertNotEqual(followup["acceptance_id"], scope["acceptance_id"])
        self.findings(resolved={"F1": "replayed with the updated fixture"})
        self.assertEqual(self.settle("--finalize")["verdict"], "passed")
        self.assertTrue(self.settle("--verify")["sealed"])

    def test_documented_acceptance_only_needs_no_domain_or_extra_receipt(self):
        write(self.source, "R1: print 1\nR2: keep other.txt")
        scope = self.example("--acceptance-only", "")
        self.assertTrue(scope["acceptance_only"])
        self.assertEqual(scope["lenses"], [])
        self.assertEqual(scope["requirements"], ["R1", "R2"])
        self.findings(coverage={"R1": {"status": "met", "evidence": "app.py prints 1"},
                                "R2": {"status": "met", "evidence": "other.txt still contains keep"}})
        self.assertEqual(self.settle("--ballot")["eligible"], [])
        verdict = self.settle("--finalize")
        self.assertEqual(verdict, self.settle("--verify"))
        self.assertTrue(verdict["acceptance_only"])
        self.assertFalse(verdict["independent_acceptance"])
        self.assertTrue(verdict["contract_reviewed"])
        self.assertEqual(verdict["verdict"], "passed")
        self.assertEqual(verdict["required_lenses"], [])
        self.assertEqual(set(verdict["artifacts"]), {"findings.json", "scope.json", "changeset.json", "review.md"})
        self.assertIn("仅验收", (self.d / "review.md").read_text(encoding="utf-8"))

    def test_optional_assessor_submits_with_the_installed_workflow(self):
        scope = self.contract("--independent-acceptance", lenses=())
        self.assertEqual(scope["lenses"], [])
        self.assertTrue(scope["independent_acceptance"])
        self.findings(missing=["contract"], reviewers={"contract": "second"},
                      lens_outcomes={"contract": {"status": "completed"}})
        self.assertEqual(self.settle("--preview")["verdict"], "needs_evidence")
        write(self.d / "contract.md", "Checked app.py against R1. It prints 1.")
        self.example("--submit", "contract", REVIEWER="second", CANDIDATE=scope["candidate"],
                     ACCEPTANCE_ID=scope["acceptance_id"])
        result = self.settle("--finalize")
        self.assertEqual(result["verdict"], "passed")
        self.assertTrue(result["independent_acceptance"])
        self.assertIn("contract.json", result["artifacts"])
        self.assertEqual(result, self.settle("--verify"))

    def test_caller_owned_round_is_never_sealed_by_a_specialist(self):
        self.d.mkdir(mode=0o700)
        ids = {"candidate": "assigned", "acceptance_id": "delivery-1"}
        scope = {**ids, "ballot_version": 4, "lenses": list(self.routes), "requirements": ["R1"],
                 "pass": 1, "round": 1, "implementers": ["author"]}
        write(self.d / "scope.json", scope)
        write(self.d / "changeset.json", dict(ids, files=["app.py"]))
        people = {lens: self.submit(lens, scope) for lens in self.routes}
        self.assertEqual(read(self.d / "scope.json"), scope)
        write(self.d / "findings.json", dict(ids, reviewers=people, synthesizer="lead",
              coverage={"R1": {"status": "met", "evidence": "fixture prints 1"}}, blockers=[], gaps=[]))
        self.assertEqual(self.settle("--preview")["verdict"], "passed")
        self.assertIn("calling workflow owns", self.settle("--finalize", reject=True))
        self.assertFalse((self.d / "verdict.json").exists())

    def test_documented_workflow_example_and_delegated_preview(self):
        guide = (self.skills / "review-workflow/references/verdict.md").read_text(encoding="utf-8")
        example = json.loads(guide.split("```json\n", 1)[1].split("\n```", 1)[0])
        self.d.mkdir(mode=0o700)
        ids = {"candidate": "assigned", "acceptance_id": "caller-1"}
        scope = dict(ids, review_schema=3, ballot_version=4, requirements=["R1", "R2"],
                     lenses=["code", "seams", "tests"], risks={"schema": "seams", "parsing": "code"})
        write(self.d / "scope.json", scope)
        write(self.d / "changeset.json", dict(ids, files=["parser.py"]))
        example.update(ids)
        example["reviewers"] = {lens: self.submit(lens, scope) for lens in scope["lenses"]}
        write(self.d / "findings.json", example)
        self.assertEqual(self.settle("--ballot")["eligible"], ["F1"])
        preview = self.settle("--preview")
        self.assertEqual(preview["verdict"], "needs_fix")
        self.assertEqual(preview["contract_left"][0]["finding"], "contract/R2")
        self.assertEqual(preview["findings"][0]["causal_class"]["clean"], ["legacy.py:24"])
        self.assertEqual(preview["risk_coverage"]["schema"]["status"], "checked")
        self.assertEqual(read(self.d / "scope.json"), scope)
        self.settle("--finalize", reject=True)
        self.assertFalse((self.d / "verdict.json").exists())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--installed"]:
        ReviewEntrypoints.package = Path(sys.argv[2]).resolve(strict=True)
        del sys.argv[1:3]
    unittest.main()
