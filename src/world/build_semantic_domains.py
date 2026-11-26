"""Word-level semantic domains via Arabic WordNet 4.0 -> Princeton WordNet 3.0.

Research use
------------
Lets every ayah be described by *what kinds of things it talks about*
(animals, plants, body, places, sky/earth objects, natural phenomena, time,
food, artifacts, feelings, motion, perception, speech ...), using the 45
standard WordNet lexicographer files as an externally defined, non-Quranic
category system. Nothing is hand-assigned.

Pipeline (per QAC-annotated master word with a lemma)
-----------------------------------------------------
1. QAC Buckwalter lemma -> Arabic letters -> skeleton_v1 (disambiguation
   digits dropped).
2. Candidate synsets: AWN4 lexical entries with the same skeleton and a
   compatible POS (QAC N/PN/ADJ -> n/a/s, V -> v). AWN synset ids encode PWN 3.0
   offsets, resolved with NLTK's PWN 3.0 copy (data/raw/pwn30/).
3. Sense choice, recorded in ``method``:
     gloss_overlap   candidate whose English lemma names overlap most with the
                     word-by-word English gloss of this exact token
     awn_first_sense AWN candidates exist but none overlaps the gloss; the
                     lowest-numbered AWN sense is used (low confidence)
     gloss_direct    no AWN candidate; PWN lookup of the gloss content words
                     under the QAC POS (first PWN sense of the best word)
     none            nothing found
4. Word-by-word glosses come from quran-bil-quran ``wbw.en.json`` (quran.com
   word-by-word). They are aligned by position only where the gloss count
   equals the master ex-basmala word count for that ayah; elsewhere the
   gloss is left empty and methods requiring it are not used.

Limitations: WordNet is a modern English ontology; senses of Quranic
vocabulary may not map cleanly. ``method`` and ``n_candidates`` must be used
to filter by confidence. Function words (particles, pronouns) are skipped.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET  # local CC-BY file; py3.12 expat blocks entity expansion
from collections import defaultdict

import nltk
import numpy as np
import pandas as pd

from src.atlas.common import GITHUB, PROCESSED, RAW, ROOT, skeleton_v1, write_manifest

nltk.data.path.insert(0, str(RAW / "pwn30"))
from nltk.corpus import wordnet as wn  # noqa: E402

WORLD = PROCESSED / "world"
AWN = GITHUB / "arabic-wordnet-v4/output/awn4.xml"
WBW = GITHUB / "quran-bil-quran/app/data/translations/wbw.en.json"
MORPH = PROCESSED / "morphology_word_dataset.csv"
BUILDER = "src/world/build_semantic_domains.py"

BW = dict(zip("'>&<}AbptvjHxd*rzs$SDTZEgfqklmnhwYy{",
              "ءأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىيٱ"))
CONTENT_POS = {"N": "n", "PN": "n", "ADJ": "a", "V": "v"}
STOP = set("the a an of to in on for and or is are was were be been by with from at as that this "
           "those these who which what whom whose it its he she they them his her their you your "
           "we our us i me my not no do does did will would shall should can could may might "
           "have has had o indeed surely then so but if when".split())

ANCHORS = {  # hypernym-closure flags (PWN 3.0 synset names)
    "is_person": "person.n.01", "is_animal": "animal.n.01", "is_plant": "plant.n.02",
    "is_body_part": "body_part.n.01", "is_location": "location.n.01",
    "is_body_of_water": "body_of_water.n.01", "is_celestial_body": "celestial_body.n.01",
    "is_natural_phenomenon": "natural_phenomenon.n.01", "is_food": "food.n.01",
    "is_time_period": "time_period.n.01", "is_artifact": "artifact.n.01",
    "is_substance": "substance.n.01", "is_social_group": "social_group.n.01",
    "is_feeling": "feeling.n.01", "is_color": "color.n.01",
}


def bw_to_skeleton(lemma: str) -> str:
    return skeleton_v1("".join(BW.get(c, "") for c in re.sub(r"\d", "", str(lemma))))


CILI = RAW / "cili" / "ili-map-pwn30.tab"
_ILI_TO_PWN30 = {}
_AWN_TO_ILI = {}


def load_awn():
    """skeleton -> list of (pos, awn_synset_id, sense_rank); also fills the
    AWN synset -> ILI map. AWN synset ids encode OEWN-2024 offsets, which are
    NOT PWN 3.0 offsets; PWN 3.0 is reached only through the ILI."""
    for line in open(CILI, encoding="utf-8"):
        ili, off = line.split()
        _ILI_TO_PWN30[ili] = off
    idx = defaultdict(list)
    for _, el in ET.iterparse(AWN, events=("end",)):
        if el.tag == "LexicalEntry":
            lem = el.find("Lemma")
            sk = skeleton_v1(lem.get("writtenForm", ""))
            pos = lem.get("partOfSpeech")
            for rank, s in enumerate(el.findall("Sense"), 1):
                n = int(s.get("n", rank))
                idx[sk].append((pos, s.get("synset"), n))
            el.clear()
        elif el.tag == "Synset":
            if el.get("ili"):
                _AWN_TO_ILI[el.get("id")] = el.get("ili")
            el.clear()
    return idx


def pwn(syn_id):
    """AWN synset id -> NLTK PWN 3.0 synset via the CILI map, or None."""
    off = _ILI_TO_PWN30.get(_AWN_TO_ILI.get(syn_id, ""))
    if not off:
        return None
    o, p = off.split("-")
    try:
        return wn.synset_from_pos_and_offset("a" if p == "s" else p, int(o))
    except Exception:
        return None


def gloss_words(g: str, pos: str):
    toks = [t for t in re.findall(r"[a-z]+", g.lower()) if t not in STOP]
    out = set()
    for t in toks:
        out.add(t)
        b = wn.morphy(t, {"n": wn.NOUN, "v": wn.VERB, "a": wn.ADJ}.get(pos, wn.NOUN))
        if b:
            out.add(b)
    return toks, out


def main():
    WORLD.mkdir(parents=True, exist_ok=True)
    awn = load_awn()
    print(f"AWN skeleton keys: {len(awn):,}")
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "lemma", "root", "part_of_speech", "has_morphology_annotation"])
    wbw = json.load(open(WBW, encoding="utf-8"))
    # master ex-basmala word index per ayah
    m["basmala_offset"] = np.where((m.ayah == 1) & ~m.surah.isin([1, 9]), 4, 0)
    m["pos_ex_basmala"] = m.word_position_in_ayah - m.basmala_offset
    n_ex = m[m.pos_ex_basmala > 0].groupby(["surah", "ayah"]).size()
    aligned = {k for k, n in n_ex.items() if len(wbw.get(f"{k[0]}:{k[1]}", [])) == n}
    print(f"ayahs with gloss count == master count: {len(aligned)}/6236")

    anchor_syn = {k: wn.synset(v) for k, v in ANCHORS.items()}
    hyper_cache = {}

    def closure(s):
        if s not in hyper_cache:
            hyper_cache[s] = set(s.closure(lambda x: x.hypernyms() + x.instance_hypernyms())) | {s}
        return hyper_cache[s]

    rows = []
    for r in m.itertuples(index=False):
        rec = {"surah": r.surah, "ayah": r.ayah, "word_position_in_ayah": r.word_position_in_ayah,
               "lemma": r.lemma, "root": r.root, "part_of_speech": r.part_of_speech}
        key = (r.surah, r.ayah)
        gl = ""
        if key in aligned and r.pos_ex_basmala > 0:
            gl = wbw[f"{r.surah}:{r.ayah}"][r.pos_ex_basmala - 1]
        rec["gloss_en"] = gl
        pos_tags = str(r.part_of_speech).split("|")
        qpos = next((CONTENT_POS[p] for p in pos_tags if p in CONTENT_POS), None)
        syn, method, ncand = None, "skipped_function_word", 0
        if qpos and isinstance(r.lemma, str) and r.has_morphology_annotation:
            # QAC writes lexical long a as dagger alif (`); restore it for matching.
            lem = r.lemma.split("|")[0].replace("`", "A")
            sk = bw_to_skeleton(lem)
            okpos = {"n": {"n"}, "a": {"a", "s"}, "v": {"v"}}[qpos]
            cands = sorted({(n, s) for p, s, n in awn.get(sk, []) if p in okpos})
            ncand = len(cands)
            toks, gset = gloss_words(gl, qpos) if gl else ([], set())
            if cands:
                best, best_sc = None, 0
                for n, sid in cands:
                    ps = pwn(sid)
                    if ps is None:
                        continue
                    names = {w for l in ps.lemma_names() for w in l.lower().split("_")}
                    sc = len(names & gset)
                    if sc > best_sc:
                        best, best_sc = ps, sc
                if best is not None:
                    syn, method = best, "gloss_overlap"
                else:
                    for n, sid in cands:
                        syn = pwn(sid)
                        if syn is not None:
                            method = "awn_first_sense"
                            break
            if syn is None and toks:
                wnpos = {"n": wn.NOUN, "v": wn.VERB, "a": wn.ADJ}[qpos]
                for t in reversed(toks):  # English head noun tends to be last
                    ss = wn.synsets(t, pos=wnpos)
                    if ss:
                        syn, method = ss[0], "gloss_direct"
                        break
            if syn is None:
                method = "none"
        rec.update({"method": method, "n_awn_candidates": ncand,
                    "synset": syn.name() if syn else "",
                    "lexname": syn.lexname() if syn else "",
                    "synset_definition": syn.definition() if syn else ""})
        cl = closure(syn) if syn is not None else set()
        for k, a in anchor_syn.items():
            rec[k] = a in cl
        rows.append(rec)
    d = pd.DataFrame(rows)
    out = WORLD / "word_semantic_domains.csv"
    d.to_csv(out, index=False)
    print(d.method.value_counts().to_string())
    print(d[d.lexname != ""].lexname.value_counts().head(25).to_string())

    # ayah-level domain counts
    content = d[d.lexname != ""]
    lex = content.pivot_table(index=["surah", "ayah"], columns="lexname", values="lemma",
                              aggfunc="size", fill_value=0)
    lex.columns = ["dom_" + c.replace(".", "_") for c in lex.columns]
    flags = content.groupby(["surah", "ayah"])[list(ANCHORS)].sum().add_prefix("n_")
    base = m[["surah", "ayah"]].drop_duplicates().set_index(["surah", "ayah"])
    ay = base.join(lex).join(flags).fillna(0).astype(int)
    ay["semantic_tagged_words"] = content.groupby(["surah", "ayah"]).size().reindex(ay.index).fillna(0).astype(int)
    hi = content[content.method == "gloss_overlap"]
    ay["semantic_tagged_words_high_conf"] = hi.groupby(["surah", "ayah"]).size().reindex(ay.index).fillna(0).astype(int)
    ay = ay.reset_index()
    out2 = WORLD / "ayah_semantic_domains.csv"
    ay.to_csv(out2, index=False)

    pol = ("WordNet senses are assigned automatically; filter by method. gloss_overlap = gloss-confirmed; "
           "awn_first_sense / gloss_direct = low confidence.")
    inputs = [AWN, WBW, MORPH, RAW / "pwn30/corpora/wordnet.zip", CILI]
    wdesc = {"surah": "Surah.", "ayah": "Ayah.", "word_position_in_ayah": "Master word position (basmala included in ayah 1).",
             "lemma": "QAC lemma (Buckwalter).", "root": "QAC root.", "part_of_speech": "QAC POS tag(s).",
             "gloss_en": "Word-by-word English gloss (quran.com via quran-bil-quran); empty if not position-alignable.",
             "method": "Sense selection method (see module docstring).",
             "n_awn_candidates": "AWN synsets matching lemma skeleton and POS.",
             "synset": "Chosen PWN 3.0 synset name.", "lexname": "PWN lexicographer file of the chosen synset.",
             "synset_definition": "PWN gloss of the chosen synset."}
    wdesc.update({k: f"Chosen synset is (an instance/hyponym of) {v}." for k, v in ANCHORS.items()})
    write_manifest(out, d, BUILDER, inputs, ["surah", "ayah", "word_position_in_ayah"], wdesc, pol,
                   extra={"method_counts": d.method.value_counts().to_dict(),
                          "gloss_aligned_ayahs": len(aligned)})
    adesc = {"surah": "Surah.", "ayah": "Ayah.",
             "semantic_tagged_words": "Words with any assigned synset.",
             "semantic_tagged_words_high_conf": "Words tagged by gloss_overlap."}
    adesc.update({c: f"Words in WordNet lexicographer file {c[4:].replace('_', '.', 1)}." for c in ay.columns if c.startswith("dom_")})
    adesc.update({f"n_{k}": f"Words whose synset falls under {v}." for k, v in ANCHORS.items()})
    write_manifest(out2, ay, BUILDER, inputs, ["surah", "ayah"], adesc, pol)


if __name__ == "__main__":
    main()
