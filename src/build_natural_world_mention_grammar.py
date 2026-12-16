"""B1: grammar columns for every nature mention.

One row per ``mention_id`` of ``data/processed/natural_world_mentions.csv`` (Step 9). Every
column is read from QAC v0.4 morphology. Nothing is inferred beyond what QAC tags, except for
two derived columns, and their rules are stated where they are built:

* ``definiteness``: derived from the article prefix, QAC's INDEF tag and a pronoun suffix.
* nearest-verb columns: the closest verb before and after the mention in the same ayah, within
  ``WINDOW`` words. **This is proximity, not syntax.** The nearest verb is often not the verb
  that governs the noun. Which verb acts on a nature word is B4's job, and it needs its own
  validation.

Columns come in three groups:

* **Word:** the mention word itself: stem POS, gender, number, person, case, definiteness,
  pronoun suffix, prefixes (conjunction, preposition, interrogative), and for verb mentions
  aspect, voice, mood and verb form.
* **Nearest verbs:** the previous and next verb: lemma, distance, aspect, person-gender-number
  and voice.
* **Ayah:** length in words (the length control of research rule 5), active verb counts by
  person (1P "We", 1S "I", 3MS "He": any referent, see B6), whether the ayah addresses a 2nd
  person, and whether it contains an interrogative.

No revelation period or order, no ``data/restricted/``, no glosses or tafsir are read. Reruns are
byte-identical.

Run after the mention table: python -m src.build_natural_world_mention_grammar
"""
from __future__ import annotations

import re

import pandas as pd

from src.atlas.common import PROCESSED, ROOT, write_manifest

MENTIONS = PROCESSED / "natural_world_mentions.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
MASTER = PROCESSED / "master_word_dataset.csv"
OUT = PROCESSED / "natural_world_mention_grammar.csv"
BUILDER = "src/build_natural_world_mention_grammar.py"
WINDOW = 5  # words either side for the nearest-verb columns (as in the A4 verb-class window)

PGN = re.compile(r"^([123])?([MF])?([SDP])?$")
POLICY = ("Grammar columns read from QAC v0.4 morphology for each nature mention. Nearest-verb "
          "columns are proximity, not syntax. No revelation period or order, no access-limited "
          "data, no glosses or tafsir. Observations about the text, not evidence of origin.")

VERB_COLS = ["lemma", "distance", "aspect", "pgn", "voice"]
COLUMNS = {
    "mention_id": "Mention id in data/processed/natural_world_mentions.csv",
    "surah": "Surah number",
    "ayah": "Ayah number",
    "word_position_in_ayah": "Word position in the ayah (master word table numbering)",
    "concept_id": "Lexicon concept of the mention",
    "stem_pos": "QAC POS of the stem segment that carries the mention lemma (N, V, ADJ, PN ...)",
    "gender": "M or F from the stem's QAC tags; blank if QAC tags none",
    "number": "singular / dual / plural from the stem's QAC tags (bare M or F = singular); blank if none",
    "person": "1 / 2 / 3 from the stem's tags (verbs and pronouns only); blank otherwise",
    "case": "NOM / ACC / GEN from the stem's QAC tags; blank if none (verbs, indeclinables)",
    "definiteness": ("Derived: 'article' if the word has the Al+ prefix; 'pronoun_suffix' if it ends in "
                     "an attached pronoun; 'indefinite' if QAC tags INDEF; 'proper_noun' for PN; "
                     "otherwise 'other' (mostly construct state, i.e. definite by annexation, or "
                     "diptotes). Nouns and adjectives only; blank for other POS"),
    "pron_suffix_pgn": "Person-gender-number of an attached pronoun suffix (e.g. 3MP in 'their hearts'); blank if none",
    "conj_prefix": "Conjunction-like prefix tag on the word (w:CONJ+, f:CONJ+, f:REM+ ...); blank if none",
    "prep_prefix": "Prepositional prefix tag on the word (bi+, l:P+, ka+ ...); blank if none",
    "has_interrogative_prefix": "True if the word carries the interrogative prefix A:INTG+",
    "verb_aspect": "PERF / IMPF / IMPV if the mention itself is a verb; blank otherwise",
    "verb_voice": "active / passive if the mention itself is a verb; blank otherwise",
    "verb_mood": "QAC mood (IND implied, SUBJ, JUS) for imperfect verb mentions; blank otherwise",
    "verb_form": "Verb form (I-XII; QAC leaves form I untagged) if the mention itself is a verb",
    **{f"prev_verb_{c}": f"Nearest verb before the mention in the same ayah within {WINDOW} words: {c}"
       for c in VERB_COLS},
    **{f"next_verb_{c}": f"Nearest verb after the mention in the same ayah within {WINDOW} words: {c}"
       for c in VERB_COLS},
    "ayah_word_count": "Words in the ayah (master word table; sums to the canonical 77,881). Length control",
    "ayah_verbs_1P_active": "Active verbs in the ayah whose stem is 1P ('We'); any referent",
    "ayah_verbs_1S_active": "Active verbs in the ayah whose stem is 1S ('I'); any referent",
    "ayah_verbs_3MS_active": "Active verbs in the ayah whose stem is 3MS ('He'); any referent",
    "ayah_has_2nd_person": "True if any verb stem or pronoun in the ayah is 2nd person (address)",
    "ayah_has_interrogative": "True if any word in the ayah has A:INTG+ or POS INTG",
}


# ----------------------------------------------------------------------------- parsing
def segments(raw: str) -> list[tuple[str, list[str]]]:
    """[(kind, tags)] for one QAC word: kind is PREFIX, STEM or SUFFIX."""
    out = []
    for seg in str(raw).split(" || "):
        parts = seg.split("|")
        out.append((parts[0], parts[1:]))
    return out


def tag_value(tags: list[str], prefix: str) -> str:
    return next((t[len(prefix):] for t in tags if t.startswith(prefix)), "")


def pgn_of(tags: list[str]) -> str:
    """The stem's person-gender-number token (e.g. 3MS, FP, M), or ''."""
    return next((t for t in tags if t and PGN.match(t)), "")


def split_pgn(token: str) -> tuple[str, str, str]:
    m = PGN.match(token) if token else None
    if not m:
        return "", "", ""
    person, gender, num = m.groups()
    number = {"S": "singular", "D": "dual", "P": "plural"}.get(num or "", "")
    if not number and gender:
        number = "singular"
    return person or "", gender or "", number


def mention_stem(segs, lemma: str):
    stems = [t for k, t in segs if k == "STEM"]
    for t in stems:
        if tag_value(t, "LEM:") == lemma:
            return t
    return stems[0] if stems else []


def verb_stem(segs):
    return next((t for k, t in segs if k == "STEM" and "POS:V" in t), None)


def verb_info(tags: list[str]) -> dict:
    aspect = next((a for a in ("PERF", "IMPF", "IMPV") if a in tags), "")
    return {"lemma": tag_value(tags, "LEM:"), "aspect": aspect, "pgn": pgn_of(tags),
            "voice": "passive" if "PASS" in tags else "active"}


# ----------------------------------------------------------------------------- build
def word_columns(raw: str, lemma: str) -> dict:
    segs = segments(raw)
    stem = mention_stem(segs, lemma)
    pos = tag_value(stem, "POS:")
    person, gender, number = split_pgn(pgn_of(stem))
    prefixes = [t[0] for k, t in segs if k == "PREFIX" and t]
    suffix = next((tag_value(t, "PRON:") for k, t in segs if k == "SUFFIX" and tag_value(t, "PRON:")), "")
    case = next((c for c in ("NOM", "ACC", "GEN") if c in stem), "")
    if pos in {"N", "ADJ", "PN"}:
        if pos == "PN":
            definiteness = "proper_noun"
        elif "Al+" in prefixes:
            definiteness = "article"
        elif suffix:
            definiteness = "pronoun_suffix"
        elif "INDEF" in stem:
            definiteness = "indefinite"
        else:
            definiteness = "other"
    else:
        definiteness = ""
    is_verb = pos == "V"
    form = next((t.strip("()") for t in stem if t.startswith("(") and t.endswith(")")), "I" if is_verb else "")
    mood = tag_value(stem, "MOOD:") if is_verb and "IMPF" in stem else ""
    if is_verb and "IMPF" in stem and not mood:
        mood = "IND"
    vi = verb_info(stem) if is_verb else {}
    return {
        "stem_pos": pos, "gender": gender, "number": number, "person": person, "case": case,
        "definiteness": definiteness, "pron_suffix_pgn": suffix,
        "conj_prefix": next((p for p in prefixes if p.split(":")[-1] in {"CONJ+", "REM+", "CIRC+", "RSLT+", "SUP+", "CAUS+"}), ""),
        "prep_prefix": next((p for p in prefixes if p in {"bi+", "ka+", "ta+"} or p.endswith(":P+")), ""),
        "has_interrogative_prefix": "A:INTG+" in prefixes,
        "verb_aspect": vi.get("aspect", ""), "verb_voice": vi.get("voice", ""),
        "verb_mood": mood, "verb_form": form,
    }


def ayah_tables(m: pd.DataFrame):
    """Per ayah: list of (position, verb info) and the ayah-level flags."""
    verbs, flags = {}, {}
    for (s, a), g in m.groupby(["surah", "ayah"], sort=False):
        vlist, c1p, c1s, c3ms, second, intg = [], 0, 0, 0, False, False
        for pos, raw in zip(g.word_position_in_ayah, g.raw_morphology_analysis):
            segs = segments(raw)
            for k, t in segs:
                if "A:INTG+" in t or "POS:INTG" in t:
                    intg = True
                p = pgn_of(t) if k == "STEM" else tag_value(t, "PRON:")
                if p.startswith("2"):
                    second = True
            vs = verb_stem(segs)
            if vs is not None:
                info = verb_info(vs)
                vlist.append((int(pos), info))
                if info["voice"] == "active":
                    c1p += info["pgn"] == "1P"
                    c1s += info["pgn"] == "1S"
                    c3ms += info["pgn"] == "3MS"
        verbs[(s, a)] = vlist
        flags[(s, a)] = {"ayah_verbs_1P_active": c1p, "ayah_verbs_1S_active": c1s,
                         "ayah_verbs_3MS_active": c3ms, "ayah_has_2nd_person": second,
                         "ayah_has_interrogative": intg}
    return verbs, flags


def nearest(vlist, pos: int, before: bool) -> dict:
    best = None
    for vp, info in vlist:
        d = pos - vp if before else vp - pos
        if 0 < d <= WINDOW and (best is None or d < best[0]):
            best = (d, info)
    if best is None:
        return {c: "" for c in VERB_COLS}
    d, info = best
    return {"lemma": info["lemma"], "distance": d, "aspect": info["aspect"], "pgn": info["pgn"],
            "voice": info["voice"]}


def build() -> pd.DataFrame:
    men = pd.read_csv(MENTIONS, dtype={"review_id": str, "sense": str})
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "lemma",
                                    "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].reset_index(drop=True)
    lengths = (pd.read_csv(MASTER, usecols=["surah", "ayah", "ayah_word_count"])
               .drop_duplicates(["surah", "ayah"]).set_index(["surah", "ayah"]).ayah_word_count)
    raw = {(s, a, p): (r, l) for s, a, p, r, l in
           zip(m.surah, m.ayah, m.word_position_in_ayah, m.raw_morphology_analysis, m.lemma)}
    verbs, flags = ayah_tables(m)
    rows = []
    for x in men.itertuples():
        key = (x.surah, x.ayah, x.word_position_in_ayah)
        if key not in raw:
            raise ValueError(f"{x.mention_id}: word {key} not in morphology")
        r, lemma = raw[key]
        row = {"mention_id": x.mention_id, "surah": x.surah, "ayah": x.ayah,
               "word_position_in_ayah": x.word_position_in_ayah, "concept_id": x.concept_id}
        row.update(word_columns(r, lemma))
        vl = verbs[(x.surah, x.ayah)]
        row.update({f"prev_verb_{k}": v for k, v in nearest(vl, x.word_position_in_ayah, True).items()})
        row.update({f"next_verb_{k}": v for k, v in nearest(vl, x.word_position_in_ayah, False).items()})
        row["ayah_word_count"] = int(lengths[(x.surah, x.ayah)])
        row.update(flags[(x.surah, x.ayah)])
        rows.append(row)
    df = pd.DataFrame(rows, columns=list(COLUMNS))
    for c in ("prev_verb_distance", "next_verb_distance"):
        df[c] = df[c].replace("", pd.NA).astype("Int64")
    return df


def main() -> None:
    df = build()
    df.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    write_manifest(OUT, df, BUILDER, [MENTIONS, MORPH, MASTER], ["mention_id"], COLUMNS, POLICY,
                   extra={"dataset_layer": "data/processed",
                          "status": "provisional: follows natural_world_mentions.csv; rebuild after it",
                          "nearest_verb_window": WINDOW})
    print(f"{OUT.relative_to(ROOT)}: {len(df)} rows, {df.shape[1]} columns")


if __name__ == "__main__":
    main()
