"""Freeze one local, read-only review. Delivery-owned scopes are never rewritten."""
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

from review_policy import (
    BALLOT_VERSION, LENSES, RETIRED_LENSES, REVIEW_SCHEMA, assignments, risk_assignments, workflow,
)
from evidence import (
    ReviewInputs,
    check_receipt,
    content_hash,
    digest,
    evaluate,
    file_hash,
    lens_hashes,
    merge_sources,
    normalized_hash,
    read_object,
    report_text,
    string_list,
    text,
)


def git(repo, *args, stdin=None):
    """Run local plumbing against the selected checkout, including its own linked-worktree index."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_TRACE") and k not in {
        "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_PREFIX", "GIT_NAMESPACE",
        "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SHALLOW_FILE", "GIT_GRAFT_FILE",
        "GIT_IMPLICIT_WORK_TREE", "GIT_REPLACE_REF_BASE", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS",
        "GIT_CONFIG_COUNT", "GIT_QUARANTINE_PATH",
    }}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0",
               GIT_TRACE2="0", GIT_TRACE2_EVENT="0", GIT_TRACE2_PERF="0")
    cmd = ["git", "--no-optional-locks", "--no-replace-objects", "-C", str(repo),
           "-c", "core.fsmonitor=false", "-c", "core.warnAmbiguousRefs=true"]
    if args[0] in ("status", "diff") and "--cached" not in args:
        # A worktree comparison may run a clean/process driver even with --no-ext-diff.
        # Disable those programs and require the conversion, so Git stops instead
        # of silently comparing unconverted content. This also applies in submodules.
        drivers = conversion_drivers(repo)
        for driver in drivers:
            for key, value in (("clean", ""), ("process", ""), ("required", "true")):
                cmd.extend(["-c", f"{driver}.{key}={value}"])
        try:
            return subprocess.check_output([*cmd, *args], env=env, input=stdin)
        except subprocess.CalledProcessError as error:
            if drivers:
                raise ValueError(f"Git comparison failed with external filters disabled; "
                                 f"use explicit files or an isolated checkout: {error}") from error
            raise
    return subprocess.check_output([*cmd, *args], env=env, input=stdin)


def conversion_drivers(repo):
    keys = git(repo, "config", "--name-only", "--null", "--list").split(b"\0")
    drivers = {os.fsdecode(key.rsplit(b".", 1)[0]) for key in keys
               if key.startswith(b"filter.") and key.endswith((b".clean", b".process"))}
    if any("=" in name or "\n" in name for name in drivers):
        raise ValueError("cannot safely disable this external conversion driver")
    for info in git(repo, "ls-files", "--stage", "-z").split(b"\0"):
        if info.startswith(b"160000 "):
            child = repo / relative(repo, os.fsdecode(info.split(b"\t", 1)[1]))
            if not child.is_symlink() and (child / ".git").exists():
                drivers.update(conversion_drivers(child))
    return drivers


def ref_name(ref):
    """The revision name before Git's ancestry and peeling operators."""
    return re.split(r"[~^]", ref, maxsplit=1)[0]


def range_uses_head(selector):
    return selector["mode"] == "range" and any(
        ref_name(selector[key]) in ("HEAD", "@") for key in ("ref", "base_ref")
    )


def qualified_ref(repo, ref):
    if not ref.strip() or ref != ref.strip():
        raise ValueError("expected a nonempty Git reference without surrounding spaces")
    # Resolve the name before applying ancestry operators. Git can return success
    # and a tag's SHA for an ambiguous short name. Its symbolic answer is empty.
    name = ref_name(ref)
    if not name or name.startswith("-") or ":" in name or ".." in name:
        raise ValueError(f"expected one Git revision: {ref!r}")
    if name not in ("HEAD", "@"):
        full = git(repo, "rev-parse", "--verify", "--symbolic-full-name",
                   "--end-of-options", name).decode().strip()
        hexadecimal = re.fullmatch(r"[0-9a-fA-F]{4,64}", name)
        if hexadecimal:
            matches = git(repo, "for-each-ref", "--format=%(refname)",
                          *(f"refs/{prefix}{name}" for prefix in ("", "heads/", "tags/", "remotes/")))
            if matches and (not full or git(repo, "rev-parse", f"--disambiguate={name}").strip()):
                raise ValueError(f"ambiguous Git reference {name!r}; qualify the revision")
        if not full and not hexadecimal:
            raise ValueError(f"ambiguous Git reference {name!r}; supply a full ref or object ID")
        if full:
            ref = full + ref[len(name):]
    return ref


def commit(repo, ref, expected=None):
    qualified = qualified_ref(repo, ref)
    if expected is not None and expected != qualified:
        raise ValueError("Git ref namespace changed; start a full review")
    return git(repo, "rev-parse", "--verify", "--end-of-options", f"{qualified}^{{commit}}").decode().strip()


def _contains_git(root, parts):
    """A differently cased entry may be a distinct file on this volume."""
    for index, part in enumerate(parts):
        if part == ".git":
            return True
        if part.casefold() == ".git":
            entry = root.joinpath(*parts[:index + 1])
            try:
                if os.path.samestat(entry.lstat(), entry.with_name(".git").lstat()):
                    return True
            except (FileNotFoundError, NotADirectoryError):
                pass
    return False


def relative(repo, name):
    path = Path(name)
    if not path.parts or path.is_absolute() or ".." in path.parts or _contains_git(repo, path.parts):
        raise ValueError(f"use a relative project path: {name!r}")
    parent = (repo / path).parent.resolve()
    if not parent.is_relative_to(repo) or _contains_git(repo, parent.relative_to(repo).parts):
        raise ValueError(f"path escapes the project: {name!r}")
    return path.as_posix()


def identity(repo, name):
    path = repo / relative(repo, name)
    try:
        mode = path.lstat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        return "absent"
    if stat.S_ISLNK(mode):
        return "link:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
    if stat.S_ISREG(mode):
        return ("x:" if mode & stat.S_IXUSR else "f:") + file_hash(path)
    if stat.S_ISDIR(mode) and (path / ".git").exists():
        if git(path, "status", "--porcelain", "-z", "--untracked-files=all"):
            raise ValueError(f"review the dirty submodule separately: {name}")
        return "git:" + commit(path, "HEAD")
    if stat.S_ISDIR(mode):
        return "directory"  # A tracked file became a directory; Git separately lists its children.
    raise ValueError(f"unsupported file: {name}")


def selected_files(repo, roots):
    files = {}
    for name in roots:
        path = repo / relative(repo, name)
        if path.is_symlink() or not path.is_dir():
            files[name] = identity(repo, name)
            continue
        # Do not follow links while enumerating a directory or read Git metadata.
        pending = [path]
        while pending:
            for child in pending.pop().iterdir():
                if _contains_git(child.parent, (child.name,)):
                    continue
                if not child.is_symlink() and child.is_dir():
                    pending.append(child)
                else:
                    key = child.relative_to(repo).as_posix()
                    files[key] = identity(repo, key)
    return files


def raw_paths(repo, *args):
    raw = git(repo, *args, "--raw", "--no-abbrev", "--no-renames", "--no-ext-diff",
              "--no-textconv", "--ignore-submodules=none", "-z", "--")
    rows = raw.split(b"\0")
    if rows.pop() or len(rows) % 2:
        raise ValueError("invalid Git raw diff")
    return {os.fsdecode(name): header.decode("ascii") for header, name in zip(rows[::2], rows[1::2])}


def first_parent(repo, head):
    # rev-list hides the parent at a shallow boundary, which looks like a root.
    header = git(repo, "cat-file", "commit", head).split(b"\n\n", 1)[0]
    for line in header.splitlines():
        if line.startswith(b"parent "):
            return line.split()[1].decode("ascii")
    return None


def check_worktree_index(repo):
    """Git diff can skip flagged paths. Prove equality without refreshing the user's index."""
    skipped = []
    for row in git(repo, "ls-files", "--stage", "-v", "-z").split(b"\0"):
        if row.startswith((b"M ", b"m ")):
            raise ValueError("unmerged paths in working copy")
        # -v lowercases assume-unchanged entries. S/s means skip-worktree.
        if not row.startswith((b"h ", b"S ", b"s ", b"H 160000 ")):
            continue
        header, raw_name = row.split(b"\t", 1)
        tag, mode, oid, _ = header.split()
        name = relative(repo, os.fsdecode(raw_name))
        path = repo / name
        if tag == b"H":  # A checked-out submodule has an independent index.
            if not path.is_symlink() and (path / ".git").exists():
                check_worktree_index(path)
            continue
        try:
            actual = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            if tag.upper() == b"S":
                skipped.append(raw_name)
                continue
        else:
            expected_mode = b"100755" if actual & stat.S_IXUSR else b"100644"
            if (stat.S_ISREG(actual) and mode == expected_mode
                    and git(repo, "hash-object", "--no-filters", "--", name).strip() == oid):
                continue
        flag = "assume-unchanged" if tag == b"h" else "skip-worktree"
        raise ValueError(f"{flag} may hide working changes at {path}; review an isolated checkout")

    if not skipped:
        return
    # A manually set skip-worktree bit can hide a deletion inside the sparse cone.
    # Ask Git about all absent paths together, including non-cone patterns.
    if git(repo, "config", "--bool", "--default=false", "--get", "core.sparseCheckout").strip() == b"true":
        try:
            matched = git(repo, "sparse-checkout", "check-rules", "-z", stdin=b"\0".join(skipped) + b"\0")
        except subprocess.CalledProcessError as error:
            raise ValueError("cannot verify skip-worktree paths with sparse-checkout check-rules; "
                             "review an isolated checkout") from error
        if not matched:
            return
        skipped = matched.split(b"\0", 1)
    raise ValueError(f"skip-worktree may hide a deletion at {os.fsdecode(skipped[0])}; review an isolated checkout")


def check_checkout_root(repo):
    top = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel")).rstrip("\n")).resolve()
    if repo != top:
        raise ValueError(f"select the Git checkout root: {top}")


def working_paths(repo, head):
    """Count or snapshot the same paths even when a working edit cancels a staged edit."""
    check_worktree_index(repo)
    staged = raw_paths(repo, "diff", "--cached", head)
    names = set(raw_paths(repo, "diff")) | set(staged)
    names.update(os.fsdecode(x) for x in git(
        repo, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0") if x)
    return names, staged


def snapshot(repo, selector):
    mode = selector["mode"]
    if mode == "files":
        return {"target": selector, "files": selected_files(repo, selector["roots"])}
    check_checkout_root(repo)
    references = selector.get("references", {})
    head = commit(repo, selector.get("ref", "HEAD"), references.get("ref"))
    target = dict(selector, head=head)
    target.pop("anchor", None)
    if mode == "commit":
        base = selector["anchor"] if "anchor" in selector else first_parent(repo, head)
        target["base"] = base
        if base is None:
            entries = git(repo, "ls-tree", "-r", "-z", head).split(b"\0")
            files = {os.fsdecode(name): info.decode("ascii")
                     for info, name in (row.split(b"\t", 1) for row in entries if row)}
        else:
            files = raw_paths(repo, "diff", base, head)
    else:
        base = selector.get("anchor", head)
        if selector.get("base_ref"):
            tip = commit(repo, selector["base_ref"], references.get("base_ref"))
            base = git(repo, "merge-base", tip, head).decode().strip()
        target["base"] = base
        if mode == "range":
            if "head_branch" in selector:
                target["head_branch"] = git(repo, "branch", "--show-current").decode().rstrip("\n")
                if target["head_branch"] != selector["head_branch"]:
                    raise ValueError("HEAD switched branches; start a full review")
            files = raw_paths(repo, "diff", base, head)
        else:
            target["branch"] = git(repo, "branch", "--show-current").decode().rstrip("\n")
            names, staged = working_paths(repo, head)
            committed = raw_paths(repo, "diff", base, head) if base != head else {}
            names.update(committed)
            files = {name: [identity(repo, name), staged.get(name)] for name in sorted(names)}
            for name, change in committed.items():
                files[name].append(change)
    return {"target": target, "files": files}


def source_hashes(paths):
    result = {}
    for name in paths:
        path = Path(name)
        if not path.is_file():
            raise ValueError(f"missing source: {path}")
        result[str(path)] = file_hash(path, require_content=True)
    return result


def _inside(directory, root):
    """Check existing ancestors by identity even if the output path does not exist yet."""
    boundary = root.stat()
    for path in (directory, *directory.parents):
        try:
            if os.path.samestat(path.stat(), boundary):
                return True
        except FileNotFoundError:
            continue
    return False


def check_location(repo, directory):
    project = next((p for p in (repo, *repo.parents) if (p / ".git").exists()), repo)
    if not repo.is_dir() or _inside(directory, project):
        raise ValueError("use a project root and a separate external review directory")
    if _contains_git(project, repo.relative_to(project).parts):
        raise ValueError("select a review root outside Git metadata")
    # Linked worktrees and --separate-git-dir may keep metadata outside the checkout.
    if (project / ".git").is_file() or (project / ".git").is_symlink():
        for flag in ("--absolute-git-dir", "--git-common-dir"):
            metadata = os.fsdecode(git(project, "rev-parse", flag)).rstrip("\n")
            if _inside(directory, (project / metadata).resolve()):
                raise ValueError("keep review artifacts outside Git metadata")


def require_ref_identities(selector):
    """An older unqualified name cannot prove which namespace the author reviewed."""
    if range_uses_head(selector) and not isinstance(selector.get("head_branch"), str):
        raise ValueError("legacy HEAD range has no frozen branch; start a full review")
    for key in ("ref", "base_ref"):
        ref = selector.get(key)
        if not ref or key in selector.get("references", {}):
            continue
        name = ref_name(ref)
        if name in ("HEAD", "@") or name.startswith("refs/") or re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", name):
            continue
        raise ValueError(f"legacy short ref {ref!r} has no frozen namespace; start a full review with a qualified ref")


def check_scope(directory, scope, changes=None):
    """Validate both the pinned target and its live inputs before judging this round."""
    expected = dict(scope)
    key = expected.pop("acceptance_id")
    if key != digest([str(directory.resolve()), expected]):
        raise ValueError("scope changed; create a fresh round")
    require_ref_identities(scope["selector"])
    repo = Path(scope["repo"])
    check_location(repo, directory.resolve())
    if changes is None:
        changes = read_object(directory / "changeset.json")
    if digest(changes) != scope["changeset_hash"]:
        raise ValueError("changeset changed")
    if scope["candidate"] != digest(snapshot(repo, scope["selector"])):
        raise ValueError("reviewed content or ref moved; create a fresh round")
    if scope["basis"] != source_hashes(scope["basis"]):
        raise ValueError("acceptance source changed; create a fresh round")
    if "previous" in scope:
        path = Path(scope["previous"]["directory"])
        if sealed_review(path)["receipt_hash"] != scope["previous"]["receipt_hash"]:
            raise ValueError("prior report changed")


def read_round(directory):
    receipt = directory / "verdict.json"
    markdown = directory / "review.md"
    if any(not p.is_file() or p.is_symlink() for p in (receipt, markdown)):
        raise ValueError("incomplete seal: review.md and verdict.json must both be present")
    record = read_object(receipt)
    content = dict(record)
    if content.pop("receipt_hash") != digest(content):
        raise ValueError("inconsistent prior verdict")
    inputs = ReviewInputs(directory)
    scope = inputs.scope
    if scope.get("origin") != "review-workflow":
        raise ValueError("expected a standalone review")
    check_receipt(scope, record, "verdict")
    require_ref_identities(scope["selector"])
    body = markdown.read_bytes()
    actual = dict(inputs.hashes)
    actual["review.md"] = content_hash(body)
    if actual != record["artifacts"]:
        raise ValueError("sealed evidence set or content changed")
    # Hash equality alone cannot detect a past seal which combined an old
    # decision with updated evidence. Re-evaluate the frozen inputs only.
    legacy = scope.get("ballot_version") == 3 and "ballot_version" not in record
    expected = evaluate(inputs, replay=True, archived_v3=legacy)
    if any(record.get(k) != value for k, value in expected.items()):
        raise ValueError("stored verdict does not match the archived evidence")
    hashes = lens_hashes(actual)
    hashes.add(content_hash(report_text(body).encode("utf-8")))
    hashes.update(normalized_hash(data) for name, data in inputs.files.items() if name.endswith(".md"))
    return record, scope.get("previous"), hashes


def review_history(directory):
    """Rebuild open provenance from verified receipts, including rounds from older clients."""
    seen = {directory.resolve()}
    latest, previous, hashes = read_round(directory)
    sources = merge_sources({}, latest["open"])
    continuous = set(sources)
    while previous:
        path = Path(previous["directory"]).resolve(strict=True)
        if path in seen:
            raise ValueError("cyclic review history")
        seen.add(path)
        record, parent, older_hashes = read_round(path)
        if record["receipt_hash"] != previous["receipt_hash"]:
            raise ValueError("prior report changed")
        hashes.update(older_hashes)
        # An ID may have been closed and subsequently reopened for a different reason.
        ongoing = [p for p in record["open"] if p["id"] in continuous]
        continuous = {p["id"] for p in ongoing}
        sources = merge_sources(sources, ongoing)
        previous = parent
    return latest, sources, hashes


def sealed_review(directory):
    return review_history(directory)[0]


def selector_for(args, repo):
    for name in ("head", "base", "commit"):
        value = getattr(args, name)
        if value is not None and not value.strip():
            raise ValueError(f"--{name} cannot be empty")
    if args.head is not None:
        if args.base is None:
            raise ValueError("provide --base together with --head")
        target = {"mode": "range", "ref": args.head, "base_ref": args.base}
        if range_uses_head(target):
            target["head_branch"] = git(repo, "branch", "--show-current").decode().rstrip("\n")
        return target
    if args.base is not None and (args.files or args.commit is not None):
        raise ValueError("--base applies only to the working tree or --head")
    if args.commit is not None:
        return {"mode": "commit", "ref": args.commit}
    if args.files:
        return {"mode": "files", "roots": sorted({relative(repo, name) for name in args.files})}
    return {"mode": "working", "base_ref": args.base}


def prepare(args):
    repo = args.repo.resolve(strict=True)
    directory = args.directory.resolve()
    check_location(repo, directory)
    if directory.exists() and any(directory.iterdir()):
        raise ValueError("use a new empty directory for each review")
    if directory.exists() and os.name == "posix" and directory.stat().st_mode & 0o077:
        raise ValueError("provide a private review directory (0700) or let scope.py create it")
    selector = selector_for(args, repo)
    refs = {key: qualified_ref(repo, selector[key]) for key in ("ref", "base_ref") if selector.get(key)}
    if refs:
        selector["references"] = refs
    if args.prior:
        previous = args.prior.resolve(strict=True)
        if previous.is_file() and previous.name in ("review.md", "verdict.json"):
            previous = previous.parent
        verdict, prior_sources, prior_hashes = review_history(previous)
        old = read_object(previous / "scope.json")
        before = read_object(previous / "changeset.json")
        initial = before["target"]
        if repo != Path(old["repo"]) or any(initial.get(k) != selector.get(k)
                                            for k in ("mode", "base_ref", "roots")):
            raise ValueError("prior report targets a different review; start a full review")
        if selector["mode"] == "range" and initial["ref"] != selector["ref"] and not all(
                re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", ref)
                for ref in (initial["ref"], selector["ref"])):
            raise ValueError("named review target changed; start a full review")
        if "head_branch" in initial and initial["head_branch"] != selector.get("head_branch"):
            raise ValueError("review target branch changed; start a full review")
        for key, original in initial.get("references", {}).items():
            if selector.get(key) == initial.get(key) and refs.get(key) != original:
                raise ValueError("Git ref namespace changed; start a full review")
        # Keep the original baseline when corrections were committed between rounds.
        if selector["mode"] in ("commit", "working") and not selector.get("base_ref"):
            selector["anchor"] = initial["base"]
    changes = snapshot(repo, selector)
    items = string_list(args.items, "items")
    sources = source_hashes(os.path.abspath(p) for p in args.source)
    if bool(items) != bool(sources):
        raise ValueError("provide both --items and --source for a contract review")
    deferred = string_list(args.defer, "deferred")
    if not set(deferred).issubset(items):
        raise ValueError("defer only explicitly assigned requirements")
    selected = string_list(args.lenses, "lenses")
    risks = risk_assignments(args.risk, LENSES)
    independent = args.independent_acceptance
    if args.prior:
        if args.acceptance_only and not (workflow(old) and old["acceptance_only"]):
            raise ValueError("a continuation cannot discard domain reviews for acceptance-only")
        independent = independent or "contract" in assignments(old, replay=True)
        # A changed route cannot erase an unfinished probe. A new owner must
        # check the same risk against the new candidate.
        for risk, check in verdict.get("risk_coverage", {}).items():
            if check["status"] == "unverified":
                risks.setdefault(risk, check["lens"])
    owners = string_list(args.by, "implementers")
    scope = {"origin": "review-workflow", "repo": str(repo), "selector": selector,
             "ballot_version": BALLOT_VERSION, "review_schema": REVIEW_SCHEMA, "risks": risks,
             "acceptance_only": args.acceptance_only, "independent_acceptance": independent,
             "candidate": digest(changes), "basis": sources, "requirements": items, "deferred": deferred,
             "lenses": selected, "reason": text(args.reason, "routing reason"),
             "implementers": owners, "prior": [], "round": 1}
    if args.prior:
        target = changes["target"]
        if initial.get("branch") != target.get("branch"):
            raise ValueError("working branch changed; start a full review")
        if "head" in target:
            git(repo, "merge-base", "--is-ancestor", initial["head"], target["head"])
        if not set(old["requirements"]).issubset(items):
            raise ValueError("a continuation must account for all earlier requirements")
        required = [name for name in verdict["required_lenses"] if name in LENSES]
        if not args.acceptance_only and old.get("acceptance_only"):
            required.append("code")
        required.extend(name for group in prior_sources.values() for name in group if name in LENSES)
        if (sources != old["basis"] or initial.get("base") != target.get("base")
                or items != old["requirements"] or set(deferred) != set(old["deferred"])):
            required = [name for name in old["lenses"] if name in LENSES] + required
            changes["full_recheck"] = True
            for risk, lens in old.get("risks", {}).items():
                risks.setdefault(risk, lens)
        prior_gaps = dict(verdict.get("pending_gaps", {}))
        for lens in RETIRED_LENSES:
            if lens in verdict["missing_lenses"]:
                reason = verdict.get("lens_outcomes", {}).get(lens, {}).get("reason", "Missing evidence")
                gap = f"Recheck unfinished {lens} review from round {old['round']}: {reason}"
                prior_gaps["gap/" + digest(gap)[:16]] = gap
        scope.update(round=old["round"] + 1, prior=[p["id"] for p in verdict["open"]],
                     prior_sources=prior_sources, prior_lens_hashes=sorted(prior_hashes),
                     protected=sorted(key for key, group in prior_sources.items() if "contract" in group),
                     prior_gaps=prior_gaps,
                     previous={"directory": str(previous), "receipt_hash": verdict["receipt_hash"]},
                     lenses=list(dict.fromkeys([*selected, *required])),
                     implementers=list(dict.fromkeys([*old["implementers"], *owners])))
        changes["delta"] = sorted(p for p in before["files"].keys() | changes["files"].keys()
                                  if before["files"].get(p) != changes["files"].get(p))
        changes["cursor"] = initial.get("head")
    elif not changes["files"] or "absent" in changes["files"].values():
        raise ValueError("no changes or files in the requested scope")
    for risk, lens in risks.items():
        if lens not in LENSES:
            raise ValueError(f"reassign the legacy risk with --risk {risk} LENS to a domain specialist")
        if lens not in scope["lenses"]:
            scope["lenses"].append(lens)
    assignments(scope)
    scope["changeset_hash"] = digest(changes)
    scope["acceptance_id"] = digest([str(directory), scope])
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    for name, value in (("changeset.json", changes), ("scope.json", scope)):
        with (directory / name).open("x", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=True, indent=2)
            stream.write("\n")
    return scope


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new round directory outside the project")
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", help="merge-base reference for a branch or working review")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--head", help="committed branch or revision, excluding local edits")
    target.add_argument("--commit", help="one commit against its first parent")
    target.add_argument("--files", nargs="+", help="explicit files or directories, including non-Git projects")
    route = parser.add_mutually_exclusive_group(required=True)
    route.add_argument("--lenses", nargs="+", default=[], metavar="LENS",
                       help=f"choose domain reviews from {', '.join(LENSES)}")
    route.add_argument("--acceptance-only", action="store_true",
                       help="check original requirements without a domain review")
    parser.add_argument("--independent-acceptance", action="store_true",
                        help="also require a separate reviewer's acceptance report and receipt")
    parser.add_argument("--reason", required=True, help="why these lenses cover the actual risks")
    parser.add_argument("--risk", action="append", nargs=2, metavar=("RISK", "LENS"), default=[],
                        help="assign an engaged risk to a specialist; repeat for each risk")
    parser.add_argument("--items", nargs="+", default=[])
    parser.add_argument("--source", type=Path, action="append", default=[])
    parser.add_argument("--by", action="append", default=[], help="actual implementer; repeat for coauthors")
    parser.add_argument("--defer", nargs="+", default=[])
    parser.add_argument("--prior", type=Path)
    try:
        print(json.dumps(prepare(parser.parse_args()), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot prepare review: {error}")


if __name__ == "__main__":
    main()
