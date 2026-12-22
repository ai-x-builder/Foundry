"""Isolated CLI fixtures. Git and the actual scripts run without a remote."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "plugins" / "review"
SCRIPTS = ROOT / "scripts"


def write(file, data):
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False)
    file.write_text(data + "\n", encoding="utf-8")


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


class ReviewCase(unittest.TestCase):
    scripts = SCRIPTS

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="review-workflow-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
        self.git("init", "-q", "-b", "base")
        self.git("config", "user.name", "Review fixture")
        self.git("config", "user.email", "sample@example.invalid")
        write(self.repo / "app.py", "print(0)")
        write(self.repo / "other.txt", "keep")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.start = self.git("rev-parse", "HEAD")
        self.git("checkout", "-qb", "topic")
        write(self.repo / "app.py", "print(1)")
        self.source = self.root / "request.md"
        write(self.source, "R1: output must be 1")
        self.d = self.root / "one"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def cli(self, script, *args, reject=False):
        result = subprocess.run([sys.executable, "-B", self.scripts / script, self.d, *args],
                                cwd=self.repo, env=self.env, capture_output=True, text=True, check=False)
        if reject:
            self.assertEqual(result.returncode, 1, f"{args}: {result.stdout} {result.stderr}")
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        self.assertEqual(result.returncode, 0, f"{args}: {result.stderr}")
        return json.loads(result.stdout)

    def scope(self, *args, lenses=("code",), reject=False, repo=None):
        route = ["--lenses", *lenses] if lenses else ["--acceptance-only"]
        return self.cli("scope.py", "--repo", repo or self.repo, *route,
                        "--reason", "fixture changed behavior", *args, reject=reject)

    def contract(self, *args, **kwargs):
        return self.scope("--items", "R1", "--source", self.source, *args, **kwargs)

    def findings(self, *, blockers=(), missing=(), resolved=None, **changes):
        spec = read(self.d / "scope.json")
        reviewers = {}
        assigned = list(spec["lenses"])
        if spec.get("independent_acceptance"):
            assigned.append("contract")
        for lens in assigned:
            if lens not in missing:
                reviewers[lens] = lens + "-reviewer"
                write(self.d / (lens + ".md"), "Evidence " + spec["acceptance_id"])
                self.bind(lens, reviewers[lens])
        data = {
            "candidate": spec["candidate"], "acceptance_id": spec["acceptance_id"],
            "reviewers": reviewers, "synthesizer": "lead", "blockers": list(blockers), "gaps": [],
            "coverage": {k: {"status": "met", "evidence": "assertion"} for k in spec["requirements"]},
            "resolved": resolved or {},
        }
        if "review_schema" in spec:
            data["risk_coverage"] = {}
            data["lens_outcomes"] = {
                lens: ({"status": "not_run", "reason": "reviewer unavailable"}
                       if lens in missing else {"status": "completed"})
                for lens in assigned
            }
        if spec.get("review_schema") == 3 and spec["requirements"]:
            data["acceptance_outcome"] = {"status": "completed"}
        data.update(changes)
        write(self.d / "findings.json", data)
        return data

    def bind(self, lens, author):
        scope = read(self.d / "scope.json")
        if scope.get("ballot_version", 0) >= 3:
            write(self.d / f"{lens}.json", {
                "candidate": scope["candidate"], "acceptance_id": scope["acceptance_id"],
                "lens": lens, "reviewer": author,
                "report_sha256": hashlib.sha256((self.d / f"{lens}.md").read_bytes()).hexdigest(),
            })

    def issue(self, name="F1", source="code", action="correct"):
        return {"id": name, "sources": [source], "action": action, "evidence": "app.py:1 observable case",
                "category": "behavior", "claim": "Missing output", "locations": ["app.py:1"],
                "impact": "No result reaches the caller"}

    def vote(self, slot, ballot, identity, *, name="F1", real=False, belongs=False):
        write(self.d / f"verify-{slot}.json", {
            "ballot": ballot, "reviewer": identity,
            "votes": [{"id": name, "real": real, "belongs": belongs, "reason": "measured on baseline"}],
        })

    def settle(self, *args, reject=False):
        return self.cli("settle.py", *args, reject=reject)

    def next_dir(self):
        prior = self.d
        self.d = self.root / "two"
        return prior
