"""Verify the Foundry entry point and its standalone runtime resources."""
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

from skill_references import PLUGINS, ROOT, skill_ids

PACKAGE = PLUGINS / "foundry"
SKILLS = PACKAGE / "skills"
ENTRY = SKILLS / "foundry-route/SKILL.md"
INDEX = PACKAGE / "references/routes.md"
COMMAND = "foundry:foundry-route"


class FoundryPackage(unittest.TestCase):
    def test_entry_point_and_default_prompt(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, {"foundry-route"})
        self.assertFalse((SKILLS / ".gitkeep").exists())
        self.assertLessEqual(ENTRY.stat().st_size, 8000)
        header = re.match(r"---\n(.*?)\n---\n", ENTRY.read_text(encoding="utf-8"), re.S)
        self.assertIsNotNone(header)
        self.assertRegex(header[1], r"(?m)^name: foundry-route$")
        self.assertRegex(header[1], r"(?m)^description: .*\w")
        ui = (ENTRY.parent / "agents/openai.yaml").read_text(encoding="utf-8")
        fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
        self.assertTrue(fields["display_name"].strip())
        self.assertTrue(25 <= len(fields["short_description"]) <= 64)
        self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]), [COMMAND])

    def test_runtime_links_resolve_in_the_router_package(self):
        # The index has to work when none of the listed packages are installed.
        pending = [ENTRY]
        seen = set()
        while pending:
            page = pending.pop()
            if page in seen:
                continue
            seen.add(page)
            for href in re.findall(r"\]\(([^)\s]+)", page.read_text(encoding="utf-8")):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                target = (page.parent / unquote(link.path)).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.is_file(),
                                f"{page}: {href}")
                if target.suffix == ".md":
                    pending.append(target)
        self.assertIn(INDEX, seen)

    def test_public_examples_use_the_router(self):
        for guide in (ROOT / "README.md", PACKAGE / "README.md"):
            with self.subTest(guide=guide):
                examples = re.findall(r"[$/]([\w-]+:[\w-]+)", guide.read_text(encoding="utf-8"))
                self.assertIn(COMMAND, examples)

    def test_example_destinations_are_available_in_the_index(self):
        destinations = skill_ids(INDEX.read_text(encoding="utf-8"))
        for page in (ENTRY, PACKAGE / "README.md", ROOT / "tests/foundry/cases.md"):
            with self.subTest(page=page):
                targets = skill_ids(page.read_text(encoding="utf-8")) - {COMMAND}
                self.assertFalse(targets - destinations)
