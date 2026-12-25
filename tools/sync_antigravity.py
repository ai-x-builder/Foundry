"""Sync workspace discovery or build an Antigravity marketplace for an HTTPS host."""
import argparse
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DISCOVERY = Path(".agents/plugins.json")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def skill_names(skills):
    """Propagate scan errors that glob would silently treat as removed skills."""
    for directory in skills.iterdir():
        if not stat.S_ISDIR(directory.stat().st_mode):
            continue
        if directory / "SKILL.md" in directory.iterdir():
            yield directory.name


def catalog(root):
    """Match the available local packages and skip scaffolds without a skill."""
    source = json.loads((root / ".agents/plugins/marketplace.json").read_bytes())
    packages = {}
    for entry in source["plugins"]:
        if entry["policy"]["installation"] != "AVAILABLE":
            continue
        name = entry["name"]
        folder = root / "plugins" / name
        if (not NAME.fullmatch(name) or name in packages or folder.resolve() != folder
                or entry["source"] != {"source": "local", "path": f"./plugins/{name}"}):
            raise ValueError(f"Expected a unique local plugin for {name!r}")
        skills = sorted(skill_names(folder / "skills"))
        if not skills:
            continue
        manifest = folder / "plugin.json"
        if manifest.is_symlink() or json.loads(manifest.read_bytes())["name"] != name:
            raise ValueError(f"Expected a matching plugin manifest for {name!r}")
        packages[name] = skills
    if not packages:
        raise ValueError("No available Foundry plugins with skills")
    return source["name"], packages


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def discovery(packages):
    return encode({"entries": [{"path": "plugins", "include_only": list(packages)}]})


def archive(folder, skills):
    """Package tracked paths only, with plugin.json at the root and fixed ZIP metadata."""
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", "."], cwd=folder)
    files = sorted(os.fsdecode(path) for path in paths.split(b"\0") if path)
    required = {"plugin.json", *(f"skills/{name}/SKILL.md" for name in skills)}
    missing = required.difference(files)
    if missing:
        raise ValueError(f"Untracked plugin files in {folder}: {sorted(missing)}")
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as bundle:
        for name in files:
            path = folder / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"Expected a regular file at {path}")
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return data.getvalue()


def build_marketplace(root, output, base_url):
    """Build the catalog and ZIPs together. No uploads or remote downloads."""
    url = urlsplit(base_url)
    if (url.scheme != "https" or not url.hostname or url.username is not None or url.port == 0
            or "?" in base_url or "#" in base_url or any(c.isspace() for c in base_url)):
        raise ValueError("Set ANTIGRAVITY_BASE_URL to an HTTPS directory without credentials, query or fragment")
    market, packages = catalog(root)
    if (root / DISCOVERY).read_bytes() != discovery(packages):
        raise ValueError(f"Outdated {DISCOVERY}. Run make sync-antigravity.")
    entries = []
    assets = {}
    for name, skills in packages.items():
        folder = root / "plugins" / name
        manifest = json.loads((folder / "plugin.json").read_bytes())
        filename = f"{name}.zip"
        assets[filename] = archive(folder, skills)
        entries.append({
            "name": name, "version": manifest["version"], "description": manifest["description"],
            "source": {"url": f"{base_url.rstrip('/')}/{filename}",
                       "sha256": hashlib.sha256(assets[filename]).hexdigest()},
        })
    assets["marketplace.json"] = encode({"name": market, "plugins": entries})
    if output.resolve() != output or any((output / name).is_symlink() for name in assets):
        raise ValueError(f"Refusing to write through a symlink in {output}")
    output.mkdir(parents=True, exist_ok=True)
    obsolete = sorted(p.name for p in output.iterdir() if p.suffix == ".zip" and p.name not in assets)
    if obsolete:
        raise ValueError(f"Review obsolete archives in {output} before rebuilding: {obsolete}")
    for name, content in assets.items():
        (output / name).write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="Check the discovery manifest without writing")
    action.add_argument("--package", action="store_true", help="Build ZIPs and marketplace.json for ANTIGRAVITY_BASE_URL")
    args = parser.parse_args()
    try:
        if args.package:
            output = ROOT / "dist/antigravity"
            build_marketplace(ROOT, output, os.environ.get("ANTIGRAVITY_BASE_URL", ""))
            print(f"Built {output / 'marketplace.json'} and plugin archives")
            return 0
        target = ROOT / DISCOVERY
        if target.resolve() != target:
            raise ValueError(f"Refusing to follow a symlink at {target}")
        content = discovery(catalog(ROOT)[1])
        if target.exists() and target.read_bytes() == content:
            return 0
        if args.check:
            print(f"Missing or outdated {DISCOVERY}. Run make sync-antigravity.", file=sys.stderr)
            return 1
        target.write_bytes(content)
        print(f"Updated {DISCOVERY}")
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
