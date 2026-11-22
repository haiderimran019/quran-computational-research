import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_surah_morphology_features import (  # noqa: E402
    build_features,
    category_column,
    validate,
)


class SurahMorphologyFeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ayahs = pd.read_csv(ROOT / "data" / "validated" / "ayah_morphology_features.csv")
        cls.words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        cls.features, cls.pos_categories, cls.grammar_categories = build_features(
            cls.ayahs, cls.words
        )

    def test_global_provenance_totals_are_preserved(self):
        checks = validate(self.features)
        self.assertTrue(all(checks.values()), checks)

    def test_pos_proportions_sum_to_one_when_annotations_exist(self):
        columns = [
            category_column("pos", category, "proportion")
            for category in self.pos_categories
        ]
        self.assertTrue(np.isclose(self.features[columns].sum(axis=1), 1.0).all())

    def test_grammar_rates_match_their_raw_category_counts(self):
        rate_columns = [
            category_column(
                "grammatical_feature", category, "rate_per_annotated_word"
            )
            for category in self.grammar_categories
        ]
        count_columns = [
            category_column("grammatical_feature", category, "count")
            for category in self.grammar_categories
        ]
        expected_counts = self.features[rate_columns].multiply(
            self.features["morphology_annotated_word_count"], axis=0
        )
        expected_counts.columns = count_columns
        self.assertTrue(np.isclose(expected_counts, self.features[count_columns]).all())


if __name__ == "__main__":
    unittest.main()
