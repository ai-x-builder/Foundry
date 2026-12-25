"""Rerun one explicitly selected, pinned Python check on a disposable frozen copy."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from checkpoint import drift, require_in_flight
from records import decode, digest, identity, outside, read, require


def snapshot(run, key, script):
    state = decode(read(run / "state.json"))
    root = Path(state["repo"])
    outside(run, root)
    require(state["version"] == 1 and state["run"] == str(run), "wrong parent")
    frozen = state["frozen"]
    require(frozen and not drift(state), "freeze current work before replay")
    require_in_flight(frozen, key)
    checks = state["tasks"][key]["result"].get("probes", [])
    matches = [p for p in checks if p["path"] == str(script)]
    require(len(matches) == 1, "supply one explicitly registered probe")
    spec = matches[0]
    require(digest(read(script)) == spec["sha256"], "probe changed since registration")
    return root, frozen["round"], frozen["contents"], spec


def replay(run, key, script):
    require(script.is_absolute() and ".." not in script.parts, "supply the approved absolute script path")
    require(os.name == "nt" or not run.stat().st_mode & 0o077, "use private storage")
    # Parent updates replace state.json atomically. Readers only write unique artifacts.
    before = snapshot(run, key, script)
    root, token, contents, spec = before
    with tempfile.TemporaryDirectory(dir=run) as tmp:
        copy = Path(tmp) / "project"
        copy.mkdir()
        for name, expected in contents.items():
            if expected == "absent":
                continue
            target = copy / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((root / name).read_bytes())
            target.chmod((root / name).stat().st_mode & 0o777)
            require(identity(copy, name) == expected, "copy differs from frozen version")
        # A separate harness may live outside the checkout. Never overwrite project files.
        if script.is_relative_to(root):
            selected = copy / script.relative_to(root)
            require(selected.is_file(), "include the project probe in --watch")
        else:
            require(script.name not in contents, "external script conflicts with a frozen path")
            selected = copy / script.name
            selected.write_bytes(read(script))
        require(digest(read(selected)) == spec["sha256"], "script differs from approved probe")
        env = {k: os.environ[k] for k in ("PATH", "LANG", "SYSTEMROOT") if k in os.environ}
        env.update(HOME=tmp, TMPDIR=tmp, TEMP=tmp, TMP=tmp)
        result = subprocess.run([sys.executable, "-E", "-s", "-B", selected], cwd=copy, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        matched = result.returncode == 0 and result.stdout.rstrip("\r\n") == spec["expected"]
    require(before == snapshot(run, key, script), "round changed during replay")
    report = dict(id=key, round=token, probe=spec, stdout=result.stdout, stderr=result.stderr,
                  exit_code=result.returncode, matched=matched)
    with tempfile.NamedTemporaryFile(dir=run, prefix="probe-", suffix=".json", mode="w",
                                     encoding="utf-8", delete=False) as out:
        json.dump(report, out, ensure_ascii=False)
    print(json.dumps(dict(id=key, round=token, matched=matched, artifact=out.name)))
    return matched


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run", type=Path)
    cli.add_argument("task")
    cli.add_argument("--script", type=Path, required=True)
    args = cli.parse_args()
    try:
        if not replay(args.run.resolve(strict=True), args.task, args.script):
            sys.exit(1)
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(f"Cannot replay probe: {error}")
