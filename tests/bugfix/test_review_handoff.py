"""Run Bugfix's published request through Review's CLI using disposable test fixtures."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests/review"))
from cases import ReviewCase, read, write


class BugfixHandoff(ReviewCase):
    bugfix = ROOT / "plugins/bugfix"
    review = ROOT / "plugins/review"

    def setUp(self):
        super().setUp()
        self.scripts = self.review / "scripts"
        guide = self.bugfix / "skills/bugfix-review/references/review-handoff.md"
        body = guide.read_text(encoding="utf-8")
        self.options = body.split("```text\n")[1].split("```")[0].split()
        self.expected = json.loads(body.split("```json\n")[1].split("```")[0])

    def request(self, *target, domains, risk, items):
        self.target = target
        self.domains = domains
        self.risk = risk
        self.items = items
        write(self.source, "\n".join(f"{k} {v}" for k, v in items.items()))
        return self.start_round()

    def start_round(self, prior=None):
        """Expand the documented options without a shell. Review chooses the target and risks."""
        domains = self.domains
        if prior:
            # Exercise Review's restoration of unfinished work even without a new UX hint.
            domains = [d for d in domains if d != "ux"]
        values = {"<domains>": domains, "<original>": [self.source],
                  "<ids>": list(self.items), "<implementer>": ["author"]}
        args = [value for token in self.options for value in values.get(token, [token])]
        if prior:
            args.extend(["--prior", prior])
        if self.risk[1] in domains:
            args.extend(["--risk", *self.risk])
        scope = self.cli("scope.py", "--repo", self.repo, *self.target, *args,
                         "--reason", self.items["R1"])
        self.assertTrue(scope["independent_acceptance"])
        self.assertFalse(scope["acceptance_only"])
        self.assertCountEqual(scope["lenses"], self.domains)
        self.assertEqual(scope["requirements"], list(self.items))
        self.assertEqual(scope["implementers"], ["author"])
        return scope

    def bind(self, lens, author):
        # The shared fixture supplies synthetic identities. Use real submission and
        # receipt validation, including the distinct contract and UX assignments.
        scope = read(self.d / "scope.json")
        write(self.d / f"{lens}.md", f"Fixture for {lens}, round {scope['round']}\n"
              f"{scope['candidate']} {scope['acceptance_id']}\n{self.proof}")
        receipt = self.settle("--submit", lens, "--by", author, "--candidate", scope["candidate"],
                              "--acceptance-id", scope["acceptance_id"])
        self.assertEqual(receipt["reviewer"], author)

    def collect(self, proof, *, missing=(), unmet=None, resolved=None):
        self.proof = proof
        risk, owner = self.risk
        check = {"status": "checked", "invariant": self.items["R2"],
                 "probe": self.items["R1"], "evidence": proof}
        coverage = {key: {"status": "met", "evidence": proof} for key in self.items}
        if owner in missing:
            check = {"status": "unverified", "evidence": proof}
            for row in coverage.values():
                row["status"] = "unverified"
        if unmet:
            key, source = unmet
            coverage[key].update(status="unmet", sources=[source], action="correct")
        self.findings(missing=missing, coverage=coverage, risk_coverage={risk: check}, resolved=resolved)
        self.assertEqual(self.settle("--ballot")["eligible"], [])
        result = self.settle("--finalize")
        self.assertEqual(result, self.settle("--verify"))
        return result

    def assert_delivery(self, result):
        # Match the required subset of the real verdict to the published example.
        expected = dict(self.expected)
        statuses = expected.pop("lens_outcomes").copy()
        self.assertEqual(statuses, {"contract": {"status": "completed"}})
        self.assertEqual({k: result[k] for k in expected}, expected)
        for domain in self.domains:
            statuses[domain] = {"status": "completed"}
        self.assertEqual(result["lens_outcomes"], statuses)
        self.assertEqual(result["contract_left"], [])
        self.assertEqual(result["risk_coverage"][self.risk[0]]["status"], "checked")
        scope = read(self.d / "scope.json")
        for field in ("candidate", "acceptance_id"):
            self.assertEqual(result[field], scope[field])
        for role in statuses:
            self.assertIn(f"{role}.json", result["artifacts"])

    def run_probe(self, expected):
        result = subprocess.run([sys.executable, "-B", "probe.py"], cwd=self.repo,
                                env=self.env, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stdout + result.stderr

    def test_csv_regression_dirty_baseline_and_candidate_drift(self):
        app = self.repo / "app.py"
        write(app, "# staged by user\nimport csv")
        self.git("add", "app.py")
        staged = self.git("diff", "--cached")
        write(self.repo / "notes.txt", "personal notes")
        before = app.read_text() + """# local edits
def quantities(rows):
    return [int(r['qty']) for r in csv.DictReader(rows)]
"""
        write(app, before)
        write(self.repo / "probe.py", """from app import quantities
print(quantities(['qty,sku', ',a', '0,b', '2,c']))""")
        self.assertIn("ValueError", self.run_probe(1))
        write(app, before.replace("int(r['qty'])", "1 if r['qty'] == '' else int(r['qty'])"))
        output = self.run_probe(0)
        self.assertEqual(output.strip(), "[1, 0, 2]")
        self.request(domains=["code", "seams", "tests", "errors"], risk=("parsing", "code"),
                     items={"R1": "Default a blank quantity to 1.", "R2": "Keep explicit zero."})
        result = self.collect(output)
        self.assert_delivery(result)
        self.assertNotIn("ux", result["lens_outcomes"])
        self.assertEqual(self.git("diff", "--cached"), staged)
        self.assertIn("# local edits", app.read_text())
        self.assertEqual((self.repo / "notes.txt").read_text(), "personal notes\n")
        write(app, before)
        self.assertIn("moved", self.settle("--verify", reject=True))

    def test_retry_protected_failure_gets_a_new_candidate_and_both_assessments(self):
        before = """def save(insert, key):
    try:
        insert(key)
    except TimeoutError:
        insert(key + '-retry')
"""
        write(self.repo / "app.py", before)
        write(self.repo / "probe.py", """import sqlite3
from tempfile import TemporaryDirectory
from app import save

with TemporaryDirectory() as tmp:
    db = sqlite3.connect(tmp + '/orders.db')
    db.execute('CREATE TABLE orders (request_id TEXT PRIMARY KEY)')
    attempts = []
    def insert(key):
        attempts.append(key)
        with db:
            db.execute('INSERT OR IGNORE INTO orders VALUES (?)', (key,))
        if len(attempts) == 1:
            raise TimeoutError  # Commit succeeded but the caller lost its acknowledgement.
    save(insert, 'order')
    print(len(attempts), db.execute('SELECT COUNT(*) FROM orders').fetchone()[0])
    db.close()""")
        first = self.request("--files", "app.py", "probe.py",
                             domains=["code", "seams", "tests", "errors"], risk=("integration", "seams"),
                             items={"R1": "Retry the interrupted write once.", "R2": "Store a single row."})
        self.assertEqual(self.run_probe(0).strip(), "2 2")
        prior = self.collect("Two attempts inserted two rows", unmet=("R2", "errors"))
        self.assertEqual(prior["verdict"], "needs_fix")
        self.assertEqual(prior["open"][0]["id"], "contract/R2")
        write(self.repo / "app.py", before.replace("key + '-retry'", "key"))
        current = self.start_round(prior=self.next_dir())
        self.assertNotEqual(first["candidate"], current["candidate"])
        self.assertEqual(self.run_probe(0).strip(), "2 1")
        proof = "Two attempts reused one request ID and stored one row"
        self.assert_delivery(self.collect(proof, resolved={"contract/R2": proof}))

    def test_missing_ux_receipt_requires_fresh_review_of_same_candidate(self):
        first = self.request("--files", "app.py", domains=["code", "ux"], risk=("lifecycle", "ux"),
                             items={"R1": "Retry a failed save.", "R2": "Preserve the draft."})
        pending = self.collect("Missing UX observation", missing=["ux"])
        self.assertEqual(pending["verdict"], "needs_evidence")
        self.assertIn("ux", pending["missing_lenses"])
        current = self.start_round(prior=self.next_dir())
        self.assertEqual(current["candidate"], first["candidate"])
        self.assertNotEqual(current["acceptance_id"], first["acceptance_id"])
        self.assert_delivery(self.collect("Synthetic UX evidence for the same candidate"))

    def test_draft_ux_finding_follows_correction_even_with_another_risk_owner(self):
        write(self.repo / "app.py", "def restore(draft): return ''")
        self.request("--files", "app.py", domains=["code", "seams", "ux"], risk=("lifecycle", "seams"),
                     items={"R1": "Restore the previous draft.", "R2": "Keep the field editable."})
        prior = self.collect("Restoration resets the draft", unmet=("R1", "ux"))
        self.assertEqual(prior["verdict"], "needs_fix")
        write(self.repo / "app.py", "def restore(draft): return draft")
        current = self.start_round(prior=self.next_dir())
        self.assertNotEqual(prior["candidate"], current["candidate"])
        self.assertIn("ux", current["prior_sources"]["contract/R1"])
        proof = "Synthetic UX evidence for restored draft"
        self.assert_delivery(self.collect(proof, resolved={"contract/R1": proof}))

    def test_unavailable_assessor_and_author_cannot_supply_missing_evidence(self):
        scope = self.request("--files", "app.py", domains=["code"], risk=("parsing", "code"),
                             items={"R1": "Accept valid input.", "R2": "Preserve the result."})
        self.assertIn("implementer", self.settle("--submit", "contract", "--by", "author",
                      "--candidate", scope["candidate"], "--acceptance-id", scope["acceptance_id"],
                      reject=True))
        result = self.collect("Only domain and lead evidence", missing=["contract"])
        self.assertEqual(result["verdict"], "needs_evidence")
        self.assertFalse(result["contract_reviewed"])
        self.assertEqual(result["missing_lenses"], ["contract"])

    def test_narrow_review_passes_do_not_match_bugfix_requirements(self):
        for mode, option in (("quality", "contract_requested"), ("lead", "independent_acceptance"),
                             ("acceptance", "acceptance_only")):
            with self.subTest(mode=mode):
                self.d = self.root / mode
                if mode == "quality":
                    self.scope("--files", "app.py")
                elif mode == "lead":
                    self.contract("--files", "app.py")
                else:
                    self.contract("--files", "app.py", "--independent-acceptance", lenses=())
                self.proof = "Partial assignment"
                self.findings()
                result = self.settle("--finalize")
                self.assertEqual(result["verdict"], "passed")
                self.assertNotEqual(result[option], self.expected[option])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--installed"]:
        BugfixHandoff.bugfix = Path(sys.argv[2]).resolve(strict=True)
        BugfixHandoff.review = Path(sys.argv[3]).resolve(strict=True)
        del sys.argv[1:4]
    unittest.main()
