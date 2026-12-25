"""Guard the parent plan and serial handoffs. Only the coordinator invokes owners."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import uuid
from contextlib import contextmanager
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and value.strip() and value == value.strip(), "expected nonblank text")
    return value


def names(rows, minimum=0):
    require(isinstance(rows, list) and len(rows) >= minimum, f"expected at least {minimum} entries")
    require(len({text(key) for key in rows}) == len(rows), "duplicate entry")
    return rows


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON field")
    return dict(pairs)


def decode(data):
    value = json.loads(data, object_pairs_hook=unique)
    require(isinstance(value, dict), "expected a JSON object")
    json.dumps(value, allow_nan=False)
    return value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    require(path.is_file() and not path.is_symlink(), f"expected a regular file: {path}")
    data = path.read_bytes()
    require(data.strip(), f"empty record: {path}")
    return data


def capture(path, records):
    data = read(path)
    key = str(path.resolve(strict=True))
    require(key not in records, "use separate record paths")
    records[key] = digest(data)
    return data


def changed(records):
    for name, expected in records.items():
        try:
            if digest(read(Path(name))) == expected:
                continue
        except (OSError, ValueError):
            pass
        yield name


def identity(root, name):
    path = Path(name)
    require(path.parts and not path.is_absolute() and path.as_posix() == name and
            ".." not in path.parts and ".git" not in name.casefold().split("/"),
            f"expected a project-relative file: {name}")
    target = root
    for part in path.parts:
        target /= part
        require(not target.is_symlink(), f"declare the actual file: {name}")
    try:
        mode = target.stat().st_mode
    except FileNotFoundError:
        return "absent"
    require(target.is_file(), f"expected a regular project file: {name}")
    h = hashlib.sha256()
    with target.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return ("x:" if mode & 0o111 else "f:") + h.hexdigest()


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


def finish(state, task, row, path):
    records = {}
    result = decode(capture(path, records))
    require(result["task"] == task["id"] and result["owner"] == task["owner"]
            and result["attempt"] == row["attempt"], "wrong child result")
    require(result["status"] == "completed", "pause unfinished work")
    text(result["evidence"])
    paths = names(result["files"])
    authors = names(result["authors"], 1 if paths else 0)
    for name in paths:
        identity(Path(state["repo"]), name)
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
    if state["frozen"]:
        text(args.reason)
        for name, expected in state["frozen"]["contents"].items():
            require(identity(Path(state["repo"]), name) == expected, "changed target, reopen its owner")
    paths = sorted(set(state["paths"]).union(names(args.watch)))
    state["paths"] = paths
    contents = {name: identity(Path(state["repo"]), name) for name in paths}
    required = list(state["tasks"]) + [j["id"] for j in state["plan"]["joint"]]
    state["frozen"] = dict(round=uuid.uuid4().hex, contents=contents, required=required, checks={})


def record(state, tasks, path):
    frozen = state["frozen"]
    require(frozen, "freeze before recording evidence")
    records = {}
    report = decode(capture(path, records))
    require(report["round"] == frozen["round"], "wrong final round")
    key = text(report["id"])
    require(key in frozen["required"] and key not in frozen["checks"], "unknown or already assessed ID")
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
        observation = decode(capture(proof, records))
        actor = "owner" if key in tasks else "by"
        require(all(observation[field] == report[field] for field in ("round", "id", actor, "status")),
                "proof does not match the final round, decision or participant")
        if key in tasks:
            require(set(names(observation["items"])) == set(report["items"]), "proof coverage differs")
        text(observation["observation"])
        for source in names(observation.get("artifacts", [])):
            require(Path(source).is_absolute(), "use absolute artifact paths")
            capture(Path(source), records)
    frozen["checks"][key] = dict(report, records=records)


def advance(state, args):
    tasks = assignments(state["plan"])
    cmd = args.command
    key = getattr(args, "task", None)
    row = state["tasks"][key] if key is not None else None
    event = dict(command=cmd)
    if key:
        event.update(task=key, previous=dict(row))
    if getattr(args, "reason", None) is not None:
        event["reason"] = text(args.reason)
    if cmd in ("freeze", "reopen") and state["frozen"]:
        event["previous_round"] = state["frozen"]
    if cmd == "reopen":
        # Keep the old results of all affected descendants available for reconciliation.
        event["tasks"] = state["tasks"].copy()
        reopen(state, key, tasks)
    elif cmd == "freeze":
        freeze(state, args)
    elif cmd == "record":
        record(state, tasks, args.report)
    elif cmd == "start":
        start(state, tasks[key], row, args)
    elif cmd == "pause":
        require(state["active"] == key and row["attempt"] == args.attempt, "wrong active attempt")
        state["active"] = None
        row.update(status="blocked", reason=text(args.reason))
    elif cmd == "finish":
        require(state["active"] == key, "not the active assignment")
        finish(state, tasks[key], row, args.report)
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


def outside(run, repo):
    require(repo.is_dir(), "expected a project directory")
    for p in (run, *run.parents):
        if p.exists():
            require(not p.samefile(repo), "use a private directory outside the project")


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
            if args.command == "status":
                return status(state)
            if args.command != "pause":
                require(not list(changed(state["inputs"])), "recover the original plan, baseline and sources")
            advance(state, args)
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
        return result


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    commands = cli.add_subparsers(required=True, dest="command")
    init = commands.add_parser("init")
    for name in ("repo", "plan", "baseline"):
        init.add_argument("--" + name, type=Path, required=True)
    init.add_argument("--source", type=Path, action="append", required=True)
    init.add_argument("--coordinator", required=True)
    commands.add_parser("status")
    start_task = commands.add_parser("start")
    start_task.add_argument("task")
    start_task.add_argument("--resume", required=True)
    start_task.add_argument("--reason")
    pause = commands.add_parser("pause")
    pause.add_argument("task")
    pause.add_argument("--attempt", required=True)
    pause.add_argument("--reason", required=True)
    finish_task = commands.add_parser("finish")
    finish_task.add_argument("task")
    finish_task.add_argument("report", type=Path)
    again = commands.add_parser("reopen")
    again.add_argument("task")
    again.add_argument("--reason", required=True)
    check = commands.add_parser("freeze")
    check.add_argument("--watch", nargs="+", default=[])
    check.add_argument("--reason")
    commands.add_parser("record").add_argument("report", type=Path)
    return cli


if __name__ == "__main__":
    try:
        print(json.dumps(execute(parser().parse_args()), ensure_ascii=False, indent=2))
    except (KeyError, TypeError, ValueError, OSError, RuntimeError, AttributeError) as exc:
        print(f"Cannot advance parent: {exc}", file=sys.stderr)
        sys.exit(1)
