import hashlib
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
            # git-ignored tables with third-party text (sources in data/SOURCES.md)
            if (ROOT / "data" / "processed" / "kg" / "private") not in path.parents
        }
        expected.update(
            str(path.relative_to(ROOT))
            for path in (ROOT / "data" / "raw").rglob("*")
            if path.is_file() and path.name != "SHA256SUMS.txt"
            # git-ignored third-party clones (provenance kept in atlas/world manifests)
            and (ROOT / "data" / "raw" / "github") not in path.parents
            and (ROOT / "data" / "raw" / "kg") not in path.parents
        )
        # Catalogued files that are git-ignored are absent from a clean clone (CI).
        # They may be missing here, but every file that IS present must be catalogued.
        extra = set(self.datasets) - expected
        self.assertEqual(expected - set(self.datasets), set())
        self.assertFalse([p for p in extra if (ROOT / p).exists()])
        # A catalogued file may be missing only because git ignores it (clean clone / CI).
        import subprocess
        for p in sorted(extra):
            ignored = subprocess.run(["git", "check-ignore", "-q", p], cwd=ROOT).returncode == 0
            self.assertTrue(ignored, f"catalogued file missing and not git-ignored: {p}")
        if not extra:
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

    def test_core_legacy_features_have_curated_definitions(self):
        examples = {
            "data/processed/advanced_ayah_features.csv": [
                "letter_count_ا",
                "letter_relative_frequency_ا",
                "letter_count_moving_average_3",
                "previous_ayah_word_jaccard",
            ],
            "data/processed/master_ayah_dataset.csv": [
                "letter_count_difference_previous",
                "word_count_ratio_next",
                "relative_position",
            ],
            "data/processed/master_surah_dataset.csv": [
                "total_words",
                "letter_direction_alternation_rate",
                "second_half_mean_words",
            ],
            "data/processed/morphology_segments.csv": [
                "is_empty_form",
                "segment_type",
                "raw_features",
            ],
            "data/processed/morphology_word_dataset.csv": [
                "morphology_alignment_status",
                "empty_form_morphological_features",
                "has_suffix_annotation",
            ],
        }
        for path, columns in examples.items():
            with self.subTest(path=path):
                definitions = self.datasets[path]["column_definitions"]
                for column in columns:
                    with self.subTest(column=column):
                        self.assertEqual(
                            definitions[column]["definition_source"], "curated"
                        )

    def test_advanced_word_count_derivatives_retain_legacy_denominators(self):
        entry = self.datasets["data/processed/advanced_ayah_features.csv"]
        definitions = entry["column_definitions"]
        self.assertIn("raw whitespace", definitions["previous_word_count"]["definition"])
        self.assertIn(
            "legacy raw whitespace",
            definitions["word_count_difference_previous"]["definition"],
        )
        self.assertIn(
            "legacy raw whitespace",
            definitions["average_letters_per_word"]["definition"].lower(),
        )
        self.assertIn("legacy raw whitespace-token table", entry["limitations"])

    def test_builder_code_hashes_match_the_catalogued_scripts(self):
        for entry in self.catalog["datasets"]:
            for item in entry["builder_script_hashes"]:
                with self.subTest(dataset=entry["file_path"], script=item["file_path"]):
                    actual = hashlib.sha256(
                        (ROOT / item["file_path"]).read_bytes()
                    ).hexdigest()
                    self.assertEqual(item["sha256"], actual)

    def test_multiline_output_builders_are_mapped_explicitly(self):
        expected = {
            "data/processed/morphology_word_dataset.csv": (
                "src/build_morphology_dataset.py"
            ),
            "data/processed/root_occurrences.csv": (
                "src/build_morphology_dataset.py"
            ),
            "data/processed/lemma_occurrences.csv": (
                "src/build_morphology_dataset.py"
            ),
            "data/processed/word_cooccurrence_pairs.csv": (
                "src/build_word_relationship_dataset.py"
            ),
            "data/processed/unified_morphology_word_dataset.csv": (
                "src/build_unified_morphology_features.py"
            ),
            "results/surah_2_sequential_detail.csv": (
                "src/investigate_recurring_sequential_patterns.py"
            ),
        }
        for path, script in expected.items():
            with self.subTest(path=path):
                self.assertIn(script, self.datasets[path]["builder_scripts"])

    def test_morphology_provenance_excludes_outputs_as_inputs(self):
        entry = self.datasets["data/processed/morphology_word_dataset.csv"]
        self.assertEqual(
            set(entry["source_datasets"]),
            {
                "data/processed/master_word_dataset.csv",
                "data/raw/quranic-corpus-morphology-0.4.txt",
            },
        )
        self.assertEqual(
            entry["provenance"]["metadata_file"],
            "data/processed/morphology_source_metadata.json",
        )

    def test_morphology_coordinate_grains_and_unified_coverage_are_documented(self):
        morphology_source = "data/raw/quranic-corpus-morphology-0.4.txt"
        for path in [
            "data/processed/morphology_by_word.csv",
            "data/processed/morphology_segments.csv",
            "data/processed/root_occurrences.csv",
            "data/processed/lemma_occurrences.csv",
        ]:
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertEqual(entry["source_datasets"], [morphology_source])
                definition = entry["column_definitions"]["word_position_in_ayah"][
                    "definition"
                ]
                self.assertIn("morphology", definition.lower())
                self.assertIn("canonical", definition.lower())

        for path in [
            "data/processed/unified_root_occurrences.csv",
            "data/processed/unified_lemma_occurrences.csv",
        ]:
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertIn(
                    "src/audit/audit_feature_integration.py",
                    entry["audit_scripts"],
                )
                self.assertEqual(entry["validation_status"], "processed and audited")

        self.assertEqual(
            self.datasets["data/processed/unified_root_occurrences.csv"]["row_count"],
            49964,
        )
        self.assertEqual(
            self.datasets["data/processed/unified_lemma_occurrences.csv"]["row_count"],
            74118,
        )
        self.assertIn(
            "pipe-delimited",
            self.datasets["data/processed/unified_lemma_occurrences.csv"][
                "limitations"
            ],
        )

    def test_word_trigram_datasets_have_canonical_lineage_and_validation(self):
        expected = {
            "data/processed/word_trigram_occurrences.csv": (
                65411,
                [
                    "surah",
                    "ayah",
                    "trigram_start_word_position_in_ayah",
                ],
            ),
            "data/processed/word_trigram_frequencies.csv": (
                53173,
                ["word_1", "word_2", "word_3"],
            ),
            "data/processed/ayah_word_trigram_features.csv": (
                6236,
                ["surah", "ayah"],
            ),
        }
        for path, (row_count, primary_key) in expected.items():
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertEqual(entry["row_count"], row_count)
                self.assertEqual(entry["primary_key"], primary_key)
                self.assertTrue(entry["primary_key_unique"])
                self.assertEqual(
                    entry["source_datasets"],
                    ["data/processed/master_word_dataset.csv"],
                )
                self.assertEqual(
                    entry["builder_scripts"],
                    ["src/build_word_trigram_features.py"],
                )
                self.assertIn(
                    "src/audit/audit_word_trigram_features.py",
                    entry["audit_scripts"],
                )
                self.assertIn(
                    "tests/test_word_trigram_features.py",
                    entry["test_coverage"],
                )
                self.assertEqual(entry["validation_status"], "processed and audited")

        entropy_definition = self.datasets[
            "data/processed/ayah_word_trigram_features.csv"
        ]["column_definitions"]["trigram_entropy_bits"]
        self.assertEqual(entropy_definition["definition_source"], "curated")
        self.assertIn(
            "Shannon entropy",
            entropy_definition["definition"],
        )

    def test_letter_bigram_datasets_have_canonical_lineage_and_validation(self):
        expected = {
            "data/processed/letter_bigram_occurrences.csv": (
                249633,
                [
                    "surah",
                    "ayah",
                    "word_position_in_ayah",
                    "bigram_start_letter_position",
                ],
                ["data/processed/master_letter_dataset.csv"],
            ),
            "data/processed/letter_bigram_frequencies.csv": (
                910,
                ["letter_1", "letter_2"],
                ["data/processed/master_letter_dataset.csv"],
            ),
            "data/processed/word_letter_bigram_features.csv": (
                77881,
                ["surah", "ayah", "word_position_in_ayah"],
                [
                    "data/processed/master_letter_dataset.csv",
                    "data/processed/master_word_dataset.csv",
                ],
            ),
        }
        for path, (row_count, primary_key, sources) in expected.items():
            with self.subTest(path=path):
                entry = self.datasets[path]
                self.assertEqual(entry["row_count"], row_count)
                self.assertEqual(entry["primary_key"], primary_key)
                self.assertTrue(entry["primary_key_unique"])
                self.assertEqual(entry["source_datasets"], sources)
                self.assertEqual(
                    entry["builder_scripts"],
                    ["src/build_letter_bigram_features.py"],
                )
                self.assertIn(
                    "src/audit/audit_letter_bigram_features.py",
                    entry["audit_scripts"],
                )
                self.assertIn(
                    "tests/test_letter_bigram_features.py",
                    entry["test_coverage"],
                )
                self.assertEqual(entry["validation_status"], "processed and audited")

        entropy_definition = self.datasets[
            "data/processed/word_letter_bigram_features.csv"
        ]["column_definitions"]["letter_bigram_entropy_bits"]
        self.assertEqual(entropy_definition["definition_source"], "curated")
        self.assertIn(
            "Shannon entropy",
            entropy_definition["definition"],
        )


if __name__ == "__main__":
    unittest.main()
