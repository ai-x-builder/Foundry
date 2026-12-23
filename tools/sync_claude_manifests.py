"""Generate the Claude Code marketplace and plugin manifests from Foundry's Codex metadata."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("name", "version", "description", "author", "repository", "license")


def manifests():
    catalog = json.loads((ROOT / ".agents/plugins/marketplace.json").read_bytes())
    entries = []
    output = {}
    for entry in catalog["plugins"]:
        name = entry["name"]
        source = entry["source"]
        local = {"source": "local", "path": f"./plugins/{name}"}
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or source != local:
            raise ValueError(f"Expected a local Foundry plugin for {name!r}")
        package = ROOT / source["path"]
        plugin = json.loads((package / "plugin.json").read_bytes())
        if plugin["name"] != name:
            raise ValueError(f"Plugin name mismatch in {package}/plugin.json")
        if not any(skill.is_file() for skill in package.glob("skills/*/SKILL.md")):
            continue  # Skip scaffolds until they ship a skill.
        entries.append({"name": name, "source": source["path"], "description": plugin["description"]})
        output[package / ".claude-plugin/plugin.json"] = {key: plugin[key] for key in FIELDS}

    output[ROOT / ".claude-plugin/marketplace.json"] = {
        "name": catalog["name"],
        "owner": {"name": "ai.x.builder"},
        "metadata": {"description": "Foundry plugins for requirements, issues, reviews, fixes and features."},
        "plugins": entries,
    }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale manifests without writing files")
    args = parser.parse_args()
    expected = manifests()
    stale = set(ROOT.glob("plugins/*/.claude-plugin/plugin.json")) - expected.keys()
    for path in sorted(stale):
        print(f"Review obsolete manifest {path.relative_to(ROOT)}", file=sys.stderr)
    changes = {}
    for path, data in expected.items():
        if path.resolve() != path:
            raise ValueError(f"Refusing to follow a symlink at {path}")
        content = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        if not path.exists() or path.read_bytes() != content:
            changes[path] = content

    for path, content in changes.items():
        if args.check:
            print(f"Missing or outdated manifest {path.relative_to(ROOT)}", file=sys.stderr)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
            print(f"Updated {path.relative_to(ROOT)}")
    if args.check and changes:
        print("Run python3 tools/sync_claude_manifests.py to refresh the manifests.", file=sys.stderr)
    return 1 if stale or (args.check and changes) else 0


if __name__ == "__main__":
    sys.exit(main())
