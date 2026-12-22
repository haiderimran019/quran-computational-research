"""Read how each era explained a word in a verse (for writing and checking dossiers).

python -m src.kg.read_verse muqatil,tabari,razi 21:30=رتقا 78:7=اوتاد
prints a short window around the word in each chosen tafsir, oldest first.
"""
import re
import sys

import pandas as pd

from .common import PRIVATE, PUBLIC, norm


def windows(verse: str, word: str, works: list[str] | None = None, width: int = 260, n: int = 1):
    s, a = map(int, verse.split(":"))
    t = pd.read_parquet(PRIVATE / "tafsir.parquet")
    t = t[(t.surah == s) & (t.ayah_from <= a) & (t.ayah_to >= a)]
    death = pd.read_csv(PUBLIC / "tafsir_works.csv").set_index("work").death_ah
    t = t.assign(death=t.work.map(death)).sort_values("death")
    for r in t.itertuples():
        if works and r.work not in works:
            continue
        plain = norm(r.text)
        for m in list(re.finditer(word, plain))[:n]:
            yield r.work, r.death, plain[max(0, m.start() - width // 4): m.start() + width]


if __name__ == "__main__":
    chosen = sys.argv[1].split(",")
    for query in sys.argv[2:]:
        verse, word = query.split("=")
        print("===", verse, word)
        for w, d, x in windows(verse, norm(word), chosen):
            print(f"[{w} {d}] {x}")
