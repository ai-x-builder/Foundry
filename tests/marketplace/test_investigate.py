"""Exercise the public investigation entry points and their installed boundaries."""
import json
import re
import unittest

from skill_references import ENTRIES, PLUGINS, skill_ids

PACKAGE = PLUGINS / "investigate"
NAMES = {"investigate-cause", "investigate-tech", "investigate-data"}
COMMANDS = {f"investigate:{name}" for name in NAMES}


def read(path):
    return path.read_text(encoding="utf-8")


class InvestigatePackage(unittest.TestCase):
    def test_three_standalone_entries_and_prompts(self):
        self.assertEqual({p.name for p in (PACKAGE / "skills").iterdir() if p.is_dir()}, NAMES)
        labels = set()
        for command in COMMANDS:
            with self.subTest(command=command):
                entry = ENTRIES[command]
                self.assertLessEqual(entry.stat().st_size, 8000)
                ui = read(entry.parent / "agents/openai.yaml")
                fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
                label = fields["display_name"].strip()
                self.assertTrue(label)
                self.assertNotIn(label, labels)
                labels.add(label)
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]), [command])

    def test_each_investigation_uses_local_guidance_and_stops_before_repair(self):
        references = {PACKAGE / "references" / name for name in ("evidence.md", "report.md")}
        for command in COMMANDS:
            with self.subTest(command=command):
                entry = ENTRIES[command]
                links = re.findall(r"\]\(([^)]+)\)", read(entry))
                targets = {(entry.parent / href).resolve() for href in links}
                self.assertTrue(references <= targets)
                for target in targets:
                    self.assertTrue(target.is_relative_to(PACKAGE) and target.is_file(), target)
                # A misdirected drafting request is the only cross-package handoff.
                instructions = "\n".join(read(p) for p in [entry, *references])
                self.assertEqual(skill_ids(instructions), {"issue:issue-create"})
                self.assertNotIn("`rooted`", instructions)

    def test_router_and_guide_cover_each_investigation(self):
        route = ENTRIES["foundry:foundry-route"]
        for page in (route, PACKAGE / "README.md", PLUGINS / "foundry/README.md"):
            with self.subTest(page=page):
                self.assertTrue(COMMANDS <= skill_ids(read(page)))
        guide = read(PACKAGE / "README.md")
        examples = re.findall(r"\[`\$(investigate:[\w-]+)`\]\(([^)]+)\)", guide)
        self.assertCountEqual([command for command, _ in examples], COMMANDS)
        for command, path in examples:
            self.assertEqual((PACKAGE / path).resolve(), ENTRIES[command])
