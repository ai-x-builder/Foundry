"""Check Feature discovery, standalone closure and the public Review handoff."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from skill_references import skill_ids

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/feature"
SKILLS = PACKAGE / "skills"
NAMES = {f"feature-{part}" for part in ("workflow", "product", "tech", "implement", "simplify", "verify")}


def read(path):
    return path.read_text(encoding="utf-8")


class FeaturePackage(unittest.TestCase):
    def test_entry_points_and_prompts(self):
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, NAMES)
        self.assertFalse((SKILLS / ".gitkeep").exists())
        labels = set()
        for name in NAMES:
            with self.subTest(skill=name):
                folder = SKILLS / name
                entry = folder / "SKILL.md"
                self.assertLessEqual(entry.stat().st_size, 8000)
                header = re.match(r"---\n(.*?)\n---\n", read(entry), re.S)
                self.assertIsNotNone(header)
                self.assertRegex(header[1], rf"(?m)^name: {name}$")
                self.assertRegex(header[1], r"(?m)^description: .*\w")
                ui = read(folder / "agents/openai.yaml")
                fields = {k: json.loads(v) for k, v in re.findall(r'^  (\w+): (".*")$', ui, re.M)}
                label = fields["display_name"].strip()
                self.assertTrue(label and label not in labels)
                labels.add(label)
                self.assertTrue(25 <= len(fields["short_description"]) <= 64)
                self.assertEqual(re.findall(r"\$([\w-]+:[\w-]+)", fields["default_prompt"]),
                                 [f"feature:{name}"])

    def test_documented_skills_match_installation(self):
        guide = read(PACKAGE / "README.md")
        root = read(ROOT / "README.md")
        manifest = json.loads(read(PACKAGE / "plugin.json"))
        self.assertNotIn("scaffold", str(manifest).lower())
        for page in (root, guide):
            self.assertIn(f"`feature@foundry` version `{manifest['version']}`", page)
            self.assertIn("codex plugin add feature@foundry", page)
        pairs = [(name, name) for name in NAMES]
        self.assertCountEqual(re.findall(
            r"\]\(plugins/feature/skills/([\w-]+)/SKILL\.md\).*?\$feature:([\w-]+)", root), pairs)
        self.assertCountEqual(re.findall(
            r"\[`\$feature:([\w-]+)`\]\(skills/([\w-]+)/SKILL\.md\)", guide), pairs)
        for page in (ROOT / "README.md", ROOT / "docs/workflow.md"):
            for href in re.findall(r"\]\(((?:\.\./)?plugins/feature/[^)]+)\)", read(page)):
                link = urlsplit(href)
                dest = (page.parent / link.path).resolve()
                self.assertTrue(dest.is_relative_to(PACKAGE) and dest.is_file(), href)
                if link.fragment:
                    self.assertIn(link.fragment, [h.lower().replace(" ", "-")
                                                  for h in re.findall(r"^#+ (.+)$", read(dest), re.M)])

    def reachable(self, entry):
        seen = set()
        todo = [entry]
        while todo:
            path = todo.pop()
            if path in seen:
                continue
            seen.add(path)
            if path.suffix != ".md":
                continue
            body = read(path)
            for forbidden in ("/Users/", ".agents/skills/", ".codex/plugins/", "feature-plan"):
                self.assertNotIn(forbidden, body, path)
            for call in skill_ids(body):
                self.assertIn(call, {f"feature:{n}" for n in NAMES} | {"review:review-workflow"}, path)
            for href in re.findall(r"\]\(([^)]+)\)", body):
                ref = urlsplit(href)
                if ref.scheme or ref.netloc:
                    continue
                target = (path.parent / ref.path).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE) and target.is_file(), f"{path}: {href}")
                todo.append(target)
        return seen

    def test_stages_do_not_chain_or_require_other_installations(self):
        entries = {SKILLS / name / "SKILL.md" for name in NAMES}
        docs = set(PACKAGE.rglob("*.md"))
        self.assertTrue(docs <= self.reachable(PACKAGE / "README.md"))
        for entry in entries:
            scope = self.reachable(entry)
            self.assertIn(PACKAGE / "references/handoff.md", scope)
            if entry.parent.name != "feature-workflow":
                self.assertEqual(scope & entries, {entry})
                continue
            self.assertEqual(scope & entries, entries)
            self.assertIn(PACKAGE / "scripts/checkpoint.py", scope)
            workflow = read(entry)
            routes = re.findall(r"\[`feature:([\w-]+)`\]\(([^)]+)\)", workflow)
            stages = NAMES - {"feature-workflow"}
            self.assertEqual(set(routes), {(name, f"../{name}/SKILL.md") for name in stages})
            self.assertIn("`review:review-workflow`", workflow)
            self.assertTrue((ROOT / "plugins/review/skills/review-workflow/SKILL.md").is_file())
            self.assertTrue((docs - {PACKAGE / "README.md"}) <= scope)

    def test_product_example_has_a_corresponding_tech_plan(self):
        product = read(SKILLS / "feature-product/references/product.md")
        tech = read(SKILLS / "feature-tech/references/tech.md")
        example = product.split("```markdown\n")[-1].split("```")[0]
        behavior = []
        examples = []
        for line in example.splitlines():
            rule = re.match(r"^([\w-]+)[.] ", line)
            scenario = re.match(r"^- (([\w-]+)-E\d+) ", line)
            if rule:
                behavior.append(rule[1])
            if scenario:
                self.assertTrue(behavior, f"Example without a parent: {scenario[1]}")
                self.assertEqual(scenario[2], behavior[-1], f"Misplaced example: {scenario[1]}")
                examples.append(scenario[1])
        self.assertTrue(behavior)
        self.assertTrue(examples)
        self.assertEqual(len(behavior + examples), len(set(behavior + examples)))
        mapped = re.findall(r"^\| ([\w-]*\d+[^|]*)\|", tech, re.M)
        self.assertCountEqual([key.strip() for row in mapped for key in row.split("/")], behavior + examples)

    def test_export_example_distinguishes_start_from_last_read(self):
        tech = read(SKILLS / "feature-tech/references/tech.md")
        self.assertRegex(tech, r"(?m)^\| AC7 / AC7-E1 \| .*\bexport-start\b")
        rows = re.findall(r"^\| Order (\d+) \| (yes|no) \| (yes|no) \| (\d+) \|$", tech, re.M)
        self.assertCountEqual(rows, [("80", "yes", "no", "1"), ("81", "no", "yes", "0")])

    def test_product_lifecycle_arrows_refer_to_written_rules(self):
        guide = read(SKILLS / "feature-product/references/product.md")
        prose, diagram = guide.split("```mermaid\n", 1)
        rules = re.findall(r"^- ([\w-]+)\. ", prose, re.M)
        self.assertTrue(rules)
        self.assertEqual(len(rules), len(set(rules)))
        edges = [line for line in diagram.split("```", 1)[0].splitlines() if "-->" in line]
        self.assertTrue(edges)
        references = set()
        for edge in edges:
            label = edge.partition(":")[2].strip()
            self.assertTrue(label, f"Transition without behavior ID: {edge}")
            references.add(label.split()[0])
        self.assertEqual(references, set(rules))
