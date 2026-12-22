"""Modern spelling for every Qur'an word.

The morphology table spells words the Uthmanic way (لوقح); tafsirs and poems use modern spelling (لواقح).
Any search for a Qur'an word in another book must use both.
"""
from __future__ import annotations

import re

import pandas as pd

from .common import ROOT, norm


def _bones(x: str) -> str:
    return re.sub("[اويءه ]", "", norm(x))


def words_with_modern() -> pd.DataFrame:
    """The word table plus `form` (Uthmanic, normalised) and `modern` (Tanzil simple-clean, normalised)."""
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", low_memory=False,
                    usecols=["surah", "ayah", "word_position_in_ayah", "original_word", "root"])
    w["form"] = w.original_word.map(norm)
    lines = [x.strip() for x in open(ROOT / "data/raw/quran-simple-clean.txt", encoding="utf-8")]
    lines = [x for x in lines if x and not x.startswith("#")][:6236]
    out, basmala = [], norm("بسم الله الرحمن الرحيم").split()
    for line, ((s, a), g) in zip(lines, w.groupby(["surah", "ayah"], sort=True)):
        m = norm(line.split("|")[-1]).split()
        forms, res, j = g.form.tolist(), [], 0
        # the word table keeps the basmala at the head of a surah; keep both texts the same
        if m[:4] == basmala and forms[0] != "بسم":
            m = m[4:]
        for k, f in enumerate(forms):
            left = len(forms) - k - 1
            take, extra = 1, len(m) - j - left - 1        # extra = modern words still to be merged
            while take <= extra and _bones(" ".join(m[j: j + take])) != _bones(f):
                take += 1
            if take > extra + 1 or (extra > 0 and _bones(" ".join(m[j: j + take])) != _bones(f)):
                take = 1
            # a particle such as "ya" has no bones of its own, so pull it in when it starts the word
            if take == 1 and extra > 0 and m[j] in ("يا", "ها", "او") and _bones(m[j]) == _bones(f) == "" and len(f) > len(m[j]) + 1:
                take = 2
            res.append(" ".join(m[j: j + take])); j += take
        out += res
    w["modern"] = out
    return w


if __name__ == "__main__":
    w = words_with_modern()
    bad = w[[_bones(a) != _bones(b) for a, b in zip(w.form, w.modern)]]
    print("words", len(w), "| spelled differently", int((w.form != w.modern).sum()), "| misaligned", len(bad))
    print(bad.head(12)[["surah", "ayah", "form", "modern"]].to_string())
    print(w[(w.surah == 15) & (w.ayah == 22)].modern.tolist())
