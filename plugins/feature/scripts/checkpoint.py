"""Manage one local Feature assignment. Only the coordinator writes this private checkpoint."""
import argparse
import json
import os
import sys
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path

from feature_evidence import (decode, decide, digest, distinct, file_hash, identity,
                              read_record, read_review, require, runtime, text)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def record(path):
    path = Path(path).resolve(strict=True)
    _, fingerprint = read_record(path)
    return {str(path): fingerprint}


def current(files):
    for name, expected in files.items():
        try:
            if file_hash(Path(name)) != expected:
                return False
        except (OSError, ValueError):
            return False
    return True


def contents(state):
    scope = state["scope"]
    repo = Path(state["repo"])
    return {name: identity(repo, name) for name in sorted(set(scope["files"] + scope["watch"]))}


def drift(state):
    changed = [key for key in ("baseline", "sources", "product", "tech", "approvals",
                               "reports", "evidence") if not current(state.get(key, {}))]
    if state.get("scope"):
        try:
            if state["scope"]["contents"] != contents(state):
                changed.append("candidate")
        except (OSError, ValueError):
            changed.append("candidate")
    return changed


def check_location(run, repo):
    """Existing ancestors can alias the project even when the last components are new."""
    require(repo.is_dir(), "expected a project directory")
    boundary = repo.stat()
    for path in (run, *run.parents):
        try:
            inside = os.path.samestat(path.stat(), boundary)
        except FileNotFoundError:
            continue
        require(not inside, "use a private directory outside the project")


def init(args, run):
    repo = args.repo.resolve(strict=True)
    check_location(run, repo)
    require(0 <= args.used <= args.max_reworks, "invalid repair budget")
    sources = {}
    for path in args.source:
        sources.update(record(path))
    state = dict(version=1, run=str(run), repo=str(repo), sources=sources, baseline=record(args.baseline),
                 phase="product", approval=args.approval, approvals={}, approval_history=[],
                 max_reworks=args.max_reworks, used=args.used, due=False, implementers=[],
                 requirements=[], checks=[], deferred={}, ux=False, second=False,
                 round=0, history=[], previous_review=None, prior_gaps={})
    return state


def stage(state, *phases):
    require(state["phase"] in phases, f"cannot do that from {state['phase']}")


def spec(args, state):
    name = args.command
    stage(state, name)
    value = record(args.spec)
    items = distinct(args.items, "requirement ID")
    if name == "product":
        require(set(state["requirements"]) <= set(items), "retain original IDs, including approved deferrals")
        deferred = {}
        for key, owner, authorization in args.defer:
            require(key in items and key not in deferred, f"invalid deferral {key}")
            deferred[key] = dict(owner=text(owner, "owner"), authorization=text(authorization, "authorization"))
        require(set(items) - deferred.keys(), "no current obligations")
        state.update(requirements=items, deferred=deferred)
    else:
        require(args.product_version == state["product_version"], "TECH references a different PRODUCT")
        require(set(items) == set(state["requirements"]), "map every product ID")
        checks = distinct(args.checks, "check")
        require("workspace" not in checks, "workspace is added automatically")
        state.update(checks=list(dict.fromkeys([*state["checks"], "workspace", *checks])),
                     ux=args.ux or state["ux"], second=args.second or state["second"])
    state[name] = value
    inputs = [name, state["run"], state["baseline"], state["sources"], state["product"],
              state["requirements"], state["deferred"], len(state["history"])]
    if name == "tech":
        inputs.extend([state["product_version"], value, state["checks"], state["ux"], state["second"]])
    version = digest(inputs)
    state[name + "_version"] = version
    if state["approval"] in (name, "both"):
        state.update(phase="approve_" + name, approval_key=version)
    else:
        state["phase"] = "tech" if name == "product" else "ready"


def approve(args, state):
    stage(state, "approve_product", "approve_tech")
    require(args.key == state["approval_key"], "approval belongs to another revision")
    proof = record(args.evidence)
    fingerprint = next(iter(proof.values()))
    require(fingerprint not in state["approval_history"], "record the decision on this new version")
    name = state["phase"][8:]
    state[name + "_approval"] = proof
    state["approvals"].update(proof)
    state["approval_history"].append(fingerprint)
    state.pop("approval_key")
    state["phase"] = "tech" if name == "product" else "ready"


def begin(args, state):
    stage(state, "ready", "implement", "needs_fix")
    authors = distinct(args.by, "implementer")
    if state["phase"] != "implement":
        if state["due"]:
            require(state["used"] < state["max_reworks"], "repair limit reached")
            state["used"] += 1
            state["due"] = False
        clear_round(state)
        state["round"] += 1
    state.update(phase="implement", writers=authors,
                 implementers=list(dict.fromkeys(state["implementers"] + authors)))


def clear_round(state):
    for key in ("assignment", "scope", "reports", "evidence", "result"):
        state.pop(key, None)


def assign(state, run):
    scope = state["scope"]
    scope.update(prior_gaps=state["prior_gaps"], previous_review=state["previous_review"])
    scope.pop("acceptance_id", None)
    scope["acceptance_id"] = digest([str(run), uuid.uuid4().hex, scope])
    path = run / ("assignment-" + scope["acceptance_id"] + ".json")
    with path.open("xb") as out:
        out.write(encode(scope))
    state["assignment"] = str(path)
    state["reports"].update(record(path))
    state["phase"] = "checking"


def freeze(args, state, run):
    stage(state, "implement")
    implementation = record(args.implementation)
    reports = implementation.copy()
    if args.simplifier:
        author = text(args.simplifier, "simplifier")
        require(author not in state["implementers"], "simplifier implemented this change")
        require(args.assessment, "supply the assessment")
        proof = record(args.assessment)
        reports.update(proof)
        simplification = dict(by=author, report=proof)
    else:
        require(not args.assessment, "supply the simplifier")
        simplification = dict(skipped=text(args.skip_simplify, "skip reason"))
    scope = {key: state[key] for key in ("repo", "baseline", "sources", "product", "product_version",
             "tech", "tech_version", "approvals", "implementers", "round", "requirements",
             "deferred", "checks", "ux", "second")}
    scope.update(files=distinct(args.files, "file"), watch=distinct(args.watch, "dependency"),
                 implementation=implementation, simplification=simplification)
    state.update(reports=reports, scope=scope)
    scope["contents"] = contents(state)
    scope["candidate"] = digest([sorted(scope["files"]), sorted(scope["watch"]), scope["contents"]])
    state.pop("writers")
    assign(state, run)


def settle(args, state):
    stage(state, "checking")
    scope = state["scope"]
    verification = args.verification.resolve(strict=True)
    data, fingerprint = read_record(verification)
    verifier, observations, gaps = runtime(decode(data), scope)
    directory = args.review.resolve(strict=True)
    verified = decode(sys.stdin.buffer.read())
    files = read_review(directory, verified, Path(state["assignment"]), scope, verifier)
    files[str(verification)] = fingerprint
    phase, actions, failures = decide(verified, observations, scope.get("prior_failures", {}))
    if phase == "needs_fix" and state["used"] >= state["max_reworks"]:
        phase = "limit"
    state.update(phase=phase, due=bool(failures), evidence=files, prior_gaps=gaps,
                 previous_review=dict(directory=str(directory), receipt_hash=verified["receipt_hash"]),
                 result=dict(review=verified["verdict"], review_candidate=verified["candidate"],
                             review_acceptance_id=verified["acceptance_id"], verifier=verifier,
                             verification=str(verification), actions=actions, failures=failures))


def recorded(state, path):
    data, fingerprint = read_record(Path(path))
    require(state["evidence"][str(path)] == fingerprint, "recover the original evidence")
    return decode(data)


def legacy_failures(state, target):
    """Recover old decisions without trusting a possibly replaced QA file to name every failure."""
    result = state["result"]
    failures = {}
    if state["due"]:
        failures["legacy"] = "needs_replan" if "needs_replan" in result["actions"] else "needs_fix"
        # The existing decision and budget suffice when accepting a correction.
        if target != "evidence":
            return failures
        previous = state["previous_review"]
        review = recorded(state, Path(previous["directory"]) / "verdict.json")
        require(review["receipt_hash"] == previous["receipt_hash"], "recover the original Review")
        _, _, review_failures = decide(review, {}, {})
        failures.update(review_failures)

    path = result["verification"]
    if not current({path: state["evidence"][path]}):
        require(not state["due"], "recover the original verification")
        return failures
    # An old digest may describe a partial write or a different assignment. Such bytes
    # cannot establish a new failure or refute the recorded one. Never certify them.
    try:
        _, observations, _ = runtime(recorded(state, path), state["scope"])
    except (KeyError, ValueError, TypeError, AttributeError, RecursionError):
        print("Unusable legacy verification. Collect fresh evidence.", file=sys.stderr)
        return failures
    for key, action in observations.items():
        if action in ("needs_replan", "needs_fix"):
            failures[key] = action
    return failures


def recheck(state, run):
    """Reissue the frozen assignment without authorizing edits or consuming a repair."""
    scope = state["scope"]
    if "result" in state:
        scope["prior_failures"] = state.pop("result")["failures"]
    state.pop("evidence", None)
    state["reports"].pop(state["assignment"])
    assign(state, run)


def reopen(args, state, run, changed):
    """Recheck evidence or supersede a plan. Never replenish a budget or erase a pending repair."""
    target = args.target
    text(args.reason, "reason")
    require("baseline" not in changed, "recover the original baseline")
    require(not args.source or target == "product", "source amendments need PRODUCT")
    if "result" in state and "failures" not in state["result"]:
        failures = legacy_failures(state, target)
        state["result"] = dict(state["result"], failures=failures)
        state["due"] = bool(failures)
    if target == "evidence":
        stage(state, "checking", "blocked", "needs_evidence", "needs_fix", "needs_replan", "limit", "passed")
        require(not set(changed).difference({"evidence"}), "revisit changed inputs first")
        recheck(state, run)
        return
    if target == "candidate":
        stage(state, "checking", "needs_evidence", "needs_fix", "blocked", "passed")
        require(not set(changed).difference({"evidence", "candidate", "reports"}),
                "revisit changed specifications or approvals first")
        failures = state.get("result", {}).get("failures", state["scope"].get("prior_failures", {}))
        require("needs_replan" not in failures.values(), "revisit TECH first")
        clear_round(state)
        state["phase"] = "ready"
        return
    if target == "product":
        if "sources" in changed:
            for key in list(state["sources"]):
                state["sources"].update(record(key))
        for extra in args.source:
            state["sources"].update(record(extra))
        for key in ("product", "product_version", "product_approval"):
            state.pop(key, None)
    else:
        require("product" in state and state["phase"] != "approve_product", "PRODUCT not ready")
        require(current(state["sources"]) and current(state["product"]) and
                current(state.get("product_approval", {})), "revisit PRODUCT first")
    clear_round(state)
    state.pop("writers", None)
    for key in ("tech", "tech_version", "tech_approval", "approval_key"):
        state.pop(key, None)
    state["approvals"] = dict(state.get("product_approval", {}))
    state["phase"] = target


def status(state, live=False):
    phase = state["phase"]
    if live:
        stage(state, "passed")
        decision = decode(sys.stdin.buffer.read())
        receipt = state["previous_review"]
        require(decision == decode((Path(receipt["directory"]) / "verdict.json").read_bytes())
                and decision["receipt_hash"] == receipt["receipt_hash"], "wrong Review verification")
    # A piped Review check may take time. Inspect dependencies after its result arrives.
    changed = drift(state)
    if live and not changed:
        # An older settlement could have recorded the hash of a replacement report.
        verifier, issues, _ = runtime(recorded(state, state["result"]["verification"]), state["scope"])
        require(verifier == state["result"]["verifier"] and not issues,
                "recorded verification cannot support a pass, reopen evidence")
    return {**state, "changed_inputs": changed, "delivery_current": live and not changed,
            "can_implement": phase == "implement" and not changed}


@contextmanager
def exclusive(run):
    # A process lock is released on interruption. It protects the checkpoint, never the checkout.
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
    if args.command == "init":
        initial = init(args, run)
        run.mkdir(parents=True, mode=0o700, exist_ok=True)
    require(run.is_dir() and (os.name == "nt" or not run.stat().st_mode & 0o077),
            "use a private task directory (0700)")
    path = run / "state.json"
    with exclusive(run):
        cmd = args.command
        if cmd == "init":
            require(not path.exists(), "task exists, use status")
            state = initial
        else:
            state = decode(path.read_bytes())
            require(state["run"] == str(run) and state["version"] == 1, "wrong task or format")
            if cmd != "status" or args.live:
                check_location(run, Path(state["repo"]))
            if cmd == "status":
                return status(state, args.live)
            changed = drift(state)
            previous = {k: state[k] for k in ("phase", "round", "used", "assignment", "result",
                                              "previous_review", "evidence") if k in state}
            if cmd == "reopen":
                reopen(args, state, run, changed)
                previous["reason"] = args.reason
            else:
                require(not changed, f"changed inputs: {changed}")
                if cmd in ("product", "tech"):
                    spec(args, state)
                elif cmd == "approve":
                    approve(args, state)
                elif cmd == "begin":
                    begin(args, state)
                elif cmd == "freeze":
                    freeze(args, state, run)
                else:
                    settle(args, state)
            state["history"].append(dict(previous, command=cmd))
        require(not drift(state), "inputs changed, check status")
        with tempfile.NamedTemporaryFile(dir=run, delete=False) as tmp:
            tmp.write(encode(state))
        try:
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        return status(state)


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    commands = cli.add_subparsers(required=True, dest="command")
    start = commands.add_parser("init")
    start.add_argument("--repo", type=Path, required=True)
    start.add_argument("--baseline", type=Path, required=True)
    start.add_argument("--source", type=Path, action="append", required=True)
    start.add_argument("--approval", choices=("none", "product", "tech", "both"), default="none")
    start.add_argument("--max-reworks", type=int, default=3)
    start.add_argument("--used", type=int, default=0)
    for name in ("product", "tech"):
        step = commands.add_parser(name)
        step.add_argument("spec", type=Path)
        step.add_argument("--items", nargs="+", required=True)
        if name == "product":
            step.add_argument("--defer", nargs=3, action="append", default=[], metavar=("ID", "OWNER", "AUTH"))
        else:
            step.add_argument("--product-version", required=True)
            step.add_argument("--checks", nargs="+", required=True)
            step.add_argument("--ux", action="store_true")
            step.add_argument("--second", action="store_true")
    approval = commands.add_parser("approve")
    approval.add_argument("key")
    approval.add_argument("--evidence", required=True, type=Path)
    edit = commands.add_parser("begin")
    edit.add_argument("--by", required=True, action="append")
    lock = commands.add_parser("freeze")
    lock.add_argument("--files", required=True, nargs="+")
    lock.add_argument("--watch", nargs="+", default=[])
    lock.add_argument("--implementation", type=Path, required=True)
    simplify = lock.add_mutually_exclusive_group(required=True)
    simplify.add_argument("--simplifier")
    simplify.add_argument("--skip-simplify")
    lock.add_argument("--assessment", type=Path)
    collect = commands.add_parser("settle", help="read verified Review JSON from stdin")
    collect.add_argument("--verification", required=True, type=Path)
    collect.add_argument("--review", required=True, type=Path)
    again = commands.add_parser("reopen")
    again.add_argument("target", choices=("product", "tech", "candidate", "evidence"))
    again.add_argument("--source", type=Path, action="append", default=[])
    again.add_argument("--reason", required=True)
    commands.add_parser("status").add_argument("--live", action="store_true")
    return cli


if __name__ == "__main__":
    try:
        print(json.dumps(execute(parser().parse_args()), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, TypeError, OSError, AttributeError, RuntimeError) as error:
        print(f"Cannot advance feature: {error}", file=sys.stderr)
        sys.exit(1)
