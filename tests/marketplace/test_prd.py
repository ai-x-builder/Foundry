"""Check the PRD skill package without installing Codex."""
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "plugins/prd/skills"
DISPLAY_NAMES = {
    "reviewer": "PRD Reviewer",
    "clarity-review": "PRD Clarity Review",
    "completeness-review": "PRD Completeness Review",
    "review-evidence": "PRD: Review Evidence",
    "ceo-review": "PRD CEO Review",
}


class PrdPackage(unittest.TestCase):
    def test_skill_directories(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, set(DISPLAY_NAMES))

    def test_skill_metadata(self):
        for name, display_name in DISPLAY_NAMES.items():
            with self.subTest(skill=name):
                folder = SKILLS / name
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                header = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
                self.assertIsNotNone(header, "Missing skill front matter")
                self.assertRegex(header[1], rf"(?m)^name: {name}$")
                self.assertRegex(header[1], r"(?m)^description: .*\w")
                ui = (folder / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn(f'  display_name: "{display_name}"', ui.splitlines())
                self.assertRegex(ui, rf"(?m)^  default_prompt: .*\$prd:{name}(?![\w-])")

    def test_readme_examples(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        examples = re.findall(
            r"\]\(plugins/prd/skills/([\w-]+)/SKILL\.md\).*?\$prd:([\w-]+)", readme)
        self.assertCountEqual(examples, [(name, name) for name in DISPLAY_NAMES])

    def test_local_links(self):
        # Investment review is independent of the combined review workflow.
        investment = set((SKILLS / "ceo-review").rglob("*.md"))
        self.assertEqual(self.reachable_from("ceo-review"), investment)
        self.assertEqual(self.reachable_from("reviewer"), set(SKILLS.rglob("*.md")) - investment)
        reviewer = (SKILLS / "reviewer/SKILL.md").read_text(encoding="utf-8")
        routes = re.findall(r"\[`prd:([\w-]+)`\]\(([^)]+)\)", reviewer)
        stages = {"completeness-review", "clarity-review", "review-evidence"}
        self.assertEqual(set(routes), {(name, f"../{name}/SKILL.md") for name in stages})

    def reachable_from(self, skill):
        pending = [SKILLS / skill / "SKILL.md"]
        visited = set()
        while pending:
            source = pending.pop()
            if source in visited:
                continue
            visited.add(source)
            # Fenced report templates link to future outputs, not package files.
            text = source.read_text(encoding="utf-8")
            prose = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", text)
            for name in re.findall(r"\bprd:([\w-]+)", prose):
                self.assertIn(name, DISPLAY_NAMES, f"Unknown PRD skill in {source}")
            for href in re.findall(r"\]\(([^)]+)\)", prose):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path.endswith(".md"):
                    continue
                target = (source.parent / link.path).resolve()
                self.assertTrue(target.is_relative_to(SKILLS) and target.is_file(),
                                f"Invalid local reference in {source}: {href}")
                pending.append(target)
        return visited
