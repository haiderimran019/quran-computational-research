import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_ayah_morphology_composition import (  # noqa: E402
    build_features,
    category_column,
    validate,
)


class AyahMorphologyCompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ayahs = pd.read_csv(ROOT / "data" / "validated" / "ayah_morphology_features.csv")
        words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        cls.features, cls.pos_categories, _ = build_features(ayahs, words)

    def test_global_provenance_totals_hold(self):
        self.assertTrue(all(validate(self.features).values()))

    def test_pos_proportions_are_well_formed(self):
        columns = [category_column("pos", category, "proportion") for category in self.pos_categories]
        nonempty = self.features["pos_occurrence_count"].gt(0)
        self.assertTrue(np.isclose(self.features.loc[nonempty, columns].sum(axis=1), 1).all())

    def test_segment_totals_reconcile(self):
        self.assertEqual(
            int(self.features["morphology_segment_count"].sum()),
            int(self.features["morphology_surface_segment_count"].sum())
            + int(self.features["morphology_empty_form_segment_count"].sum()),
        )

    def test_keys_are_canonical_and_ordered(self):
        expected = (
            pd.read_csv(ROOT / "data" / "validated" / "ayah_morphology_features.csv")
            [["surah", "ayah"]]
            .sort_values(["surah", "ayah"])
            .reset_index(drop=True)
        )
        actual = self.features[["surah", "ayah"]].reset_index(drop=True)
        self.assertTrue(actual.equals(expected))


if __name__ == "__main__":
    unittest.main()
