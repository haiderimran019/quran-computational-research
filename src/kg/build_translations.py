"""Phase 2: translations from Tanzil (layer b), one row per verse and translator.

Output: translations.parquet (private) and translations_index.csv (public: who, language, coverage).
"""
from __future__ import annotations

import re

import pandas as pd

from .common import PRIVATE, PUBLIC, RAW


def build() -> None:
    rows, info = [], []
    for path in sorted((RAW / "translations").glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        name = re.search(r"#\s+Translator: (.*)", text)
        n = 0
        for line in text.splitlines():
            m = re.match(r"^(\d+)\|(\d+)\|(.*)$", line)
            if m:
                rows.append((path.stem, path.stem[:2], int(m[1]), int(m[2]), m[3].strip()))
                n += 1
        info.append((path.stem, path.stem[:2], name[1].strip() if name else "", n))
    t = pd.DataFrame(rows, columns=["translation", "lang", "surah", "ayah", "text"])
    PRIVATE.mkdir(parents=True, exist_ok=True)
    t.to_parquet(PRIVATE / "translations.parquet", index=False)
    i = pd.DataFrame(info, columns=["translation", "lang", "translator", "verses"])
    i.to_csv(PUBLIC / "translations_index.csv", index=False)
    print(i.to_string())
    assert (i.verses == 6236).all(), "a translation is incomplete"


if __name__ == "__main__":
    build()
