"""Assemble the Ayah Atlas: one row per Kufi ayah, every angle family joined.

Each column is prefixed or documented with its family and source file, and
its description is taken from the source manifest when one exists. Joins are
validated 1:1 on (surah, ayah); a row-count change is an error.

Output: data/processed/atlas/ayah_atlas.csv (+ manifest)
"""
from __future__ import annotations

import json

import pandas as pd

from .common import ATLAS, PROCESSED, ROOT, write_manifest

BUILDER = "src/atlas/build_ayah_atlas.py"

FAMILIES = [
    # (family, path, columns or None for all, prefix)
    ("structure", ATLAS / "ayah_structure.csv", None, ""),
    ("length", PROCESSED / "master_ayah_dataset.csv",
     ["raw_whitespace_token_count", "letter_bearing_word_count", "letter_count",
      "average_letters_per_letter_bearing_word", "relative_position", "surah_ayah_count"], "len_"),
    ("morphology", ROOT / "data/validated/ayah_morphology_features.csv", None, ""),
    ("composition", ROOT / "data/validated/ayah_morphology_composition_features.csv", None, "comp_"),
    ("trigram", PROCESSED / "ayah_word_trigram_features.csv", None, "tri_"),
    ("counting", ATLAS / "ayah_counting_system_features.csv", None, "cnt_"),
    ("rhyme", ATLAS / "ayah_rhyme_features.csv", None, "rhy_"),
    ("qiraat", ATLAS / "ayah_qiraat_features.csv", None, ""),
    ("concordance", ATLAS / "ayah_edition_concordance.csv", None, "ed_"),
    ("lexical", ATLAS / "ayah_lemma_lsa.csv", None, ""),
]


def _source_desc(path):
    m = path.with_suffix(".manifest.json")
    if m.exists():
        cols = json.loads(m.read_text()).get("columns", {})
        return {c: v.get("description", "") for c, v in cols.items()}
    return {}


def main():
    atlas = None
    desc, family_of = {}, {}
    inputs = []
    for fam, path, cols, prefix in FAMILIES:
        df = pd.read_csv(path)
        inputs.append(path)
        keep = [c for c in (cols or df.columns) if c not in ("surah", "ayah")]
        if atlas is not None:
            keep = [c for c in keep if prefix + c not in atlas.columns]
        part = df[["surah", "ayah"] + keep].rename(columns={c: prefix + c for c in keep})
        sd = _source_desc(path)
        for c in keep:
            desc[prefix + c] = f"[{fam}] " + (sd.get(c) or f"Column {c} from {path.relative_to(ROOT)}.")
            family_of[prefix + c] = fam
        if atlas is None:
            atlas = part
        else:
            n = len(atlas)
            atlas = atlas.merge(part, on=["surah", "ayah"], how="left", validate="1:1")
            assert len(atlas) == n
        print(f"{fam:12s} +{len(keep):4d} cols  <- {path.relative_to(ROOT)}")
    assert len(atlas) == 6236 and not atlas.duplicated(["surah", "ayah"]).any()
    desc["surah"], desc["ayah"] = "Surah number.", "Ayah number (Kufi/Hafs)."
    out = ATLAS / "ayah_atlas.csv"
    atlas.to_csv(out, index=False)
    write_manifest(out, atlas, BUILDER, inputs, ["surah", "ayah"], desc,
                   "Join of documented families; no values are imputed. Missing values mean the family does not define the feature for that ayah.",
                   extra={"families": {f: [c for c, x in family_of.items() if x == f] for f, *_ in FAMILIES}})
    print(f"Ayah Atlas: {atlas.shape[0]} rows x {atlas.shape[1]} columns")


if __name__ == "__main__":
    main()
