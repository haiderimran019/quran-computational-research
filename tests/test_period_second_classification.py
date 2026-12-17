import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "period_second_classification" / "noldeke_primary.csv"


class PeriodSecondClassificationTests(unittest.TestCase):
    def test_labels_are_noldeke_last_24(self):
        from src.exploratory.period_second_classification import noldeke_labels
        L = noldeke_labels()
        madani = {i + 1 for i, v in enumerate(L) if v}
        self.assertEqual(len(madani), 24)
        self.assertEqual(madani, {2, 98, 64, 62, 8, 47, 3, 61, 57, 4, 65, 59, 33, 63, 24, 58, 22,
                                  48, 66, 60, 110, 49, 9, 5})

    def test_differs_from_tanzil_only_on_four_surahs(self):
        from src.exploratory.period_second_classification import noldeke_labels
        with open(ROOT / "data" / "validated" / "surah_revelation.csv", encoding="utf-8-sig") as f:
            tanzil = {int(r["surah"]) for r in csv.DictReader(f)
                      if r["period"].strip().lower() in ("medinan", "madani")}
        L = noldeke_labels()
        noldeke = {i + 1 for i, v in enumerate(L) if v}
        self.assertEqual(tanzil - noldeke, {13, 55, 76, 99})
        self.assertEqual(noldeke - tanzil, set())

    def test_output_and_manifest(self):
        with open(OUT, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["test"] for r in rows], ["C1", "C2", "C3"])
        self.assertTrue(all(r["n_madani_surahs"] == "24" for r in rows))
        m = json.loads(OUT.with_suffix(".manifest.json").read_text(encoding="utf-8"))
        self.assertIn("exploratory", json.dumps(m))
        for c in rows[0]:
            self.assertIn(c, json.dumps(m))


if __name__ == "__main__":
    unittest.main()
