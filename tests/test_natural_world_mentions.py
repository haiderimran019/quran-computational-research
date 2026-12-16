"""Tests for src/build_natural_world_mentions.py (Step 9 mention table).

Identity tests recompute the strict matches with plain csv loops written separately from
the builder (no pandas, no shared helpers). The review-path test runs the builder on a
temporary, fully labelled copy of the review sheet, so the path that will be used after
the owner's review is exercised before it is needed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/natural_world_mentions.csv"
MANIFEST = OUT.with_suffix(".manifest.json")
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
LEX = ROOT / "data/reference/nature_science_lexicon_v1.csv"
REVIEW = ROOT / "docs/review/gloss_disambiguation_review.csv"
LABEL_MAP = ROOT / "data/reference/gloss_review_label_map.csv"


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def independent_strict():
    """{(surah, ayah, pos, concept)} recomputed without the builder."""
    lex = [e for e in read(LEX) if not e["gloss_regex"]]
    hits = set()
    for w in read(MORPH):
        if not w["raw_morphology_analysis"]:
            continue
        tags = w["part_of_speech"].split("|")
        for e in lex:
            if w["root"] not in e["root"].split("|"):
                continue
            if w["lemma"] not in e["lemma"].split("|"):
                continue
            if e["pos"] != "any" and e["pos"] not in tags:
                continue
            hits.add((int(w["surah"]), int(w["ayah"]), int(w["word_position_in_ayah"]),
                      e["concept_id"]))
    return hits


@unittest.skipUnless(OUT.exists() and MORPH.exists(), "needs built mention table and morphology")
class TestMentionTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read(OUT)
        cls.man = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_manifest_hash_and_count(self):
        self.assertEqual(self.man["output_sha256"], hashlib.sha256(OUT.read_bytes()).hexdigest())
        self.assertEqual(self.man["row_count"], len(self.rows))

    def test_no_forbidden_inputs(self):
        for i in self.man["inputs"]:
            p = i["path"]
            self.assertNotIn("restricted", p)
            self.assertNotIn("revelation", p)
            self.assertNotIn("gloss", p.replace("gloss_disambiguation_review", "")
                             .replace("gloss_review_label_map", ""))

    def test_strict_rows_match_independent_count(self):
        got = {(int(r["surah"]), int(r["ayah"]), int(r["word_position_in_ayah"]), r["concept_id"])
               for r in self.rows if r["match_basis"] == "strict_lexicon"}
        self.assertEqual(got, independent_strict())

    def test_barzakh_rootless_entry_is_matched(self):
        # Lexicon 'barrier' has no root on purpose; the older loaders missed it (NaN root).
        locs = sorted((r["surah"], r["ayah"]) for r in self.rows if r["concept_id"] == "barrier")
        self.assertEqual(locs, [("23", "100"), ("25", "53"), ("55", "20")])

    def test_ids_and_order(self):
        self.assertEqual([r["mention_id"] for r in self.rows],
                         [f"NWM{i:05d}" for i in range(1, len(self.rows) + 1)])
        keys = [(int(r["surah"]), int(r["ayah"]), int(r["word_position_in_ayah"]), r["concept_id"])
                for r in self.rows]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(keys), len(set(keys)))

    def test_pending_review_means_strict_only(self):
        labelled = sum(1 for r in read(REVIEW) if r["my_label"].strip())
        bases = {r["match_basis"] for r in self.rows}
        if labelled < len(read(REVIEW)):
            self.assertEqual(self.man["gloss_review_status"], "pending")
            self.assertEqual(bases, {"strict_lexicon"})
        else:
            self.assertEqual(self.man["gloss_review_status"], "complete")


class TestLabelMap(unittest.TestCase):
    def test_covers_every_sheet_option(self):
        lm = {(r["lemma_group"], r["label"]) for r in read(LABEL_MAP)}
        for r in read(REVIEW):
            for opt in r["options"].split(" | "):
                self.assertIn((r["lemma_group"], opt.split("=")[0].strip()), lm)

    def test_concepts_exist_and_are_gloss_entries(self):
        gloss = {e["concept_id"] for e in read(LEX) if e["gloss_regex"]}
        for r in read(LABEL_MAP):
            if r["concept_id"]:
                self.assertIn(r["concept_id"], gloss, r)


@unittest.skipUnless(MORPH.exists(), "needs morphology")
class TestReviewPath(unittest.TestCase):
    """Run the builder on a fully labelled temporary sheet (every row 'A', 3 ambiguous)."""

    def test_complete_review_adds_reviewed_rows(self):
        import src.build_natural_world_mentions as b
        with tempfile.TemporaryDirectory() as d:
            sheet = Path(d) / "review.csv"
            rows = read(REVIEW)
            for i, r in enumerate(rows):
                r["my_label"] = "ambiguous" if i < 3 else "a"
            with open(sheet, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            old = b.REVIEW
            b.REVIEW = sheet
            try:
                df, status = b.build()
            finally:
                b.REVIEW = old
        self.assertEqual(status["gloss_review_status"], "complete")
        self.assertEqual(status["gloss_review_ambiguous"], 3)
        rev = df[df.match_basis == "human_gloss_review"]
        self.assertEqual(len(rev), len(rows) - 3)
        lm = {(r["lemma_group"], r["label"]): r["concept_id"] for r in read(LABEL_MAP)}
        want = {r["review_id"]: lm[(r["lemma_group"], "A")] for r in rows[3:]}
        self.assertEqual(dict(zip(rev.review_id, rev.concept_id)), want)

    def test_bad_label_is_rejected(self):
        import src.build_natural_world_mentions as b
        with tempfile.TemporaryDirectory() as d:
            sheet = Path(d) / "review.csv"
            shutil.copy(REVIEW, sheet)
            rows = read(sheet)
            rows[0]["my_label"] = "spring"
            with open(sheet, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            old = b.REVIEW
            b.REVIEW = sheet
            try:
                with self.assertRaises(ValueError):
                    b.build()
            finally:
                b.REVIEW = old


if __name__ == "__main__":
    unittest.main()
