"""Verify the Foundry entry point and its standalone runtime resources."""
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

from skill_references import ENTRIES, PLUGINS, ROOT, package_guidance, skill_ids

PACKAGE = PLUGINS / "foundry"
SKILLS = PACKAGE / "skills"
ENTRY = SKILLS / "foundry-workflow/SKILL.md"
COMMAND = "foundry:foundry-workflow"


class FoundryPackage(unittest.TestCase):
    def test_entry_point_and_default_prompt(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, {"foundry-workflow"})
        self.assertFalse((SKILLS / ".gitkeep").exists())
        self.assertLessEqual(ENTRY.stat().st_size, 8000)
        self.assertEqual(ENTRIES[COMMAND], ENTRY)
        ui = (ENTRY.parent / "agents/openai.yaml").read_text(encoding="utf-8")
        fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
        self.assertTrue(fields["display_name"].strip())
        self.assertTrue(25 <= len(fields["short_description"]) <= 64)
        self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]), [COMMAND])

    def test_runtime_links_resolve_in_the_workflow_package(self):
        pending = [ENTRY]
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
        self.assertIn(PACKAGE / "references/checkpoint.md", seen)
        self.assertIn(PACKAGE / "scripts/checkpoint.py", seen)
        self.assertLessEqual(package_guidance(PACKAGE), seen)

    def test_examples_use_public_skills(self):
        examples = skill_ids((ROOT / "tests/foundry/cases.md").read_text(encoding="utf-8"))
        self.assertIn(COMMAND, examples)
        self.assertFalse(examples - ENTRIES.keys())
