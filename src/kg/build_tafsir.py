"""Phase 2: 84 Arabic tafsirs, aligned to verses (layer b).

The source gives the verse *text*, not its number, and one entry can cover several verses. So we look
for that text inside the surah and record the range it covers. Entries that cannot be found exactly
once are dropped and counted, never guessed.

Authors who comment passage by passage (Ibn Kathir, al-Tabatabai ...) appear in the source under the
FIRST verse of the passage only. We checked this: verses with no entry of their own are quoted inside
the previous entry, the next entry's verse almost never is. So an entry runs until the next entry of the
same work in that surah. Short word-glossaries really do skip verses, so they are left at one verse.

Output: tafsir.parquet (private, with text) and tafsir_works.csv (public: who, when, coverage).
"""
from __future__ import annotations

import bisect
import re

import duckdb
import pandas as pd

from .common import PRIVATE, PUBLIC, RAW, ROOT, norm
from .tafsir_meta import works


def bones(text: str) -> str:
    """Consonants only, no spaces: spelling differences between editions (long vowels, hamza) vanish."""
    return re.sub("[اويءه ]", "", norm(text))


def verse_table() -> pd.DataFrame:
    rows = []
    for line in open(ROOT / "data/raw/quran-uthmani.txt", encoding="utf-8"):
        p = line.rstrip("\n").split("|")
        if len(p) == 3 and p[0].isdigit():
            rows.append((int(p[0]), int(p[1]), p[2]))
    v = pd.DataFrame(rows, columns=["surah", "ayah", "text"])
    if len(v) == 0:     # plain file: one verse per line, in order
        m = pd.read_csv(ROOT / "data/processed/master_ayah_dataset.csv", usecols=["surah", "ayah"])
        lines = [x.strip() for x in open(ROOT / "data/raw/quran-uthmani.txt", encoding="utf-8") if x.strip()][:6236]
        v = m.assign(text=lines)
    return v


BASMALA = bones("بسم الله الرحمن الرحيم")


def surah_strings(v: pd.DataFrame) -> dict[int, tuple[str, list[int], list[int]]]:
    """surah -> (all its verses glued together, start position of each verse, verse numbers)"""
    out = {}
    for s, g in v.groupby("surah"):
        glued, starts, nums = "", [], []
        for a, t in zip(g.ayah, g.text):
            b = bones(t)
            if a == 1 and s not in (1, 9) and b.startswith(BASMALA):
                b = b[len(BASMALA):]
            starts.append(len(glued)); nums.append(a); glued += b
        out[s] = (glued, starts, nums)
    return out


def locate(block: str, glued: str, starts: list[int], nums: list[int]) -> tuple[int, int] | None:
    """Range of verses that the quoted text covers, or None if not found at a verse boundary."""
    if not block:
        return None
    hits, i = [], glued.find(block)
    while i >= 0:
        if i in starts and (i + len(block) == len(glued) or i + len(block) in starts):
            hits.append(i)
        i = glued.find(block, i + 1)
    if len(hits) != 1:
        return None
    first = nums[bisect.bisect_right(starts, hits[0]) - 1]
    last = nums[bisect.bisect_left(starts, hits[0] + len(block)) - 1]
    return first, last


def build() -> None:
    strings = surah_strings(verse_table())
    con = duckdb.connect()
    raw = con.execute(f"SELECT tafsir_book b, surah_name s, ayah a, tafsir_content t FROM "
                      f"read_parquet('{RAW}/tafsir/*.parquet')").df()
    # surah name -> number, learned from the text itself: the surah where most of its blocks are found
    raw["bone"] = raw.a.map({x: bones(x) for x in raw.a.unique()})
    name_to_num: dict[str, int] = {}
    for name, g in raw.groupby("s"):
        # longest blocks first: they identify a surah best (short surahs only have short blocks)
        sample = sorted(g.bone.unique(), key=len, reverse=True)[:40]
        votes = {s: sum(len(b) for b in sample if locate(b, *strings[s])) for s in strings}
        name_to_num[name] = max(votes, key=votes.get)
    assert len(set(name_to_num.values())) == len(name_to_num), "two surah names point to one surah"
    print("surahs not in the source:", sorted(set(strings) - set(name_to_num.values())))
    cache: dict[tuple, tuple | None] = {}
    rng = []
    for s, b in zip(raw.s, raw.bone):
        k = (name_to_num[s], b)
        if k not in cache:
            cache[k] = locate(b, *strings[k[0]])
        rng.append(cache[k])
    raw["surah"] = raw.s.map(name_to_num)
    raw["ok"] = [r is not None for r in rng]
    raw["ayah_from"] = [r[0] if r else -1 for r in rng]
    raw["ayah_to"] = [r[1] if r else -1 for r in rng]

    meta = works()
    book_to_work = {}
    for b in raw.b.unique():
        hit = [m["work"] for m in meta if m["match"] in b]
        assert len(hit) == 1, (b, hit)
        book_to_work[b] = hit[0]
    raw["work"] = raw.b.map(book_to_work)
    assert raw.work.nunique() == len(meta)

    good = raw[raw.ok].drop_duplicates(["work", "surah", "ayah_from", "ayah_to", "t"])
    # some books split one comment over several rows: join them, longest scope key first
    t = (good.groupby(["work", "surah", "ayah_from", "ayah_to"], sort=True).t
         .agg(lambda x: "\n".join(x)).reset_index(name="text"))
    size = pd.Series({k: max(v[2]) for k, v in strings.items()})
    nxt = t.groupby(["work", "surah"]).ayah_from.shift(-1)
    end = nxt.sub(1).fillna(t.surah.map(size)).astype(int)
    gloss = {m["work"] for m in meta if m["method"] == "gloss"}
    t["ayah_to"] = [a if w in gloss else max(a, e) for w, a, e in zip(t.work, t.ayah_to, end)]
    t["n_words"] = t.text.str.split().str.len()
    PRIVATE.mkdir(parents=True, exist_ok=True)
    t.to_parquet(PRIVATE / "tafsir.parquet", index=False)

    w = pd.DataFrame(meta).drop(columns="match").set_index("work")
    w["entries"] = t.groupby("work").size()
    w["words"] = t.groupby("work").n_words.sum()
    w["verses_covered"] = t.assign(n=t.ayah_to - t.ayah_from + 1).groupby("work").apply(
        lambda g: len({(s, a) for s, f, l in zip(g.surah, g.ayah_from, g.ayah_to) for a in range(f, l + 1)}))
    w["verses_per_entry"] = (w.verses_covered / w.entries).round(1)
    w["rows_aligned_pct"] = (100 * raw.groupby("work").ok.mean()).round(1)
    w.sort_values(["death_ah", "entries"]).to_csv(PUBLIC / "tafsir_works.csv")
    print("rows", len(raw), "| aligned", f"{raw.ok.mean():.1%}", "| words", f"{t.n_words.sum():,}")
    print(w.sort_values("verses_covered")[["death_ah", "entries", "words", "verses_covered", "rows_aligned_pct"]].to_string())


if __name__ == "__main__":
    build()
