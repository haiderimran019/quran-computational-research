"""Checks for the L1 label sheets (prereg/L1_labels.md)."""
import csv
import unittest
from pathlib import Path

L1 = Path(__file__).resolve().parents[1] / "docs/review/kg/L1"


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class SheetTests(unittest.TestCase):
    def test_same_300_verses_and_none_seen_before(self):
        a, b = ({(r["id"], r["surah"], r["ayah"], r["VERSE_TO_GRADE"]) for r in rows(L1 / f"reader_{x}.csv")} for x in "AB")
        self.assertEqual(len(a), 300); self.assertEqual(a, b)
        seen = {(r["surah"], r["ayah"]) for r in rows(L1.parent / "S2_ruling_or_nature.csv")}
        self.assertFalse(seen & {(s, y) for _, s, y, _ in a})

    def test_75_per_group_and_sheets_do_not_show_it(self):
        g = [r["old_group"] for r in rows(L1 / "key_do_not_open_first.csv")]
        self.assertEqual({x: g.count(x) for x in set(g)}, dict.fromkeys(["ruling_only", "nature_only", "both", "neither"], 75))
        self.assertNotIn("old_group", rows(L1 / "reader_A.csv")[0])

    def test_project_reading_is_complete(self):
        ok = {"0", "1", "2", "unsure"}; q = ("ruling_0_1_2_unsure", "nature_0_1_2_unsure")
        done = rows(L1 / "project_reading.csv")
        self.assertEqual(len(done), 300); self.assertTrue(all(r[c] in ok for r in done for c in q))


class AgreementTests(unittest.TestCase):
    def setUp(self):
        try:
            import pandas as pd
            from src.kg.studies.l1_agreement import judge
        except ImportError as e:
            self.skipTest(str(e))
        self.S, self.judge = pd.Series, judge

    def test_known_answers(self):
        x = self.S(["0", "1", "2"] * 20)
        self.assertAlmostEqual(self.judge(x, x, 50)["kappa"], 1); self.assertEqual(self.judge(x, x, 50)["verdict"], "go on")
        self.assertEqual(self.judge(x, x[::-1].reset_index(drop=True), 50)["verdict"], "stop")

    def test_too_many_unsure_is_a_miss_and_typos_are_refused(self):
        x = self.S(["0", "1", "2"] * 20); y = x.copy(); y[:9] = "unsure"
        self.assertTrue(self.judge(x, y, 50)["verdict"].startswith("miss"))
        y[0] = ""
        with self.assertRaises(ValueError):
            self.judge(x, y, 50)


if __name__ == "__main__":
    unittest.main()
