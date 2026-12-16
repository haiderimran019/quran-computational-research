"""Build the natural-world mention table (Step 9): one row per nature mention.

A nature mention is one QAC word matched to one lexicon concept. A word that matches two
concepts gives two rows.

Two match bases:

* ``strict_lexicon``: lexicon entries without a gloss rule, matched on QAC root + lemma
  (+ POS unless ``any``), exactly as in Task 2 and the nature discovery pack.
* ``human_gloss_review``: the 15 gloss-dependent entries. Their senses come only from the
  owner's labels in ``docs/review/gloss_disambiguation_review.csv`` (column ``my_label``),
  turned into concepts by ``data/reference/gloss_review_label_map.csv``. The uncleared
  English glosses are never read.

The gloss rows are used only when every review row is labelled. Until then the table is
strict-only and the manifest records ``gloss_review_status = pending``. Labels are never
used piecemeal, so a half-finished review cannot leak into the table.

Output: ``data/processed/natural_world_mentions.csv`` + manifest. It moves to
``data/validated/`` only after Step 8 (lexicon v2) is reviewed; that is a separate,
deliberate step.

No revelation period or order, no ``data/restricted/``, no glosses or tafsir are read.
Reruns are byte-identical.

Run: python -m src.build_natural_world_mentions
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.atlas.common import PROCESSED, ROOT, write_manifest

LEX = ROOT / "data/reference/nature_science_lexicon_v1.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
REVIEW = ROOT / "docs/review/gloss_disambiguation_review.csv"
LABEL_MAP = ROOT / "data/reference/gloss_review_label_map.csv"
OUT = PROCESSED / "natural_world_mentions.csv"
BUILDER = "src/build_natural_world_mentions.py"
N_REVIEW_ROWS = 281

POLICY = ("Descriptive table of nature-lexicon matches in QAC v0.4 morphology and the Tanzil "
          "Uthmani text. Gloss-dependent senses come only from the owner's blind review labels. "
          "No revelation period or order, no access-limited data, no glosses or tafsir. "
          "Observations about the text, not evidence of origin.")

COLUMNS = {
    "mention_id": "Stable row id NWM00001..., in text order (surah, ayah, word position, concept_id)",
    "surah": "Surah number (1-114)",
    "ayah": "Ayah number within the surah",
    "word_position_in_ayah": "Word position in the ayah, counting the surah-initial basmala as words 1-4 (master word table)",
    "original_word": "The word as written in the Tanzil Uthmani text",
    "root": "QAC root (Buckwalter)",
    "lemma": "QAC lemma (Buckwalter)",
    "part_of_speech": "QAC part-of-speech tags of the word's segments, '|'-joined",
    "concept_id": "Lexicon v1 concept matched by this word",
    "domain": "Lexicon v1 domain of the concept",
    "subdomain": "Lexicon v1 subdomain of the concept",
    "sense": "Sense flag from the review label map (physical / figurative / covering); blank for strict matches and for reviewed senses without a flag",
    "match_basis": "strict_lexicon (root+lemma+POS) or human_gloss_review (owner's label in the gloss review sheet)",
    "review_id": "Gloss review row id (GDnnn) for human_gloss_review rows; blank otherwise",
}


def _words() -> pd.DataFrame:
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "lemma", "root", "part_of_speech", "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].drop(columns="raw_morphology_analysis")
    return m.fillna("").reset_index(drop=True)


def _lexicon() -> pd.DataFrame:
    return pd.read_csv(LEX, dtype=str).fillna("")


def strict_mentions(m: pd.DataFrame, lex: pd.DataFrame) -> pd.DataFrame:
    strict = lex[lex.gloss_regex == ""]
    pos_lists = [str(p).split("|") for p in m.part_of_speech]
    parts = []
    for e in strict.itertuples():
        hit = m.root.isin(e.root.split("|")) & m.lemma.isin(e.lemma.split("|"))
        if e.pos != "any":
            hit &= pd.Series([e.pos in pl for pl in pos_lists], index=m.index)
        sub = m[hit].copy()
        sub["concept_id"] = e.concept_id
        parts.append(sub)
    out = pd.concat(parts, ignore_index=True)
    out["sense"] = ""
    out["match_basis"] = "strict_lexicon"
    out["review_id"] = ""
    return out


def read_review() -> tuple[pd.DataFrame, dict]:
    """Return the review sheet and a status dict. Raises on a malformed sheet."""
    r = pd.read_csv(REVIEW, dtype=str, keep_default_na=False)
    if len(r) != N_REVIEW_ROWS or r.review_id.duplicated().any():
        raise ValueError(f"{REVIEW.name}: expected {N_REVIEW_ROWS} unique rows, got {len(r)}")
    r["my_label"] = r.my_label.str.strip()
    lab = r.my_label.str.upper()
    allowed = {"A", "B", "C", "AMBIGUOUS", ""}
    bad = r[~lab.isin(allowed)]
    if len(bad):
        raise ValueError(f"Unrecognised labels in {REVIEW.name}: {sorted(set(bad.my_label))[:10]}")
    r["label"] = lab
    filled = int((lab != "").sum())
    status = {
        "gloss_review_status": "complete" if filled == len(r) else "pending",
        "gloss_review_rows": int(len(r)),
        "gloss_review_labelled": filled,
        "gloss_review_ambiguous": int((lab == "AMBIGUOUS").sum()),
    }
    return r, status


def reviewed_mentions(m: pd.DataFrame, r: pd.DataFrame) -> pd.DataFrame:
    lm = pd.read_csv(LABEL_MAP, dtype=str, keep_default_na=False)
    key = {(g, l): (c, s) for g, l, c, s in zip(lm.lemma_group, lm.label, lm.concept_id, lm.sense)}
    rows = []
    for x in r.itertuples():
        if x.label == "AMBIGUOUS":
            continue
        if (x.lemma_group, x.label) not in key:
            raise ValueError(f"{x.review_id}: no label-map entry for {x.lemma_group!r} / {x.label}")
        concept, sense = key[(x.lemma_group, x.label)]
        if concept:
            rows.append({"surah": int(x.surah), "ayah": int(x.ayah),
                         "word_position_in_ayah": int(x.word_position_in_ayah),
                         "concept_id": concept, "sense": sense, "review_id": x.review_id})
    rev = pd.DataFrame(rows, columns=["surah", "ayah", "word_position_in_ayah", "concept_id",
                                      "sense", "review_id"])
    out = rev.merge(m, on=["surah", "ayah", "word_position_in_ayah"], how="left",
                    validate="many_to_one")
    lost = out[out.lemma.isna()]
    if len(lost):
        raise ValueError(f"Review rows not found in morphology: {list(lost.review_id)[:10]}")
    out["match_basis"] = "human_gloss_review"
    return out


def check_review_locations(m: pd.DataFrame, r: pd.DataFrame) -> None:
    """Every review row must still point at a word with its root and lemma."""
    j = r.astype({"surah": int, "ayah": int, "word_position_in_ayah": int}).merge(
        m, on=["surah", "ayah", "word_position_in_ayah"], how="left", suffixes=("", "_m"))
    bad = j[(j.root != j.root_m) | (j.lemma != j.lemma_m)]
    if len(bad):
        raise ValueError(f"Review rows no longer match morphology: {list(bad.review_id)[:10]}")


def build() -> tuple[pd.DataFrame, dict]:
    m, lex = _words(), _lexicon()
    r, status = read_review()
    check_review_locations(m, r)
    parts = [strict_mentions(m, lex)]
    if status["gloss_review_status"] == "complete":
        parts.append(reviewed_mentions(m, r))
    df = pd.concat(parts, ignore_index=True)
    dom = lex.set_index("concept_id")
    df["domain"] = df.concept_id.map(dom.domain)
    df["subdomain"] = df.concept_id.map(dom.subdomain)
    if df.domain.isna().any():
        raise ValueError(f"Concepts missing from lexicon: {sorted(set(df[df.domain.isna()].concept_id))}")
    df = df.sort_values(["surah", "ayah", "word_position_in_ayah", "concept_id"]).reset_index(drop=True)
    if df.duplicated(["surah", "ayah", "word_position_in_ayah", "concept_id"]).any():
        raise ValueError("Duplicate (word, concept) rows")
    df.insert(0, "mention_id", [f"NWM{i:05d}" for i in range(1, len(df) + 1)])
    df = df[list(COLUMNS)]
    status.update({
        "dataset_layer": "data/processed",
        "status": ("provisional: strict lexicon only, gloss review pending"
                   if status["gloss_review_status"] == "pending"
                   else "provisional: strict lexicon + reviewed gloss senses; awaits Step 8 lexicon v2"),
        "nature_ayahs": int(df[["surah", "ayah"]].drop_duplicates().shape[0]),
        "nature_words": int(df[["surah", "ayah", "word_position_in_ayah"]].drop_duplicates().shape[0]),
        "concepts_present": int(df.concept_id.nunique()),
    })
    return df, status


def main() -> None:
    df, status = build()
    df.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    write_manifest(OUT, df, BUILDER, [LEX, MORPH, REVIEW, LABEL_MAP],
                   ["surah", "ayah", "word_position_in_ayah", "concept_id"], COLUMNS, POLICY,
                   extra=status)
    print(f"{OUT.relative_to(ROOT)}: {len(df)} mentions, {status['nature_ayahs']} ayahs, "
          f"gloss review {status['gloss_review_status']} "
          f"({status['gloss_review_labelled']}/{status['gloss_review_rows']})")


if __name__ == "__main__":
    main()
