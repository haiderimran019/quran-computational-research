import json
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "feature_catalog.json"


class FeatureCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.datasets = {
            entry["file_path"]: entry for entry in cls.catalog["datasets"]
        }

    def test_catalog_covers_repository_csvs_and_raw_sources(self):
        expected = {
            str(path.relative_to(ROOT))
            for base in ["data/processed", "data/validated", "results"]
            for path in (ROOT / base).rglob("*.csv")
        }
        expected.update(
            str(path.relative_to(ROOT))
            for path in (ROOT / "data" / "raw").rglob("*")
            if path.is_file() and path.name != "SHA256SUMS.txt"
        )
        self.assertEqual(set(self.datasets), expected)
        self.assertEqual(self.catalog["dataset_count"], len(expected))

    def test_core_datasets_have_unique_declared_or_inferred_keys(self):
        required = [
            "data/processed/master_ayah_dataset.csv",
            "data/processed/master_word_dataset.csv",
            "data/processed/master_letter_dataset.csv",
            "data/processed/morphology_word_dataset.csv",
            "data/validated/ayah_morphology_features.csv",
            "data/validated/ayah_morphology_composition_features.csv",
            "data/processed/surah_morphology_features.csv",
        ]
        for path in required:
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertTrue(entry["primary_key"], entry)
                self.assertTrue(entry["primary_key_unique"], entry)

    def test_catalog_records_canonical_letter_join_convention(self):
        entry = self.datasets["data/processed/master_letter_dataset.csv"]
        self.assertIn("word_position_in_ayah", entry["column_definitions"])
        self.assertIn("raw_whitespace_word_position", entry["column_definitions"])
        self.assertIn("alias", entry["column_definitions"]["word_position"]["definition"])

    def test_blank_exported_headers_are_explicitly_labeled(self):
        for path in [
            "results/long_cluster_letter_differences.csv",
            "results/surah_numeric_spearman_matrix.csv",
        ]:
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertIn("Unnamed: 0", entry["column_definitions"])
                self.assertIn("Unnamed: 0", entry["empty_header_columns"])
                self.assertTrue(entry["primary_key_unique"])

    def test_catalog_shape_matches_canonical_datasets(self):
        expected = {
            "data/processed/master_ayah_dataset.csv": (6236, 33),
            "data/processed/master_word_dataset.csv": (77881, 22),
            "data/processed/master_letter_dataset.csv": (327514, 16),
            "data/validated/ayah_morphology_features.csv": (6236, 23),
            "data/validated/ayah_morphology_composition_features.csv": (6236, 296),
        }
        for path, shape in expected.items():
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertEqual(
                    (entry["row_count"], entry["column_count"]),
                    shape,
                )
                actual = pd.read_csv(ROOT / path, nrows=1)
                self.assertEqual(entry["column_count"], len(actual.columns))


if __name__ == "__main__":
    unittest.main()
