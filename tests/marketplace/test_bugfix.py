"""Check Bugfix entry points, packaged guidance and the public Review handoff."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from skill_references import skill_ids

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/bugfix"
SKILLS = PACKAGE / "skills"
STAGES = {"bugfix-investigate", "bugfix-implement", "bugfix-review"}
NAMES = {"bugfix-workflow", *STAGES}
REVIEW = "review:review-workflow"
REVIEW_UX = "review:review-ux"
ISSUE_CREATE = "issue:issue-create"


def read(path):
    return path.read_text(encoding="utf-8")


class BugfixPackage(unittest.TestCase):
    def test_entry_points_and_default_prompts(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, NAMES)
        self.assertFalse((SKILLS / ".gitkeep").exists())
        seen = set()
        for name in NAMES:
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                self.assertLessEqual(entry.stat().st_size, 8000)
                header = re.match(r"---\n(.*?)\n---\n", read(entry), re.DOTALL)
                self.assertIsNotNone(header)
                self.assertRegex(header[1], rf"(?m)^name: {name}$")
                self.assertRegex(header[1], r"(?m)^description: .*\w")
                ui = read(entry.parent / "agents/openai.yaml")
                fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
                self.assertTrue(fields["display_name"].strip())
                self.assertNotIn(fields["display_name"], seen)
                seen.add(fields["display_name"])
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]),
                                 [f"bugfix:{name}"])

    def test_workflow_routes_and_public_handoffs(self):
        workflow = read(SKILLS / "bugfix-workflow/SKILL.md")
        routes = re.findall(r"\[`bugfix:([\w-]+)`\]\(([^)]+)\)", workflow)
        self.assertEqual(set(routes), {(name, f"../{name}/SKILL.md") for name in STAGES})
        for stage, target in (("bugfix-review", REVIEW), ("bugfix-investigate", ISSUE_CREATE)):
            with self.subTest(stage=stage):
                self.assertIn(f"`{target}`", read(SKILLS / stage / "SKILL.md"))
                plugin, skill = target.split(":")
                self.assertTrue((ROOT / "plugins" / plugin / "skills" / skill / "SKILL.md").is_file())

    def test_preflight_rechecks_and_handoff_ship_with_the_calling_skills(self):
        workflow = SKILLS / "bugfix-workflow"
        review = SKILLS / "bugfix-review"
        for entry, links in (
            (workflow, ["references/preflight.md", "references/rework.md",
                        "../bugfix-review/references/review-handoff.md"]),
            (review, ["../bugfix-workflow/references/preflight.md", "references/review-handoff.md"]),
        ):
            body = read(entry / "SKILL.md")
            self.assertIn("--independent-acceptance", body)
            for link in links:
                self.assertIn(f"]({link}", body)
                self.assertTrue(read(entry / link).strip())
        preflight = read(workflow / "references/preflight.md")
        self.assertIn(f"`{REVIEW}`", preflight)
        self.assertIn(f"`{REVIEW_UX}`", preflight)

    def test_links_and_invocations(self):
        public = {f"bugfix:{name}" for name in NAMES} | {REVIEW}
        additional = {
            SKILLS / "bugfix-investigate/SKILL.md": {ISSUE_CREATE},
            SKILLS / "bugfix-workflow/references/preflight.md": {REVIEW_UX},
        }
        for page in [ROOT / "README.md", ROOT / "docs/workflow.md", *PACKAGE.rglob("*.md")]:
            body = read(page)
            packaged = page.is_relative_to(PACKAGE)
            if packaged:
                for path in (".agents/skills/", ".codex/plugins/", "/Users/", "review-workflow/"):
                    self.assertNotIn(path, body, page)
            allowed = public | additional.get(page, set())
            for invocation in skill_ids(body):
                if packaged or invocation.startswith("bugfix:"):
                    self.assertIn(invocation, allowed, page)
            for href in re.findall(r"\]\(([^)]+)\)", body):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                if not packaged and "plugins/bugfix/" not in link.path:
                    continue
                target = (page.parent / link.path).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.exists(), f"{page}: {href}")
                if link.fragment:
                    headings = re.findall(r"^#+ (.+)$", read(target), re.M)
                    self.assertIn(link.fragment, [h.lower().replace(" ", "-") for h in headings], href)

    def test_readme_examples_and_version(self):
        root = read(ROOT / "README.md")
        guide = read(PACKAGE / "README.md")
        examples = re.findall(r"\]\(plugins/bugfix/skills/([\w-]+)/SKILL\.md\).*?\$bugfix:([\w-]+)",
                              root)
        prompts = re.findall(r"\[`\$bugfix:([\w-]+)`\]\(skills/([\w-]+)/SKILL\.md\)", guide)
        for pairs in (examples, prompts):
            self.assertCountEqual(pairs, [(name, name) for name in NAMES])
        manifest = json.loads(read(PACKAGE / "plugin.json"))
        self.assertNotIn("scaffold", str(manifest).lower())
        for page in (root, guide):
            versions = re.findall(r"`bugfix@foundry`[^\n]*?\bversion `([^`]+)`", page)
            self.assertEqual(versions, [manifest["version"]])
        self.assertIn("codex plugin add bugfix@foundry", guide)
