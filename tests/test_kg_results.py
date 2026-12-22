"""The published Knowledge Graph results must agree with each other (public files only)."""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KG = ROOT / "results/kg"


def table(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Results(unittest.TestCase):
    def test_joint_correction(self):
        """Redo Holm's correction by hand and compare."""
        rows = sorted(table(KG / "phase6_tests.csv"), key=lambda r: float(r["p"]))
        self.assertEqual(len(rows), 8)
        worst = 0
        for i, r in enumerate(rows):
            worst = max(worst, min(1, float(r["p"]) * (8 - i)))
            self.assertAlmostEqual(worst, float(r["p_holm"]), places=3)
            if float(r["p_holm"]) >= 0.05:
                self.assertEqual(r["registered_verdict"], "no")

    def test_s3_scores_match_the_claims_table(self):
        rows = table(KG / "S3/claims.csv")
        old = [r for r in rows if r["in_early_dictionary"] == "True"]
        used = [r for r in old if int(r["authors_before_700"]) >= 2]
        res = json.loads((KG / "S3/results.json").read_text())
        self.assertAlmostEqual(len(old) / len(rows), res["H3a"]["share_attested"], places=3)
        self.assertAlmostEqual(len(used) / len(old), res["H3b"]["share_used_by_2_authors"], places=3)

    def test_public_tables_hold_no_long_text(self):
        """Dictionary and tafsir passages must never reach a public table."""
        files = list(KG.glob("S*/*.csv")) + list((ROOT / "data/processed/kg").glob("*.csv"))
        self.assertTrue(files)
        for path in files:
            for r in table(path):
                for k, v in r.items():
                    arabic = sum("\u0621" <= c <= "\u064a" for c in v or "")
                    self.assertLess(arabic, 200, f"{path.name}: {k}")


if __name__ == "__main__":
    unittest.main()
