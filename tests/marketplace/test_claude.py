"""Check the Claude Code catalog and its synchronization with Codex."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYNC = Path("tools/sync_claude_manifests.py")
CATALOG = Path(".agents/plugins/marketplace.json")
MARKET = Path(".claude-plugin/marketplace.json")


def sync(root, *args):
    return subprocess.run([sys.executable, "-B", root / SYNC, *args], cwd=root,
                          capture_output=True, text=True, check=False)


class ClaudeMarketplace(unittest.TestCase):
    def test_checked_in_manifests_are_current(self):
        result = sync(ROOT, "--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_only_skill_packages_are_listed_with_shared_metadata(self):
        catalog = json.loads((ROOT / CATALOG).read_bytes())
        market = json.loads((ROOT / MARKET).read_bytes())
        self.assertEqual(market["name"], catalog["name"])
        self.assertEqual(market["owner"]["name"], "ai.x.builder")
        self.assertTrue(market["metadata"]["description"].strip())
        skills = ROOT.glob("plugins/*/skills/*/SKILL.md")
        packages = {skill.parents[2].name for skill in skills if skill.is_file()}
        self.assertCountEqual([entry["name"] for entry in market["plugins"]], packages)
        for entry in market["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertEqual(entry["source"], f"./plugins/{entry['name']}")
                self.assertNotIn("version", entry)
                package = ROOT / entry["source"]
                codex = json.loads((package / "plugin.json").read_bytes())
                claude = json.loads((package / ".claude-plugin/plugin.json").read_bytes())
                fields = ("name", "version", "description", "author", "repository", "license")
                self.assertEqual(claude, {key: codex[key] for key in fields})
                self.assertEqual(entry["description"], claude["description"])

    def test_documented_installs_and_slash_commands_match_the_catalog(self):
        market = json.loads((ROOT / MARKET).read_bytes())
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        commands = set()
        for entry in market["plugins"]:
            name = entry["name"]
            package = ROOT / entry["source"]
            guide = (package / "README.md").read_text(encoding="utf-8")
            for page in (readme, guide):
                self.assertIn(f"claude plugin install {name}@{market['name']}", page)
                self.assertIn(f"`/{name}:", page)
            commands.update(f"{name}:{path.parent.name}" for path in package.glob("skills/*/SKILL.md"))

        for page in [ROOT / "README.md", ROOT / "docs/workflow.md", *ROOT.glob("plugins/**/*.md")]:
            for command in re.findall(r"`/([\w-]+:[\w-]+)", page.read_text(encoding="utf-8")):
                self.assertIn(command, commands, page)

    def test_check_reports_drift_without_changing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / SYNC).parent.mkdir()
            shutil.copyfile(ROOT / SYNC, root / SYNC)
            (root / CATALOG).parent.mkdir(parents=True)
            shutil.copyfile(ROOT / CATALOG, root / CATALOG)
            for source in ROOT.glob("plugins/*/plugin.json"):
                target = root / source.relative_to(ROOT)
                target.parent.mkdir(parents=True)
                shutil.copyfile(source, target)
            skill = root / "plugins/issue/skills/issue-create/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.touch()
            self.assertNotEqual(sync(root, "--check").returncode, 0)
            self.assertFalse((root / MARKET).exists())
            self.assertEqual(sync(root).returncode, 0)
            entries = json.loads((root / MARKET).read_bytes())["plugins"]
            self.assertEqual([e["name"] for e in entries], ["issue"])

            manifest = root / "plugins/issue/.claude-plugin/plugin.json"
            manifest.write_bytes(b"{}")
            result = sync(root, "--check")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(manifest.relative_to(root)), result.stderr)
            self.assertEqual(manifest.read_bytes(), b"{}")
            self.assertEqual(sync(root).returncode, 0)
            self.assertEqual(sync(root, "--check").returncode, 0)

            skill.unlink()
            self.assertNotEqual(sync(root, "--check").returncode, 0)
            self.assertTrue(manifest.exists())
