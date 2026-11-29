"""Guards for manual review sheets: keys are valid and the sheet stays blind."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

from src.review import build_gloss_review_sheet as builder

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "docs" / "review"
KEY_FILE = ROOT / "data" / "restricted" / "review_blind_key" / "gloss_disambiguation_current_guess.csv"


class GlossReviewSheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheet = pd.read_csv(REVIEW / "gloss_disambiguation_review.csv", dtype=str, keep_default_na=False)
        # The key lives in git-ignored data/restricted/, so it may be absent on a fresh clone.
        cls.key = (pd.read_csv(KEY_FILE, dtype=str, keep_default_na=False)
                   if KEY_FILE.exists() else None)

    def test_sheet_is_blind(self):
        forbidden = ("period", "order", "revelation", "gloss", "guess", "concept")
        leaked = [c for c in self.sheet.columns if any(f in c.lower() for f in forbidden)]
        self.assertEqual(leaked, [])

    def test_rows_are_unique_valid_word_keys(self):
        words = pd.read_csv(ROOT / "data" / "processed" / "master_word_dataset.csv",
                            usecols=["surah", "ayah", "word_position_in_ayah"], dtype=str)
        keys = set(map(tuple, words.values))
        cols = ["surah", "ayah", "word_position_in_ayah"]
        self.assertFalse(self.sheet.duplicated(cols).any())
        self.assertTrue(all(tuple(k) in keys for k in self.sheet[cols].values))

    def test_key_is_not_inside_docs(self):
        self.assertFalse((REVIEW / "blind_key").exists())
        self.assertEqual(builder.KEY_FILE, KEY_FILE)

    def test_key_aligns_with_sheet_and_has_no_gloss_text(self):
        if self.key is None:
            self.skipTest(f"blind key absent ({KEY_FILE.relative_to(ROOT)}); git-ignored, rebuild locally")
        self.assertEqual(list(self.sheet.review_id), list(self.key.review_id))
        self.assertNotIn("gloss_en", self.key.columns)
        self.assertTrue(self.key.current_guess_option.isin(["A", "B", "rejected_by_rule"]).all())

    def test_label_column_present_and_options_allow_review(self):
        self.assertIn("my_label", self.sheet.columns)
        self.assertIn("notes", self.sheet.columns)
        self.assertTrue(self.sheet.options.str.startswith("A=").all())


class OverwriteGuardTests(unittest.TestCase):
    """The builder must not silently destroy a reviewer's labels."""

    def _sheet(self, folder, label="", note=""):
        path = Path(folder) / "sheet.csv"
        pd.DataFrame({"review_id": ["GD001", "GD002"], "my_label": ["", label],
                      "notes": [note, ""]}).to_csv(path, index=False)
        return path

    def test_counts_filled_cells(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(builder.filled_label_cells(Path(d) / "missing.csv"), 0)
            self.assertEqual(builder.filled_label_cells(self._sheet(d)), 0)
            self.assertEqual(builder.filled_label_cells(self._sheet(d, label="A")), 1)
            self.assertEqual(builder.filled_label_cells(self._sheet(d, label="ambiguous", note="x")), 2)
            self.assertEqual(builder.filled_label_cells(self._sheet(d, note="   ")), 0)

    def test_refuses_without_force_and_leaves_file_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            path = self._sheet(d, label="B", note="checked")
            before = path.read_bytes()
            with mock.patch.object(builder, "SHEET", path), \
                 mock.patch.object(builder, "KEY", Path(d) / "key"), \
                 contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(builder.main([]), 1)
            self.assertEqual(path.read_bytes(), before)
            self.assertIn("REFUSING", err.getvalue())
            self.assertFalse((Path(d) / "key").exists())

    def test_force_overwrites(self):
        if not builder.MATCHES.exists():
            self.skipTest("git-ignored nature_word_matches.csv absent (clean clone / CI)")
        with tempfile.TemporaryDirectory() as d:
            path = self._sheet(d, label="B")
            key = Path(d) / "key"
            with mock.patch.object(builder, "SHEET", path), \
                 mock.patch.object(builder, "KEY", key), \
                 mock.patch.object(builder, "KEY_FILE", key / "guess.csv"), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(builder.main(["--force"]), 0)
            self.assertEqual(builder.filled_label_cells(path), 0)
            self.assertEqual(len(pd.read_csv(path)), len(pd.read_csv(key / "guess.csv")))


if __name__ == "__main__":
    unittest.main()
