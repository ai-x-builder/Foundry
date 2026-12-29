"""Screen a selected local comparison for leads before assigning the code review."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from scope import add_target_arguments, check_location, content_hash, digest, git, relative, select_target

APPLE = (".m", ".mm", ".swift", ".h")
SOURCES = (*APPLE, ".c", ".cc", ".cpp", ".hpp", ".java", ".kt", ".js", ".jsx", ".ts", ".tsx")
# Mask common non-executable spellings while preserving physical line numbers.
NOISE = re.compile(
    r'//[^\n]*|/\*.*?(?:\*/|\Z)|@?"(?:\\.|[^"\\\n])*"|'
    r"'(?:\\.|[^'\\\n])*'|[@#]selector\s*\([^)]*\)", re.S)
UI = re.compile(
    r"\b(?:cellFor(?:Item|Row)At(?:IndexPath)?|layoutSubviews|viewDidLoad|viewWillAppear|"
    r"scrollViewDidScroll|didFinishLaunchingWithOptions|dispatch_get_main_queue|DispatchQueue\.main|"
    r"MainActor|IBAction|onDraw|onBindViewHolder|onCreate)\b")
CALL = re.compile(r"\[\s*[\w.]+\s+\w+|\b\w+\s*\(")
OBJC_DECLARATION = re.compile(r"^\s*[-+]\s*\([^)]*\)\s*\w+[^;{]*")
CHECKS = {
    "wait": re.compile(
        r"\b(?:dispatch_(?:semaphore_wait|group_wait|sync|barrier_sync)|pthread_join|"
        r"Thread\.sleep|runBlocking)\s*[({]|\.\s*(?:sync|wait|join|await)\s*[({]|"
        r"\b(?:waitUntilAllOperationsAreFinished|waitUntilFinished|performChangesAndWait)\s*[\]:(]"),
    "sync-io": re.compile(
        r"\b(?:dataWithContentsOf(?:URL|File)|contentsOfFile|writeToFile|sendSynchronousRequest)\s*:|"
        r"\b(?:Data|String|NSData)\s*\(\s*contentsOf\s*:|"
        r"\b(?:(?:read|write|append)FileSync|readdirSync|readAllBytes|fread|fwrite)\s*\("),
}
PHOTO = {
    "sync-option": re.compile(
        r"(?:\.\s*(?:isSynchronous|synchronous)\s*=(?!=)|\bsetSynchronous\s*:)"
        r"(?!\s*(?:NO|false|0)\s*(?:[;}\]]|$))"),
    "network-option": re.compile(
        r"(?:\.\s*(?:isNetworkAccessAllowed|networkAccessAllowed)\s*=(?!=)|"
        r"\bsetNetworkAccessAllowed\s*:)\s*(?:YES|true|1)\b"),
    "photo-request": re.compile(
        r"\brequestImage(?:Data(?:AndOrientation)?)?ForAsset\s*:|"
        r"\.\s*requestImage(?:Data(?:AndOrientation)?)?\s*\("),
}


def normalize_newlines(source):
    """Use physical lines consistently before and after masking comments."""
    return source.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n")


def changed_lines(previous, current, repo=None):
    """Use Git's minimal edit script, with line IDs in place of private source."""
    offset = 0
    old_end, new_end = len(previous), len(current)
    while offset < min(old_end, new_end) and previous[offset] == current[offset]:
        offset += 1
    while min(old_end, new_end) > offset and previous[old_end - 1] == current[new_end - 1]:
        old_end -= 1
        new_end -= 1
    if offset == old_end or offset == new_end:
        return set(range(offset, new_end))

    # Give equal lines the same token in both versions. Never reread the
    # checkout or put source text in a temporary file or a diagnostic.
    ids = {}
    scratch = Path(os.getenv("TMPDIR") or os.getenv("TEMP") or os.getenv("TMP") or tempfile.gettempdir()).resolve()
    if repo is not None:
        check_location(repo, scratch)
    with tempfile.TemporaryDirectory(prefix="review-lines-", dir=scratch) as directory:
        root = Path(directory)
        for name, lines in (("old", previous[offset:old_end]), ("new", current[offset:new_end])):
            with (root / name).open("w", encoding="ascii", newline="\n") as stream:
                for line in lines:
                    stream.write(f"{ids.setdefault(line, len(ids))}\n")
        try:
            git(root, "diff", "--no-index", "--no-ext-diff", "--no-textconv", "--no-color",
                "--minimal", "--unified=0", "--inter-hunk-context=0", "--", "old", "new")
        except subprocess.CalledProcessError as error:
            # --no-index returns 1 for a successful comparison with differences.
            if error.returncode != 1:
                raise
            hunks = re.findall(rb"^@@ -[0-9,]+ \+([0-9]+)(?:,([0-9]+))? @@", error.output, re.M)
            if hunks:
                return {offset + i for start, count in hunks
                        for i in range(int(start) - 1, int(start) - 1 + int(count or 1))}
    raise ValueError("Git did not report the expected line differences")


def leads(path, before, after, repo=None):
    """Return candidate-side locations. Never infer reachability or a defect."""
    before = normalize_newlines(before)
    after = normalize_newlines(after)
    changed = changed_lines(before.split("\n") if before else [], after.split("\n") if after else [], repo)
    checks = {**CHECKS, **PHOTO} if path.endswith(APPLE) else CHECKS
    code = NOISE.sub(lambda m: " " + "\n" * m[0].count("\n"), after)
    # One reminder per sensitive block catches new calls to unchanged wrappers.
    depth = 0
    entry = None
    for i, line in enumerate(code.split("\n")):
        sensitive = UI.search(line)
        if sensitive and entry is None:
            entry = depth
        if i in changed:
            if entry is not None and (CALL.search(line) or sensitive):
                yield i + 1, "trace-caller"
                entry = None
            body = OBJC_DECLARATION.sub("", line)
            for name, pattern in checks.items():
                if pattern.search(body):
                    yield i + 1, name
        depth += line.count("{") - line.count("}")
        if entry is not None and "}" in line and depth <= entry:
            entry = None


def blob(repo, mode, oid):
    # Never dereference a link or descend into a submodule.
    return git(repo, "cat-file", "blob", oid) if mode.startswith("100") else b""


def revision(repo, header):
    old_mode, new_mode, old, new, _ = header.removeprefix(":").split()
    return blob(repo, old_mode, old), blob(repo, new_mode, new)


def versions(repo, changes, path, working):
    target = changes["target"]
    info = changes["files"][path]
    if target["mode"] == "commit" and target["base"] is None:
        mode, _, oid = info.split()
        yield "head", b"", blob(repo, mode, oid)
        return
    if target["mode"] in ("range", "commit"):
        yield "head", *revision(repo, info)
        return
    before = b""
    if target["mode"] == "working":
        current, staged, *committed = info
        if committed:
            yield "head", *revision(repo, committed[0])
        if staged:
            yield "index", *revision(repo, staged)
        if path not in working:
            return
        if working[path] is not None:
            old_mode, _, old, _, _ = working[path].removeprefix(":").split()
            before = blob(repo, old_mode, old)
    else:
        current = info
    if current.startswith(("f:", "x:")):
        source = repo / relative(repo, path)
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"File changed during screening: {path}")
        data = source.read_bytes()
        if content_hash(data) != current[2:]:
            raise ValueError(f"File changed during screening: {path}")
        yield "working", before, data


def survey(repo, changes, working):
    paths = sorted(p for p in changes["files"] if p.endswith(SOURCES))
    candidates, skipped = [], []
    for path in paths:
        for version, before, after in versions(repo, changes, path, working):
            location = {"file": path, "version": version}
            try:
                old, new = before.decode(), after.decode()
            except UnicodeDecodeError:
                skipped.append(dict(location, reason="non-UTF-8 source"))
                continue
            if "\0" in old or "\0" in new:
                skipped.append(dict(location, reason="binary source"))
                continue
            for line, check in leads(path, old, new, repo):
                candidates.append(dict(location, line=line, check=check))
    return {"candidate": digest(changes), "candidates": candidates, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_target_arguments(parser)
    args = parser.parse_args()
    try:
        repo = args.repo.resolve(strict=True)
        _, changes, _, working = select_target(args, repo)
        print(json.dumps(survey(repo, changes, working), indent=2))
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot screen review target: {error}")


if __name__ == "__main__":
    main()
