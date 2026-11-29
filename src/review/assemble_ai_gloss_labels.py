"""Assemble the AI (LLM) sense labels for the gloss-disambiguation review sheet.

EXPLORATORY. Three LLM annotator runs (model claude-opus-5-5) each labelled a
disjoint set of lemma groups of docs/review/gloss_disambiguation_review.csv and
wrote a part CSV with the columns review_id, ai_label, ai_confidence,
ai_rationale. This script merges the parts ONCE into

  docs/review/gloss_ai_labels.csv   (+ .manifest.json)

and validates them against the review sheet. The part contents are kept exactly
(no relabelling); the only added column is annotation_source.

Blindness: the sheet is read with an explicit usecols list that excludes the
reviewer's my_label and notes columns, so this script never sees human labels.
The AI labels file must not be opened by the human reviewer until they have
finished labelling (see docs/review/README.md).

Usage:
  python -m src.review.assemble_ai_gloss_labels PART1.csv PART2.csv PART3.csv [--force]
The script refuses to overwrite an existing gloss_ai_labels.csv unless --force.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

from src.atlas.common import ROOT, write_manifest

REVIEW = ROOT / "docs/review"
SHEET = REVIEW / "gloss_disambiguation_review.csv"
AI_LABELS = REVIEW / "gloss_ai_labels.csv"
# Columns of the review sheet this code may read. my_label and notes are never read.
SHEET_PUBLIC_COLUMNS = ["review_id", "lemma_group", "surah", "ayah", "word_position_in_ayah",
                        "surface_form", "root", "lemma", "part_of_speech", "options",
                        "context", "ayah_arabic"]
PART_COLUMNS = ["review_id", "ai_label", "ai_confidence", "ai_rationale"]
AI_COLUMNS = PART_COLUMNS + ["annotation_source"]
ANNOTATION_SOURCE = "llm:claude-opus-5-5"
CONFIDENCE_LEVELS = ("high", "medium", "low")
AMBIGUOUS = "ambiguous"


def load_sheet_public(path: Path = SHEET) -> pd.DataFrame:
    """Review sheet without the reviewer's my_label / notes columns."""
    return pd.read_csv(path, usecols=SHEET_PUBLIC_COLUMNS, dtype=str, keep_default_na=False)


def option_letters(options: str) -> list[str]:
    """'A=spring | B=eye | C=other' -> ['A', 'B', 'C']."""
    return [p.split("=", 1)[0].strip() for p in options.split("|")]


def validate(labels: pd.DataFrame, sheet: pd.DataFrame) -> list[str]:
    """Return a list of problems (empty list = valid)."""
    problems = []
    if list(labels.columns[:len(PART_COLUMNS)]) != PART_COLUMNS:
        problems.append(f"columns {list(labels.columns)} do not start with {PART_COLUMNS}")
        return problems
    dup = labels.review_id[labels.review_id.duplicated()].tolist()
    if dup:
        problems.append(f"duplicate review_ids: {dup}")
    missing = sorted(set(sheet.review_id) - set(labels.review_id))
    extra = sorted(set(labels.review_id) - set(sheet.review_id))
    if missing:
        problems.append(f"review_ids missing: {missing}")
    if extra:
        problems.append(f"review_ids not in sheet: {extra}")
    opts = dict(zip(sheet.review_id, sheet.options))
    for r in labels.itertuples():
        if r.review_id not in opts:
            continue
        allowed = option_letters(opts[r.review_id]) + [AMBIGUOUS]
        if r.ai_label not in allowed:
            problems.append(f"{r.review_id}: label {r.ai_label!r} not in {allowed}")
        if r.ai_confidence not in CONFIDENCE_LEVELS:
            problems.append(f"{r.review_id}: confidence {r.ai_confidence!r}")
        if not str(r.ai_rationale).strip():
            problems.append(f"{r.review_id}: empty rationale")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("parts", nargs="+", type=Path, help="annotator part CSVs")
    ap.add_argument("--force", action="store_true", help="overwrite an existing gloss_ai_labels.csv")
    args = ap.parse_args(argv)
    if AI_LABELS.exists() and not args.force:
        print(f"REFUSING to overwrite {AI_LABELS}: it is the annotated artefact. "
              "Rerun with --force only if you mean to replace it.", file=sys.stderr)
        return 1
    parts = [pd.read_csv(p, dtype=str, keep_default_na=False) for p in args.parts]
    for p, df in zip(args.parts, parts):
        if list(df.columns) != PART_COLUMNS:
            print(f"{p}: unexpected columns {list(df.columns)}", file=sys.stderr)
            return 1
    labels = pd.concat(parts, ignore_index=True)
    labels = labels.sort_values("review_id", kind="mergesort").reset_index(drop=True)
    labels["annotation_source"] = ANNOTATION_SOURCE
    sheet = load_sheet_public()
    problems = validate(labels, sheet)
    if problems:
        print("INVALID AI labels:\n  " + "\n  ".join(problems[:50]), file=sys.stderr)
        return 1
    labels.to_csv(AI_LABELS, index=False, lineterminator="\n")
    part_info = [{"file": p.name, "rows": int(len(df)),
                  "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p, df in zip(args.parts, parts)]
    write_manifest(
        AI_LABELS, labels, "src/review/assemble_ai_gloss_labels.py", [SHEET], ["review_id"],
        {
            "review_id": "Row id of docs/review/gloss_disambiguation_review.csv (GD001...GD281).",
            "ai_label": "LLM sense label: one option letter of that row's options, or 'ambiguous'.",
            "ai_confidence": "LLM self-reported confidence: high, medium or low.",
            "ai_rationale": "LLM's short reason in its own words; third-party works are cited only "
                            "by reference (e.g. 'cf. Jalalayn ad loc.'), never quoted.",
            "annotation_source": "Who produced the label; here always the LLM model id.",
        },
        "LLM annotation of the blind gloss review sheet. Made without reading my_label/notes, "
        "the blind key, any git-ignored key files, English glosses or any dating of the text. "
        "Not a human or lexicographic judgement.",
        extra={"dataset_layer": "docs/review", "status": "exploratory (not pre-registered); AI annotation",
               "parameters": {"annotation_source": ANNOTATION_SOURCE, "parts": part_info,
                              "sheet_columns_read": SHEET_PUBLIC_COLUMNS}},
    )
    print(f"AI labels: {len(labels)} rows -> {AI_LABELS.relative_to(ROOT)}")
    print(labels.groupby(["ai_label"]).size().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
