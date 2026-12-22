"""The frozen pre-registration lists must stay well formed (public files only, no extra packages)."""
import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PreregLists(unittest.TestCase):
    def rows(self, name):
        with open(ROOT / "prereg/lists" / name, encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_terms_belong_to_one_list(self):
        terms = [r["term"] for r in self.rows("science_terms.csv")]
        self.assertEqual(len(terms), len(set(terms)))

    def test_sense_claims(self):
        rows = self.rows("sense_claims.csv")
        self.assertEqual(len(rows), 31)
        for r in rows:
            re.compile(r["sense_words"])
            self.assertRegex(r["verse"], r"^\d+:\d+$")


if __name__ == "__main__":
    unittest.main()
