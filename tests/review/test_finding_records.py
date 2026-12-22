import sys
import unittest

from cases import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
from review_findings import settled_findings, validate_findings


def record(key, **changes):
    return {"id": key, "claim": "Reader drops a saved flag", "sources": ["code"],
            "impact": "A resumed job starts twice", "category": "behavior",
            "locations": ["job state/读取.py:8-10"], "evidence": "Restarted a paused job", **changes}


class FindingRecords(unittest.TestCase):
    scope = {"lenses": ["code"], "prior": ["F0"], "protected": ["F0"]}

    def reject(self, **sections):
        with self.assertRaises((ValueError, TypeError)):
            validate_findings(self.scope, {"blockers": [], **sections})

    def test_notes_and_discoveries_share_the_finding_id_space(self):
        for section in ("notes", "discoveries"):
            for item in ("legacy prose", record("F0"), record("F1"), record("N1", action="ask"),
                         record("contract/R1"), record("verify/1"), record("gap/one")):
                with self.subTest(section=section, item=item):
                    self.reject(blockers=[record("F1", action="correct")], **{section: [item]})
        self.reject(notes=[record("N1")], discoveries=[record("N1")])
        self.reject(blockers=[record("F0", action="correct")])
        original = record("F0", action="correct", sources=["contract", "code"])
        self.assertEqual(validate_findings(self.scope, {"blockers": [original]}), [])

    def test_each_record_carries_evidence_and_an_attributed_claim(self):
        for fields in (dict(sources=[]), dict(sources=["tests"]), dict(sources=[" code "]),
                       dict(sources=["code", "code"]), dict(claim="\u200b"), dict(evidence=""),
                       dict(impact=None), dict(category="unknown"), dict(disposition="blocking")):
            with self.subTest(fields=fields):
                self.reject(notes=[record("N1", **fields)])
        self.reject(blockers=[record("F1")])
        self.reject(blockers=[record("F1", action="ignore")])

    def test_locations_are_relative_and_line_ranges_are_inclusive(self):
        self.reject(notes=[record("N1", locations=[])])
        for path in ("/host/a:1", "C:/repo/a:1", r"C:\repo\a:1", "~/a:1", "$PROJECT/a:1",
                     "../a:1", "src/../a:1", "src//a:1", "src/./a:1", "a", "a:0",
                     "a:2-1", "a:3-", "a:2-0", "a:-2", "a:1:2", "a\nb:2"):
            with self.subTest(path=path):
                self.reject(discoveries=[record("D1", locations=[path])])

    def test_severity_requires_a_concrete_alternative_or_test(self):
        for category, fields in (("complexity", ("simplification", "preservation")),
                                 ("ownership", ("simplification", "preservation")),
                                 ("redundant_test", ("simplification", "preservation")),
                                 ("test_gap", ("regression", "assertion"))):
            with self.subTest(category=category):
                note = record("N1", category=category)
                self.assertEqual(validate_findings(self.scope, {"blockers": [], "notes": [note]}), [])
                blocker = dict(note, action="correct", **dict.fromkeys(fields, "observed proof"))
                for field in fields:
                    self.reject(blockers=[{k: v for k, v in blocker.items() if k != field}])
                self.assertEqual(validate_findings(self.scope, {"blockers": [blocker]}), [])

    def test_inventory_is_disjoint_and_checks_remaining_are_gaps(self):
        inventory = dict(invariant="no duplicate starts", mechanism="lost flag", method="all flag readers",
                         affected=["a.py:3-6"], clean=["a.py:7", "b.py:3"], remaining=[])
        report = {"blockers": [record("F1", action="correct", causal_class=inventory)]}
        self.assertEqual(validate_findings(self.scope, report), [])
        for key in inventory:
            self.reject(notes=[record("N1", causal_class={k: v for k, v in inventory.items() if k != key})])
        for changes in (dict(affected=[]), dict(clean=["a.py:3"]), dict(remaining=["a.py:6-9"]),
                        dict(clean=["b.py:0"]), dict(method=" ")):
            self.reject(notes=[record("N1", causal_class={**inventory, **changes})])
        inventory["remaining"] = ["c.py:8"]
        gap, = validate_findings(self.scope, report)
        self.assertIn("F1", gap)
        self.assertIn("c.py:8", gap)

    def test_settlement_retains_details_and_uses_final_attribution(self):
        first, second = (record(key, action="correct") for key in ("F1", "F2"))
        report = {"blockers": [first, second], "notes": [record("N1")], "discoveries": [record("D1")]}
        remaining = [{"id": "contract/R1"}, dict(first, sources=["tests", "code"])]
        for disposition in ("disproved", "discovery", "note"):
            demoted = [{"id": "F2", "disposition": disposition, "against": 2}]
            results = settled_findings(report, remaining, demoted)
            self.assertEqual(results, [dict(remaining[1], disposition="blocking"),
                                       dict(second, disposition=disposition),
                                       dict(record("N1"), disposition="note"),
                                       dict(record("D1"), disposition="discovery")])
        self.assertEqual(first["sources"], ["code"])
        self.assertNotIn("disposition", second)
