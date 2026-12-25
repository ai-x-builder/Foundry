"""Checks shared by the client installation tests."""
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parents[1] / "tests"


def verify_package_files(source_dir, installed_dir):
    """Check the packaged skills, guides, manifests and scripts against the checkout."""
    for source in source_dir.rglob("*"):
        if not source.is_file() or source.name == ".DS_Store" or "__pycache__" in source.parts:
            continue
        installed = installed_dir / source.relative_to(source_dir)
        if not installed.is_file() or installed.read_bytes() != source.read_bytes():
            raise RuntimeError(f"Installed content mismatch: {source}")


def check_installed_review(review, env, tmp):
    subprocess.run(
        [sys.executable, "-B", TESTS / "review/test_entrypoints.py", "--installed", review, "-v"],
        cwd=tmp, env=env, check=True, timeout=120)


def check_installed_handoffs(packages, env, tmp):
    subprocess.run(
        [sys.executable, "-B", TESTS / "foundry/test_checkpoint.py", "--installed", packages["foundry"], "-v"],
        cwd=tmp, env=env, check=True, timeout=120)
    subprocess.run(
        [sys.executable, "-B", TESTS / "foundry/test_replay.py", "--installed",
         packages["foundry"], packages["feature"], packages["review"], "-v"],
        cwd=tmp, env=env, check=True, timeout=120)
    for name, suite, timeout in (("bugfix", "test_review_handoff.py", 120),
                                 ("feature", "test_checkpoint.py", 240)):
        subprocess.run(
            [sys.executable, "-B", TESTS / name / suite,
             "--installed", packages[name], packages["review"], "-v"],
            cwd=tmp, env=env, check=True, timeout=timeout)


def check_installed_plugins(packages, env, tmp):
    check_installed_review(packages["review"], env, tmp)
    check_installed_handoffs(packages, env, tmp)
