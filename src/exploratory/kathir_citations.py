"""Extract the Qur'an-to-Qur'an citations in Ibn Kathir's tafsir (Urdu edition) and verify each one.

A citation is printed as a reference such as [7-al-A'raf:23], normally just after the Arabic it
quotes. Three checks need no trust in the edition: the ayah exists, the printed surah name fits the
printed surah number, and the quoted Arabic occurs in the cited ayah(s).

Only references are written out, never commentary text.
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher

import pandas as pd

from src.atlas.common import GITHUB, ROOT

KATHIR = GITHUB / "quran-bil-quran/app/data/tafsirs/ibn-kathir-ur"
TEXT = ROOT / "data/raw/quran-uthmani.txt"
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
REF = re.compile(r"(\d{1,3})\s*[-–۔]\s*([^\d<>\[\]()«»:،,]{2,25}?)\s*[:：]\s*(\d{1,3}(?:\s*[-–،,]\s*\d{1,3}(?![\d]*\s*[-–]\s*[^\d\s]))*)")
QUOTE = re.compile(r"«([^»]{4,})»")


def skeleton(s: str) -> str:
    """Consonantal skeleton shared by Uthmani, simple and Urdu-keyboard spellings (alifs dropped)."""
    s = re.sub(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]", "", s)
    s = re.sub(r"[أإآٱاءٰ]", "", s)
    s = s.translate(str.maketrans({"ی": "ي", "ى": "ي", "ئ": "ي", "ے": "ي", "ک": "ك", "ہ": "ه", "ھ": "ه",
                                   "ۃ": "ه", "ة": "ه", "ۂ": "ه", "ؤ": "و", "ۤ": ""}))
    return re.sub(r"[^\u0621-\u064a]", "", s)


def load_quran() -> dict:
    q = {}
    for line in TEXT.read_text(encoding="utf-8").splitlines():
        p = line.split("|")
        if len(p) == 3 and p[0].isdigit():
            q[int(p[0]), int(p[1])] = skeleton(p[2])
    assert len(q) == 6236
    return q


def load_passages() -> list[dict]:
    """One row per commentary passage, with the ayahs it covers (pointer entries resolved)."""
    raw = {}
    for f in sorted(KATHIR.glob("*.json"), key=lambda p: int(p.stem)):
        raw.update(json.loads(f.read_text(encoding="utf-8")))
    cover = defaultdict(set)
    for k, v in raw.items():
        head = k
        while isinstance(raw[head], str):
            head = raw[head]
        cover[head].add(k)
        if isinstance(v, dict):
            cover[k].update(v.get("ayah_keys") or [])
    key = lambda k: tuple(map(int, k.split(":")))
    return [{"head": key(h), "ayahs": sorted(key(x) for x in c), "text": raw[h]["text"].translate(DIGITS)}
            for h, c in sorted(cover.items(), key=lambda z: key(z[0]))]


def coverage(quote: str, target: str) -> float:
    """Share of the quote's skeleton found in the target, in blocks of 4+ letters."""
    if not quote:
        return 0.0
    m = SequenceMatcher(None, quote, target, autojunk=False)
    return sum(b.size for b in m.get_matching_blocks() if b.size >= 4) / len(quote)


def extract() -> tuple[pd.DataFrame, pd.DataFrame]:
    quran, passages = load_quran(), load_passages()
    rows = []
    for n, p in enumerate(passages):
        text, last_end = html.unescape(p["text"]), 0
        for m in REF.finditer(text):
            s, name = int(m.group(1)), skeleton(m.group(2))
            nums = []
            for part in re.split(r"[،,]", m.group(3)):
                b = [int(x) for x in re.findall(r"\d+", part)]
                lo, hi = min(b), max(b)  # right-to-left printing often reverses a range
                nums += range(lo, hi + 1) if hi - lo <= 60 else b
            nums = sorted(set(nums))
            exists = 1 <= s <= 114 and all((s, a) in quran for a in nums)
            window = text[max(last_end, m.start() - 2500):m.start()]
            quotes = [skeleton(x) for x in QUOTE.findall(window)]
            target = "".join(quran[s, a] for a in nums) if exists else ""
            cov = max((coverage(x, target) for x in quotes[-2:] if len(x) >= 5), default=float("nan"))
            rows.append({"passage": n, "t_surah": s, "t_ayahs": nums, "name": name, "exists": exists, "quote_coverage": cov})
            last_end = m.end()
    c = pd.DataFrame(rows)
    usual = c[c.exists].groupby("t_surah").name.agg(lambda z: Counter(z).most_common(1)[0][0])
    c["name_ok"] = [e and SequenceMatcher(None, n, usual[s]).ratio() >= 0.6 for n, s, e in zip(c.name, c.t_surah, c.exists)]
    c["verified"] = c.exists & c.name_ok & (c.quote_coverage >= 0.70)
    return c, pd.DataFrame([{"passage": n, "ayahs": p["ayahs"], "chars": len(re.sub(r"<[^>]+>", "", p["text"]))}
                            for n, p in enumerate(passages)])
