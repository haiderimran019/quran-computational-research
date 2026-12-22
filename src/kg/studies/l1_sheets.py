"""L1: draw the 300 verses and write one sheet per reader.  Plan: prereg/L1_labels.md (frozen before this file was written)

Run once:  .venv-embed/bin/python -m src.kg.studies.l1_sheets
It refuses to overwrite existing sheets, so filled answers cannot be lost.
"""
import numpy as np
import pandas as pd

from src.confirmatory.natural_world_period import ruling_frame

from ..build_tafsir import verse_table
from ..common import ROOT, SEED
from .tafsir_text import nature_verses

OUT = ROOT / "docs/review/kg/L1"
SEEN = ROOT / "docs/review/kg/S2_ruling_or_nature.csv"      # the 60 verses that shaped the rules
PER_GROUP = 75


def groups() -> dict[str, list]:
    """The four groups of the plan, using the OLD labels."""
    r = ruling_frame(); rul = set(r.index[r.astype(bool)]); nat = nature_verses()
    every = set(zip(verse_table().surah, verse_table().ayah))
    return {"ruling_only": sorted(rul - nat), "nature_only": sorted(nat - rul),
            "both": sorted(rul & nat), "neither": sorted(every - rul - nat)}


def draw() -> pd.DataFrame:
    rng = np.random.default_rng(SEED); s = pd.read_csv(SEEN, encoding="utf-8-sig"); seen = set(zip(s.surah, s.ayah))
    rows = []
    for name, verses in groups().items():
        free = [v for v in verses if v not in seen]
        rows += [(name, *free[i]) for i in rng.choice(len(free), PER_GROUP, replace=False)]
    d = pd.DataFrame(rows, columns=["old_group", "surah", "ayah"]).sample(frac=1, random_state=SEED).reset_index(drop=True)
    d.insert(0, "id", d.index + 1)
    return d


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if list(OUT.glob("*.csv")):
        raise SystemExit("Sheets already exist. Not overwriting.")
    d = draw(); text = verse_table().set_index(["surah", "ayah"]).text
    sheet = pd.DataFrame({"id": d.id, "surah": d.surah, "ayah": d.ayah,
                          "verse_before": [text.get((s, a - 1), "") for s, a in zip(d.surah, d.ayah)],
                          "VERSE_TO_GRADE": [text[s, a] for s, a in zip(d.surah, d.ayah)],
                          "verse_after": [text.get((s, a + 1), "") for s, a in zip(d.surah, d.ayah)],
                          "ruling_0_1_2_unsure": "", "nature_0_1_2_unsure": "", "tags": "", "note": ""})
    # the second reader gets another order, so tiredness does not hit the same verses
    for name, x in (("reader_A.csv", sheet), ("reader_B.csv", sheet.sample(frac=1, random_state=SEED + 1))):
        x.to_csv(OUT / name, index=False, encoding="utf-8-sig")          # -sig: Excel shows Arabic correctly
    d[["id", "old_group"]].to_csv(OUT / "key_do_not_open_first.csv", index=False, encoding="utf-8-sig")
    print({k: len(v) for k, v in groups().items()}, d.old_group.value_counts().to_dict())


if __name__ == "__main__":
    main()
