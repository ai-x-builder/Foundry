"""Check Antigravity discovery and the release catalog without a network or CLI."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from skill_references import ROOT

SYNC = Path("tools/sync_antigravity.py")
CATALOG = Path(".agents/plugins/marketplace.json")
DISCOVERY = Path(".agents/plugins.json")
ENV = {"PATH": os.environ["PATH"], "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def sync(root, *args, base=""):
    return subprocess.run([sys.executable, "-B", root / SYNC, *args], cwd=root,
                          env=dict(ENV, ANTIGRAVITY_BASE_URL=base),
                          capture_output=True, text=True)


class AntigravityMarketplace(unittest.TestCase):
    def test_discovery_matches_available_skill_packages(self):
        result = sync(ROOT, "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        entries = json.loads((ROOT / CATALOG).read_bytes())["plugins"]
        expected = [entry["name"] for entry in entries
                    if entry["policy"]["installation"] == "AVAILABLE"
                    and any((ROOT / entry["source"]["path"]).glob("skills/*/SKILL.md"))]
        self.assertEqual(json.loads((ROOT / DISCOVERY).read_bytes()),
                         {"entries": [{"path": "plugins", "include_only": expected}]})

    def fixture(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        (root / "tools").mkdir()
        shutil.copyfile(ROOT / SYNC, root / SYNC)
        (root / CATALOG).parent.mkdir(parents=True)
        catalog = json.loads((ROOT / CATALOG).read_bytes())
        catalog["plugins"] = [p for p in catalog["plugins"] if p["name"] in {"issue", "prd", "review"}]
        for entry in catalog["plugins"]:
            if entry["name"] == "review":
                entry["policy"]["installation"] = "NOT_AVAILABLE"
        (root / CATALOG).write_text(json.dumps(catalog), encoding="utf-8")
        (root / "plugins/prd/skills").mkdir(parents=True)
        package = root / "plugins/issue"
        skill = package / "skills/issue-create/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b"Test skill")
        (package / "README.md").write_bytes(b"Package guide")
        shutil.copyfile(ROOT / "plugins/issue/plugin.json", package / "plugin.json")
        return root

    def test_sync_skips_scaffolds_and_disabled_entries_and_preserves_drift(self):
        root = self.fixture()
        target = root / DISCOVERY
        self.assertEqual(sync(root, "--check").returncode, 1)
        self.assertFalse(target.exists())
        self.assertEqual(sync(root).returncode, 0)
        self.assertEqual(json.loads(target.read_bytes())["entries"][0]["include_only"], ["issue"])
        target.write_bytes(b"stale")
        self.assertEqual(sync(root, "--check").returncode, 1)
        self.assertEqual(target.read_bytes(), b"stale")
        self.assertEqual(sync(root, "--package", base="https://example.org").returncode, 2)
        self.assertFalse((root / "dist").exists())
        (root / "plugins/prd/skills").rmdir()
        for args in ((), ("--check",)):
            self.assertEqual(sync(root, *args).returncode, 2)
            self.assertEqual(target.read_bytes(), b"stale")

    @unittest.skipUnless(os.name == "posix", "Requires POSIX directory permissions")
    def test_unreadable_directories_preserve_discovery(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        original = (root / DISCOVERY).read_bytes()
        skills = root / "plugins/issue/skills"
        for directory in (skills, skills / "issue-create"):
            mode = directory.stat().st_mode
            try:
                directory.chmod(0)
                if os.access(directory, os.R_OK | os.X_OK):
                    self.skipTest("Current user bypasses directory permissions")
                for args in ((), ("--check",)):
                    result = sync(root, *args)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(str(directory.relative_to(root)), result.stderr)
                    self.assertEqual((root / DISCOVERY).read_bytes(), original)
            finally:
                directory.chmod(mode)
            self.assertEqual(sync(root, "--check").returncode, 0)

    def test_invalid_archive_locations_fail_before_writing(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        base = "https://example.org/packages/v1"
        for url in ("", "http://example.org", "https://user:secret@example.org", base + "?token=value",
                    base + "?", base + "#", "https://example.org:invalid"):
            with self.subTest(url=url):
                result = sync(root, "--package", base=url)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("not a git repository", result.stderr)
                self.assertFalse((root / "dist").exists())

    def test_marketplace_pins_exact_archives_and_excludes_untracked_files(self):
        root = self.fixture()
        self.assertEqual(sync(root).returncode, 0)
        source = root / "plugins/issue"
        subprocess.run(["git", "init", "-q"], cwd=root, env=ENV, check=True)
        subprocess.run(["git", "add", "plugins/issue"], cwd=root, env=ENV, check=True)
        (source / "private.txt").write_bytes(b"untracked")
        dest = root / "dist/antigravity"
        base = "https://example.org/packages/v1"
        result = sync(root, "--package", base=base + "/")
        self.assertEqual(result.returncode, 0, result.stderr)
        market = json.loads((dest / "marketplace.json").read_bytes())
        self.assertEqual(market["name"], "foundry")
        entry, = market["plugins"]
        manifest = json.loads((source / "plugin.json").read_bytes())
        for field in ("name", "version", "description"):
            self.assertEqual(entry[field], manifest[field])
        archive = dest / "issue.zip"
        original = archive.read_bytes()
        self.assertEqual(entry["source"], {"url": base + "/issue.zip",
                                           "sha256": hashlib.sha256(original).hexdigest()})
        with zipfile.ZipFile(archive) as bundle:
            files = [p for p in source.rglob("*") if p.is_file() and p.name != "private.txt"]
            self.assertCountEqual(bundle.namelist(), [p.relative_to(source).as_posix() for p in files])
            for path in files:
                self.assertEqual(bundle.read(path.relative_to(source).as_posix()), path.read_bytes())
        (source / "README.md").touch()
        self.assertEqual(sync(root, "--package", base=base).returncode, 0)
        self.assertEqual(archive.read_bytes(), original)
        stale = dest / "removed.zip"
        stale.write_bytes(b"old")
        result = sync(root, "--package", base=base)
        self.assertEqual(result.returncode, 2)
        self.assertIn("removed.zip", result.stderr)
        self.assertEqual(stale.read_bytes(), b"old")
        stale.unlink()
        (source / "README.md").unlink()
        (source / "README.md").symlink_to(root / CATALOG)
        self.assertEqual(sync(root, "--package", base=base).returncode, 2)
        self.assertEqual(archive.read_bytes(), original)
