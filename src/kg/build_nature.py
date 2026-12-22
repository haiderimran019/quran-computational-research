"""Phase 4: find nature passages two independent ways, then lay out the evidence side by side.

Way 1 (words)    the verse contains a word of the topic, from the repo's checked root/lemma search.
Way 2 (tafsirs)  at least half of the verse-by-verse tafsirs use the topic's words there, not counting
                 words that are already in the verse. This finds verses scholars read as nature
                 verses although no nature word appears, and shows which word hits they ignore.
"""
import re

import pandas as pd

from .build_tafsir import verse_table
from .common import PRIVATE, PUBLIC, ROOT, SURAH_NAME_WORDS, norm, root_key
from .meaning_spread import FINE
from .nature_data import CITE, T


def build() -> None:
    v = verse_table()
    own = {(s, a): norm(x) for s, a, x in zip(v.surah, v.ayah, v.text)}
    m = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    t = pd.read_parquet(PRIVATE / "tafsir.parquet")
    t = t[t.work.isin(FINE) & (t.ayah_from == t.ayah_to)]
    t = t.assign(plain=[" ".join(w for w in norm(x).split() if w not in SURAH_NAME_WORDS) for x in t.text])
    readers = t.groupby(["surah", "ayah_from"]).work.nunique()
    out = []
    for k in T:
        word_hits = set(zip(*m[m.concept_id.isin(k["concepts"])][["surah", "ayah"]].values.T))
        rx = re.compile(r"(?<!\S)[وفبل]?(?:" + k["words"] + r")(?!\S)")   # whole words only
        hit = []
        for s, a, w, x in zip(t.surah, t.ayah_from, t.work, t.plain):
            found = {y.group() for y in rx.finditer(x)}
            if any(f.lstrip("وفبل") not in own[(s, a)] for f in found):
                hit.append((s, a, w))
        share = pd.DataFrame(hit, columns=["surah", "ayah_from", "work"]).groupby(["surah", "ayah_from"]).work.nunique()
        share = (share / readers).fillna(0)
        share = share[readers >= 6]
        by_tafsir = {x for x, y in share.items() if y >= 0.5}
        for s, a in sorted(word_hits | by_tafsir):
            out.append((k["topic"], s, a, (s, a) in word_hits, round(float(share.get((s, a), float("nan"))), 3),
                        "both" if (s, a) in word_hits & by_tafsir else "word only" if (s, a) in word_hits else "tafsir only"))
    d = pd.DataFrame(out, columns=["topic", "surah", "ayah", "word_hit", "tafsir_share", "found_by"])
    d.to_csv(PUBLIC / "nature_topics.csv", index=False)
    pd.DataFrame([(k["topic"], k["verse"], f, CITE[c][0], CITE[c][1]) for k in T for f, c in k["science"]],
                 columns=["topic", "key_verse", "fact", "source", "link"]).to_csv(PUBLIC / "science_facts.csv", index=False)
    count = pd.crosstab(d.topic, d.found_by)
    print(count)
    pages(v, count)


def pages(v, count) -> None:
    """One public report (short) and one private file per topic with every dictionary and tafsir in full."""
    L = pd.read_parquet(PRIVATE / "lex_sense.parquet")
    tr = pd.read_parquet(PRIVATE / "translations.parquet")
    en = tr[tr.lang == "en"]
    tf = pd.read_parquet(PRIVATE / "tafsir.parquet")
    works = pd.read_csv(PUBLIC / "tafsir_works.csv").set_index("work")
    text = {(s, a): x for s, a, x in zip(v.surah, v.ayah, v.text)}
    md = ["# Nature passages side by side", "",
          "Layers are always labelled: **(a)** Arabic text, **(b)** what scholars said, **(c)** science now, "
          "**(d)** our own judgement. Written by `src/kg/build_nature.py`. Era readings are my English summaries "
          "of the Arabic and **need checking by a scholar**. They cover the opening of each entry only, so "
          "\"not mentioned here\" does not prove an author never said it.", "",
          "| Topic | Key verse | (d) Our verdict | Verses: word + tafsir / word only / tafsir only |", "|---|---|---|---|"]
    for k in T:
        c = count.loc[k["topic"]]
        md.append(f"| [{k['title']}](#{k['topic'].replace('_', '-')}) | {k['verse']} | {k['verdict']} | "
                  f"{c.get('both', 0)} / {c.get('word only', 0)} / {c.get('tafsir only', 0)} |")
    (PRIVATE / "dossiers").mkdir(exist_ok=True)
    for k in T:
        s, a = map(int, k["verse"].split(":"))
        lex = L[L.root_key == root_key(k["root"])]
        faris = lex[lex.dict.str.contains("maq")].sort_values("sense_no").sense_text.head(2).tolist()
        by = lex.groupby("dict").size()
        md += ["", f"## {k['topic'].replace('_', '-')}", "", f"**{k['title']}, {k['verse']}**", "",
               f"**(a) Arabic:** {text[(s, a)]}", "",
               f"**(b) Root {k['root']}:** " + (f"Ibn Faris (395 AH): {' / '.join(faris)}. " if faris else "no entry in Ibn Faris under this root. ")
               + f"{len(lex)} statements in {len(by)} dictionaries (all in the graph).", "", "**(b) How each era read it:**", ""]
        md += [f"- {w}: {x}" for w, x in k["eras"]] or ["- not summarised yet"]
        md += ["", "**(c) Science now:**", ""] + [f"- {f} [{CITE[c][0]}]({CITE[c][1]})" for f, c in k["science"]]
        md += ["", f"**(d) Our judgement, {k['verdict']}:** {k['note']}"]
        full = [f"# {k['title']} {k['verse']} (PRIVATE: third-party text)", text[(s, a)], "", "## All dictionary statements"]
        full += [f"- [{r.dict} {r.death_ah}] {r.sense_text}" for r in lex.sort_values(["death_ah", "sense_no"]).itertuples()]
        full += ["", "## English translations"] + [f"- {r.translation}: {r.text}" for r in en[(en.surah == s) & (en.ayah == a)].itertuples()]
        x = tf[(tf.surah == s) & (tf.ayah_from <= a) & (tf.ayah_to >= a)]
        x = x.assign(d=x.work.map(works.death_ah)).sort_values("d")
        full += ["", "## All tafsirs, oldest first"] + [f"### {r.work} ({r.d})\n{r.text}\n" for r in x.itertuples()]
        (PRIVATE / "dossiers" / f"{k['topic']}.md").write_text("\n".join(map(str, full)), encoding="utf-8")
    (ROOT / "reports" / "nature_passages.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
