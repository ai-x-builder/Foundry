"""Suggest local review targets without creating a round or choosing for the user."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from scope import check_checkout_root, git, working_paths


def suggested_bases(repo, head):
    # Preserve Git's recency order within each priority group. Use full names
    # throughout so refs/heads/origin/main cannot replace refs/remotes/origin/main.
    rows = git(repo, "for-each-ref", "--sort=refname", "--sort=-committerdate",
               "--format=%(refname)%00%(symref)%00%(objectname)%00%(objecttype)",
               "refs/heads", "refs/remotes")
    defaults = {}
    branches = []
    for row in rows.splitlines():
        ref, target, tip, kind = row.decode().split("\0")
        if target:
            if ref.startswith("refs/remotes/") and ref.endswith("/HEAD"):
                defaults[target] = 0 if ref == "refs/remotes/origin/HEAD" else 1
        elif kind == "commit" and tip != head:
            branches.append((ref, tip))
    branches.sort(key=lambda entry: defaults.get(entry[0], 2))

    # Bound history walks even when a large checkout has no useful comparison.
    # Equal trees also catch reverted changes with distinct commit IDs.
    choices = []
    comparable = {}
    for ref, tip in branches:
        if tip not in comparable:
            if len(comparable) >= 12:
                break
            try:
                base = git(repo, "merge-base", tip, head).decode().strip()
            except subprocess.CalledProcessError as error:
                if error.returncode != 1:
                    raise
                comparable[tip] = False
                continue
            trees = git(repo, "rev-parse", f"{base}^{{tree}}", f"{head}^{{tree}}").splitlines()
            comparable[tip] = trees[0] != trees[1]
        if comparable[tip]:
            choices.append({"ref": ref, "tip": tip})
            if len(choices) == 3:
                break
    return choices


def options(repo):
    check_checkout_root(repo)
    branch = git(repo, "branch", "--show-current").decode().rstrip("\n")
    result = {"branch": branch or None, "head": None, "working_files": None, "bases": []}
    try:
        head = git(repo, "rev-parse", "--verify", "--quiet", "HEAD^{commit}").decode().strip()
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
        result["working_error"] = "No HEAD commit available. Ask for explicit files or directories."
        return result
    result["head"] = head
    try:
        staged, working = working_paths(repo, head)
        result["working_files"] = len(staged.keys() | working.keys())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        # Hidden edits or a required conversion filter need not block a committed range.
        result["working_error"] = str(error)
    try:
        result["bases"] = suggested_bases(repo, head)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        result["bases_error"] = str(error)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Git checkout root")
    args = parser.parse_args()
    try:
        print(json.dumps(options(args.repo.resolve(strict=True)), indent=2))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot list review targets: {error}")


if __name__ == "__main__":
    main()
