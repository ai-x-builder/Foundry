"""Check the public Review entry points, route bindings and installed resource layout."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from skill_references import package_guidance

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/review"
SKILLS = PACKAGE / "skills"
LENSES = ("code", "seams", "tests", "errors", "docs", "ux")
EXPERTS = {lens: f"review-{lens}" for lens in LENSES}
WORKFLOW = SKILLS / "review-workflow"
NAMES = {WORKFLOW.name, *EXPERTS.values()}


def read(path):
    return path.read_text(encoding="utf-8")


class ReviewPackage(unittest.TestCase):
    def test_review_entrypoints_fit_the_codex_prompt(self):
        # The local invocation probe cut four longer entries at 8,000 UTF-8
        # bytes, including their handoff instructions. Keep detailed checks
        # reachable in the package and test the installed prompts separately.
        for name in NAMES:
            with self.subTest(skill=name):
                self.assertLessEqual((SKILLS / name / "SKILL.md").stat().st_size, 8000)

    def test_names_and_default_prompts(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, NAMES)
        self.assertFalse((SKILLS / ".gitkeep").exists())
        seen = set()
        for name in NAMES:
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                header = re.match(r"---\n(.*?)\n---\n", read(entry), re.DOTALL)
                self.assertIsNotNone(header)
                self.assertRegex(header[1], rf"(?m)^name: {name}$")
                self.assertRegex(header[1], r"(?m)^description: .*\w")
                ui = read(entry.parent / "agents/openai.yaml")
                fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
                self.assertTrue(fields["display_name"].strip())
                self.assertNotIn(fields["display_name"], seen)
                seen.add(fields["display_name"])
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]),
                                 [f"review:{name}"])

    def test_routes_link_to_the_named_specialist(self):
        body = read(WORKFLOW / "SKILL.md")
        routes = re.findall(r"\| `(\w+)` \| \[`review:([\w-]+)`\]\(([^)]+)\)", body)
        self.assertCountEqual(routes, [(lens, name, f"../{name}/SKILL.md")
                                       for lens, name in EXPERTS.items()])
        routing = read(WORKFLOW / "references/routing.md")
        self.assertCountEqual(re.findall(r"^\| `(\w+)` \|", routing, re.M), LENSES)

    def test_ux_guide_covers_eight_dimensions_and_foldable_layouts(self):
        guide = read(SKILLS / "review-ux/references/interaction-checks.md")
        rows = re.findall(r"^\| ([^|\n]+) \| ([^|\n]+) \| ([^|\n]+) \|$", guide, re.M)
        checks = [(name, probe, result) for name, probe, result in rows if name != "Dimension"]
        self.assertCountEqual([name for name, _, _ in checks], [
            "Page layout", "Screen adaptation", "Interaction behavior", "State feedback",
            "Recovery", "Keyboard and focus", "Accessibility", "Motion",
        ])
        for name, probe, result in checks:
            self.assertTrue(probe.strip() and result.strip(), name)
        adaptation = next(probe for name, probe, _ in checks if name == "Screen adaptation")
        self.assertIn("(#foldable-displays)", adaptation)
        section = guide.partition("## Foldable displays\n")[2].split("\n## ", 1)[0].lower()
        for posture in ("folded", "unfolded", "half-open"):
            self.assertRegex(section, rf"\b{posture}\b")
        exclusions = next((line for line in section.splitlines()
                           if line.startswith("**out of scope")), "")
        for term in ("hinge", "cover", "inner", "evidence", "retest"):
            self.assertIn(term, exclusions)

    def test_all_entrypoints_share_target_selection_before_review(self):
        guide = read(PACKAGE / "references/scope.md")
        self.assertIn("## Choose the review target", guide)
        self.assertIn("scope_options.py", guide)
        for name in NAMES:
            with self.subTest(skill=name):
                body = read(SKILLS / name / "SKILL.md")
                self.assertIn("../../references/scope.md#choose-the-review-target", body)
                self.assertIn("wait for the user's", body)
        workflow = read(WORKFLOW / "SKILL.md")
        self.assertLess(workflow.index("#choose-the-review-target"), workflow.index("## 1."))
        self.assertIn("ask which changes", read(WORKFLOW / "agents/openai.yaml"))
        self.assertNotIn("Default to current staged", read(WORKFLOW / "references/scope.md"))

    def reachable(self, start):
        pending = [start]
        visited = set()
        while pending:
            page = pending.pop()
            if page in visited:
                continue
            visited.add(page)
            text = read(page)
            for skill in re.findall(r"\breview:([\w-]+)", text):
                self.assertIn(skill, NAMES, page)
            for href in re.findall(r"\]\(([^)]+)\)", text):
                link = urlsplit(href)
                if not link.path or link.scheme or link.netloc:
                    continue
                target = (page.parent / link.path).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.exists(),
                                f"Invalid package link in {page}: {href}")
                if target.suffix == ".md":
                    pending.append(target)
        return visited

    def test_workflow_reaches_all_guidance_and_specialists_stand_alone(self):
        docs = package_guidance(PACKAGE)
        for page in docs:
            text = read(page)
            self.assertTrue(text.strip(), f"Empty review guidance: {page}")
            self.assertNotIn(".agents/skills/", text)
            self.assertNotIn("/Users/", text)
        self.assertEqual(self.reachable(WORKFLOW / "SKILL.md"), docs)
        shared = {PACKAGE / "references" / name for name in ("scope.md", "specialist.md", "strategy.md")}
        for name in EXPERTS.values():
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                pages = self.reachable(entry)
                self.assertTrue(shared <= pages)
                self.assertEqual({p for p in pages if p.name == "SKILL.md"}, {entry})
                self.assertEqual({p for p in pages if p.is_relative_to(SKILLS)},
                                 set(entry.parent.rglob("*.md")))

    def test_workflow_packages_acceptance_and_followup_guidance(self):
        guides = {"scope", "contract", "staged-delivery", "routing", "synthesis",
                  "challenge", "re-review", "verdict"}
        self.assertFalse(guides - {p.stem for p in (WORKFLOW / "references").glob("*.md")})
        instructions = "\n".join(read(p) for p in WORKFLOW.rglob("*.md"))
        for option in ("--acceptance-only", "--independent-acceptance"):
            self.assertIn(option, instructions)

    def test_skills_link_to_their_own_guides(self):
        for name in NAMES:
            with self.subTest(skill=name):
                directory = SKILLS / name
                guides = set((directory / "references").glob("*.md"))
                self.assertTrue(guides)
                links = re.findall(r"\]\((references/[^)]+)\)", read(directory / "SKILL.md"))
                self.assertFalse(guides - {directory / urlsplit(href).path for href in links})

    def test_evidence_engine_is_shared(self):
        for script in ("evidence.py", "scope.py", "settle.py", "review_policy.py", "review_findings.py"):
            self.assertEqual(list(PACKAGE.rglob(script)), [PACKAGE / "scripts" / script])
