import math
import sys
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audit.audit_letter_bigram_features import run_checks  # noqa: E402
from build_letter_bigram_features import build_features  # noqa: E402


class LetterBigramFeatureTests(unittest.TestCase):
    EXPECTED_OUTPUT_ROWS = {
        "letter_bigram_occurrences.csv": 249633,
        "letter_bigram_frequencies.csv": 910,
        "word_letter_bigram_features.csv": 77881,
    }

    def test_builds_within_word_transitions_and_entropy(self):
        words = pd.DataFrame(
            [
                (1, 1, 1, 4),
                (1, 1, 2, 1),
                (1, 1, 3, 2),
            ],
            columns=[
                "surah",
                "ayah",
                "word_position_in_ayah",
                "word_letter_count",
            ],
        )
        letters = pd.DataFrame(
            [
                (1, 1, 1, 1, "A"),
                (1, 1, 1, 2, "B"),
                (1, 1, 1, 3, "A"),
                (1, 1, 1, 4, "B"),
                (1, 1, 2, 1, "Z"),
                (1, 1, 3, 1, "C"),
                (1, 1, 3, 2, "C"),
            ],
            columns=[
                "surah",
                "ayah",
                "word_position_in_ayah",
                "word_letter_position",
                "letter",
            ],
        )

        occurrences, frequencies, features = build_features(words, letters)
        self.assertEqual(
            list(
                occurrences[
                    [
                        "surah",
                        "ayah",
                        "word_position_in_ayah",
                        "bigram_start_letter_position",
                        "letter_1",
                        "letter_2",
                    ]
                ].itertuples(index=False, name=None)
            ),
            [
                (1, 1, 1, 1, "A", "B"),
                (1, 1, 1, 2, "B", "A"),
                (1, 1, 1, 3, "A", "B"),
                (1, 1, 3, 1, "C", "C"),
            ],
        )

        first_word = features.set_index(
            ["surah", "ayah", "word_position_in_ayah"]
        ).loc[(1, 1, 1)]
        expected_entropy = -(
            (2 / 3) * math.log2(2 / 3) + (1 / 3) * math.log2(1 / 3)
        )
        self.assertEqual(first_word["letter_bigram_window_count"], 3)
        self.assertEqual(first_word["unique_letter_bigram_count"], 2)
        self.assertAlmostEqual(first_word["letter_bigram_entropy_bits"], expected_entropy)
        self.assertAlmostEqual(
            first_word["letter_bigram_entropy_normalized"], expected_entropy
        )

        single_letter_word = features.set_index(
            ["surah", "ayah", "word_position_in_ayah"]
        ).loc[(1, 1, 2)]
        self.assertEqual(single_letter_word["letter_bigram_window_count"], 0)
        self.assertFalse(single_letter_word["has_letter_bigram_windows"])
        self.assertTrue(math.isnan(single_letter_word["letter_bigram_entropy_bits"]))

        deterministic_word = features.set_index(
            ["surah", "ayah", "word_position_in_ayah"]
        ).loc[(1, 1, 3)]
        self.assertEqual(deterministic_word["letter_bigram_entropy_bits"], 0)
        self.assertEqual(deterministic_word["letter_bigram_entropy_normalized"], 0)
        pair = frequencies.set_index(["letter_1", "letter_2"]).loc[("A", "B")]
        self.assertEqual(pair["occurrence_count"], 2)
        self.assertEqual(pair["unique_word_occurrence_count"], 1)

    def test_rejects_noncontiguous_letter_positions(self):
        words = pd.DataFrame(
            [(1, 1, 1, 2)],
            columns=[
                "surah",
                "ayah",
                "word_position_in_ayah",
                "word_letter_count",
            ],
        )
        letters = pd.DataFrame(
            [(1, 1, 1, 1, "A"), (1, 1, 1, 3, "B")],
            columns=[
                "surah",
                "ayah",
                "word_position_in_ayah",
                "word_letter_position",
                "letter",
            ],
        )
        with self.assertRaisesRegex(ValueError, "Non-contiguous"):
            build_features(words, letters)

    def test_saved_datasets_pass_independent_audit(self):
        for filename, expected_rows in self.EXPECTED_OUTPUT_ROWS.items():
            with self.subTest(dataset=filename):
                actual = pd.read_csv(ROOT / "data" / "processed" / filename)
                self.assertEqual(len(actual), expected_rows)
        checks = run_checks()
        self.assertTrue(all(checks.values()), checks)


if __name__ == "__main__":
    unittest.main()
