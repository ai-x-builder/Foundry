"""Keep shared instructions independent of the client that loads them."""
import re
import unittest
from pathlib import Path

from skill_references import ENTRIES, PLUGINS, PLUGIN_NAMES, ROOT, SKILL_NAMES, skill_ids

WORKFLOW = ROOT / "docs/workflow.md"
CLIENT = re.compile(r"\b(?:codex|claude|openai|anthropic|antigravity|agy|skill tool)\b"
                    r"|\.agents/(?:plugins|skills)(?:/|\.json)", re.I)


def problems(page, line):
    client = CLIENT.search(line)
    if client:
        yield f"Client-specific instruction: {client[0]}"
    for identifier in skill_ids(line):
        if any(prefix + identifier in line for prefix in "$/@"):
            yield f"Use plugin:skill without a client prefix: {identifier}"
        if identifier not in ENTRIES:
            yield f"Unknown skill: {identifier}"
    for prefix, name in re.findall(r"(?<![\w.])([$/@])([\w-]+)(?![\w:-])", line):
        if name in SKILL_NAMES or (prefix == "@" and name.lower() in PLUGIN_NAMES):
            yield f"Use a full skill ID instead of {prefix}{name}"

    # Single-word names can also appear in ordinary prose. Keep filenames,
    # relative paths and the skill's own front matter name intact.
    bare = set(re.findall(r"\b(?:invoke|call|use|run|delegate to|hand off to|route to) `(\w+)`", line, re.I))
    if not line.startswith("name: "):
        bare.update(re.findall(r"(?<![\w/:-])(\w+(?:-\w+)+)(?![\w/-]|\.\w)", line))
    for name in bare & SKILL_NAMES:
        yield f"Missing plugin name: {name}"

    for label, href in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", line):
        path = Path(href.split("#", 1)[0])
        identifier = label.strip("`")
        if path.name != "SKILL.md" and identifier not in ENTRIES:
            continue
        if path.is_absolute() or ENTRIES.get(identifier) != (page.parent / path).resolve():
            yield f"Skill label and relative link must match: [{label}]({href})"
        elif page != WORKFLOW and page.relative_to(PLUGINS).parts[0] != identifier.split(":")[0]:
            yield f"Use only the public skill ID across plugins: {identifier}"


class SkillNeutrality(unittest.TestCase):
    def test_shared_instructions_and_references(self):
        pages = {WORKFLOW, *PLUGINS.glob("*/skills/**/*.md"), *PLUGINS.glob("*/references/**/*.md")}
        self.assertTrue(ENTRIES)
        self.assertTrue(set(ENTRIES.values()) <= pages)
        errors = [
            f"{page.relative_to(ROOT)}:{number}: {problem}"
            for page in sorted(pages)
            for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1)
            for problem in problems(page, line)
        ]
        if errors:
            self.fail("\n".join(errors))

    def test_rejects_client_syntax_and_invalid_handoffs(self):
        page = ENTRIES["review:review-workflow"]
        for text in (
            "Use `$review:review-code`", "/review:review-code", "@Review", "In Codex",
            "In Claude Code", "In Antigravity", "agy plugin list", ".agents/plugins.json", "/issue-create",
            "Use the Skill tool", "Use `prd-reviewer`", "Use review-code.",
            "Hand off to `prd-reviewer`", "review:unknown", "wrong:review-code", "`unknown:missing`",
            "[code](../review-code/SKILL.md)",
            "[`review:review-code`](../review-tests/SKILL.md)",
            "[`prd:prd-reviewer`](../../../prd/skills/prd-reviewer/SKILL.md)",
        ):
            with self.subTest(text=text):
                self.assertTrue(list(problems(page, text)))

    def test_allows_local_links_public_ids_and_ordinary_examples(self):
        page = ENTRIES["review:review-workflow"]
        text = ("Use [`review:review-code`](../review-code/SKILL.md) and `issue:issue-create`. "
                "A reviewer cites `path:line`, src/unit.py:42, `$D/code.md` and `ceo-review.md`. "
                "Set `reviewer` to `$REVIEWER`. See https://host:8080/, /tmp:42 and $PATH:extra.")
        self.assertEqual(list(problems(page, text)), [])
