"""Verify the Foundry entry points and their standalone runtime resources."""
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

from skill_references import ENTRIES, PLUGINS, ROOT, package_guidance, skill_ids

PACKAGE = PLUGINS / "foundry"
SKILLS = PACKAGE / "skills"
NAMES = {"foundry-plan", "foundry-workflow"}


class FoundryPackage(unittest.TestCase):
    def test_entry_points_and_default_prompts(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, NAMES)
        self.assertFalse((SKILLS / ".gitkeep").exists())
        labels = set()
        for name in NAMES:
            with self.subTest(skill=name):
                command = f"foundry:{name}"
                entry = SKILLS / name / "SKILL.md"
                self.assertLessEqual(entry.stat().st_size, 8000)
                self.assertEqual(ENTRIES[command], entry)
                ui = (entry.parent / "agents/openai.yaml").read_text(encoding="utf-8")
                fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
                label = fields["display_name"].strip()
                self.assertTrue(label)
                self.assertNotIn(label, labels)
                labels.add(label)
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]), [command])

    def test_runtime_links_resolve_in_the_workflow_package(self):
        pending = [SKILLS / "foundry-workflow/SKILL.md"]
        seen = set()
        while pending:
            page = pending.pop()
            if page in seen:
                continue
            seen.add(page)
            if page.suffix != ".md":
                continue
            for href in re.findall(r"\]\(([^)\s]+)", page.read_text(encoding="utf-8")):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                target = (page.parent / unquote(link.path)).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.is_file(),
                                f"{page}: {href}")
                pending.append(target)
        self.assertIn(SKILLS / "foundry-plan/SKILL.md", seen)
        self.assertIn(PACKAGE / "references/checkpoint.md", seen)
        self.assertIn(PACKAGE / "scripts/checkpoint.py", seen)
        self.assertLessEqual(package_guidance(PACKAGE), seen)

    def test_examples_use_public_skills(self):
        examples = skill_ids((ROOT / "tests/foundry/cases.md").read_text(encoding="utf-8"))
        self.assertLessEqual({f"foundry:{name}" for name in NAMES}, examples)
        self.assertFalse(examples - ENTRIES.keys())
