"""Check documented facts against the catalogs, manifests and local files."""
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

from skill_references import ENTRIES, PLUGINS, ROOT, skill_ids

READMES = [ROOT / "README.md", *sorted(PLUGINS.glob("*/README.md"))]


def plugin_tags(catalog):
    market = json.loads((ROOT / catalog).read_bytes())
    return {f"{plugin['name']}@{market['name']}" for plugin in market["plugins"]}


def prose(page):
    # Fenced examples can contain literal Markdown links and headings.
    return re.sub(r"(?ms)^```.*?^```[ \t]*$", "", page.read_text(encoding="utf-8"))


def anchors(page):
    return {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            for title in re.findall(r"^#+ (.+)$", prose(page), re.M)}


class ReadmeConsistency(unittest.TestCase):
    def test_plugin_versions_match_manifests(self):
        # Only tie versions to explicit package tags, leaving release history alone.
        tags = plugin_tags(".agents/plugins/marketplace.json")
        for page in READMES:
            body = page.read_text(encoding="utf-8").replace("`", "").replace("*", "")
            for tag, version in re.findall(
                    r"\b([\w-]+@[\w-]+)\b[^.@\n]*?\bversion\s+v?(\d+(?:\.\d+)+)", body, re.I):
                self.assertIn(tag, tags, page)
                manifest = json.loads((PLUGINS / tag.split("@")[0] / "plugin.json").read_bytes())
                self.assertEqual(version, manifest["version"], f"{page}: {tag}")

    def test_install_commands_match_catalogs(self):
        installs = {
            ("codex", "add"): plugin_tags(".agents/plugins/marketplace.json"),
            ("claude", "install"): plugin_tags(".claude-plugin/marketplace.json"),
        }
        for page in READMES:
            body = page.read_text(encoding="utf-8")
            for client, action, tag in re.findall(
                    r"\b(codex|claude)\s+plugin\s+(add|install)\s+(\w[\w-]*(?:@[\w-]+)?)", body):
                self.assertIn((client, action), installs, page)
                self.assertIn(tag, installs[client, action], page)

    def test_documented_commands_exist(self):
        for page in READMES:
            body = page.read_text(encoding="utf-8")
            commands = re.findall(r"(?<![\w/])[$/]([\w-]+:[\w-]+)", body)
            for cmd in skill_ids(body) | set(commands):
                self.assertIn(cmd, ENTRIES, page)

    def test_antigravity_examples_match_discovery_and_skill_names(self):
        manifest = json.loads((ROOT / ".agents/plugins.json").read_bytes())
        packages = set(manifest["entries"][0]["include_only"])
        skills = [key.split(":")[1] for key in ENTRIES if key.split(":")[0] in packages]
        self.assertEqual(len(skills), len(set(skills)), "Slash commands must be unambiguous")
        for page in READMES:
            body = page.read_text(encoding="utf-8")
            installs = set(re.findall(r"agy plugin install ([^\s`]+)", body))
            self.assertLessEqual(installs, {f"./plugins/{name}" for name in packages}, page)
            expected = packages if page == ROOT / "README.md" else {page.parent.name} & packages
            for name in expected:
                self.assertIn(f"./plugins/{name}", installs, page)
            for skill in re.findall(r"`/([\w-]+)(?=[\s`])", body):
                if skill != "skill-name":
                    self.assertIn(skill, skills, page)

    def test_local_links(self):
        for page in [*READMES, ROOT / "docs/workflow.md", ROOT / "AGENTS.md", ROOT / "SECURITY.md"]:
            for label, href in re.findall(r'\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)', prose(page)):
                link = urlsplit(href)
                if link.scheme or link.netloc:
                    continue
                with self.subTest(page=page, href=href):
                    dest = (page.parent / unquote(link.path)).resolve() if link.path else page
                    self.assertTrue(dest.is_relative_to(ROOT) and dest.exists())
                    cmd = label.strip("`").lstrip("$/")
                    if cmd in ENTRIES:
                        self.assertEqual(dest, ENTRIES[cmd])
                    if link.fragment and dest.suffix == ".md":
                        self.assertIn(unquote(link.fragment), anchors(dest))
