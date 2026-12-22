"""Phase 1: the root-meaning layer (layer b: what scholars said words mean).

Makes three things:
  1. lex_sense   (private)  one row per attested meaning: root, dictionary, era, text of that meaning
  2. root_polysemy.csv      (public) per root: how many meanings each dictionary gives (numbers only)
  3. wujuh_counts.csv       (public) how many Qur'anic meanings (wujuh) two classical scholars count
                            for each word they treat, e.g. "al-huda has 24 meanings"

We never pick one meaning. Every meaning of every root is kept, with its source and date.
"""
from __future__ import annotations

import re

import pandas as pd

from .common import PRIVATE, PUBLIC, RAW, ROOT, norm, root_ar, root_key

# name -> (title, death year AH of the author)
DICTS = {
    "ayn": ("al-Ayn (al-Khalil)", 170), "sihah": ("al-Sihah (al-Jawhari)", 393),
    "maqayis": ("Maqayis al-lugha (Ibn Faris)", 395), "gharibayn": ("al-Gharibayn (al-Harawi)", 401),
    "mufradat": ("al-Mufradat (al-Raghib)", 502), "lisan": ("Lisan al-Arab (Ibn Manzur)", 711),
    "taj": ("Taj al-Arus (al-Zabidi)", 1205), "lane": ("Arabic-English Lexicon (Lane)", 1293),
}
ISLAMLAB = {"sihah": "shamela.6061", "maqayis": "shamela.5826", "taj": "shamela.2502",
            "gharibayn": "0401AbuCubaydHarawi.Gharibayn.Sham19Y0016782-ara1", "ayn": "shamela.1459"}


# ---------- reading each dictionary: yields (root, article text) ----------

def openiti_lines(book: str) -> list[str]:
    """OpenITI file -> clean paragraphs ('~~' continues the line above; page marks removed)."""
    path = next((RAW / "openiti").glob(f"*{book}*"))
    text = path.read_text(encoding="utf-8").split("#META#Header#End#", 1)[-1]
    text = re.sub(r"\n~~", " ", text)
    text = re.sub(r"PageV\d+P\d+|ms\d+|@\d+@", " ", text)
    return [line for line in text.split("\n") if line.strip()]


def read_islamlab(name: str):
    d = pd.read_parquet(RAW / "lexicon" / "islamlab.parquet", columns=["work_id", "root", "headword", "text"])
    d = d[d.work_id == ISLAMLAB[name]]
    for r in d.itertuples():
        if name == "ayn":   # one chapter holds several roots, each starting a line "root: ..."
            parts = re.split(r"(?m)^\s*([\u0621-\u064a]{3,5})\s*:", r.text)
            yield from zip(parts[1::2], parts[2::2])
        elif r.root:
            yield r.root, r.text


def read_mufradat():
    root, buf = None, []
    for line in openiti_lines("0502RaghibIsbahani.Mufradat"):
        m = re.match(r"^# ([\u0621-\u064a]{2,5}) : (.*)", line)
        if m:
            if root:
                yield root, " ".join(buf)
            root, buf = m.group(1), [m.group(2)]
        elif root:
            buf.append(line.lstrip("# "))
    yield root, " ".join(buf)


def read_lisan():
    """Entries look like:  ### $ رتق: text of the article ..."""
    root, buf = None, []
    for line in openiti_lines("0711IbnManzurIfriqi.LisanCarab"):
        m = re.match(r"^###[ $|]*([\u0621-\u064a]{2,6})\s*:(.*)", line)
        if m:
            if root:
                yield root, " ".join(buf)
            root, buf = m.group(1), [m.group(2)]
        elif line.startswith("### |"):      # a new chapter of the dictionary
            continue
        elif root:
            buf.append(line.lstrip("#$ "))
    if root:
        yield root, " ".join(buf)


def read_lane():
    for path in sorted((RAW / "lexicon" / "arabic-lexicon" / "lane-xml").glob("*.xml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'<div2\s+n="([^"]+)"[^>]*type="root"[^>]*>(.*?)</div2>', text, re.S):
            yield root_ar(m.group(1)), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2)))


READERS = {"mufradat": read_mufradat, "lisan": read_lisan, "lane": read_lane}


# ---------- cutting an article into separate meanings ----------

def split_senses(name: str, text: str) -> list[str]:
    """Lane numbers his meanings (-A2-, -b2-). Arabic dictionaries do not, so there one sentence
    is one attested meaning. Ibn Faris counts base meanings himself (see asl_count)."""
    if name == "lane":
        parts = re.split(r"-[AbB]\d+-", text)
    else:
        parts = re.split(r"[.؛;\n]+|(?:\s\|\s)", text)
    return [p.strip() for p in parts if len(norm(p) if name != "lane" else p.strip()) >= 8]


NUM = {"واحد": 1, "اصلان": 2, "اصلين": 2, "كلمتان": 2, "ثلاثه": 3, "اربعه": 4, "خمسه": 5, "سته": 6, "سبعه": 7}


def asl_count(text: str) -> int | None:
    """How many base meanings (asl) Ibn Faris says a root has, read from his opening formula."""
    t = norm(text)[:170]
    for w in ("اصلان", "اصلين", "كلمتان"):
        if re.search(rf"\b{w}\b", t):
            return 2
    m = re.search(r"\b(ثلاثه|اربعه|خمسه|سته|سبعه)\b (?:\w+ ){0,2}(?:اصول|كلمات)|(?:اصول|كلمات) (?:\w+ ){0,2}\b(ثلاثه|اربعه|خمسه|سته|سبعه)\b", t)
    if m:
        return NUM[m.group(1) or m.group(2)]
    if re.search(r"\b(اصل|اصيل|كلمه|كلمه واحده|قياس واحد|اصل واحد)\b", t):
        return 1
    return None


# ---------- the wujuh books: scholars counting the meanings of Qur'anic words ----------

COUNT = {"وجهين": 2, "ثلاثه": 3, "اربعه": 4, "خمسه": 5, "سته": 6, "سبعه": 7, "ثمانيه": 8, "تسعه": 9,
         "عشره": 10, "احد عشر": 11, "اثني عشر": 12, "اثنا عشر": 12, "ثلاثه عشر": 13, "اربعه عشر": 14,
         "خمسه عشر": 15, "سته عشر": 16, "سبعه عشر": 17, "ثمانيه عشر": 18, "تسعه عشر": 19,
         "عشرين": 20, "اربعه وعشرين": 24}


def read_count(text: str) -> int | None:
    t = norm(text)
    best = None
    for m in re.finditer(r"(?:علي|في القران|تفسير)\s+(?:القران\s+)?(?:علي\s+)?((?:\w+\s+){0,2}?)(وجهين|اوجه|وجها)", t):
        phrase = m.group(1).strip() if m.group(2) != "وجهين" else "وجهين"
        phrase = " ".join(w for w in phrase.split() if w in " ".join(COUNT).split())
        if phrase in COUNT and best is None:
            best = COUNT[phrase]
    return best


def read_wujuh(book: str, header: str):
    """yield (headword, chapter text)"""
    text = "\n".join(openiti_lines(book))
    parts = re.split(header, text)
    yield from zip(parts[1::2], parts[2::2])


def build() -> None:
    words = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", dtype=str)
    roots = words.dropna(subset=["root"]).copy()
    q = pd.DataFrame({"root": sorted(roots.root.unique())})
    q["root_ar"] = q.root.map(root_ar)
    q["key"] = q.root_ar.map(root_key)

    quran_keys = set(q.key)
    rows, seen = [], {}
    for name in DICTS:
        reader = READERS.get(name) or (lambda n=name: read_islamlab(n))
        for r, text in reader():
            k = root_key(r)
            if k in quran_keys:
                for s in split_senses(name, text):
                    rows.append((k, name, DICTS[name][1], s))
                if name == "maqayis" and k not in seen:
                    c = asl_count(text)
                    if c:
                        seen[k] = c
    sense = pd.DataFrame(rows, columns=["root_key", "dict", "death_ah", "sense_text"])
    sense["sense_no"] = sense.groupby(["root_key", "dict"]).cumcount() + 1
    PRIVATE.mkdir(parents=True, exist_ok=True)
    sense.to_parquet(PRIVATE / "lex_sense.parquet", index=False)

    counts = sense.pivot_table(index="root_key", columns="dict", values="sense_no", aggfunc="max").reindex(columns=list(DICTS))
    out = q.merge(counts.add_prefix("n_").reset_index(), left_on="key", right_on="root_key", how="left").drop(columns="root_key")
    out["asl_ibn_faris"] = out.key.map(seen)
    occ = roots.groupby("root").size()
    out["quran_tokens"] = out.root.map(occ)
    for c in out.columns:
        if c.startswith("n_") or c == "asl_ibn_faris":
            out[c] = out[c].astype("Int64")
    out.to_csv(PUBLIC / "root_polysemy.csv", index=False)

    # wujuh: match each chapter to a QAC root by the verses it quotes
    tok = roots.assign(w=roots.original_word.map(norm))
    by_word = tok.groupby("w").root.agg(set).to_dict()
    result = []
    specs = [("ibn_jawzi_597", "0597IbnJawzi.NuzhatAcyun", r"\(\s*\d+\s*-\s*باب ([^)]{2,40}?)\s*\)"),
             ("askari_395", "0395AbuHilalCaskari.WujuhWaNazair", r"(?m)^### \| ([^\n]{2,40})$")]
    for work, book, header in specs:
        for head, text in read_wujuh(book, header):
            if not re.search("[\u0621-\u064a]", head) or head.strip().startswith("الباب"):
                continue        # blank headings and "Chapter N" lines are not words
            n = read_count(text)
            h = re.sub(r"^ال", "", norm(head).split()[0]) if norm(head) else ""
            found = re.findall(r"@QB@(.*?)@QE@|\(([^()]{6,200})\)", text.replace("\n", " "))
            quotes = norm(" ".join(x or y for x, y in found)).split()
            votes: dict[str, int] = {}
            for w in quotes:
                for r in by_word.get(w, ()):
                    votes[r] = votes.get(r, 0) + 1
            strong = {r: v for r, v in votes.items() if fits(root_ar(r), h)}
            root = max(strong, key=lambda r: (strong[r], r)) if strong else None
            result.append((work, head.strip(), root, n))
    w = pd.DataFrame(result, columns=["work", "headword", "root", "n_wujuh"])
    w.to_csv(PUBLIC / "wujuh_counts.csv", index=False)
    cov = {d: round(100 * float(roots.root.isin(out[out[f"n_{d}"].notna()].root).mean()), 1) for d in DICTS}
    print("meanings:", len(sense), "| Qur'anic roots:", len(q))
    print("share of rooted words whose root is in each dictionary (%):", cov)
    print("Ibn Faris base-meaning count found for", out.asl_ibn_faris.notna().sum(), "roots")
    print(w.groupby("work").agg(chapters=("headword", "size"), with_count=("n_wujuh", "count"), with_root=("root", "count")))


def fits(root: str, head: str) -> bool:
    """Do the strong letters of the root appear, in order, in the headword?"""
    i = 0
    letters = [c for c in norm(root_key(root)) if c not in "اوي"] or list(norm(root))
    for c in head:
        if i < len(letters) and c == letters[i]:
            i += 1
    return i == len(letters)


if __name__ == "__main__":
    build()
