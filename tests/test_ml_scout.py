"""Guards for the exploratory ML scout outputs (results/exploratory/ml_scout/).

Checks are independent of the builder: frequencies and example locations are
recomputed from the QAC word table, and the lexicon is re-read directly.
"""
import hashlib
import json
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "ml_scout"
FORBIDDEN = ("period", "revelation", "order", "meccan", "medinan", "gloss", "rhetorical")


def _lexicon_roots():
    lex = pd.read_csv(ROOT / "data/reference/nature_science_lexicon_v1.csv", dtype=str).fillna("")
    return {r for cell in lex.root for r in cell.split("|")}


class LexiconGapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cand = pd.read_csv(OUT / "lexicon_gap_candidates.csv")
        m = pd.read_csv(ROOT / "data/processed/morphology_word_dataset.csv",
                        usecols=["surah", "ayah", "word_position_in_ayah", "root"])
        m = m[m.root.notna()]
        cls.morph = m.assign(root=m.root.str.split("|")).explode("root")

    def test_candidates_are_not_in_lexicon(self):
        self.assertEqual(set(self.cand.root_bw) & _lexicon_roots(), set())

    def test_frequencies_recompute(self):
        freq = self.morph.root.value_counts()
        for r in self.cand.itertuples():
            self.assertEqual(r.frequency, freq[r.root_bw], r.root_bw)
            self.assertGreaterEqual(r.frequency, 5)

    def test_example_locations_contain_the_root(self):
        keys = set(zip(self.morph.surah, self.morph.ayah, self.morph.word_position_in_ayah, self.morph.root))
        for r in self.cand.itertuples():
            for n in (1, 2):
                ref, pos = getattr(r, f"example_{n}_ref"), getattr(r, f"example_{n}_word_position")
                if isinstance(ref, str) and ref:
                    s, a = map(int, ref.split(":"))
                    self.assertIn((s, a, int(pos), r.root_bw), keys)

    def test_ranked_and_unique(self):
        self.assertEqual(list(self.cand["rank"]), list(range(1, len(self.cand) + 1)))
        self.assertTrue(self.cand.similarity_score.is_monotonic_decreasing)
        self.assertFalse(self.cand.root_bw.duplicated().any())

    def test_no_period_or_label_columns_anywhere(self):
        for csv in OUT.glob("*.csv"):
            cols = pd.read_csv(csv, nrows=0).columns
            leaked = [c for c in cols if any(f in c.lower() for f in FORBIDDEN)]
            self.assertEqual(leaked, [], csv.name)

    def test_manifests_match_outputs(self):
        for csv in OUT.glob("*.csv"):
            man = json.loads(csv.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], hashlib.sha256(csv.read_bytes()).hexdigest(), csv.name)
            self.assertEqual(man["dataset_layer"], "results/exploratory")
            self.assertTrue(all("restricted" not in i["path"] and "review" not in i["path"]
                                for i in man["inputs"]), csv.name)

    def test_map_exists(self):
        self.assertTrue((OUT / "embedding_map.html").stat().st_size > 100_000)


if __name__ == "__main__":
    unittest.main()
