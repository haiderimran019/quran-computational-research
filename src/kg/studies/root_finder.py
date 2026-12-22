"""A small root finder used on every text in S3, so that no text gets special treatment.

It strips prefixes and suffixes, tries the common Arabic word shapes, and keeps only roots that have an
article in Ibn Faris' dictionary. It never sees the Qur'an's own root annotation.
"""
from __future__ import annotations

import re
from functools import lru_cache

from ..common import RAW, norm, root_key

PRE = {"": 0, "و": 1, "ف": 1, "ب": 1, "ل": 1, "ك": 1.2, "ال": .3, "وال": .5, "فال": .5, "بال": .5, "كال": .6,
       "لل": .6, "ولل": .7, "وب": 1.3, "فب": 1.3, "ول": 1.3, "فل": 1.3, "وبال": .7, "ا": 1.2, "س": 1.6, "فس": 1.7, "وس": 1.7}
SUF = {"": 0, "ه": .6, "ها": .6, "هم": .6, "هن": .7, "هما": .7, "ك": 1, "كم": .6, "كن": 1, "كما": .8, "نا": .6, "ني": .8,
       "ي": 1, "وا": .5, "ون": .4, "ين": .4, "ان": .7, "ات": .5, "ت": .9, "تم": .8, "تن": 1.2, "ا": .7, "ن": 1.1, "و": 1.2,
       "وه": .9, "وها": .9, "وهم": .9, "ناه": .9, "ناهم": .9, "ناها": .9, "ناكم": .9, "تهم": .9, "ته": 1, "تكم": .9, "تي": 1.1,
       "اتنا": .9, "اتهم": .9, "اته": .9, "وني": .9, "تنا": 1, "يه": 1, "اتي": 1, "ونه": .8, "ونهم": .8, "ونها": .8, "اه": 1,
       "ونكم": .9, "نكم": 1.1, "نهم": 1.1, "ينا": 1.1, "وك": 1.2, "اهم": 1, "يهم": 1, "تها": 1, "يين": .8}
# word shapes: 1 2 3 are the root letters
SHAPES = [("123", 0), ("1ا23", .3), ("12ا3", .4), ("12و3", .4), ("12ي3", .4), ("م123", .3), ("م12و3", .3), ("م12ا3", .5),
          ("م1ا23", .4), ("م12ي3", .4), ("ا123", .4), ("ا12ا3", .4), ("ي123", .3), ("ت123", .4), ("ن123", .5), ("ي1ا23", .5),
          ("ت1ا23", .6), ("ن1ا23", .7), ("تت123", .7), ("يت123", .5), ("مت123", .6), ("ت12ي3", .6), ("ان123", .7),
          ("ين123", .7), ("من123", .7), ("ا1ت23", .6), ("ي1ت23", .6), ("م1ت23", .6), ("ت1ت23", .7), ("ن1ت23", .8),
          ("ا1ت2ا3", .7), ("است123", .4), ("يست123", .4), ("تست123", .5), ("نست123", .6), ("مست123", .4), ("است12ا3", .5),
          ("1و123", 1.5), ("1وا23", .6), ("م1ا2ي3", .6), ("12ا3ي", .9), ("ا1ا2ي3", .7), ("1ا2و3", .7), ("يت1ا23", .7)]
# shapes with a weak or doubled letter: (pattern, how to rebuild the root)
WEAK = [("1ا3", "1و3", .5), ("1ا3", "1ي3", .55), ("1ي3", "1و3", .8), ("13", "1و3", 1.1), ("13", "1ي3", 1.15),
        ("ي1و3", "1و3", .4), ("ي1ي3", "1ي3", .4), ("ي1ي3", "1و3", .7), ("ت1و3", "1و3", .5), ("ا1ا3", "1و3", .6), ("ي1ا3", "1و3", .6),
        ("م1ا3", "1و3", .6), ("م1ي3", "1و3", .7), ("م1ي3", "1ي3", .75), ("ا1و3", "1و3", .6), ("ت1ي3", "1ي3", .6),
        ("12", "12و", .9), ("12ا", "12و", .5), ("12ي", "12و", .5), ("12و", "12و", .5), ("ي12ي", "12و", .4), ("ي12و", "12و", .4),
        ("ت12ي", "12و", .5), ("ت12و", "12و", .5), ("ا12ي", "12و", .5), ("ا12", "12و", .9), ("ي12", "12و", .7), ("م12ي", "12و", .6),
        ("1ا2", "12و", 1), ("1ا2ي", "12و", .5), ("12ا", "12ا", .6), ("ت12", "12و", .9), ("ن12و", "12و", .6), ("ن12ي", "12و", .6),
        ("يت12ي", "12و", .6), ("ا1ت2ي", "12و", .6), ("ي1ت2ي", "12و", .7), ("م1ت2ي", "12و", .7),
        ("12", "12", .5), ("ي12", "12", .6), ("ت12", "12", .7), ("ا12", "12", .7), ("12ا2", "12", .4), ("12ي2", "12", .4),
        ("12و2", "12", .5), ("122", "12", .4), ("م12", "12", .8), ("ا12ا2", "12", .5), ("ن12", "12", .9), ("1ا2", "12", .9),
        ("ي23", "و23", .7), ("ت23", "و23", .8), ("مي2ا3", "و23", .5), ("مو23", "و23", .5), ("ا2ت3", "و23", 1.2), ("يو23", "و23", .5), ("ات23", "و23", .6), ("مت23", "و23", .8), ("تت23", "و23", .8), ("يت23", "و23", .8),
        ("ا23", "ا23", .3), ("ي23", "ا23", .9), ("يا23", "ا23", .4), ("تا23", "ا23", .5), ("نا23", "ا23", .7), ("ما23", "ا23", .7), ("مو23", "ا23", .6), ("يو23", "ا23", .5), ("تو23", "ا23", .6),
        ("23", "ا23", 1.3), ("12", "12ا", 1.0), ("13", "1ا3", 1.2), ("1ي3", "1ا3", .9), ("ي13", "1ا3", 1.0)]


def _rx(p: str) -> re.Pattern:
    seen, out = set(), ""
    for c in p:
        if c in "123":
            out += f"(?P=r{c})" if c in seen else f"(?P<r{c}>.)"
            seen.add(c)
        else:
            out += c
    return re.compile(out + r"\Z")


RULES = [(_rx(p), p_out, cost) for p, p_out, cost in [(p, "123", c) for p, c in SHAPES] + WEAK]


@lru_cache(None)
def dictionary() -> dict[str, str]:
    """root key -> Ibn Faris' own words on it (verse and poetry quotations removed)."""
    path = next((RAW / "openiti").glob("*MucjamMaqayis*"))
    t = path.read_text(encoding="utf-8").split("#META#Header#End#", 1)[-1]
    t = re.sub(r"\n~~", " ", t)
    t = re.sub(r"PageV\d+P\d+|ms\d+|@\d+@", " ", t)
    t = re.sub(r"@QB@.*?@QE@", " ", t, flags=re.S)
    t = re.sub(r"(?m)^# %.*? %\s*%?(?=[^%]*$)", " ", t)          # a line of poetry; keep prose after it
    parts = re.split(r"\(\s*([\u0621-\u064a]{2,4})\s*\)", t)
    out: dict[str, str] = {}
    for r, body in zip(parts[1::2], parts[2::2]):
        k = root_key(r)
        if len(k) in (2, 3) and len(norm(body)) > 15:
            out[k] = (out.get(k, "") + " " + norm(body)).strip()
    return out


@lru_cache(None)
def find_root(word: str) -> str | None:
    """Best root key for a letters-only word, or None."""
    d, best = dictionary(), {}
    for p, cp in PRE.items():
        if not word.startswith(p):
            continue
        for s, cs in SUF.items():
            if not word.endswith(s) or len(word) - len(p) - len(s) < 2:
                continue
            stem = word[len(p):len(word) - len(s)]
            if len(stem) > 7:
                continue
            for rx, build, cost in RULES:
                m = rx.match(stem)
                if m:
                    g = m.groupdict()
                    k = root_key("".join(g["r" + c] if c in "123" else c for c in build))
                    if k in d:
                        c = cp + cs + cost - min(len(d[k]), 3000) / 6000    # common roots have long articles
                        best[k] = min(c, best.get(k, 99))
    return min(best, key=lambda k: (best[k], k)) if best else None
