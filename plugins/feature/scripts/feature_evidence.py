"""Read the public Review handoff and a separate Feature verifier's observations."""
import hashlib
import json
import stat
from pathlib import Path


ACTIONS = {"correct": "needs_fix", "replan": "needs_replan", "ask": "blocked"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, field):
    require(isinstance(value, str) and value.strip() and value == value.strip(),
            f"expected a nonblank, trimmed {field}")
    return value


def distinct(values, field):
    require(isinstance(values, list), f"{field} must be a list")
    names = [text(item, field) for item in values]
    require(len(set(names)) == len(names), f"duplicate {field}")
    return names


def pairs(items):
    obj = {}
    for key, value in items:
        require(key not in obj, f"duplicate JSON field {key}")
        obj[key] = value
    return obj


def decode(data):
    obj = json.loads(data, object_pairs_hook=pairs)
    require(isinstance(obj, dict), "expected a JSON object")
    json.dumps(obj, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return obj


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False).encode()).hexdigest()


def read_record(path):
    """Bind a decision to the bytes actually read, even if a writer replaces the file."""
    require(path.is_file() and not path.is_symlink(), f"expected regular file: {path}")
    data = path.read_bytes()
    require(data.strip(), f"empty record: {path}")
    return data, hashlib.sha256(data).hexdigest()


def file_hash(path):
    require(path.is_file() and not path.is_symlink(), f"expected regular file: {path}")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def identity(repo, name):
    """Use the same public file representation as local Review targets."""
    path = Path(name)
    require(path.parts and not path.is_absolute() and name == path.as_posix()
            and ".." not in path.parts and ".git" not in name.casefold().split("/"),
            f"expected a relative target file: {name}")
    target = repo / path
    for part in path.parts:
        repo = repo / part
        require(not repo.is_symlink(), f"declare the real file or use manual checks: {name}")
    try:
        mode = target.stat().st_mode
    except FileNotFoundError:
        return "absent"
    return ("x:" if mode & stat.S_IXUSR else "f:") + file_hash(target)


def require_scope(record, scope, label):
    for key in ("candidate", "acceptance_id"):
        require(record[key] == scope[key], f"{label} {key} mismatch")


def runtime(report, scope):
    require_scope(report, scope, "verification")
    verifier = text(report["verifier"], "verifier")
    checks = report["checks"]
    coverage = report["coverage"]
    require(set(checks) == set(scope["checks"]), "verification checks differ from assignment")
    require(set(coverage) == set(scope["requirements"]), "verification requirements differ from assignment")
    gaps = report.get("gaps", {})
    resolved = report.get("resolved", {})
    require(isinstance(gaps, dict) and isinstance(resolved, dict), "gaps and resolved must be objects")
    prior = scope["prior_gaps"]
    require(set(resolved) <= set(prior) and not set(resolved).intersection(gaps),
            "invalid verification gap disposition")
    for key, value in resolved.items():
        text(value, f"closure evidence for {key}")
    pending = {key: value for key, value in prior.items() if key not in resolved}
    for key, value in gaps.items():
        pending[text(key, "gap ID")] = text(value, "gap")
    issues = {"gaps": "needs_evidence"} if pending else {}
    for name, row in checks.items():
        text(row["evidence"], f"check evidence for {name}")
        status = row["status"]
        require(status in ("passed", "failed", "blocked", "unverified"), f"invalid check {name}")
        if status == "failed":
            issues["check/" + name] = "blocked" if name == "workspace" else "needs_fix"
        elif status != "passed":
            issues["check/" + name] = "blocked" if status == "blocked" else "needs_evidence"
    for key, row in coverage.items():
        text(row["evidence"], f"coverage evidence for {key}")
        status = row["status"]
        if key in scope["deferred"]:
            require(status == "deferred" and all(row[k] == v for k, v in scope["deferred"][key].items()),
                    f"deferral mismatch for {key}")
        elif status == "unmet":
            issues["requirement/" + key] = ACTIONS[row["action"]]
        elif status == "unverified":
            issues["requirement/" + key] = "needs_evidence"
        else:
            require(status == "met", f"invalid coverage for {key}")
    return verifier, issues, pending


def check_roles(review, findings, result, scope, verifier):
    reviewers = {name.strip() for name in [*findings["reviewers"].values(), findings["synthesizer"],
                                          *result["voters"]]}
    implementers = {name.strip() for name in review["implementers"]}
    assessor = scope["simplification"].get("by")
    require(set(scope["implementers"]) <= implementers, "Review omitted implementers")
    require(not reviewers.intersection(implementers), "Review must be independent of implementation")
    require(verifier not in reviewers | implementers | {assessor}, "verification must be independent")
    require(assessor not in reviewers | implementers, "simplification must be independent")


def read_review(directory, verified, assignment, scope, verifier):
    """Review performs --verify. Match that output to this assignment without importing its code."""
    path = directory / "verdict.json"
    data, fingerprint = read_record(path)
    result = decode(data)
    require(verified == result and result["sealed"] is True, "expected verified, sealed Review output")
    require(result["receipt_hash"] == digest({k: v for k, v in result.items() if k != "receipt_hash"}),
            "invalid Review receipt")
    hashes = {str(path): fingerprint}
    artifacts = result["artifacts"]
    records = {"scope.json", "changeset.json", "findings.json"}
    require((records | {"review.md"}) <= artifacts.keys(), "missing Review artifacts")
    documents = {}
    for name, expected in artifacts.items():
        require(Path(name).name == name and name not in ("", ".", ".."), "invalid artifact path")
        item = directory / name
        if name in records:
            data, hashes[str(item)] = read_record(item)
            documents[name] = decode(data)
        else:
            hashes[str(item)] = file_hash(item)
        require(hashes[str(item)] == expected, f"Review artifact changed: {name}")
    review = documents["scope.json"]
    changes = documents["changeset.json"]
    findings = documents["findings.json"]
    require_scope(result, review, "Review verdict")
    require_scope(findings, review, "Review findings")
    require(review["origin"] == "review-workflow" and review["repo"] == scope["repo"],
            "Review must own a local round on the assigned target")
    # Review preserves absolute source spellings. Compare resolved paths as well
    # as content, e.g. when a temporary directory is reached via /var on macOS.
    sources = {(str(Path(path).resolve(strict=True)), value) for path, value in review["basis"].items()}
    require((str(assignment), file_hash(assignment)) in sources,
            "Review did not include this Feature assignment as a source")
    require(scope["sources"].items() <= sources, "Review omitted an original source")
    require(set(review["requirements"]) == set(scope["requirements"])
            and set(review["deferred"]) == set(scope["deferred"]), "Review requirements mismatch")
    check_roles(review, findings, result, scope, verifier)
    require(result["contract_requested"] is True and result["acceptance_only"] is False
            and review["lenses"], "request quality and acceptance together")
    require(not scope["ux"] or "ux" in review["lenses"], "Review must include UX")
    require(not scope["second"] or result["independent_acceptance"] is True,
            "missing second acceptance assessment")
    if scope["previous_review"]:
        require(review.get("previous") == scope["previous_review"], "missing or different prior Review")
    mode = changes["target"]["mode"]
    require(mode in ("working", "files"), "use a working-tree or explicit-file Review")
    for name in scope["files"]:
        require(name in changes["files"], f"Review omitted {name}")
        value = changes["files"][name]
        observed = value[0] if mode == "working" else value
        require(observed == scope["contents"][name], f"Review contents differ for {name}")
    verdict = result["verdict"]
    require(verdict in ("passed", "blocked", "needs_fix", "needs_replan", "needs_evidence"),
            "unknown Review decision")
    # An authorized deferral can still be blocked by this change or lack evidence.
    for key, record in scope["deferred"].items():
        row = findings["coverage"].get(key, {})
        if verdict == "passed" or row.get("status") == "deferred":
            require(row.get("status") == "deferred" and all(row.get(k) == v for k, v in record.items()),
                    f"Review deferral mismatch for {key}")
    if verdict == "passed":
        require(result["contract_reviewed"] is True and result["acceptance_outcome"]["status"] == "completed"
                and not result["missing_lenses"] and not result["open"] and not result["gaps"],
                "incomplete Review cannot pass")
        for key in set(scope["requirements"]) - scope["deferred"].keys():
            require(findings["coverage"][key]["status"] == "met", f"incomplete Review for {key}")
    return hashes


def decide(verified, observations, prior):
    """Carry repairs only while their check, requirement or Review ID is still open."""
    issues = dict(observations)
    # Old checkpoints cannot reliably identify which runtime rows originally failed.
    if "legacy" in prior and any(key not in ("gaps", "check/workspace") for key in observations):
        issues["legacy"] = prior["legacy"]
    for finding in verified["open"]:
        issues["review/" + finding["id"]] = ACTIONS[finding["action"]]
    failures = {}
    for key, action in issues.items():
        # Asking a question or lacking proof does not close a confirmed failure.
        if "needs_replan" in (action, prior.get(key)):
            failures[key] = "needs_replan"
        elif "needs_fix" in (action, prior.get(key)):
            failures[key] = "needs_fix"
    actions = {verified["verdict"], *issues.values(), *failures.values()}
    phase = next(p for p in ("blocked", "needs_replan", "needs_fix", "needs_evidence", "passed")
                 if p in actions)
    return phase, sorted(actions), failures
