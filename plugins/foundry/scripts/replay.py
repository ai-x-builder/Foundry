"""Replay native checks on the frozen version and bind an owner's fresh observation."""
import argparse
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

from checkpoint import drift, require_in_flight
from records import (absolute, capture, changed, decode, outside, read, require,
                     review_result, text, verify_review)


def installed(registry, name, script, repo):
    """Only explicit host registrations select executable files."""
    skill = name + "-workflow"
    entry = absolute(registry[f"{name}:{skill}"])
    require(entry.parts[-3:] == ("skills", skill, "SKILL.md") and entry.is_file(),
            f"expected the registered {name} workflow")
    package = entry.parents[2]
    outside(package, repo)
    tool = package / "scripts" / script
    require(decode(read(package / "plugin.json"))["name"] == name
            and tool.resolve(strict=True) == tool and tool.is_file(), f"invalid {name} package")
    return tool


def invoke(tool, *args, data=None):
    proc = subprocess.run([sys.executable, "-B", "-E", "-s", tool, *args], cwd=tool.parent,
                          stdin=subprocess.DEVNULL if data is None else None,
                          input=data, capture_output=True, timeout=90)
    require(proc.returncode == 0, f"{tool.name}: {proc.stderr.decode(errors='replace')[:500]}")
    return proc.stdout


def directory(result, field, supplied, repo):
    saved = result.get(field)
    require(supplied or saved, "provide --" + field.replace("_", "-"))
    path = absolute(supplied or saved)
    require(path.is_dir() and (field == "review_dir" or not saved or path == absolute(saved)), f"wrong {field}")
    outside(path, repo)
    return path


def verify_feature(path, data, parent, child, verdict, review, records):
    live = decode(data)
    require(live["phase"] == "passed" and live["delivery_current"] is True
            and live["repo"] == parent["repo"] and live["run"] == str(path)
            and live["previous_review"] == {"directory": str(review), "receipt_hash": verdict["receipt_hash"]},
            "Feature needs live delivery evidence for this Review")
    scope = live["scope"]
    require(set(scope["files"]) == set(child["files"]) and set(scope["implementers"]) == set(child["authors"])
            and scope["contents"].items() <= parent["frozen"]["contents"].items(),
            "verify Feature authors, files and frozen dependencies")
    current = decode(capture(path / "state.json", records))
    require(all(live[key] == value for key, value in current.items()), "Feature changed during replay")
    for key in ("sources", "baseline", "product", "tech", "approvals", "reports", "evidence"):
        records.update({str(absolute(p)): h for p, h in live.get(key, {}).items()})
    return dict(feature_run=str(path), feature_candidate=scope["candidate"],
                feature_acceptance_id=scope["acceptance_id"], delivery_current=True)


def replay(args):
    run = args.directory.resolve(strict=True)
    require(os.name == "nt" or not run.stat().st_mode & 0o077, "use a private directory")
    state = decode(read(run / "state.json"))
    repo = Path(state["repo"])
    outside(run, repo)
    require(state["run"] == str(run) and state["version"] == 1 and state["frozen"]
            and not state["active"] and not drift(state), "freeze current results before replay")
    require_in_flight(state["frozen"], args.task)
    task = {t["id"]: t for t in state["plan"]["tasks"]}[args.task]
    child = review_result(state, args.task)
    require(task["owner"] in ("feature:feature-workflow", "bugfix:bugfix-workflow")
            and task["owner"] == child["owner"], "expected a repair or feature assignment")
    if args.registry:
        require(not args.feature_skill, "use only one source of registered entries")
        registry_path = absolute(args.registry)
        outside(registry_path, repo)
        registry = decode(read(registry_path))
    else:
        registry = {"review:review-workflow": args.review_skill, "feature:feature-workflow": args.feature_skill}
    review = directory(child, "review_dir", args.review_dir, repo)
    anchor = absolute(child.get("review_dir", review))
    tool = installed(registry, "review", "settle.py", repo)
    data = invoke(tool, review, "--verify")
    records = {}
    verdict = verify_review(review, anchor, data, state, task, child, records)
    native = dict(review_anchor=str(anchor), review_dir=str(review), review_candidate=verdict["candidate"],
                  review_acceptance_id=verdict["acceptance_id"], receipt_hash=verdict["receipt_hash"])
    if task["owner"] == "feature:feature-workflow":
        feature = directory(child, "feature_run", args.feature_run, repo)
        tool = installed(registry, "feature", "checkpoint.py", repo)
        live = invoke(tool, feature, "status", "--live", data=data)
        native.update(verify_feature(feature, live, state, child, verdict, review, records))

    fields = dict(id=args.task, owner=task["owner"], round=state["frozen"]["round"],
                  items=task["items"], status="passed")
    for path in args.artifact:
        source = absolute(path)
        outside(source, repo)
        raw = capture(source, records)
        if raw.lstrip().startswith(b"{"):
            evidence = decode(raw)
            for name in ("round", "id", "status"):
                if isinstance(evidence.get(name), str):
                    require(evidence[name] == fields[name], f"wrong observation {name}")
            require(evidence.get("matched", True) is True and evidence.get("exit_code", 0) == 0,
                    "observation failed")
            if "probe" in evidence:
                require(evidence["probe"] in child.get("probes", [])
                        and evidence["round"] == fields["round"] and evidence["id"] == args.task
                        and evidence["matched"] is True and evidence["exit_code"] == 0
                        and evidence["stdout"].rstrip("\r\n") == evidence["probe"]["expected"],
                        "expected a matching replay of this task's registered probe")
    latest = decode(read(run / "state.json"))
    require(latest["frozen"] and latest["frozen"]["round"] == fields["round"]
            and not drift(latest) and not list(changed(records)), "evidence changed during replay")
    require_in_flight(latest["frozen"], args.task)
    proof = run / ("replay-" + uuid.uuid4().hex + ".json")
    observation = text(args.observation)
    with proof.open("x", encoding="utf-8") as f:
        json.dump(dict(fields, observation=observation, native=native, artifacts=sorted(records),
                       artifact_hashes=records), f, ensure_ascii=False, indent=2)
    return dict(fields, evidence=observation, proof=str(proof))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("task")
    cli.add_argument("--review-dir")
    cli.add_argument("--feature-run")
    entries = cli.add_mutually_exclusive_group(required=True)
    entries.add_argument("--registry")
    entries.add_argument("--review-skill")
    cli.add_argument("--feature-skill")
    cli.add_argument("--observation", required=True)
    cli.add_argument("--artifact", required=True, action="append")
    try:
        print(json.dumps(replay(cli.parse_args()), ensure_ascii=False))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, RuntimeError, subprocess.TimeoutExpired) as e:
        cli.exit(1, f"Cannot replay: {e}\n")


if __name__ == "__main__":
    main()
