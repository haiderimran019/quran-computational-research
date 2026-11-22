import sys
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_validated_ayah_morphology_features import build_features, validate  # noqa: E402


class AyahMorphologyFeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        cls.features = build_features(cls.words)

    def test_preserves_all_known_alignment_cases(self):
        checks = validate(self.features, self.words)
        self.assertTrue(all(checks.values()), checks)

    def test_no_missing_annotation_is_recast_as_linguistic_absence(self):
        unmatched = self.features["morphology_unannotated_master_word_count"]
        classified = (
            self.features["morphology_basmala_source_omission_count"]
            + self.features["morphology_tokenization_difference_count"]
        )
        self.assertTrue(unmatched.equals(classified))

    def test_empty_forms_are_preserved_in_ayah_aggregation(self):
        self.assertEqual(
            int(self.features["morphology_empty_form_segment_count"].sum()), 208
        )


if __name__ == "__main__":
    unittest.main()
