import sys
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audit.audit_feature_integration import (  # noqa: E402
    RAW_UTHMANI,
    _letter_sequence,
    run_checks,
)
from build_master_word_dataset import extract_letters  # noqa: E402
from build_ayah_morphology_composition import (  # noqa: E402
    build_features as build_ayah_composition,
)
from build_surah_morphology_features import (  # noqa: E402
    build_features as build_surah_morphology,
)
from build_validated_ayah_morphology_features import (  # noqa: E402
    build_features as build_ayah_morphology,
)


class FeatureIntegrationTests(unittest.TestCase):
    def test_cross_scale_integrity_audit_passes(self):
        checks = run_checks()
        self.assertTrue(all(checks.values()), checks)

    def test_audit_letter_rule_matches_master_builder(self):
        # The audit keeps its own copy of the Arabic-letter rule so that it stays
        # independent of the builder; this test fails if the two ever diverge.
        arabic_blocks = [
            (0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF),
            (0xFB50, 0xFDFF), (0xFE70, 0xFEFF),
        ]
        for start, end in arabic_blocks:
            for code_point in range(start, end + 1):
                character = chr(code_point)
                self.assertEqual(
                    _letter_sequence(character), extract_letters(character),
                    f"U+{code_point:04X}",
                )
        with open(RAW_UTHMANI, encoding="utf-8") as handle:
            for line in handle:
                parts = line.rstrip("\n").split("|", 2)
                if len(parts) != 3:
                    continue
                for token in parts[2].split():
                    self.assertEqual(_letter_sequence(token), extract_letters(token), token)

    def test_validated_ayah_output_rebuilds_identically(self):
        words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        expected = pd.read_csv(
            ROOT / "data" / "validated" / "ayah_morphology_features.csv"
        )
        actual = build_ayah_morphology(words)
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=False)

    def test_composition_output_rebuilds_identically(self):
        ayahs = pd.read_csv(
            ROOT / "data" / "validated" / "ayah_morphology_features.csv"
        )
        words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        expected = pd.read_csv(
            ROOT / "data" / "validated" / "ayah_morphology_composition_features.csv"
        )
        actual, _, _ = build_ayah_composition(ayahs, words)
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=False)

    def test_surah_output_rebuilds_identically(self):
        ayahs = pd.read_csv(
            ROOT / "data" / "validated" / "ayah_morphology_features.csv"
        )
        words = pd.read_csv(ROOT / "data" / "processed" / "morphology_word_dataset.csv")
        expected = pd.read_csv(
            ROOT / "data" / "processed" / "surah_morphology_features.csv"
        )
        actual, _, _ = build_surah_morphology(ayahs, words)
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=False)

    def test_unified_morphology_matches_current_alignment_and_occurrence_coverage(self):
        processed = ROOT / "data" / "processed"
        keys = ["surah", "ayah", "word_position_in_ayah"]
        morphology = pd.read_csv(processed / "morphology_word_dataset.csv")
        unified = pd.read_csv(processed / "unified_morphology_word_dataset.csv")
        pd.testing.assert_frame_equal(
            morphology[keys + ["has_morphology_annotation"]].sort_values(keys).reset_index(drop=True),
            unified[keys + ["has_morphology_annotation"]].sort_values(keys).reset_index(drop=True),
            check_dtype=False,
        )

        for field, filename in [
            ("root", "unified_root_occurrences.csv"),
            ("lemma", "unified_lemma_occurrences.csv"),
        ]:
            with self.subTest(field=field):
                expected_keys = set(
                    map(
                        tuple,
                        unified.loc[
                            unified[field].fillna("").astype(str).str.strip().ne(""),
                            keys,
                        ].itertuples(index=False, name=None),
                    )
                )
                occurrences = pd.read_csv(processed / filename)
                self.assertFalse(occurrences.duplicated(keys).any())
                self.assertEqual(
                    set(map(tuple, occurrences[keys].itertuples(index=False, name=None))),
                    expected_keys,
                )


if __name__ == "__main__":
    unittest.main()
