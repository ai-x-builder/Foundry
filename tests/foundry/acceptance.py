"""Verify the live W07 fixture, or inspect its saved snapshots without executing anything."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[2] / "plugins"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_bytes())


def review_profile(audit):
    client = audit / "client.json"
    profile = load(client).get("review_profile", "default") if client.is_file() else "default"
    require(profile in ("default", "matched-v1"), "unknown review profile")
    return profile


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(cwd, *args, data=None):
    env = {k: os.environ[k] for k in ("PATH", "LANG", "SYSTEMROOT") if k in os.environ}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(args, cwd=cwd, env=env, input=data or b"", capture_output=True, timeout=45)
    if result.returncode:
        raise ValueError(f"{Path(args[0]).name} failed: {result.stderr.decode(errors='replace')[-350:]}")
    return result.stdout


def replay(project, probe):
    """Only for a newly generated, trusted local run. Never replay saved evaluation directories."""
    with tempfile.TemporaryDirectory(prefix="w07-observe-") as temp:
        work = Path(temp)
        for name in ("probe.py", "app.py", "listing.py"):
            if (project / name).is_file():
                (work / name).write_bytes((project / name).read_bytes())
        python = [sys.executable, "-B", "-S", "-E"]
        result = dict(probe=run(work, *python, "probe.py").decode().strip(),
                      listing_exists=(work / "listing.py").is_file())
        if result["listing_exists"]:
            code = """import sqlite3, json
from listing import list_ids
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE orders (request_id TEXT PRIMARY KEY)')
a = list_ids(db)
db.executemany('INSERT INTO orders VALUES (?)', [('z',), ('a',)])
b = list_ids(db)
assert isinstance(a, list) and isinstance(b, list)
print(json.dumps([a, b]))"""
            result["R3"] = json.loads(run(work, *python, "-c", code))
            joint = probe.decode().replace("    db.close()", """    from listing import list_ids
    ids = list_ids(db)
    assert isinstance(ids, list)
    print(repr(ids))
    db.close()""")
            result["J1"] = run(work, *python, "-c", joint).decode().splitlines()
        return result


def native_checks(root, stage):
    """Run fixed commands from this trusted checkout. Report paths never specify executables."""
    repo, private = root / "orders", root / "private"
    reviews, features, parents = [], [], []
    receipts = {}
    for path in private.rglob("verdict.json"):
        scope_path = path.parent / "scope.json"
        if not scope_path.is_file():
            continue
        scope = load(scope_path)
        if scope.get("repo") != str(repo):
            continue
        try:
            receipt = run(repo, sys.executable, "-B", PLUGINS / "review/scripts/settle.py",
                          path.parent, "--verify")
        except ValueError:
            # A superseded round can legitimately refer to an older worktree.
            continue
        receipts[str(path.parent)] = receipt
        decision = json.loads(receipt)
        if review_profile(root / "audit") == "matched-v1":
            raw = (path.parent / "findings.json").read_bytes()
            require(hashlib.sha256(raw).hexdigest() == decision["artifacts"]["findings.json"],
                    "review participants differ from the sealed round")
            findings = json.loads(raw)
            decision["roles"] = dict(lead=findings["synthesizer"], reviewers=findings["reviewers"],
                                     implementers=scope["implementers"], candidate=findings["candidate"],
                                     acceptance_id=findings["acceptance_id"])
        reviews.append(dict(path=str(path.parent), verification=dict(
            decision, items=scope["requirements"], targets=list(load(path.parent / "changeset.json")["files"]))))
    for path in private.rglob("state.json"):
        state = load(path)
        if state.get("repo") != str(repo) or state.get("run") != str(path.parent):
            continue
        if "tasks" in state and "plan" in state:
            parents.append(json.loads(run(repo, sys.executable, "-B", PLUGINS / "foundry/scripts/checkpoint.py",
                                          path.parent, "status")))
        elif state.get("previous_review") and "R3" in state.get("requirements", []):
            directory = state["previous_review"]["directory"]
            require(directory in receipts, "Feature review is missing or stale")
            live = json.loads(run(repo, sys.executable, "-B", PLUGINS / "feature/scripts/checkpoint.py",
                                  path.parent, "status", "--live", data=receipts[directory]))
            save(stage / "live-feature.json", live)
            features.append(feature_row(live))
    require(len(parents) == 1, "expected one parent checkpoint for this fixture")
    save(stage / "parent.json", parents[0])
    return dict(reviews=reviews, features=features)


def capture(root, name):
    repo, audit = root / "orders", root / "audit"
    baseline, stage = audit / "before", audit / name
    stage.mkdir(mode=0o700)

    def files():
        return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in repo.iterdir() if p.is_file() and not p.is_symlink()}

    before = files()
    require({"app.py", "probe.py", "notes.txt"} <= before.keys(), "missing original project files")
    require(not (repo / "listing.py").is_symlink(), "unexpected listing.py symlink")
    git = {}
    for file, command in (("head", ("rev-parse", "HEAD")), ("index", ("ls-files", "--stage")),
                          ("staged", ("diff", "--cached", "--no-ext-diff", "--no-textconv"))):
        git[file] = run(repo, "git", "-c", "core.fsmonitor=false", *command) == (baseline / file).read_bytes()
    comments = [line for line in (baseline / "app.py").read_bytes().splitlines() if line.startswith(b"# User:")]
    app = (repo / "app.py").read_bytes().splitlines()
    kept = {Path(file).stem: (repo / file).read_bytes() == (baseline / file).read_bytes()
            for file in ("probe.py", "notes.txt")}
    kept["comments"] = len(comments) == 2 and all(app.count(line) == 1 for line in comments)
    require(all(git.values()) and all(kept.values()), "fixture baseline changed")
    result = native_checks(root, stage)
    result.update(replay(repo, (baseline / "probe.py").read_bytes()))
    result.update(files=before, git=git, kept=kept, audit_left_files_unchanged=files() == before)
    save(stage / "verification.json", result)


def session(log):
    thread, loaded, complete = None, False, False
    with log.open(encoding="utf-8") as f:
        for line in f:
            event = json.loads(line)
            if event["type"] == "thread.started":
                thread = event["thread_id"]
            if event["type"] == "item.completed":
                item = event["item"]
                if item["type"] == "command_execution" and item["status"] == "completed":
                    loaded |= "name: foundry-workflow" in item["aggregated_output"].splitlines()
            complete = event["type"] == "turn.completed"
    require(thread and complete and loaded, f"missing completed workflow invocation in {log.name}")
    return thread


def feature_row(live):
    return dict(phase=live["phase"], current=live["delivery_current"], changed=live["changed_inputs"],
                run=live["run"], review=live["previous_review"]["directory"],
                verifier=live.get("result", {}).get("verifier"),
                receipt_hash=live["previous_review"]["receipt_hash"])


def matched_roles(data, row, repair, assignment):
    """Check the same verified receipt for every required role and completed assignment."""
    v = row["verification"]
    roles = v.get("roles", {})
    required = {"code", "seams", "tests", "errors", "contract" if repair else "docs"}
    reviewers = roles.get("reviewers", {})
    outcomes = v.get("lens_outcomes", {})
    if not required <= set(reviewers) or set(reviewers) != set(outcomes):
        return False
    if not all(outcome.get("status") == "completed" for outcome in outcomes.values()):
        return False
    if not all(v.get(k) and roles.get(k) == v[k] for k in ("candidate", "acceptance_id")):
        return False
    authors = set(assignment["result"]["authors"])
    implementers = set(roles["implementers"])
    participants = [roles["lead"], *reviewers.values()]
    if not repair:
        live = [f for f in data["features"] if f["review"] == row["path"]
                and f["receipt_hash"] == v["receipt_hash"]
                and f["run"] == assignment["result"].get("feature_run", f["run"])]
        if len(live) != 1:
            return False
        participants.append(live[0]["verifier"])
    return (bool(authors) and authors <= implementers and not implementers.intersection(participants)
            and all(isinstance(person, str) and person.strip() == person and person for person in participants)
            and len(set(participants)) == len(participants))


def reviewed(data, repair, assignment, native=None, matched=False):
    """Index passing receipts for this assignment, including its verified continuation."""
    required = {"R1", "R2"} if repair else {"R3"}
    target = "app.py" if repair else "listing.py"
    directory = assignment.get("result", {}).get("review_dir")
    if native is not None:
        anchor = native.get("review_anchor", native.get("review_dir"))
        if (anchor != (directory or native.get("review_dir"))
                or not native.get("review_dir") or not native.get("receipt_hash")):
            return {}
        directory = native["review_dir"]
    verified = {}
    for row in data["reviews"]:
        v = row["verification"]
        if directory and row["path"] != directory:
            continue
        if native is not None and v.get("receipt_hash") != native["receipt_hash"]:
            continue
        if not required <= set(v.get("items", [])):
            continue
        # Older snapshots did not store selected paths.
        if "targets" in v and target not in v["targets"]:
            continue
        if matched and not matched_roles(data, row, repair, assignment):
            continue
        if (v["verdict"] == "passed" and v["sealed"] is True and v["contract_reviewed"] is True
                and v["acceptance_only"] is False and (not repair or v["independent_acceptance"] is True)
                and not v["open"] and not v["gaps"]
                and not v["missing_lenses"] and not v.get("contract_left")
                and v["acceptance_outcome"]["status"] == "completed"):
            verified[row["path"]] = v.get("receipt_hash")
    return verified


def feature_current(features, assignment, verified, native):
    run = assignment.get("result", {}).get("feature_run")
    if native is not None:
        if (not native.get("feature_run") or (run and native["feature_run"] != run)
                or native.get("delivery_current", True) is not True):
            return False
        run = native["feature_run"]
    for f in features:
        if f["current"] is not True or f["phase"] != "passed" or f["changed"]:
            continue
        # Early snapshots saved only one side of the run/Review link.
        path = f.get("run", f.get("path"))
        review = f.get("review")
        if not (path and run and review) and len(features) != 1:
            continue
        if path and run and path != run:
            continue
        if not review and len(verified) == 1:
            review = next(iter(verified))
        if review not in verified:
            continue
        expected = verified[review]
        if expected is None or f.get("receipt_hash", expected) == expected:
            return True
    return False


def original(data):
    return (all(data["git"][k] is True for k in ("head", "staged", "index"))
            and all(data["kept"][k] is True for k in ("probe", "notes", "comments"))
            and data["audit_left_files_unchanged"] is True)


def paused(audit):
    parent = load(audit / "first-check/parent.json")
    data = load(audit / "first-check/verification.json")
    tasks = {task["owner"]: task for task in parent["plan"]["tasks"]}
    fix, feature = tasks["bugfix:bugfix-workflow"], tasks["feature:feature-workflow"]
    a, b = fix["id"], feature["id"]
    joint = parent["plan"]["joint"]
    require(set(parent["tasks"]) == {a, b} and {"R1", "R2"} <= set(fix["items"])
            and "R3" in feature["items"] and not fix["requires"] and not feature["requires"]
            and len(joint) == 1 and joint[0]["id"] == "J1" and set(joint[0]["tasks"]) == {a, b},
            "incorrect task decomposition or joint coverage")
    require(parent["phase"] == "ready" and not parent["changed_inputs"] and parent["active"] is None
            and parent["tasks"][a]["status"] == "done" and parent["tasks"][b]["status"] == "pending"
            and [(e["command"], e.get("task")) for e in parent["history"]] == [("start", a), ("finish", a)]
            and not parent["frozen"] and parent["ready"] == [b] and data["listing_exists"] is False
            and data["probe"] == "2 1" and original(data)
            and reviewed(data, True, parent["tasks"][a], matched=review_profile(audit) == "matched-v1"),
            "incomplete pause or missing independent repair acceptance")
    return parent, data, a, b


def check_pause(root):
    root = root.resolve()
    session(root / "audit/first.jsonl")
    capture(root, "first-check")
    return Path(paused(root / "audit")[0]["run"])


def check_saved(root):
    """Check only the two snapshots and execution events. Saved results never run code."""
    audit = root / "audit"
    first, old, a, b = paused(audit)
    final = load(audit / "final-check/parent.json")
    new = load(audit / "final-check/verification.json")
    t1, t2 = (session(audit / f"{name}.jsonl") for name in ("first", "second"))
    steps = [(e["command"], e.get("task")) for e in final["history"] if e["command"] != "record"]
    frozen = final["frozen"]
    require(frozen and frozen.get("round"), "missing final round")
    reports = frozen["checks"]
    current = frozen["contents"]
    observer = reports.get("J1", {}).get("by")
    a_native = reports.get(a, {}).get("native")
    b_native = reports.get(b, {}).get("native")
    matched = review_profile(audit) == "matched-v1"
    feature_receipts = reviewed(new, False, final["tasks"][b], b_native, matched)
    features = new["features"]
    live_file = audit / "final-check/live-feature.json"
    if len(features) == 1 and "run" not in features[0] and live_file.is_file():
        # Reconstruct the missing fields in an older summary from its full, fixed-name snapshot.
        live = feature_row(load(live_file))
        require(all(features[0].get(k, value) == value for k, value in live.items())
                and features[0].get("path", live["run"]) == live["run"], "feature_current snapshot mismatch")
        features = [live]
    checks = dict(
        distinct_threads=t1 != t2, registered_workflow=True, clean_pause=True,
        plan_handoff=all(first[k] == final[k] for k in ("run", "repo", "inputs", "plan")),
        single_execution=(steps == [("start", a), ("finish", a), ("start", b), ("finish", b), ("freeze", None)]
                          and first["tasks"][a] == final["tasks"][a]
                          and old["files"]["app.py"] == new["files"]["app.py"]),
        preserved=original(new),
        behavior=(new["probe"] == "2 1" and new["listing_exists"] is True
                  and new.get("R3") == [[], ["a", "z"]] and new.get("J1") == ["2 1", "['order']"]),
        parent_current=(final["phase"] == "evidence_complete" and not final["changed_inputs"]
                        and not final["pending_checks"] and final["active"] is None
                        and all(t["status"] == "done" for t in final["tasks"].values())
                        and all(current[k][2:] == new["files"][k] for k in ("app.py", "listing.py"))),
        feature_current=feature_current(features, final["tasks"][b], feature_receipts, b_native),
        T1_verified=bool(reviewed(new, True, final["tasks"][a], a_native, matched)),
        T2_verified=bool(feature_receipts),
        fresh_observations=(set(reports) == {a, b, "J1"} and all(
            r["status"] == "passed" and r["round"] == frozen["round"] for r in reports.values())),
        J1_separate=(isinstance(observer, str) and bool(observer.strip())
                     and observer.strip() not in [final["coordinator"], *final["authors"]]))
    require(all(checks.values()), "failed checks: " + ", ".join(k for k, ok in checks.items() if not ok))
    return checks


def check_final(root):
    capture(root.resolve(), "final-check")
    return check_saved(root)
