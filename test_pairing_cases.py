"""Run the portable corpus against the installed pairing logic."""
import copy
import json
from pathlib import Path
import unittest

from toolturn import check


CASES = json.loads(Path(__file__).with_name("pairing-cases.json").read_text(encoding="utf-8"))


class PairingCases(unittest.TestCase):
    def test_corpus(self):
        self.assertEqual(CASES["version"], 1)
        rows = CASES["cases"]
        self.assertEqual(len(rows), len({r["id"] for r in rows}))
        self.assertEqual({r["provider"] for r in rows}, {"openai", "anthropic"})
        for row in rows:
            with self.subTest(case=row["id"]):
                provider = row["provider"]
                original = copy.deepcopy(row["request"])
                report = check(row["request"], provider)
                self.assertEqual(row["request"], original)
                self.assertEqual([{"code": f.code, "path": f.path} for f in report.findings],
                                 row["findings"])
                starts = row["starts"]
                if row["findings"]:
                    self.assertIsNone(starts)
                    for cut in (report.suffix, report.at_most):
                        with self.assertRaises(ValueError):
                            cut(1)
                    continue
                messages = original["messages"]
                n = len(messages)
                legal = [i for i in range(n + 1) if not check(messages[i:], provider).findings]
                self.assertEqual(legal, starts)
                for size in range(n + 2):
                    self.assertEqual(report.suffix(size), max(i for i in starts if i <= max(0, n - size)))
                    self.assertEqual(report.at_most(size), min(i for i in starts if i >= n - size))

    def test_mixed_user_content_stays_with_its_batch(self):
        mixed = next(r for r in CASES["cases"] if r["id"] == "anthropic-with-followup-BA")
        messages = mixed["request"]["messages"]
        report = check(mixed["request"], "anthropic")
        self.assertEqual(messages[-1]["content"][-1]["text"], "Which costs less?")
        self.assertEqual(messages[report.at_most(1):], [])
        self.assertEqual(messages[report.suffix(1):], messages[1:])
