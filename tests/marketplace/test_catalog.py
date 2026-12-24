"""Validate the repository marketplace, including plugins that have no skills yet."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGINS = ROOT / "plugins"
CATALOG = ROOT / ".agents/plugins/marketplace.json"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


class Catalog(unittest.TestCase):
    def setUp(self):
        self.catalog = read_json(CATALOG)
        self.entries = self.catalog["plugins"]

    def test_marketplace_covers_plugin_directories_once(self):
        self.assertEqual(self.catalog["name"], "foundry")
        self.assertTrue(self.catalog["interface"]["displayName"].strip())
        names = [entry["name"] for entry in self.entries]
        required = {"foundry", "prd", "review", "bugfix", "feature", "issue", "investigate"}
        self.assertFalse(required - set(names))
        self.assertCountEqual(names, [path.name for path in PLUGINS.iterdir() if path.is_dir()])

    def test_local_plugin_manifests(self):
        for entry in self.entries:
            name = entry["name"]
            with self.subTest(plugin=name):
                self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertEqual(entry["source"], {"source": "local", "path": f"./plugins/{name}"})
                self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
                self.assertEqual(entry["policy"]["authentication"], "ON_INSTALL")
                package = PLUGINS / name
                self.assertEqual(package.resolve(), package)
                manifest = read_json(package / "plugin.json")
                self.assertEqual(manifest["name"], name)
                self.assertRegex(manifest["version"], r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
                self.assertTrue(manifest["description"].strip())
                ui = manifest["extensions"]["com.openai"]["interface"]
                self.assertEqual(ui["category"], entry["category"])
                self.assertTrue(ui["displayName"].strip())
                self.assertTrue(ui["shortDescription"].strip())
                self.assertTrue((package / "skills").is_dir())
                if not any((package / "skills").glob("*/SKILL.md")):
                    self.assertNotIn("defaultPrompt", ui)

    def test_packages_are_self_contained(self):
        for package in PLUGINS.iterdir():
            for path in package.rglob("*"):
                self.assertFalse(path.is_symlink(), path)
