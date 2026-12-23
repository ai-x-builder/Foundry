"""Check the Issue skills, templates and shared references as one portable package."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from skill_references import skill_ids

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/issue"
SKILLS = PACKAGE / "skills"
NAMES = {"issue-create", "issue-triage", "issue-refine", "issue-split", "issue-review"}
REFERENCES = PACKAGE / "references"
REPORTS = {
    "Bug Report": "bug-report.md",
    "Feature Request": "feature-request.md",
    "Investigation Request": "investigation-request.md",
    "Review Request": "review-request.md",
}
CHANGE = ["## Problem", "## Why", "## Desired outcome", "## Acceptance"]
NOTES = ["## Constraints and related work", "## Additional notes"]
EVIDENCE = ["## Evidence", "### Reproduction steps", "### Environment", "### Logs"]
HEADINGS = {
    "Bug Report": CHANGE + EVIDENCE + NOTES,
    "Feature Request": CHANGE + NOTES,
    "Investigation Request": [
        "## Context and objective", "## Questions", "## Evidence and hypotheses",
        "## Scope and constraints", "## Deliverables",
    ],
    "Review Request": [
        "## Target and objective", "## Focus areas", "## Review criteria",
        "## Scope and constraints", "## Deliverables",
    ],
}


def read(path):
    return path.read_text(encoding="utf-8")


class IssueReferences(unittest.TestCase):
    def test_entry_points_and_prompts(self):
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
                display = fields["display_name"].strip()
                self.assertTrue(display)
                self.assertNotIn(display, seen)
                seen.add(display)
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]),
                                 [f"issue:{name}"])

    def test_documented_entry_points(self):
        manifest = json.loads(read(PACKAGE / "plugin.json"))
        expected = [(name, name) for name in NAMES]
        root = read(ROOT / "README.md")
        guide = read(PACKAGE / "README.md")
        self.assertCountEqual(re.findall(
            r"\]\(plugins/issue/skills/([\w-]+)/SKILL\.md\).*?\$issue:([\w-]+)", root), expected)
        self.assertCountEqual(re.findall(
            r"\[`\$issue:([\w-]+)`\]\(skills/([\w-]+)/SKILL\.md\)", guide), expected)
        self.assertIn(f"`issue@foundry` version `{manifest['version']}`", guide)
        self.assertIn(f"`issue@foundry` version `{manifest['version']}`", root)
        for page in (root, guide, read(ROOT / "docs/workflow.md")):
            for invocation in skill_ids(page):
                if invocation.startswith("issue:"):
                    self.assertIn(invocation.removeprefix("issue:"), NAMES)

    def test_type_index_covers_each_report_once(self):
        index = read(REFERENCES / "issue-types.md")
        links = []
        for row in index.splitlines():
            for name, guide in re.findall(r"\[([^\]]+)\]\(reports/([^)]+)\)", row):
                links.append((name, guide))
                templates = re.findall(r"\[Template\]\(templates/([^)]+)\)", row)
                self.assertEqual(templates, [guide], name)
        self.assertCountEqual(links, REPORTS.items())
        for directory in ("reports", "templates"):
            files = (REFERENCES / directory).glob("*.md")
            self.assertCountEqual((p.name for p in files), REPORTS.values())

    def reachable_from(self, start):
        pending = [start]
        visited = set()
        while pending:
            page = pending.pop()
            if page in visited:
                continue
            visited.add(page)
            # Only the surrounding guide links to package resources.
            prose = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", read(page))
            for href in re.findall(r"\]\(([^)]+)\)", prose):
                link = urlsplit(href)
                if link.scheme or link.netloc:
                    continue
                target = (page.parent / link.path).resolve() if link.path else page
                self.assertTrue(target.is_relative_to(PACKAGE) and target.is_file(),
                                f"{page}: {href}")
                if target.suffix == ".md":
                    pending.append(target)
                    if link.fragment:
                        headings = re.findall(r"^#+ (.+)$", read(target), re.M)
                        self.assertIn(link.fragment, [h.lower().replace(" ", "-") for h in headings],
                                      f"{page}: {href}")
        return visited

    def test_standalone_skills_reach_the_shared_guidance(self):
        shared = set(REFERENCES.rglob("*.md"))
        self.assertFalse(shared - self.reachable_from(PACKAGE / "README.md"))
        for name in NAMES:
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                for reference in ("issue-contract.md", "issue-types.md"):
                    self.assertIn(f"](../../references/{reference})", read(entry))
                self.assertFalse(shared - self.reachable_from(entry))

    def test_issue_handoffs(self):
        # Splitting can deliver drafts directly. Readiness checks finish the chain.
        expected = {
            "issue-triage": {"issue-create", "issue-split", "issue-review"},
            "issue-create": {"issue-split", "issue-review"},
            "issue-refine": {"issue-review"},
            "issue-split": {"issue-review"},
            "issue-review": set(),
        }
        self.assertEqual(set(expected), NAMES)
        for name, targets in expected.items():
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                links = re.findall(r"\[`issue:([\w-]+)`\]\(([^)]+/SKILL\.md)\)", read(entry))
                self.assertEqual(set(links), {(t, f"../{t}/SKILL.md") for t in targets})
                reachable = {p.parent.name for p in self.reachable_from(entry)
                             if p.name == "SKILL.md" and p != entry}
                self.assertEqual(reachable, targets)

    def assert_draft(self, draft, report_type):
        self.assertRegex(draft, r"^# \S.*\n+\*\*Type\*\* ")
        self.assertEqual(len(re.findall(r"^# ", draft, re.M)), 1)
        self.assertEqual(re.findall(r"^\*\*Type\*\* (.+)$", draft, re.M), [report_type])
        self.assertNotRegex(draft, r"(?im)^\s*[-*] \[x\]")
        headings = HEADINGS[report_type]
        self.assertEqual(re.findall(r"^##+ .+$", draft, re.M), headings)
        checklist = "## Acceptance" if "## Acceptance" in headings else "## Deliverables"
        criteria = draft.partition(f"\n{checklist}\n")[2].partition("\n## ")[0]
        self.assertRegex(criteria, r"(?m)^- \[ \] \S")

    def test_issue_templates(self):
        for report_type, filename in REPORTS.items():
            with self.subTest(report_type=report_type):
                draft = read(REFERENCES / "templates" / filename)
                self.assertNotRegex(draft, r"(?m)^ *(?:```|~~~)")
                self.assertRegex(draft, r"\{[^{}\n]+\}")
                self.assert_draft(draft, report_type)

    def test_examples_are_drafts_of_the_indexed_type(self):
        for report_type, filename in REPORTS.items():
            with self.subTest(report_type=report_type):
                guide = read(REFERENCES / "reports" / filename)
                self.assertIn(f"](../templates/{filename})", guide)
                examples = re.findall(r"(?ms)^```markdown\n(.*?)^```[ \t]*$", guide)
                self.assertTrue(examples)
                for draft in examples:
                    self.assertNotRegex(draft, r"\{[^{}\n]+\}")
                    self.assert_draft(draft, report_type)
