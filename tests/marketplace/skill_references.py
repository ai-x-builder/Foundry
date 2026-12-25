"""Shared skill identifiers in instructions and client-facing examples."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGINS = ROOT / "plugins"
ENTRIES = {
    f"{entry.parents[2].name}:{entry.parent.name}": entry
    for entry in PLUGINS.glob("*/skills/*/SKILL.md")
}
PLUGIN_NAMES = {package.name for package in PLUGINS.iterdir() if package.is_dir()}
SKILL_NAMES = {entry.parent.name for entry in ENTRIES.values()}


def package_guidance(package):
    """Public plugin guides are checked separately in test_readme."""
    return set(package.rglob("*.md")) - {package / "README.md"}


def skill_ids(text):
    """Recognize explicit IDs and plain prose references with either half known."""
    # Review uses `path:line` as a placeholder for source citations.
    quoted = set(re.findall(r"`[$/@]?([a-z][\w-]*:[a-z][\w-]*)`", text)) - {"path:line"}
    return quoted | {
        f"{plugin}:{skill}"
        for plugin, skill in re.findall(r"(?<![\w-])([\w-]+):([\w-]+)", text)
        if plugin.lower() in PLUGIN_NAMES or skill.lower() in SKILL_NAMES
    }
