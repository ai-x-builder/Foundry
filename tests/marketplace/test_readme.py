"""Check documented facts against the catalogs, manifests and local files."""
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

from skill_references import ENTRIES, PLUGINS, ROOT, skill_ids

READMES = [ROOT / "README.md", *sorted(PLUGINS.glob("*/README.md"))]
SHORT_NAMES = {entry.parent.name: key for key, entry in ENTRIES.items()}


def plugin_tags(catalog):
    market = json.loads((ROOT / catalog).read_bytes())
    return {f"{plugin['name']}@{market['name']}" for plugin in market["plugins"]}


def documented_skills(body):
    qualified = re.findall(r"(?<![\w/])[$/]([\w-]+:[\w-]+)", body)
    # A bare slash can also start a path. Only known skill names count toward coverage.
    names = re.findall(r"(?<![\w/])/([\w-]+)(?=[\s`\]]|$)", body)
    short = {SHORT_NAMES[name] for name in names if name in SHORT_NAMES}
    return skill_ids(body) | set(qualified) | short


def prose(page):
    # Fenced examples can contain literal Markdown links and headings.
    return re.sub(r"(?ms)^```.*?^```[ \t]*$", "", page.read_text(encoding="utf-8"))


def anchors(page):
    return {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            for title in re.findall(r"^#+ (.+)$", prose(page), re.M)}


def local_links(page):
    for label, href in re.findall(r'\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)', prose(page)):
        link = urlsplit(href)
        if link.scheme or link.netloc:
            continue
        dest = (page.parent / unquote(link.path)).resolve() if link.path else page
        yield label, href, dest, unquote(link.fragment)


class ReadmeConsistency(unittest.TestCase):
    def test_plugin_guides_cover_their_skills(self):
        for name in sorted({key.split(":")[0] for key in ENTRIES}):
            page = PLUGINS / name / "README.md"
            with self.subTest(page=page):
                documented = documented_skills(page.read_text(encoding="utf-8"))
                linked = {dest for _, _, dest, _ in local_links(page)}
                for key, entry in ENTRIES.items():
                    if key.startswith(name + ":") and entry not in linked:
                        self.assertIn(key, documented, page)

    def test_skill_references_allow_different_client_examples(self):
        for example in ("`$issue:issue-create`", "[/issue:issue-create](skills/issue-create/SKILL.md)",
                        "/issue-create Draft a ticket.", "Use issue:issue-create twice.\n/issue-create"):
            with self.subTest(example=example):
                self.assertEqual(documented_skills(example), {"issue:issue-create"})
        self.assertFalse(documented_skills("/orders\n[/orders](orders.md)\n`/Users/{id}`"))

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
            for cmd in documented_skills(body):
                self.assertIn(cmd, ENTRIES, page)

    def test_antigravity_examples_match_discovery_and_skill_names(self):
        manifest = json.loads((ROOT / ".agents/plugins.json").read_bytes())
        packages = set(manifest["entries"][0]["include_only"])
        paths = {f"./plugins/{name}" for name in packages}
        skills = [key.split(":")[1] for key in ENTRIES if key.split(":")[0] in packages]
        self.assertEqual(len(skills), len(set(skills)), "Slash commands must be unambiguous")
        for page in READMES:
            body = page.read_text(encoding="utf-8")
            installs = set(re.findall(r"agy plugin install ([^\s`]+)", body))
            if page == ROOT / "README.md":
                self.assertEqual(installs, paths, page)
            else:
                self.assertLessEqual(installs, paths, page)
            for skill in re.findall(r"`/([\w-]+)(?=[\s`])", body):
                if skill != "skill-name":
                    self.assertIn(skill, skills, page)

    def test_local_links(self):
        for page in [*READMES, ROOT / "docs/workflow.md", ROOT / "docs/foundry-planning.md",
                     ROOT / "AGENTS.md", ROOT / "SECURITY.md"]:
            for label, href, dest, fragment in local_links(page):
                with self.subTest(page=page, href=href):
                    self.assertTrue(dest.is_relative_to(ROOT) and dest.exists())
                    cmd = label.strip("`").removeprefix("$")
                    if cmd.startswith("/"):
                        cmd = cmd[1:]
                        cmd = SHORT_NAMES.get(cmd, cmd)
                    if cmd in ENTRIES:
                        self.assertEqual(dest, ENTRIES[cmd])
                    if fragment and dest.suffix == ".md":
                        self.assertIn(fragment, anchors(dest))
