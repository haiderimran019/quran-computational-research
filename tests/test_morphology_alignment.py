import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_morphology_dataset import (  # noqa: E402
    EXPECTED_BASMALA_ONLY_MASTER_WORDS,
    EXPECTED_EMPTY_FORM_ANNOTATIONS,
    EXPECTED_STRICTLY_MATCHED_WORDS,
    EXPECTED_TOKENIZATION_DIFFERENCE_MASTER_WORDS,
    TOKENIZATION_DIFFERENCE_MASTER_LOCATIONS,
    align_with_master_words,
    validate,
)


class MorphologyAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master = pd.read_csv(ROOT / "data/processed/master_word_dataset.csv")
        cls.segments = pd.read_csv(ROOT / "data/processed/morphology_segments.csv")
        cls.word_morphology = pd.read_csv(
            ROOT / "data/processed/morphology_by_word.csv"
        )
        (
            cls.merged,
            cls.unmatched_source,
            cls.matched,
            cls.coverage,
        ) = align_with_master_words(
            cls.master, cls.word_morphology, write_outputs=False
        )

    def test_empty_form_annotations_are_preserved(self):
        empty = self.segments[self.segments["is_empty_form"]]
        self.assertEqual(len(empty), EXPECTED_EMPTY_FORM_ANNOTATIONS)
        self.assertTrue(empty["segment_type"].eq("SUFFIX").all())
        self.assertTrue(empty["segment_tag"].eq("PRON").all())
        self.assertEqual(
            self.word_morphology["morphology_empty_form_segment_count"].sum(),
            EXPECTED_EMPTY_FORM_ANNOTATIONS,
        )

    def test_alignment_quarantines_known_convention_differences(self):
        self.assertEqual(self.matched, EXPECTED_STRICTLY_MATCHED_WORDS)
        self.assertEqual(
            self.merged["morphology_alignment_status"].eq(
                "basmala_not_annotated_by_source"
            ).sum(),
            EXPECTED_BASMALA_ONLY_MASTER_WORDS,
        )
        self.assertEqual(
            self.merged["morphology_alignment_status"].eq(
                "source_token_combines_master_tokens"
            ).sum(),
            EXPECTED_TOKENIZATION_DIFFERENCE_MASTER_WORDS,
        )
        for location in TOKENIZATION_DIFFERENCE_MASTER_LOCATIONS:
            row = self.merged[
                (self.merged["surah"] == location[0])
                & (self.merged["ayah"] == location[1])
                & (self.merged["word_position_in_ayah"] == location[2])
            ].iloc[0]
            self.assertFalse(row["has_morphology_annotation"])

    def test_validation_uses_current_alignment_not_a_saved_report(self):
        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory) / "not-created"
            with patch("build_morphology_dataset.OUTPUT_DIR", output_dir):
                validate(
                    self.segments,
                    self.master,
                    self.word_morphology,
                    self.merged,
                    self.unmatched_source,
                    self.matched,
                    self.coverage,
                )
            self.assertFalse(output_dir.exists())

    def test_metadata_does_not_mislabel_build_date_as_source_acquisition(self):
        metadata = json.loads(
            (ROOT / "data/processed/morphology_source_metadata.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertIsNone(metadata["source_acquisition_date"])
        self.assertEqual(
            metadata["repository_first_committed_date"], "2026-11-22"
        )


if __name__ == "__main__":
    unittest.main()
