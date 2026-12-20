"""Phase 3: graded hadith linked to verses (layer b).

Grades are copied from named scholars in the source; we never grade anything ourselves.
 * Bukhari and Muslim: no per-hadith grade in the source, so 'sahih_by_collection'.
 * Others: every grader is kept; 'grade' is the majority class and 'disputed' marks disagreement
   between acceptable (sahih/hasan) and weak (daif/mawdu).

Three kinds of link, from strongest to weakest:
  explicit_reference   the English text prints the verse number, e.g. (3.77)
  explicit_quotation   the Arabic text quotes 5+ words in a row found in exactly one verse
  semantic_candidate   a language model finds the texts similar. UNVERIFIED. Never used in a test.

Run:  python -m src.kg.build_hadith            (grades + explicit links)
      python -m src.kg.build_hadith --semantic (adds the unverified candidates)
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from .build_tafsir import verse_table
from .common import PRIVATE, PUBLIC, RAW, norm

COLL = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik"]


def grade_class(g: str) -> str:
    """Grader's wording -> one of five classes. The wording itself is kept in grades_raw."""
    g = g.lower()
    if "mawdu" in g or "fabricat" in g:
        return "mawdu"
    if any(w in g for w in ("daif", "da'if", "munkar", "shadh", "weak", "very", "batil", "muallaq")):
        return "daif"
    if "sahih" in g or "agreed upon" in g:
        return "sahih"
    if "hasan" in g:
        return "hasan"
    return "other"


def combine(classes: list[str]) -> tuple[str, bool]:
    use = [c for c in classes if c != "other"]
    if not use:
        return "ungraded", False
    top = Counter(use).most_common()
    best = [c for c, n in top if n == top[0][1]]
    # in a tie take the more cautious class
    order = ["mawdu", "daif", "hasan", "sahih"]
    return min(best, key=order.index), bool({"sahih", "hasan"} & set(use)) and bool({"daif", "mawdu"} & set(use))


def load() -> pd.DataFrame:
    info = json.load(open(RAW / "hadith/info.json", encoding="utf-8"))
    rows = []
    for c in COLL:
        ar = json.load(open(RAW / f"hadith/ara-{c}.min.json", encoding="utf-8"))
        en = json.load(open(RAW / f"hadith/eng-{c}.min.json", encoding="utf-8"))
        en_by = {h["hadithnumber"]: h["text"] for h in en["hadiths"]}
        sections = ar["metadata"]["sections"]
        grades = {h["hadithnumber"]: h["grades"] for h in info[c]["hadiths"]}
        for h in ar["hadiths"]:
            n = h["hadithnumber"]
            g = grades.get(n, [])
            if c in ("bukhari", "muslim"):
                grade, disputed = "sahih_by_collection", False
            else:
                grade, disputed = combine([grade_class(x["grade"]) for x in g])
            book = str(h["reference"]["book"])
            rows.append((f"{c}:{n:g}", c, n, book, sections.get(book, ""), grade, disputed,
                         "; ".join(f"{x['name']}: {x['grade']}" for x in g), h["text"], en_by.get(n, "")))
    return pd.DataFrame(rows, columns=["hadith_id", "collection", "number", "book", "book_title", "grade",
                                       "disputed", "grades_raw", "text_ar", "text_en"])


def quotation_links(h: pd.DataFrame, v: pd.DataFrame, n: int = 5):
    """Find runs of n+ Qur'anic words inside the Arabic of each hadith."""
    grams = defaultdict(set)
    tokens = {}
    for s, a, t in zip(v.surah, v.ayah, v.text):
        # compare on consonant skeletons, word by word
        w = [re.sub("[اوي]", "", x) or x for x in norm(t).split()]
        tokens[(s, a)] = w
        for i in range(len(w) - n + 1):
            grams[tuple(w[i:i + n])].add((s, a))
    unique = {g: next(iter(x)) for g, x in grams.items() if len(x) == 1}
    for hid, text in zip(h.hadith_id, h.text_ar):
        w = [re.sub("[اوي]", "", x) or x for x in norm(text).split()]
        hits = Counter(unique[tuple(w[i:i + n])] for i in range(len(w) - n + 1) if tuple(w[i:i + n]) in unique)
        for (s, a), k in hits.items():
            yield hid, s, a, "explicit_quotation", k + n - 1


def build(semantic: bool) -> None:
    h, v = load(), verse_table()
    size = v.groupby("surah").ayah.max().to_dict()
    h.to_parquet(PRIVATE / "hadith.parquet", index=False)
    h.drop(columns=["text_ar", "text_en"]).to_csv(PUBLIC / "hadith_grades.csv", index=False)
    links = []
    for hid, t in zip(h.hadith_id, h.text_en):
        for s, a, b in re.findall(r"\((\d{1,3})[.:]\s?(\d{1,3})(?:-(\d{1,3}))?\)", t):
            s, a, b = int(s), int(a), int(b or a)
            if s in size and a <= b <= size[s] and b - a <= 30:
                links += [(hid, s, x, "explicit_reference", None) for x in range(a, b + 1)]
    links += quotation_links(h, v)
    L = pd.DataFrame(links, columns=["hadith_id", "surah", "ayah", "link_type", "strength"]).drop_duplicates(
        ["hadith_id", "surah", "ayah", "link_type"])
    if semantic:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        tr = pd.read_parquet(PRIVATE / "translations.parquet")
        q = tr[tr.translation == "en.sahih"].sort_values(["surah", "ayah"])
        qv = m.encode(q.text.tolist(), batch_size=256, normalize_embeddings=True)
        hv = m.encode(h.text_en.str.slice(0, 700).tolist(), batch_size=256, normalize_embeddings=True)
        keys = list(zip(q.surah, q.ayah))
        known = set(zip(L.hadith_id, L.surah, L.ayah))
        out = []
        for i in range(0, len(h), 2000):
            sim = hv[i:i + 2000] @ qv.T
            j = sim.argmax(1)
            for r, c in enumerate(j):
                x = (h.hadith_id.iat[i + r], *keys[c])
                if sim[r, c] >= 0.70 and h.text_en.iat[i + r].strip() and x not in known:
                    out.append((*x, "semantic_candidate", round(float(sim[r, c]), 3)))
        L = pd.concat([L, pd.DataFrame(out, columns=L.columns)])
    L = L.merge(h[["hadith_id", "grade", "disputed"]], on="hadith_id")
    L["status"] = np.where(L.link_type == "semantic_candidate", "candidate, unverified", "explicit in the text")
    L.sort_values(["surah", "ayah", "link_type", "hadith_id"]).to_csv(PUBLIC / "hadith_verse_links.csv", index=False)
    print(pd.crosstab(h.collection, h.grade)); print("disputed:", int(h.disputed.sum()))
    print(pd.crosstab(L.link_type, L.grade)); print("verses with an explicit link:",
          len(L[L.link_type != "semantic_candidate"].drop_duplicates(["surah", "ayah"])))
    ref = set(zip(*[L[L.link_type == "explicit_reference"][c] for c in ("hadith_id", "surah", "ayah")]))
    quo = L[L.link_type == "explicit_quotation"]
    both = [(a, b, c) in ref for a, b, c in zip(quo.hadith_id, quo.surah, quo.ayah)]
    has = quo.hadith_id.isin({r[0] for r in ref})
    print("check: where the English prints a number, the Arabic quotation agrees with it in",
          f"{np.mean(np.array(both)[has.values]):.0%} of {int(has.sum())} quotations")


if __name__ == "__main__":
    build("--semantic" in sys.argv)
