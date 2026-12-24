"""Exercise the packaged routing index and its maintenance command."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_references import ENTRIES, ROOT

SYNC = Path("tools/sync_foundry_routes.py")
CATALOG = Path(".agents/plugins/marketplace.json")
INDEX = Path("plugins/foundry/references/routes.md")


def sync(root, *args):
    return subprocess.run([sys.executable, "-B", root / SYNC, *args], cwd=root,
                          capture_output=True, text=True)


class FoundryRoutes(unittest.TestCase):
    def test_packaged_descriptions_match_public_skills(self):
        result = sync(ROOT, "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = re.findall(r"^- `([^`]+)` — (.+)$", (ROOT / INDEX).read_text(encoding="utf-8"), re.M)
        expected = []
        plugins = json.loads((ROOT / CATALOG).read_bytes())["plugins"]
        available = {p["name"] for p in plugins if p["policy"]["installation"] == "AVAILABLE"} - {"foundry"}
        for identifier, source in sorted(ENTRIES.items(), key=lambda item: item[0].split(":")):
            if identifier.partition(":")[0] not in available:
                continue
            header = re.split(r"^---[ \t]*$", source.read_text(encoding="utf-8"), maxsplit=2, flags=re.M)[1]
            value = re.search(r"^description: (.+)$", header, re.M)
            self.assertIsNotNone(value, source)
            expected.append((identifier, json.loads(value[1])))
        self.assertEqual(rows, expected)

    def fixture(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / SYNC).parent.mkdir()
        shutil.copyfile(ROOT / SYNC, root / SYNC)
        (root / CATALOG).parent.mkdir(parents=True)
        catalog = json.loads((ROOT / CATALOG).read_bytes())
        catalog["plugins"] = [p for p in catalog["plugins"] if p["name"] in {"foundry", "issue", "review"}]
        for plugin in catalog["plugins"]:
            if plugin["name"] == "review":
                plugin["policy"]["installation"] = "NOT_AVAILABLE"
        (root / CATALOG).write_text(json.dumps(catalog), encoding="utf-8")
        for name in ("foundry", "issue", "review", "unlisted"):
            path = root / f"plugins/{name}/skills/{name}-one/SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text(f'---\nname: {name}-one\ndescription: "A \\"quoted\\" task."\n---\nPrivate body\n',
                            encoding="utf-8")
        return root

    def test_check_reports_drift_without_writing(self):
        root = self.fixture()
        target = root / INDEX
        self.assertEqual(sync(root, "--check").returncode, 1)
        self.assertFalse(target.exists())
        self.assertEqual(sync(root).returncode, 0)
        original = target.read_bytes()
        self.assertIn(b'`issue:issue-one`', original)
        self.assertIn(b'A "quoted" task.', original)
        for excluded in (b"foundry:", b"unlisted:", b"review:", b"Private body"):
            self.assertNotIn(excluded, original)

        skill = root / "plugins/issue/skills/issue-one/SKILL.md"
        skill.write_text(skill.read_text().replace("Private body", "Changed body"))
        self.assertEqual(sync(root, "--check").returncode, 0)
        added = skill.parents[1] / "issue-two/SKILL.md"
        added.parent.mkdir()

        def check_stale():
            result = sync(root, "--check")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(str(INDEX), result.stderr)
            self.assertEqual(target.read_bytes(), original)

        added.write_text(skill.read_text().replace("issue-one", "issue-two"))
        check_stale()  # Added skill.
        skill.unlink()
        check_stale()  # Same description under a different name.
        added.unlink()
        check_stale()  # Last skill removed.
        skill.write_text('---\nname: issue-one\ndescription: "Different task."\n---\n')
        check_stale()
        self.assertEqual(sync(root).returncode, 0)
        self.assertIn(b"Different task.", target.read_bytes())
        self.assertEqual(sync(root, "--check").returncode, 0)

    def assert_sync_error(self, root, expected):
        original = (root / INDEX).read_bytes()
        for args in (("--check",), ()):
            with self.subTest(expected=expected, args=args):
                result = sync(root, *args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(expected, result.stderr)
                self.assertEqual((root / INDEX).read_bytes(), original)

    def test_missing_skills_directory_is_not_an_empty_plugin(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        skills = root / "plugins/issue/skills"
        skills.rename(root / "unavailable")
        self.assert_sync_error(root, str(skills.relative_to(root)))

    @unittest.skipUnless(os.name == "posix", "Requires POSIX directory permissions")
    def test_unreadable_directories_preserve_index(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        skills = root / "plugins/issue/skills"
        for directory in (skills, skills / "issue-one"):
            mode = directory.stat().st_mode
            try:
                directory.chmod(0)
                if os.access(directory, os.R_OK | os.X_OK):
                    self.skipTest("Current user bypasses directory permissions")
                self.assert_sync_error(root, str(directory.relative_to(root)))
            finally:
                directory.chmod(mode)
            self.assertEqual(sync(root, "--check").returncode, 0)

    def test_closing_delimiter_with_whitespace_excludes_body_fields(self):
        root = self.fixture()
        path = root / "plugins/issue/skills/issue-one/SKILL.md"
        for suffix in (" ", "\t"):
            with self.subTest(suffix=suffix):
                body = f'---{suffix}\ndescription: "Body text"\n---\n'
                path.write_text('---\nname: issue-one\ndescription: "Public"\n' + body)
                result = sync(root)
                self.assertEqual(result.returncode, 0, result.stderr)
                content = (root / INDEX).read_text(encoding="utf-8")
                self.assertIn("- `issue:issue-one` — Public\n", content)
                self.assertNotIn("Body text", content)
                self.assertEqual(sync(root, "--check").returncode, 0)

                path.write_text('---\nname: issue-one\n' + body)
                self.assert_sync_error(root, "description")

    def test_invalid_header_leaves_existing_index_intact(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        original = (root / INDEX).read_bytes()
        path = root / "plugins/issue/skills/issue-one/SKILL.md"
        for header in ('name: wrong\ndescription: "Task"', 'name: issue-one', 'name: issue-one\ndescription: ""',
                       'name:issue-one\ndescription: "Task"', 'name: issue-one\ndescription:"Task"',
                       'name: issue-one\ndescription: "A"\ndescription: "B"'):
            with self.subTest(header=header):
                path.write_text(f'---\n{header}\n---\ndescription: "Body text"\n')
                result = sync(root)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("issue-one/SKILL.md", result.stderr)
                self.assertEqual((root / INDEX).read_bytes(), original)
