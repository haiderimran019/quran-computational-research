"""Tafsir entries with letters-only text, made once and kept locally (private: third-party text)."""
from __future__ import annotations

from multiprocessing import Pool

import pandas as pd

from ..common import PRIVATE, PUBLIC, ROOT, norm

CACHE = PRIVATE / "tafsir_norm.parquet"


def entries() -> pd.DataFrame:
    """work, surah, ayah_from, ayah_to, words, text (normalised), plus who/when/school/method."""
    if not CACHE.exists():
        t = pd.read_parquet(PRIVATE / "tafsir.parquet", columns=["work", "surah", "ayah_from", "ayah_to", "text"])
        with Pool(4) as pool:
            t["text"] = pool.map(norm, t.text, chunksize=500)
        t["words"] = t.text.str.count(" ") + 1
        t[t.text != ""].to_parquet(CACHE, index=False)
    meta = pd.read_csv(PUBLIC / "tafsir_works.csv", usecols=["work", "death_ah", "tradition", "method", "verses_covered"])
    return pd.read_parquet(CACHE).merge(meta, on="work")


def nature_verses() -> set[tuple[int, int]]:
    m = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv", usecols=["surah", "ayah"])
    return set(zip(m.surah, m.ayah))


def surah_sizes() -> pd.Series:
    return pd.read_csv(ROOT / "data/processed/master_ayah_dataset.csv", usecols=["surah", "ayah"]).groupby("surah").ayah.max()
