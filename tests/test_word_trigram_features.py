import math
import sys
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audit.audit_word_trigram_features import run_checks  # noqa: E402
from build_word_trigram_features import build_features  # noqa: E402


class WordTrigramFeatureTests(unittest.TestCase):
    EXPECTED_OUTPUT_ROWS = {
        "word_trigram_occurrences.csv": 65411,
        "word_trigram_frequencies.csv": 53173,
        "ayah_word_trigram_features.csv": 6236,
    }

    def test_builds_canonical_windows_and_ayah_information_measures(self):
        words = pd.DataFrame(
            [
                (1, 1, position, token)
                for position, token in enumerate(
                    ["a", "b", "a", "b", "a"], start=1
                )
            ]
            + [(1, 2, 1, "x"), (1, 2, 2, "y")]
            + [(2, 1, position, "z") for position in range(1, 4)],
            columns=["surah", "ayah", "word_position_in_ayah", "normalized_word"],
        )

        occurrences, frequencies, features = build_features(words)

        self.assertEqual(
            list(
                occurrences[
                    ["surah", "ayah", "trigram_start_word_position_in_ayah"]
                ].itertuples(index=False, name=None)
            ),
            [(1, 1, 1), (1, 1, 2), (1, 1, 3), (2, 1, 1)],
        )
        self.assertEqual(
            list(
                occurrences[["word_1", "word_2", "word_3"]].itertuples(
                    index=False, name=None
                )
            ),
            [
                ("a", "b", "a"),
                ("b", "a", "b"),
                ("a", "b", "a"),
                ("z", "z", "z"),
            ],
        )

        first_ayah = features.set_index(["surah", "ayah"]).loc[(1, 1)]
        expected_entropy = -(
            (2 / 3) * math.log2(2 / 3) + (1 / 3) * math.log2(1 / 3)
        )
        self.assertEqual(first_ayah["trigram_window_count"], 3)
        self.assertEqual(first_ayah["unique_trigram_count"], 2)
        self.assertAlmostEqual(first_ayah["trigram_entropy_bits"], expected_entropy)
        self.assertAlmostEqual(first_ayah["trigram_entropy_normalized"], expected_entropy)

        short_ayah = features.set_index(["surah", "ayah"]).loc[(1, 2)]
        self.assertEqual(short_ayah["trigram_window_count"], 0)
        self.assertFalse(short_ayah["has_trigram_windows"])
        self.assertTrue(math.isnan(short_ayah["trigram_entropy_bits"]))
        self.assertTrue(math.isnan(short_ayah["trigram_entropy_normalized"]))

        deterministic_ayah = features.set_index(["surah", "ayah"]).loc[(2, 1)]
        self.assertEqual(deterministic_ayah["unique_trigram_count"], 1)
        self.assertEqual(deterministic_ayah["trigram_entropy_bits"], 0)
        self.assertEqual(deterministic_ayah["trigram_entropy_normalized"], 0)
        self.assertEqual(int(frequencies["occurrence_count"].sum()), len(occurrences))

    def test_rejects_noncanonical_word_positions(self):
        words = pd.DataFrame(
            [
                (1, 1, 1, "a"),
                (1, 1, 3, "b"),
                (1, 1, 4, "c"),
            ],
            columns=["surah", "ayah", "word_position_in_ayah", "normalized_word"],
        )
        with self.assertRaisesRegex(ValueError, "Non-contiguous"):
            build_features(words)

    def test_saved_trigram_datasets_pass_independent_audit(self):
        for filename, expected_rows in self.EXPECTED_OUTPUT_ROWS.items():
            with self.subTest(dataset=filename):
                actual = pd.read_csv(ROOT / "data" / "processed" / filename)
                self.assertEqual(len(actual), expected_rows)
        checks = run_checks()
        self.assertTrue(all(checks.values()), checks)


if __name__ == "__main__":
    unittest.main()
