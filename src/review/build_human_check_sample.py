"""Blind human check sample of the AI gloss labels.

EXPLORATORY. Builds docs/review/human_check_sample.csv (+ .manifest.json): a
subset of docs/review/gloss_disambiguation_review.csv for a human to label, so
that human-vs-AI agreement can be measured afterwards.

Selection rule (reproducible from docs/review/gloss_ai_labels.csv + SEED):
  1. every row whose ai_confidence is low or medium;
  2. every row whose ai_label is 'ambiguous';
  3. a fixed-seed random 20% of the remaining rows (high confidence, not
     ambiguous). The number drawn is round-half-up(0.20 * pool size). The draw
     ranks the pool by sha256("<SEED>:<review_id>") (hex, ascending) and takes
     the first n. This needs no random-number library, so it is stable across
     numpy versions.

The sample is BLIND: it carries no AI label, confidence, rationale or selection
reason, and my_label / notes are blank. Rows are sorted by review_id. The sheet
is read with usecols that exclude my_label and notes. The existing SAMPLE's
my_label / notes cells are only counted (filled_label_cells), never shown: the
script refuses to overwrite a sample with any filled cell unless --force.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from src.atlas.common import ROOT, write_manifest
from src.review.assemble_ai_gloss_labels import (AI_LABELS, AMBIGUOUS, SHEET, load_sheet_public)
from src.review.build_gloss_review_sheet import filled_label_cells

SAMPLE = ROOT / "docs/review/human_check_sample.csv"
SEED = 20261128
HIGH_FRACTION = Decimal("0.20")
ALWAYS_CONFIDENCE = ("low", "medium")
SAMPLE_COLUMNS = ["review_id", "lemma_group", "surah", "ayah", "word_position_in_ayah",
                  "surface_form", "options", "context", "ayah_arabic", "my_label", "notes"]


def n_high(pool_size: int) -> int:
    return int((HIGH_FRACTION * pool_size).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def rank_key(review_id: str) -> str:
    return hashlib.sha256(f"{SEED}:{review_id}".encode("utf-8")).hexdigest()


def select_ids(ai: pd.DataFrame) -> list[str]:
    """review_ids in the sample, sorted."""
    always = ai.ai_confidence.isin(ALWAYS_CONFIDENCE) | (ai.ai_label == AMBIGUOUS)
    pool = sorted(ai.review_id[~always], key=rank_key)
    return sorted(set(ai.review_id[always]) | set(pool[:n_high(len(pool))]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true",
                    help="overwrite the sample even if my_label/notes contain entries")
    args = ap.parse_args(argv)
    filled = filled_label_cells(SAMPLE)
    if filled and not args.force:
        print(f"REFUSING to overwrite {SAMPLE}: {filled} my_label/notes cell(s) are filled in. "
              "Copy the file elsewhere, then rerun with --force.", file=sys.stderr)
        return 1
    ai = pd.read_csv(AI_LABELS, usecols=["review_id", "ai_label", "ai_confidence"],
                     dtype=str, keep_default_na=False)
    sheet = load_sheet_public()
    assert sorted(ai.review_id) == sorted(sheet.review_id), "AI labels must cover the sheet"
    ids = select_ids(ai)
    sample = sheet[sheet.review_id.isin(ids)].copy()
    sample["my_label"] = ""
    sample["notes"] = ""
    sample = sample[SAMPLE_COLUMNS].sort_values("review_id", kind="mergesort").reset_index(drop=True)
    sample.to_csv(SAMPLE, index=False, lineterminator="\n")
    always = ai.ai_confidence.isin(ALWAYS_CONFIDENCE) | (ai.ai_label == AMBIGUOUS)
    pool = int((~always).sum())
    write_manifest(
        SAMPLE, sample, "src/review/build_human_check_sample.py", [AI_LABELS, SHEET], ["review_id"],
        {
            "review_id": "Row id, same as in gloss_disambiguation_review.csv.",
            "lemma_group": "QAC root and lemma(s) of the group; the options apply to the whole group.",
            "surah": "Surah number.",
            "ayah": "Ayah number.",
            "word_position_in_ayah": "Word position (the surah-initial basmala counts as words 1-4).",
            "surface_form": "The word as written in the Tanzil Uthmani text.",
            "options": "Senses to choose from, as letters.",
            "context": "Three words either side, with the word marked.",
            "ayah_arabic": "The full ayah (Tanzil Uthmani).",
            "my_label": "Reviewer's label (blank when built): one option letter or 'ambiguous'.",
            "notes": "Reviewer's free-text notes (blank when built).",
        },
        "Blind subset of the gloss review sheet. No AI label, confidence, rationale or selection "
        "reason, no English gloss, no dating of the text.",
        extra={"dataset_layer": "docs/review", "status": "review sheet",
               "parameters": {"seed": SEED, "high_fraction": str(HIGH_FRACTION),
                              "rounding": "round half up",
                              "always_included": "ai_confidence in {low, medium} or ai_label == ambiguous",
                              "high_draw": "rank pool by sha256('<seed>:<review_id>'), take first n",
                              "always_included_rows": int(always.sum()),
                              "high_pool_rows": pool, "high_drawn_rows": n_high(pool)}},
    )
    print(f"sample rows: {len(sample)} = {int(always.sum())} always-included "
          f"+ {n_high(pool)} of {pool} high-confidence (20%, round half up)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
