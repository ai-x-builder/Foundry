"""Guard the parent plan and serial handoffs. Only the coordinator invokes owners."""
import argparse
import json
import os
import re
import sys
import tempfile
import uuid
from contextlib import contextmanager
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from records import (capture, changed, check_native, decode, digest, identity,
                     names, outside, read, require, text)


def assignments(plan):
    tasks = plan["tasks"]
    joint = plan["joint"]
    require(isinstance(tasks, list) and isinstance(joint, list), "expected tasks and joint lists")
    ids = set(names([t["id"] for t in tasks], 2))
    checks = set(names([j["id"] for j in joint]))
    require(not ids & checks, "task and joint IDs must differ")
    covered = set()
    for t in tasks:
        owner = text(t["owner"])
        require(re.fullmatch(r"[a-z][a-z0-9-]*:[a-z][a-z0-9-]*", owner)
                and not owner.startswith("foundry:"), "expected a public child skill")
        text(t["outcome"])
        covered.update(names(t["items"], 1))
        require(set(names(t["requires"])) <= ids, "unknown prerequisite")
    for j in joint:
        text(j["check"])
        require(set(names(j["tasks"], 2)) <= ids, "unknown joint participant")
    require(not covered & checks and covered | checks == set(names(plan["requirements"], 1)),
            "map every requirement to child tasks or a parent check")
    try:
        TopologicalSorter({t["id"]: t["requires"] for t in tasks}).prepare()
    except CycleError as error:
        raise ValueError(f"cyclic dependencies: {error.args[1]}") from None
    return {t["id"]: t for t in tasks}


def initialize(args, run, repo):
    inputs = {}
    plan = decode(capture(args.plan, inputs))
    tasks = assignments(plan)
    capture(args.baseline, inputs)
    for path in args.source:
        capture(path, inputs)
    return dict(version=1, run=str(run), repo=str(repo), inputs=inputs, plan=plan,
                plan_file=str(args.plan.resolve()), baseline=str(args.baseline.resolve()),
                sources=[str(p.resolve()) for p in args.source],
                coordinator=text(args.coordinator), active=None, authors=[], paths=[],
                tasks={key: {"status": "pending"} for key in tasks}, frozen=None, history=[])


def drift(state):
    issues = list(changed(state["inputs"]))
    for row in state["tasks"].values():
        issues.extend(changed(row.get("records", {})))
    frozen = state["frozen"]
    if frozen:
        for name, expected in frozen["contents"].items():
            try:
                if identity(Path(state["repo"]), name) == expected:
                    continue
            except (OSError, ValueError):
                pass
            issues.append(name)
        for report in frozen["checks"].values():
            issues.extend(changed(report["records"]))
    return issues


def status(state):
    tasks = state["tasks"]
    ready = [t["id"] for t in state["plan"]["tasks"]
             if tasks[t["id"]]["status"] == "pending"
             and all(tasks[key]["status"] == "done" for key in t["requires"])]
    frozen = state["frozen"]
    pending = []
    issues = drift(state)
    if issues:
        phase = "stale"
    elif frozen:
        pending = [key for key in frozen["required"] if key not in frozen["checks"]]
        outcomes = {v["status"] for v in frozen["checks"].values()}
        if "failed" in outcomes:
            phase = "needs_fix"
        elif "blocked" in outcomes:
            phase = "blocked"
        else:
            phase = "checking" if pending else "evidence_complete"
    elif state["active"]:
        phase = "running"
    elif all(row["status"] == "done" for row in tasks.values()):
        phase = "ready_to_freeze"
    else:
        phase = "ready" if ready else "blocked"
    return dict(state, phase=phase, ready=ready if phase == "ready" else [],
                pending_checks=pending, changed_inputs=issues)


def brief(state):
    """Expose current decisions and pointers without replaying history or evidence bodies."""
    view = {k: state[k] for k in ("phase", "run", "repo", "active", "ready", "changed_inputs",
                                  "pending_checks", "plan_file", "sources", "baseline", "authors")}
    view["tasks"] = {}
    for key, row in state["tasks"].items():
        fields = {k: row[k] for k in ("status", "resume", "reason") if k in row}
        result = row.get("result", {})
        fields.update({k: result[k] for k in ("review_dir", "feature_run", "probes", "files") if k in result})
        differences = []
        for name, previous in row.get("contents", {}).items():
            try:
                if identity(Path(state["repo"]), name) == previous:
                    continue
            except (OSError, ValueError):
                pass
            differences.append(name)
        if differences:
            fields["changed_since_finish"] = differences
        view["tasks"][key] = fields
    if state["frozen"]:
        view["round"] = state["frozen"]["round"]
        view["checks"] = {k: {field: report[field] for field in
                             ("status", "proof", "by", "owner") if field in report}
                          for k, report in state["frozen"]["checks"].items()}
        view["joint"] = state["plan"]["joint"]
        if "slots" in state["frozen"]:
            view["dispatch"] = dispatch_view(state)
            for task in state["plan"]["tasks"]:
                view["tasks"][task["id"]].update(owner=task["owner"], items=task["items"])
    if state["history"]:
        prior = next((e["previous_round"] for e in reversed(state["history"]) if "previous_round" in e), None)
        if prior:
            view["prior_issues"] = {key: row["status"] for key, row in prior["checks"].items()
                                    if row["status"] != "passed"}
    return view


def handoff(state):
    """Return the current assignment or preview the first eligible one without starting it."""
    view = brief(state)
    if state["changed_inputs"]:
        return view
    key = state["active"] or next(iter(state["ready"]), None)
    if key:
        task = assignments(state["plan"])[key]
        view["assignment"] = dict(task, attempt=state["tasks"][key].get("attempt"),
                                  prerequisites={k: state["tasks"][k]["result"] for k in task["requires"]},
                                  joint=[j for j in state["plan"]["joint"] if key in j["tasks"]])
        view["action"] = "resume" if state["active"] else "preview"
    return view


def dispatch_view(state):
    """Only the transition reserving a slot can issue a launch. Reads just recover it."""
    frozen = state["frozen"]
    launch = state.get("issued_now", [])
    waiting = [k for k in frozen["in_flight"] if k not in launch]
    queued = [k for k in state["pending_checks"] if k not in frozen["in_flight"]]
    if state["phase"] != "checking":
        action = "drain" if waiting else state["phase"]
    else:
        action = "launch" if launch else "wait"
    return dict(action=action, slots=frozen["slots"], launch=launch, waiting=waiting,
                queued=queued, excluded=[state["coordinator"], *state["authors"]])


def reserve(state):
    """Refill a read-only batch once per successful transition, under the parent lock."""
    frozen = state["frozen"]
    if not frozen or "slots" not in frozen:
        return []
    active = [k for k in frozen["in_flight"] if k not in frozen["checks"]]
    frozen["in_flight"] = active
    if any(check["status"] != "passed" for check in frozen["checks"].values()):
        return []
    queue = [k for k in frozen["required"] if k not in frozen["checks"] and k not in active]
    new = queue[:frozen["slots"] - len(active)]
    active.extend(new)
    return new


def require_in_flight(frozen, key):
    if "slots" in frozen:
        require(key in frozen["in_flight"], "check is not in flight for this round")


def start(state, task, row, args):
    require(not state["active"] and not state["frozen"], "another assignment or verification is active")
    require(row["status"] in ("pending", "blocked"), "resume existing work or reopen first")
    require(all(state["tasks"][key]["status"] == "done" for key in task["requires"]),
            "prerequisite unfinished")
    if row["status"] == "blocked":
        text(args.reason)
    if "resume" in row:
        require(row["resume"] == args.resume, "resume the original child record")
    state["active"] = args.task
    row.pop("reason", None)
    row.update(status="running", attempt=uuid.uuid4().hex, resume=text(args.resume))


def finish(state, task, row, args):
    records = {}
    if args.command == "complete":
        result = dict(task=task["id"], owner=task["owner"], attempt=args.attempt, status="completed",
                      files=args.files, authors=args.by, evidence=args.evidence)
        for key in ("review_dir", "feature_run"):
            path = getattr(args, key)
            if path:
                require(path.is_absolute() and path.is_dir(), f"expected absolute directory: {path}")
                result[key] = str(path.resolve())
        if args.probe:
            names([name for name, _ in args.probe])
            result["probes"] = []
            for path, expected in args.probe:
                path = Path(path)
                require(path.is_absolute(), "specify an absolute approved probe path")
                result["probes"].append(dict(path=str(path), sha256=digest(read(path)), expected=expected))
    else:
        result = decode(capture(args.report, records))
    require(result["task"] == task["id"] and result["owner"] == task["owner"]
            and result["attempt"] == row["attempt"], "wrong child result")
    require(result["status"] == "completed", "pause unfinished work")
    text(result["evidence"])
    paths = names(result["files"])
    authors = names(result["authors"], 1 if paths else 0)
    row["contents"] = {name: identity(Path(state["repo"]), name) for name in paths}
    state["authors"] = sorted(set(state["authors"]).union(authors))
    state["paths"] = sorted(set(state["paths"]).union(paths))
    row.update(status="done", records=records, result=result)
    state["active"] = None


def reopen(state, key, tasks):
    require(not state["active"] and state["tasks"][key]["status"] == "done",
            "reopen a completed assignment with no active writer")
    affected = {key}
    while True:
        more = {k for k, t in tasks.items() if affected.intersection(t["requires"])} - affected
        if not more:
            break
        affected.update(more)
    for k in affected:
        row = state["tasks"][k]
        if row["status"] == "done":
            state["tasks"][k] = dict(status="pending", resume=row["resume"])
    state["frozen"] = None


def freeze(state, args):
    require(all(row["status"] == "done" for row in state["tasks"].values()), "finish all tasks")
    if args.slots is not None:
        require(args.slots > 0, "supply a positive read-only slot count")
    if state["frozen"]:
        text(args.reason)
        for name, expected in state["frozen"]["contents"].items():
            require(identity(Path(state["repo"]), name) == expected, "changed target, reopen its owner")
    paths = sorted(set(state["paths"]).union(names(args.watch)))
    state["paths"] = paths
    contents = {name: identity(Path(state["repo"]), name) for name in paths}
    required = list(state["tasks"]) + [j["id"] for j in state["plan"]["joint"]]
    state["frozen"] = dict(round=uuid.uuid4().hex, contents=contents, required=required, checks={})
    if args.slots is not None:
        state["frozen"].update(slots=args.slots, in_flight=[])


def record(state, tasks, path, *, collect=False):
    frozen = state["frozen"]
    require(frozen, "freeze before recording evidence")
    records = {}
    source = decode(capture(path, records))
    if collect:
        report = {k: source[k] for k in ("round", "id", "status", "items", "owner", "by") if k in source}
        report.update(evidence=text(source["observation"]), proof=str(path.resolve()))
    else:
        report = source
    require(report["round"] == frozen["round"], "wrong final round")
    key = text(report["id"])
    require(key in frozen["required"] and key not in frozen["checks"], "unknown or already assessed ID")
    require_in_flight(frozen, key)
    require(report["status"] in ("passed", "blocked", "failed"), "expected a final observation")
    text(report["evidence"])
    if key in tasks:
        require(report["owner"] == tasks[key]["owner"], "wrong task owner")
        require(set(names(report["items"])) == set(tasks[key]["items"]), "check all assigned items")
    elif report["status"] != "blocked":
        require(text(report["by"]) not in [*state["authors"], state["coordinator"]],
                "joint verification must be independent")
    if report["status"] == "passed":
        proof = Path(report["proof"])
        require(proof.is_absolute(), "use an absolute evidence path")
        observation = source if collect else decode(capture(proof, records))
        actor = "owner" if key in tasks else "by"
        require(all(observation[field] == report[field] for field in ("round", "id", actor, "status")),
                "proof does not match the final round, decision or participant")
        if key in tasks:
            require(set(names(observation["items"])) == set(report["items"]), "proof coverage differs")
            check_native(state, tasks[key], observation)
            if observation.get("native"):
                report["native"] = observation["native"]
        text(observation["observation"])
        for source in names(observation.get("artifacts", [])):
            require(Path(source).is_absolute(), "use absolute artifact paths")
            data = capture(Path(source), records)
            if data.lstrip().startswith(b"{"):
                try:
                    observed = decode(data)
                except ValueError:
                    continue  # Artifacts may be ordinary text logs.
                if "probe" in observed and "matched" in observed:
                    require(observed.get("id") == key and observed.get("round") == frozen["round"]
                            and observed["matched"] is True and observed.get("exit_code") == 0,
                            "failed or stale probe")
        if "artifact_hashes" in observation:
            require(observation["artifact_hashes"] == {
                name: records[str(Path(name).resolve())] for name in observation["artifacts"]
            }, "artifact changed since verification")
    frozen["checks"][key] = dict(report, records=records)
    return key


def advance(state, args):
    tasks = assignments(state["plan"])
    cmd = args.command
    key = getattr(args, "task", None)
    row = state["tasks"][key] if key is not None else None
    event = dict(command={"handoff": "start", "complete": "finish"}.get(cmd, cmd))
    if key:
        event.update(task=key, previous=dict(row))
    if getattr(args, "reason", None) is not None:
        event["reason"] = text(args.reason)
    if cmd in ("freeze", "reopen") and state["frozen"]:
        if state["frozen"].get("in_flight"):
            require(args.drained == state["frozen"]["round"],
                    "stop outstanding checks first and confirm with --drained ROUND")
            event["drained"] = args.drained
        event["previous_round"] = state["frozen"]
    if cmd == "reopen":
        # Keep the old results of all affected descendants available for reconciliation.
        event["tasks"] = state["tasks"].copy()
        reopen(state, key, tasks)
    elif cmd == "freeze":
        freeze(state, args)
    elif cmd == "record":
        event["id"] = record(state, tasks, args.report)
    elif cmd == "collect":
        for path in args.proofs:
            key = record(state, tasks, path, collect=True)
            state["history"].append(dict(command="record", id=key))
        return
    elif cmd in ("start", "handoff"):
        start(state, tasks[key], row, args)
    elif cmd == "pause":
        require(state["active"] == key and row["attempt"] == args.attempt, "wrong active attempt")
        state["active"] = None
        row.update(status="blocked", reason=text(args.reason))
    elif cmd in ("finish", "complete"):
        require(state["active"] == key, "not the active assignment")
        finish(state, tasks[key], row, args)
    state["history"].append(event)


@contextmanager
def lock(run):
    # Serialize checkpoint updates. The active assignment spans calls and host restarts.
    if os.name == "nt":
        import msvcrt
        with (run / ".lock").open("a+b") as f:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            yield
    else:
        import fcntl
        fd = os.open(run, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        finally:
            os.close(fd)


def execute(args):
    run = args.directory.resolve()
    path = run / "state.json"
    if args.command == "init":
        repo = args.repo.resolve(strict=True)
        outside(run, repo)
        run.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(run.is_dir() and (os.name == "nt" or not run.stat().st_mode & 0o077),
            "use a private directory (0700)")
    with lock(run):
        if args.command == "init":
            require(not path.exists() and not path.is_symlink(), "run exists, use status")
            state = initialize(args, run, repo)
        else:
            state = decode(read(path))
            require(state["version"] == 1 and state["run"] == str(run), "wrong run or format")
            outside(run, Path(state["repo"]))
            if args.command in ("status", "inspect", "next", "finalize"):
                result = status(state)
                if args.command == "finalize":
                    require(result["phase"] == "evidence_complete",
                            f"cannot finalize from {result['phase']}, inspect outstanding work")
                return result
            if args.command != "pause":
                require(not list(changed(state["inputs"])), "recover the original plan, baseline and sources")
            advance(state, args)
        issued = reserve(state)
        result = status(state)
        if args.command not in ("pause", "reopen"):
            require(not result["changed_inputs"], "inputs changed, check status")
        with tempfile.NamedTemporaryFile(dir=run, delete=False) as tmp:
            tmp.write((json.dumps(state, ensure_ascii=False, indent=2) + "\n").encode())
            tmp.flush()
            os.fsync(tmp.fileno())
        try:
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        if issued:
            result["issued_now"] = issued
        return result


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("--brief", action="store_true", help="return only decisions and record locations")
    commands = cli.add_subparsers(required=True, dest="command")
    init = commands.add_parser("init")
    for name in ("repo", "plan", "baseline"):
        init.add_argument("--" + name, type=Path, required=True)
    init.add_argument("--source", type=Path, action="append", required=True)
    init.add_argument("--coordinator", required=True)
    commands.add_parser("status")
    commands.add_parser("inspect", help="show a compact live status")
    commands.add_parser("next", help="preview eligible work or recover the active handoff")
    commands.add_parser("finalize", help="check all recorded evidence without issuing approval")
    start_task = commands.add_parser("start")
    start_task.add_argument("task")
    start_task.add_argument("--resume", required=True)
    start_task.add_argument("--reason")
    dispatch = commands.add_parser("handoff", help="start one assignment and print its handoff")
    dispatch.add_argument("task")
    dispatch.add_argument("--resume", required=True)
    dispatch.add_argument("--reason")
    pause = commands.add_parser("pause")
    pause.add_argument("task")
    pause.add_argument("--attempt", required=True)
    pause.add_argument("--reason", required=True)
    finish_task = commands.add_parser("finish")
    finish_task.add_argument("task")
    finish_task.add_argument("report", type=Path)
    complete = commands.add_parser("complete", help="save an inspected child result")
    complete.add_argument("task")
    complete.add_argument("--attempt", required=True)
    complete.add_argument("--by", action="append", default=[])
    complete.add_argument("--files", nargs="+", default=[])
    complete.add_argument("--evidence", required=True)
    complete.add_argument("--review-dir", type=Path)
    complete.add_argument("--feature-run", type=Path)
    complete.add_argument("--probe", nargs=2, action="append", metavar=("SCRIPT", "EXPECTED_STDOUT"))
    again = commands.add_parser("reopen")
    again.add_argument("task")
    again.add_argument("--reason", required=True)
    again.add_argument("--drained", metavar="ROUND", help="all outstanding verifiers have stopped")
    check = commands.add_parser("freeze")
    check.add_argument("--watch", nargs="+", default=[])
    check.add_argument("--reason")
    check.add_argument("--slots", type=int, help="issue up to this many independent read-only checks")
    check.add_argument("--drained", metavar="ROUND", help="all outstanding verifiers have stopped")
    commands.add_parser("record").add_argument("report", type=Path)
    gather = commands.add_parser("collect", help="record checked task and joint observations together")
    gather.add_argument("proofs", type=Path, nargs="+")
    return cli


if __name__ == "__main__":
    try:
        args = parser().parse_args()
        result = execute(args)
        if args.command in ("next", "handoff"):
            result = handoff(result)
            if args.command == "handoff":
                result["action"] = "start"
        elif args.brief or args.command in ("inspect", "finalize", "complete", "collect") or (
                args.command in ("record", "freeze") and "slots" in result["frozen"]):
            result = brief(result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (KeyError, TypeError, ValueError, OSError, RuntimeError, AttributeError) as exc:
        print(f"Cannot advance parent: {exc}", file=sys.stderr)
        sys.exit(1)
