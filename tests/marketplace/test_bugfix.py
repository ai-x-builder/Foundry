"""Check Bugfix entry points, packaged guidance and public handoffs."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from skill_references import skill_ids

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/bugfix"
SKILLS = PACKAGE / "skills"
STAGES = {"bugfix-implement", "bugfix-review"}
NAMES = {"bugfix-workflow", *STAGES}
REVIEW = "review:review-workflow"
REVIEW_UX = "review:review-ux"
ISSUE_CREATE = "issue:issue-create"
INVESTIGATE_CAUSE = "investigate:investigate-cause"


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
        for stage, target in (("bugfix-review", REVIEW), ("bugfix-workflow", ISSUE_CREATE),
                              ("bugfix-workflow", INVESTIGATE_CAUSE)):
            with self.subTest(stage=stage, target=target):
                body = read(SKILLS / stage / "SKILL.md").partition("\n---\n")[2]
                self.assertIn(f"`{target}`", body)
                plugin, skill = target.split(":")
                self.assertTrue((ROOT / "plugins" / plugin / "skills" / skill / "SKILL.md").is_file())

    def test_direct_implementation_requests_only_an_assessment(self):
        implementation = read(SKILLS / "bugfix-implement/SKILL.md")
        workflow = "[`bugfix:bugfix-workflow`](../bugfix-workflow/SKILL.md)"
        handoff = [line for line in implementation.splitlines() if workflow in line]
        self.assertEqual(len(handoff), 1)
        self.assertIn("assessment only", handoff[0].lower())
        self.assertIn("source limits", handoff[0].lower())

    def test_review_retains_the_same_materials_for_direct_follow_up(self):
        review = SKILLS / "bugfix-review"
        entry = read(review / "SKILL.md")
        handoff = read(review / "references/review-handoff.md")
        self.assertIn("](references/review-handoff.md#before-review-freezes-the-scope)", entry)
        example = next(line for line in read(PACKAGE / "README.md").splitlines()
                       if "`$bugfix:bugfix-review`" in line)
        for source, body in (("shared review", handoff),
                             ("direct return", entry.partition("## Return the decision")[2]),
                             ("example", example)):
            with self.subTest(source=source):
                for material in ("Bugfix assessment", "causal evidence", "implementation report"):
                    self.assertIn(material.lower(), body.lower())

    def test_trial_changes_reenter_the_causal_evidence_handoff(self):
        workflow = SKILLS / "bugfix-workflow"
        entry = read(workflow / "SKILL.md")
        trial = read(workflow / "references/rework.md").partition("## Trial changes")[2]
        self.assertIn("](references/rework.md#trial-changes)", entry)
        self.assertIn("[`bugfix:bugfix-workflow`](../SKILL.md#establish-the-cause)", trial)
        self.assertIn("user edits", trial)
        self.assertIn("blocked", trial)
        cause = entry.partition("## Establish the cause")[2].partition("\n## ")[0]
        self.assertIn(INVESTIGATE_CAUSE, skill_ids(cause))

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
            SKILLS / "bugfix-workflow/SKILL.md": {ISSUE_CREATE, INVESTIGATE_CAUSE},
            SKILLS / "bugfix-workflow/references/preflight.md": {REVIEW_UX},
        }
        for page in PACKAGE.rglob("*.md"):
            body = read(page)
            for path in (".agents/skills/", ".codex/plugins/", "/Users/", "review-workflow/"):
                self.assertNotIn(path, body, page)
            if page == PACKAGE / "README.md":
                continue  # Public examples and links are checked by test_readme.
            allowed = public | additional.get(page, set())
            for invocation in skill_ids(body):
                self.assertIn(invocation, allowed, page)
            for href in re.findall(r"\]\(([^)]+)\)", body):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                target = (page.parent / link.path).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.exists(), f"{page}: {href}")
                if link.fragment:
                    headings = re.findall(r"^#+ (.+)$", read(target), re.M)
                    self.assertIn(link.fragment, [h.lower().replace(" ", "-") for h in headings], href)
