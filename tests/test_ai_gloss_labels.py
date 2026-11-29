"""AI gloss labels and the blind human check sample (EXPLORATORY).

The sheet docs/review/gloss_disambiguation_review.csv is always read with usecols
that exclude my_label and notes, so these tests never see human labels.
"""
import contextlib
import hashlib
import io
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

from src.review import assemble_ai_gloss_labels as assemble
from src.review import build_human_check_sample as builder

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "docs" / "review"
SHEET = REVIEW / "gloss_disambiguation_review.csv"
AI = REVIEW / "gloss_ai_labels.csv"
SAMPLE = REVIEW / "human_check_sample.csv"
PUBLIC = ["review_id", "lemma_group", "surah", "ayah", "word_position_in_ayah",
          "surface_form", "options", "context", "ayah_arabic"]
TEST_SEED = 20261128          # written out again here on purpose (not imported)


def read_sheet():
    return pd.read_csv(SHEET, usecols=PUBLIC, dtype=str, keep_default_na=False)


def read_sample_public():
    return pd.read_csv(SAMPLE, usecols=PUBLIC, dtype=str, keep_default_na=False)


def independent_sample_ids(ai):
    """Re-implementation of the selection rule, written separately from the builder."""
    keep, pool = set(), []
    for rid, label, conf in zip(ai.review_id, ai.ai_label, ai.ai_confidence):
        if conf in ("low", "medium") or label == "ambiguous":
            keep.add(rid)
        else:
            pool.append(rid)
    n = (len(pool) * 20 + 50) // 100                       # 20%, round half up, integer maths
    pool.sort(key=lambda r: hashlib.sha256((str(TEST_SEED) + ":" + r).encode()).hexdigest())
    return sorted(keep | set(pool[:n])), len(keep), len(pool), n


class AILabelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheet = read_sheet()
        cls.ai = pd.read_csv(AI, dtype=str, keep_default_na=False)

    def test_columns(self):
        self.assertEqual(list(self.ai.columns),
                         ["review_id", "ai_label", "ai_confidence", "ai_rationale", "annotation_source"])

    def test_coverage_every_id_exactly_once(self):
        self.assertEqual(len(self.sheet), 281)
        self.assertEqual(len(self.ai), 281)
        self.assertFalse(self.ai.review_id.duplicated().any())
        self.assertEqual(set(self.ai.review_id), set(self.sheet.review_id))
        self.assertEqual(list(self.ai.review_id), sorted(self.ai.review_id))

    def test_labels_valid_against_options(self):
        opts = dict(zip(self.sheet.review_id, self.sheet.options))
        for r in self.ai.itertuples():
            letters = re.findall(r"(?:^|\|)\s*([A-Z])=", opts[r.review_id])
            self.assertIn(r.ai_label, letters + ["ambiguous"], r.review_id)
        self.assertEqual(assemble.validate(self.ai, read_sheet()), [])

    def test_confidence_and_source(self):
        self.assertTrue(self.ai.ai_confidence.isin(["high", "medium", "low"]).all())
        self.assertTrue((self.ai.annotation_source == "llm:claude-opus-5-5").all())
        self.assertTrue((self.ai.ai_rationale.str.strip() != "").all())

    def test_validate_catches_errors(self):
        bad = self.ai.copy()
        bad.loc[0, "ai_label"] = "Z"
        bad = pd.concat([bad, bad.iloc[[1]]], ignore_index=True).iloc[1:]
        problems = " ".join(assemble.validate(bad, self.sheet))
        self.assertIn("duplicate", problems)
        self.assertIn("missing", problems)

    def test_known_answers(self):
        ai = self.ai.set_index("review_id")
        sheet = self.sheet.set_index("review_id")
        # Ambiguous rows reported by the annotators: 51:47, 37:22, 2:17.
        for rid, loc in [("GD204", ("51", "47")), ("GD260", ("37", "22")), ("GD147", ("2", "17"))]:
            self.assertEqual(ai.loc[rid, "ai_label"], "ambiguous")
            self.assertEqual((sheet.loc[rid, "surah"], sheet.loc[rid, "ayah"]), loc)
        self.assertEqual(ai.loc["GD088", "ai_label"], "A")          # barrier between the two seas
        self.assertEqual(sheet.loc["GD088", "lemma_group"], "Hjz HaAjiz")
        self.assertEqual(ai.loc["GD020", "ai_label"], "C")          # bi-a'yunina idiom
        self.assertEqual(ai.loc["GD001", "ai_label"], "A")          # bones

    def test_no_third_party_quotation_markers(self):
        # Third-party works may be cited by reference only.
        refs = self.ai.ai_rationale[self.ai.ai_rationale.str.contains("Jalalayn", case=False)]
        self.assertTrue(refs.str.contains("ad loc").all())


class SampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheet = read_sheet()
        cls.ai = pd.read_csv(AI, usecols=["review_id", "ai_label", "ai_confidence"],
                             dtype=str, keep_default_na=False)
        cls.sample = read_sample_public()

    def test_composition_matches_independent_rule(self):
        ids, n_keep, n_pool, n = independent_sample_ids(self.ai)
        self.assertEqual(list(self.sample.review_id), ids)
        self.assertEqual(builder.select_ids(self.ai), ids)
        self.assertEqual(len(ids), n_keep + n)
        self.assertEqual(n, builder.n_high(n_pool))

    def test_all_medium_low_and_ambiguous_included(self):
        must = self.ai[self.ai.ai_confidence.isin(["low", "medium"]) | (self.ai.ai_label == "ambiguous")]
        self.assertTrue(set(must.review_id) <= set(self.sample.review_id))
        high = self.ai[self.ai.review_id.isin(self.sample.review_id)
                       & (self.ai.ai_confidence == "high") & (self.ai.ai_label != "ambiguous")]
        pool = (self.ai.ai_confidence == "high") & (self.ai.ai_label != "ambiguous")
        self.assertEqual(len(high), int(pool.sum() * 0.2 + 0.5))

    def test_round_half_up(self):
        # 0.2 * n never ends in exactly .5 for integer n, so ties cannot occur here;
        # these cases check ordinary rounding either side of .5.
        self.assertEqual(builder.n_high(229), 46)       # 45.8
        self.assertEqual(builder.n_high(2), 0)          # 0.4
        self.assertEqual(builder.n_high(3), 1)          # 0.6
        self.assertEqual(builder.n_high(13), 3)         # 2.6
        self.assertEqual(builder.n_high(12), 2)         # 2.4
        self.assertEqual(builder.n_high(25), 5)         # 5.0

    def test_sample_rows_identical_to_sheet(self):
        merged = self.sample.merge(self.sheet, on="review_id", suffixes=("", "_sheet"))
        self.assertEqual(len(merged), len(self.sample))
        for c in PUBLIC[1:]:
            self.assertTrue((merged[c] == merged[c + "_sheet"]).all(), c)

    def test_sample_is_blind(self):
        cols = list(pd.read_csv(SAMPLE, nrows=0).columns)
        self.assertEqual(cols, PUBLIC + ["my_label", "notes"])
        leaked = [c for c in cols if re.search(r"ai_|confidence|rationale|reason|guess|gloss|"
                                               r"revelation|period|order|source", c, re.I)]
        self.assertEqual(leaked, [])

    def test_fresh_build_is_blank_and_matches(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "sample.csv"
            with mock.patch.object(builder, "SAMPLE", out), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(builder.main([]), 0)
            fresh = pd.read_csv(out, dtype=str, keep_default_na=False)
            self.assertTrue((fresh.my_label == "").all() and (fresh.notes == "").all())
            self.assertTrue(fresh[PUBLIC].equals(self.sample))
            self.assertTrue(out.with_suffix(".manifest.json").exists())


class OverwriteGuardTests(unittest.TestCase):
    def _sample(self, folder, label="", note=""):
        path = Path(folder) / "sample.csv"
        pd.DataFrame({"review_id": ["GD001", "GD002"], "my_label": ["", label],
                      "notes": [note, ""]}).to_csv(path, index=False)
        return path

    def test_refuses_without_force_and_leaves_file_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            path = self._sample(d, label="A", note="checked")
            before = path.read_bytes()
            with mock.patch.object(builder, "SAMPLE", path), \
                 contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(builder.main([]), 1)
            self.assertEqual(path.read_bytes(), before)
            self.assertIn("REFUSING", err.getvalue())
            self.assertFalse(path.with_suffix(".manifest.json").exists())

    def test_blank_sample_is_rebuilt(self):
        with tempfile.TemporaryDirectory() as d:
            path = self._sample(d, note="   ")
            with mock.patch.object(builder, "SAMPLE", path), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(builder.main([]), 0)
            self.assertGreater(len(pd.read_csv(path)), 2)

    def test_force_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            path = self._sample(d, label="B")
            with mock.patch.object(builder, "SAMPLE", path), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(builder.main(["--force"]), 0)
            self.assertEqual(builder.filled_label_cells(path), 0)

    def test_assembler_refuses_to_overwrite_labels(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ai.csv"
            path.write_text("existing\n")
            with mock.patch.object(assemble, "AI_LABELS", path), \
                 contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(assemble.main([str(Path(d) / "part.csv")]), 1)
            self.assertEqual(path.read_text(), "existing\n")
            self.assertIn("REFUSING", err.getvalue())


class SourceHygieneTests(unittest.TestCase):
    FILES = [ROOT / "src/review/assemble_ai_gloss_labels.py",
             ROOT / "src/review/build_human_check_sample.py"]

    def test_no_restricted_or_chronology_references(self):
        pat = re.compile(r"restricted|revelation|period|chronolog|noldeke|nöldeke|tanzil_revelation|"
                         r"surah_revelation|blind_key|nature_word_matches|word_semantic_domains|gloss_en",
                         re.I)
        for f in self.FILES:
            self.assertEqual(pat.findall(f.read_text(encoding="utf-8")), [], f.name)

    def test_sheet_read_without_label_columns(self):
        self.assertNotIn("my_label", assemble.SHEET_PUBLIC_COLUMNS)
        self.assertNotIn("notes", assemble.SHEET_PUBLIC_COLUMNS)
        for f in self.FILES:
            text = f.read_text(encoding="utf-8")
            for call in re.findall(r"read_csv\([^)]*\)", text):
                if re.search(r"\b(path|SHEET|AI_LABELS)\b", call):
                    self.assertIn("usecols", call, f"{f.name}: {call}")


if __name__ == "__main__":
    unittest.main()
