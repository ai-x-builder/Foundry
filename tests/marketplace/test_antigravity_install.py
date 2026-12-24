"""Exercise Antigravity installation failures without requiring the CLI."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
with patch.object(sys, "path", [str(ROOT), str(ROOT / "tools"), *sys.path]):
    from tools import test_antigravity_install as agy


class AntigravityInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        root = patch.object(agy, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)
        self.source = self.root / "plugins/demo"
        skill = self.source / "skills/demo-task/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("Test skill", encoding="utf-8")
        (self.source / "plugin.json").write_text('{"name":"demo","version":"1.0.0"}', encoding="utf-8")

    def test_only_available_local_skill_packages_reach_the_cli(self):
        catalog = self.root / ".agents/plugins/marketplace.json"
        catalog.parent.mkdir(parents=True)
        (self.root / "plugins/empty/skills").mkdir(parents=True)
        plugins = [{"name": name, "source": {"source": "local", "path": f"./plugins/{name}"},
                    "policy": {"installation": "AVAILABLE"}} for name in ("empty", "demo")]
        plugins.append({"name": "disabled", "policy": {"installation": "NOT_AVAILABLE"}})
        catalog.write_text(json.dumps({"name": "foundry", "plugins": plugins}), encoding="utf-8")
        self.assertEqual(agy.catalog(self.root)[1], {"demo": ["demo-task"]})
        plugins[1]["source"]["path"] = "../elsewhere"
        catalog.write_text(json.dumps({"name": "foundry", "plugins": plugins}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local plugin"):
            agy.catalog(self.root)

    def test_missing_duplicate_disabled_or_mismatched_installs_fail(self):
        with patch.dict(os.environ, GEMINI_API_KEY="unused"):
            env = agy.profile(self.root)
        self.assertNotIn("GEMINI_API_KEY", env)
        home = Path(env["HOME"])
        installed = home / ".gemini/config/plugins/demo"
        shutil.copytree(self.source, installed)
        expected = {"demo": ["demo-task"]}
        item = {"name": "demo", "version": "1.0.0", "enabled": True,
                "path": str(installed), "skills": ["demo-task"]}
        self.assertEqual(agy.verify_install(home, expected, [item]), {"demo": installed})
        for entries in ([], [item, item], [dict(item, enabled=False)], [dict(item, version="0.9.0")],
                        [dict(item, path=str(self.source))], [dict(item, skills=["other"])],
                        [dict(item, skills=["demo-task", "demo-task"])]):
            with self.subTest(entries=entries), self.assertRaises(RuntimeError):
                agy.verify_install(home, expected, entries)
        (installed / "skills/demo-task/SKILL.md").unlink()
        with self.assertRaisesRegex(RuntimeError, "Installed content mismatch"):
            agy.verify_install(home, expected, [item])
