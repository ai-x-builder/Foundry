"""Common file identities and native evidence bindings for one parent run."""
import hashlib
import json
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


def outside(run, repo):
    require(repo.is_dir(), "expected a project directory")
    for p in (run, *run.parents):
        if p.exists():
            require(not p.samefile(repo), "use a private directory outside the project")


def absolute(value):
    require(value, "supply the required registered entry or absolute directory")
    path = Path(value)
    require(path.is_absolute(), f"expected an absolute path: {value}")
    return path.resolve(strict=True)


def same_directory(left, right):
    """Legacy finish records may spell the same absolute directory differently."""
    return bool(left and right and Path(left).is_absolute() and Path(right).is_absolute()
                and Path(left).resolve() == Path(right).resolve())


def bind_history(path, anchor, verdict, repo, records):
    """Review verified the full history. Pin those same sealed bytes through collection."""
    expected = verdict["receipt_hash"]
    seen = set()
    while True:
        require(path not in seen, "cyclic Review history")
        seen.add(path)
        receipt = decode(capture(path / "verdict.json", records))
        require(receipt.pop("receipt_hash") == expected
                and digest(json.dumps(receipt, sort_keys=True, ensure_ascii=False).encode()) == expected,
                "Review receipt changed during replay")
        for name, fingerprint in receipt["artifacts"].items():
            require(Path(name).name == name and name not in ("", ".", ".."), "invalid Review artifact")
            records[str(path / name)] = fingerprint
        scope = decode(read(path / "scope.json"))
        require(scope["origin"] == "review-workflow" and scope["repo"] == str(repo),
                "Review belongs to another project")
        previous = scope.get("previous")
        if not previous:
            break
        path = absolute(previous["directory"])
        outside(path, repo)
        expected = previous["receipt_hash"]
    require(anchor in seen, "use the saved Review or a --prior continuation")


def native_links(native):
    links = {"review_dir": native.get("review_anchor", native.get("review_dir"))}
    if "feature_run" in native:
        links["feature_run"] = native["feature_run"]
    return links


def check_review_links(repo, prior, current, *, optional=False):
    """Accept an equivalent path or a sealed continuation, never an unrelated Review."""
    old = prior.get("review_dir")
    new = current.get("review_dir")
    if old and (new or not optional) and not same_directory(old, new):
        require(new, "retain original review_dir")
        review = absolute(new)
        outside(review, repo)
        bind_history(review, absolute(old), decode(read(review / "verdict.json")), repo, {})
    if "feature_run" in prior and ("feature_run" in current or not optional):
        require(same_directory(prior["feature_run"], current.get("feature_run")),
                "retain original feature_run")


def verify_review(path, anchor, data, parent, task, child, records):
    verdict = decode(data)
    require(verdict["sealed"] is True and verdict["verdict"] == "passed"
            and verdict["contract_requested"] is True and verdict["contract_reviewed"] is True
            and verdict["acceptance_only"] is False and verdict["acceptance_outcome"]["status"] == "completed"
            and not verdict["missing_lenses"] and not verdict["open"] and not verdict["gaps"],
            "need a current quality and acceptance pass")
    bind_history(path, anchor, verdict, Path(parent["repo"]), records)
    scope = decode(read(path / "scope.json"))
    changes = decode(read(path / "changeset.json"))
    require(all(scope[key] == verdict[key] for key in ("candidate", "acceptance_id")),
            "Review belongs to another assignment")
    require(set(task["items"]) <= set(scope["requirements"]) - set(scope["deferred"])
            and set(child["authors"]) <= set(scope["implementers"]), "Review omitted items or authors")
    if task["owner"] == "bugfix:bugfix-workflow":
        require(verdict["independent_acceptance"] is True
                and verdict["lens_outcomes"]["contract"]["status"] == "completed",
                "repair requires a second independent assessment")
        require(any(parent["inputs"][p] in scope["basis"].values() for p in parent["sources"]),
                "Review needs the original repair source")
    records.update({str(absolute(p)): h for p, h in scope["basis"].items()})
    mode = changes["target"]["mode"]
    require(mode in ("working", "files"), "expected a working tree or file review")
    for name in child["files"]:
        require(name in changes["files"], f"Review omitted {name}")
        target = changes["files"][name]
        require((target[0] if mode == "working" else target) == parent["frozen"]["contents"][name],
                f"Review checked another version of {name}")
    return verdict


def review_result(state, key):
    """Recover native bindings first supplied at replay without altering a child's result."""
    child = state["tasks"][key]["result"]
    for event in reversed(state["history"]):
        check = event.get("previous_round", {}).get("checks", {}).get(key)
        if check and check["status"] == "passed" and check.get("native"):
            return {**native_links(check["native"]), **child}
    return child


def check_native(state, task, observation):
    """Check the binding again at collection, without executing anything from a report."""
    child = review_result(state, task["id"])
    native = observation.get("native")
    if not native and "review_dir" not in child and "feature_run" not in child:
        return
    require(native and observation.get("artifact_hashes"), "need native evidence and artifact hashes")
    review = absolute(native["review_dir"])
    anchor = absolute(child.get("review_dir", native["review_dir"]))
    require(same_directory(native.get("review_anchor", review), anchor), "wrong original review")
    outside(review, Path(state["repo"]))
    required = {}
    verdict = verify_review(review, anchor, read(review / "verdict.json"), state, task, child, required)
    require(native["receipt_hash"] == verdict["receipt_hash"]
            and native["review_candidate"] == verdict["candidate"]
            and native["review_acceptance_id"] == verdict["acceptance_id"], "wrong Review receipt")
    if task["owner"] == "feature:feature-workflow":
        path = absolute(native["feature_run"])
        require(native["delivery_current"] is True and same_directory(path, child.get("feature_run", path)),
                "need matching live Feature evidence")
        feature = decode(capture(path / "state.json", required))
        require(feature["phase"] == "passed" and feature["repo"] == state["repo"]
                and feature["scope"]["candidate"] == native["feature_candidate"]
                and feature["scope"]["acceptance_id"] == native["feature_acceptance_id"]
                and feature["previous_review"] == {"directory": str(review), "receipt_hash": verdict["receipt_hash"]},
                "different Feature assignment")
    require(required.items() <= observation["artifact_hashes"].items(), "missing native evidence")
