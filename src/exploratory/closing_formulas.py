"""Closing-formula extractor (build A1). EXPLORATORY, not pre-registered.

Serves research question Q1 (verse-ending cognition) in docs/research_questions.md,
and gives context columns for Q3 (2nd vs 3rd person address) and Q5 (polemic closings).

What it does
------------
Finds stock closing formulas such as "li-qawmin yatafakkaruna", "afala ta'qiluna",
"la'allakum tattaquna", "li-uli al-albab" and the frame "inna fi dhalika la-ayatin
li-...". Detection uses only QAC v0.4 tags (prefixes, lemma, POS, aspect,
person-gender-number, pronoun suffixes) from data/processed/morphology_word_dataset.csv.
No list of locations is used. Every rule is written out in FORMULA_RULES below and in
docs/closing_formulas.md.

Then a documented heuristic links each ayah-final formula back to the preceding
ayahs it plausibly closes (see passage_ranges()).

The only inputs are the QAC word table and the atlas. No human review columns of docs/review/,
no gloss text, no access-limited files, and no dating / sequence-of-descent data are read. The atlas is read with an explicit
column list (ATLAS_COLS) that holds only rukū' and rhyme columns.

Outputs (results/exploratory/closing_formulas/), each with a manifest:
  closing_formulas.csv                         one row per formula occurrence
  closing_formula_type_counts.csv              counts per formula type (with formula_tier)
  closing_formula_tier_counts.csv              counts per formula_tier (core / secondary)
  closing_formula_verb_counts.csv              closing verb / head lemma counts (ayah-final rows)
  closing_formula_span_sensitivity.csv         closes-range length under other caps
  closing_formula_validation_sample.csv        50 detected rows for the human (blank my_* columns)
  closing_formula_recall_sample.csv            50 ayahs from a broader pool for the human
  closing_formula_validation_metrics.csv       precision / recall from the LLM judgement files
The two *_ai_judgement.csv files are written by hand (an LLM read the Arabic of each
sampled row) and are only read here; manifests are refreshed for them.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
import pandas as pd

from src.atlas.common import ATLAS, EXPLORATORY, PROCESSED, write_manifest
from src.exploratory.ml_scout_lexicon_gaps import ar

MORPH = PROCESSED / "morphology_word_dataset.csv"
ATLAS_CSV = ATLAS / "ayah_atlas.csv"
ATLAS_COLS = ["surah", "ayah", "ruku_global_start", "rhy_rhyme_consonant", "rhy_rhyme_pre_vowel"]
OUT = EXPLORATORY / "closing_formulas"
BUILDER = "src/exploratory/closing_formulas.py"
STATUS = "exploratory (not pre-registered)"
POLICY = ("Exploratory. Closing formulas detected from QAC v0.4 tags only; passage ranges are a "
          "heuristic. No dating or sequence-of-descent data, no access-limited data, no gloss text.")

SEED_VALIDATION = 20261128      # sample of detected rows (precision)
SEED_RECALL = 20261129          # sample of the broader candidate pool (recall)
N_SAMPLE = 50
CAP_N = 5                       # max ayahs a formula may close, counting its own ayah
CAP_SENSITIVITY = (1, 3, 5, 7, 10, None)

PERSONS = ("2MP", "3MP")
FRAME_NOUNS = ("'aAyap", "Eiborap", "*ikoraY`", "bala`g")   # aya, 'ibra, dhikra, balagh
ULI_FACULTIES = (">aloba`b", "n~uhaY`", "baSar")            # albab, nuha, absar
# Cognition / perception / response roots. The six families marked "COG" in FORMULA_RULES only
# accept a verb of these roots (without it they would match ordinary clauses).
COG_ROOTS = ("fkr", "Eql", "smE", "Elm", "*kr", "$kr", "yqn", "bSr", "fqh", "dbr", "Amn", "$Er", "nZr",
             "jhl")
SAWFA_ROOTS = ("Elm", "bSr")    # "you will know / see"; other roots after sa- are ordinary futures
# Broader recall pool: final verb roots of cognition / perception / response (task list + Amn).
POOL_ROOTS = ("fkr", "Eql", "smE", "Elm", "*kr", "$kr", "yqn", "bSr", "fqh", "dbr", "Amn")

FORMULA_RULES = {
    "li_qawm": "l:P + qawm (indefinite, no suffix) + [la] + IMPF verb 2MP/3MP, or + indefinite MP participle",
    "qawm_pred": "COG: qawm (indefinite, no suffix, no l:P) + [la] + IMPF verb 2MP/3MP (qawmun la ya'qilun)",
    "li_uli": "l:P + uli (lemma >uwliY) + next word (albab, nuha, absar ...)",
    "uli_other": "uli/ulu (no l:P) + albab/nuha/absar; start extended back over a verb, illa and ma before it",
    "li_group": "frame noun + l:P + al- + masculine plural noun/adjective, not al-nas (li-l-'alimin)",
    "li_kull": "frame noun + l:P + kull + up to 2 indefinite nouns/adjectives (li-kulli sabbarin shakur)",
    "li_man": "frame noun + l:P + man + first verb within 3 words (li-man yakhsha)",
    "aya_frame": "inna + fi + demonstrative + la- + frame noun, with no beneficiary formula after it",
    "afala": "A:INTG + fa- + la + IMPF verb 2MP/3MP (afala ta'qilun)",
    "a_la": "A:INTG + la (no fa-) + IMPF verb 2MP/3MP (a-la tattaqun, a-wa-la ya'lamun)",
    "laalla": "la'alla + suffix 2MP/3MP + first IMPF verb of the same person within 3 words",
    "qalilan_ma": "qalil + ma + IMPF verb 2MP/3MP (qalilan ma tadhakkarun)",
    "akthar_la": "[lakinna] + akthar (+ suffix 2MP/3MP, or + al-nas) + la + IMPF verb 2MP/3MP",
    "akthar_pcpl": "[ma kana | lakinna] + akthar (+ suffix 2MP/3MP, or + al-nas) + MP participle "
                   "(wa-ma kana aktharuhum mu'minin)",
    "kana_cond": "COG: in/law (COND) + kana PERF 2MP/3MP + [la] + IMPF verb of the same person "
                 "(law kanu ya'lamun)",
    "wa_antum": "COG: wa- (CIRC) + pronoun 2MP/3MP + [la] + IMPF verb of the same person (wa-antum ta'lamun)",
    "sawfa": "sawfa + IMPF verb 2MP/3MP, or sa- prefixed IMPF verb 2MP/3MP; roots Elm/bSr only "
             "(fa-sawfa ta'lamun)",
    "lakin_la": "COG: lakin/lakinna (directly) + la + IMPF verb 2MP/3MP (wa-lakin la yash'urun)",
    "ma_la": "COG: ma (REL) + la + IMPF verb 2MP/3MP (ma la ta'lamun)",
    "haythu_la": "COG: haythu + la + IMPF verb 2MP/3MP (min haythu la ya'lamun)",
    "bal_la": "COG: bal + la + IMPF verb 2MP/3MP (bal la yash'urun)",
}
# Tier decision (decided_by haider, 2026-11-29; see "Decisions" in docs/closing_formulas.md).
# These five families are kept and detected exactly as before, but tagged "secondary": Q1 analyses
# use the "core" cognition / belief formulas by default. The tier does not change any detection rule.
SECONDARY_TYPES = ("a_la", "akthar_pcpl", "ma_la", "sawfa", "wa_antum")
TIER_DECISION = {"decided_by": "haider", "decided_on": "2026-11-29",
                 "secondary_types": list(SECONDARY_TYPES),
                 "what": "formula_tier = secondary for the listed types, core for every other type; Q1 "
                         "analyses use core only by default",
                 "why": "user's scope decision, pending the human check of the frozen samples"}


def formula_tier(ftype: str) -> str:
    """'secondary' for the five context families, 'core' for every other formula type."""
    return "secondary" if ftype in SECONDARY_TYPES else "core"


FRAME_RULE = ("Frame: a frame noun (aya, 'ibra, dhikra, balagh) directly before the l:P word, or 2 "
              "words before it with one noun/adjective between. The l:P word must not carry wa-/fa-. "
              "If the 3 words before the frame noun are inna + fi + demonstrative, the formula starts at "
              "inna; otherwise it starts at the frame noun. Without a frame noun it starts at the l:P word.")


# ---------------------------------------------------------------------------
# Word parsing
# ---------------------------------------------------------------------------

def parse(raw: str) -> dict:
    """Parse one QAC raw_morphology_analysis string into prefixes / first stem / suffix."""
    out = {"prefixes": [], "pos": "", "lemma": "", "root": "", "feats": set(), "pgn": "",
           "suffix": ""}
    if not isinstance(raw, str) or not raw:
        return out
    stem_seen = False
    for seg in raw.split(" || "):
        parts = seg.split("|")
        kind = parts[0]
        if kind == "PREFIX":
            out["prefixes"].append(parts[1].rstrip("+"))
        elif kind == "STEM" and not stem_seen:
            stem_seen = True
            for p in parts[1:]:
                if p.startswith("POS:"):
                    out["pos"] = p[4:]
                elif p.startswith("LEM:"):
                    out["lemma"] = p[4:]
                elif p.startswith("ROOT:"):
                    out["root"] = p[5:]
                elif len(p) in (2, 3) and p[0] in "123" and p[-1] in "SDP":
                    out["pgn"] = p
                else:
                    out["feats"].add(p)
        elif kind == "SUFFIX" and len(parts) > 1 and parts[1].startswith("PRON:"):
            out["suffix"] = parts[1][5:]
    return out


def load_words() -> dict:
    """{(surah, ayah): list of word dicts}, basmala words (no morphology) dropped."""
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "raw_morphology_analysis", "morphology_alignment_status"])
    m = m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
    m = m.sort_values(["surah", "ayah", "word_position_in_ayah"])
    ayahs: dict = {}
    for s, a, p, w, r in zip(m.surah, m.ayah, m.word_position_in_ayah, m.original_word,
                             m.raw_morphology_analysis):
        d = parse(r)
        d["position"] = int(p)
        d["word"] = w
        ayahs.setdefault((int(s), int(a)), []).append(d)
    return ayahs


def impf(x: dict, persons=PERSONS) -> bool:
    return x["pos"] == "V" and "IMPF" in x["feats"] and x["pgn"] in persons


def mp_participle(x: dict) -> bool:
    # QAC gives no INDEF tag to sound masculine plurals, so "indefinite" = no al- prefix.
    return (x["pos"] in ("N", "ADJ") and "PCPL" in x["feats"] and "MP" in x["feats"]
            and "Al" not in x["prefixes"])


def is_la(x: dict) -> bool:
    return x["pos"] == "NEG" and x["lemma"] == "laA"


# ---------------------------------------------------------------------------
# Detection
# ---------------------------------------------------------------------------

def _row(w, start, end, ftype, head, frame=None, verb=None, negated=False):
    return {"start": start, "end": end, "formula_type": ftype, "head": head, "frame": frame,
            "verb": verb, "negated": negated}


def _frame_noun(w, i):
    """Index of a frame noun directly before index i, or 2 before with a noun/adjective between."""
    k = i - 1
    if k >= 0 and w[k]["lemma"] in FRAME_NOUNS and w[k]["pos"] == "N":
        return k
    k = i - 2
    if (k >= 0 and w[k]["lemma"] in FRAME_NOUNS and w[k]["pos"] == "N"
            and w[k + 1]["pos"] in ("N", "ADJ")):
        return k
    return None


def _frame_start(w, k):
    if (k >= 3 and w[k - 3]["lemma"] == "<in~" and w[k - 2]["lemma"] == "fiY"
            and w[k - 1]["pos"] == "DEM"):
        return k - 3
    return k


def _pred_after(w, j):
    """[la] + IMPF 2MP/3MP verb, or indefinite MP participle, starting at index j."""
    neg = j < len(w) and is_la(w[j])
    if neg:
        j += 1
    if j >= len(w):
        return None
    if impf(w[j]):
        return j, j, neg
    if not neg and mp_participle(w[j]):
        return j, None, False
    return None


def _conj(x: dict) -> bool:
    return any(p.startswith(("w:", "f:")) for p in x["prefixes"])


def detect_ayah(w: list) -> list:
    rows = []
    n = len(w)
    used_frames = set()
    for i, x in enumerate(w):
        lem, pre = x["lemma"], x["prefixes"]
        # --- beneficiary formulas (li-...) -----------------------------------
        if "l:P" in pre and not _conj(x):
            k = _frame_noun(w, i)
            start = _frame_start(w, k) if k is not None else i
            hit = None
            if lem == "qawom" and "INDEF" in x["feats"] and not x["suffix"]:
                p = _pred_after(w, i + 1)
                if p:
                    hit = _row(w, start, p[0], "li_qawm", p[0], k, p[1], p[2])
            elif lem == ">uwliY" and i + 1 < n:
                hit = _row(w, start, i + 1, "li_uli", i + 1, k)
            elif (k is not None and "Al" in pre and x["pos"] in ("N", "ADJ") and "MP" in x["feats"]
                  and lem != "n~aAs"):
                hit = _row(w, start, i, "li_group", i, k)
            elif k is not None and lem == "kul~":
                e = i
                while e + 1 < n and e < i + 2 and w[e + 1]["pos"] in ("N", "ADJ") \
                        and "INDEF" in w[e + 1]["feats"]:
                    e += 1
                if e > i:
                    hit = _row(w, start, e, "li_kull", e, k)
            elif k is not None and lem == "man" and x["pos"] == "REL":
                for j in range(i + 1, min(i + 4, n)):
                    if w[j]["pos"] == "V":
                        hit = _row(w, start, j, "li_man", j, k, j)
                        break
            if hit:
                rows.append(hit)
                if k is not None:
                    used_frames.add(k)
        # --- qawm + predicate without li- -------------------------------------
        if lem == "qawom" and "l:P" not in pre and "INDEF" in x["feats"] and not x["suffix"]:
            p = _pred_after(w, i + 1)
            if p and p[1] is not None and w[p[1]]["root"] in COG_ROOTS:
                rows.append(_row(w, i, p[0], "qawm_pred", p[0], None, p[1], p[2]))
        # --- uli / ulu without li- ------------------------------------------
        if lem == ">uwliY" and "l:P" not in pre and i + 1 < n and w[i + 1]["lemma"] in ULI_FACULTIES:
            s, verb = i, None
            if i >= 1 and w[i - 1]["pos"] == "V":
                s = verb = i - 1
            elif i >= 2 and w[i - 1]["lemma"] == "<il~aA" and w[i - 2]["pos"] == "V":
                s = verb = i - 2
            if verb is not None and verb >= 1 and w[verb - 1]["pos"] == "NEG":
                s = verb - 1
            rows.append(_row(w, s, i + 1, "uli_other", i + 1, None, verb))
        # --- afala / a-la + verb ----------------------------------------------
        if lem == "laA" and "A:INTG" in pre and i + 1 < n and impf(w[i + 1]):
            ftype = "afala" if any(p.startswith("f:") for p in pre) else "a_la"
            rows.append(_row(w, i, i + 1, ftype, i + 1, None, i + 1))
        # --- la'alla + suffix + verb -----------------------------------------
        if lem == "laEal~" and x["suffix"] in PERSONS:
            for j in range(i + 1, min(i + 4, n)):
                if impf(w[j], (x["suffix"],)):
                    rows.append(_row(w, i, j, "laalla", j, None, j))
                    break
        # --- qalilan ma + verb -----------------------------------------------
        if lem == "qaliyl" and i + 2 < n and w[i + 1]["lemma"] == "maA" and impf(w[i + 2]):
            rows.append(_row(w, i, i + 2, "qalilan_ma", i + 2, None, i + 2))
        # --- akthar (+hum / al-nas) + la + verb -------------------------------
        if lem == ">akovar":
            j = None
            if x["suffix"] in PERSONS:
                j = i + 1
            elif i + 1 < n and w[i + 1]["lemma"] == "n~aAs":
                j = i + 2
            if j is not None and j + 1 < n and is_la(w[j]) and impf(w[j + 1]):
                s = i - 1 if i >= 1 and w[i - 1]["lemma"] == "la`kin~" else i
                rows.append(_row(w, s, j + 1, "akthar_la", j + 1, None, j + 1, True))
            elif (j is not None and j < n and w[j]["pos"] in ("N", "ADJ") and "PCPL" in w[j]["feats"]
                  and "MP" in w[j]["feats"]):
                s = i
                if i >= 1 and w[i - 1]["lemma"] == "la`kin~":
                    s = i - 1
                elif i >= 1 and w[i - 1]["lemma"] == "kaAna":
                    s = i - 2 if i >= 2 and w[i - 2]["pos"] == "NEG" else i - 1
                rows.append(_row(w, s, j, "akthar_pcpl", j))
        # --- in/law kana + verb -----------------------------------------------
        if (x["pos"] == "COND" and lem in ("<in", "law") and i + 2 < n
                and w[i + 1]["lemma"] == "kaAna" and "PERF" in w[i + 1]["feats"]
                and w[i + 1]["pgn"] in PERSONS):
            j = i + 3 if is_la(w[i + 2]) else i + 2
            if j < n and impf(w[j], (w[i + 1]["pgn"],)) and w[j]["root"] in COG_ROOTS:
                rows.append(_row(w, i, j, "kana_cond", j, None, j, j == i + 3))
        # --- COG families: cognition-root verb required -------------------------
        if x["pos"] == "PRON" and "w:CIRC" in pre and x["pgn"] in PERSONS:
            j = i + 2 if i + 1 < n and is_la(w[i + 1]) else i + 1
            if j < n and impf(w[j], (x["pgn"],)) and w[j]["root"] in COG_ROOTS:
                rows.append(_row(w, i, j, "wa_antum", j, None, j, j == i + 2))
        if x["pos"] == "FUT" and lem == "sawof" and i + 1 < n and impf(w[i + 1]) \
                and w[i + 1]["root"] in SAWFA_ROOTS:
            rows.append(_row(w, i, i + 1, "sawfa", i + 1, None, i + 1))
        if "sa" in pre and impf(x) and x["root"] in SAWFA_ROOTS:
            rows.append(_row(w, i, i, "sawfa", i, None, i))
        lead = {"la`kin": "lakin_la", "la`kin~": "lakin_la", "Hayov": "haythu_la", "bal": "bal_la"}
        ftype = lead.get(lem) or ("ma_la" if lem == "maA" and x["pos"] == "REL" else None)
        if (ftype and i + 2 < n and is_la(w[i + 1]) and impf(w[i + 2])
                and w[i + 2]["root"] in COG_ROOTS):
            rows.append(_row(w, i, i + 2, ftype, i + 2, None, i + 2, True))
    # --- frame without beneficiary ----------------------------------------------
    for k, x in enumerate(w):
        if (x["lemma"] in FRAME_NOUNS and "l:EMPH" in x["prefixes"] and k not in used_frames
                and _frame_start(w, k) != k):
            rows.append(_row(w, k - 3, k, "aya_frame", k, k))
    return rows


def detect(ayahs: dict) -> pd.DataFrame:
    out = []
    for (s, a), w in sorted(ayahs.items()):
        last_pos = w[-1]["position"]
        for r in detect_ayah(w):
            v = w[r["verb"]] if r["verb"] is not None else None
            h = w[r["head"]]
            fr = w[r["frame"]]["lemma"] if r["frame"] is not None else ""
            out.append({
                "surah": s, "ayah": a,
                "word_start": w[r["start"]]["position"], "word_end": w[r["end"]]["position"],
                "formula_type": r["formula_type"],
                "formula_text": " ".join(x["word"] for x in w[r["start"]:r["end"] + 1]),
                "frame_has_aya": fr == "'aAyap",
                "frame_noun_lemma": fr,
                "verb_lemma": v["lemma"] if v else "",
                "verb_lemma_ar": ar(v["lemma"]) if v else "",
                "verb_root": v["root"] if v else "",
                "verb_person": v["pgn"] if v else "",
                "verb_negated": bool(r["negated"]),
                "head_lemma": h["lemma"], "head_lemma_ar": ar(h["lemma"]),
                "head_root": h["root"], "head_pos": h["pos"],
                "n_words": r["end"] - r["start"] + 1,
                "is_ayah_final": w[r["end"]]["position"] == last_pos,
            })
    df = pd.DataFrame(out)
    return df.sort_values(["surah", "ayah", "word_start", "word_end", "formula_type"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Passage-closing heuristic
# ---------------------------------------------------------------------------

RULE_PRIORITY = ("own_ayah_ruku_start", "previous_formula", "ruku_start", "rhyme_change", "cap",
                 "surah_start")


def load_atlas() -> pd.DataFrame:
    a = pd.read_csv(ATLAS_CSV, usecols=ATLAS_COLS).sort_values(["surah", "ayah"]).reset_index(drop=True)
    pre = a.rhy_rhyme_pre_vowel.fillna("").replace({"و": "W", "ي": "W"})   # -un and -in rhyme together
    a["rhyme_family"] = pre + a.rhy_rhyme_consonant.fillna("")
    prev = a.groupby("surah").rhyme_family.shift()
    a["rhyme_boundary"] = (a.rhyme_family != prev) & a.ayah.gt(1)
    a["ruku_global_start"] = a.ruku_global_start.astype(bool)
    return a


def write_frozen_sample(path, new: pd.DataFrame, key_cols: list, human_cols: list,
                        id_col: str | None = "review_id") -> pd.DataFrame:
    """Write a human review sample without ever discarding human work.

    If the file already exists, its rows must be the same (id_col + key_cols) as the
    regenerated sample; otherwise the detector or pool changed after the sample was drawn,
    the hand-written judgements no longer pair with the rows, and we stop with an error
    (move the old sample aside deliberately to redraw). Existing human cells are kept.
    id_col=None keys the rows on key_cols alone (for review files without a review_id).
    """
    if path.exists():
        old = pd.read_csv(path, dtype=str, keep_default_na=False)
        cols = ([id_col] if id_col else []) + list(key_cols)
        if not old[cols].equals(new[cols].astype(str)):
            raise SystemExit(f"{path.name}: sample rows changed since it was drawn; the existing human "
                             "and LLM judgements would be re-paired with different rows. Move the old "
                             "sample and judgement files aside deliberately to redraw.")
        for c in human_cols:
            new[c] = old[c].values
    new.to_csv(path, index=False)
    return new


def closing_start(a_idx: int, surah_atlas: pd.DataFrame, prev_formula: int | None, cap: int | None):
    """Return (start ayah, rule) for a formula ending ayah a_idx. See docs/closing_formulas.md."""
    ay = surah_atlas.set_index("ayah")
    if ay.at[a_idx, "ruku_global_start"]:
        return a_idx, "own_ayah_ruku_start"
    cand = {"surah_start": 1}
    if prev_formula is not None:
        cand["previous_formula"] = prev_formula + 1
    ruku = [b for b in ay.index if b < a_idx and ay.at[b, "ruku_global_start"]]
    if ruku:
        cand["ruku_start"] = max(ruku)
    rhy = [b for b in ay.index if b < a_idx and ay.at[b, "rhyme_boundary"]]
    if rhy:
        cand["rhyme_change"] = max(rhy)
    if cap is not None:
        cand["cap"] = a_idx - cap + 1
    start = max(cand.values())
    rule = next(r for r in RULE_PRIORITY if cand.get(r) == start)
    return start, rule


def passage_ranges(df: pd.DataFrame, atlas: pd.DataFrame, cap: int | None) -> dict:
    """{(surah, ayah): (start, rule)} for every ayah holding an ayah-final formula."""
    final = df[df.is_ayah_final][["surah", "ayah"]].drop_duplicates().sort_values(["surah", "ayah"])
    out = {}
    for s, g in final.groupby("surah"):
        sa = atlas[atlas.surah == s]
        prev = None
        for a in g.ayah:
            out[(s, int(a))] = closing_start(int(a), sa, prev, cap)
            prev = int(a)
    return out


def add_ranges(df: pd.DataFrame, atlas: pd.DataFrame) -> pd.DataFrame:
    rng = passage_ranges(df, atlas, CAP_N)
    starts, ends, rules = [], [], []
    for s, a, fin in zip(df.surah, df.ayah, df.is_ayah_final):
        if fin:
            st, ru = rng[(s, a)]
            starts.append(st), ends.append(a), rules.append(ru)
        else:
            starts.append(pd.NA), ends.append(pd.NA), rules.append("not_ayah_final")
    df = df.copy()
    df["closes_ayah_start"] = pd.array(starts, dtype="Int64")
    df["closes_ayah_end"] = pd.array(ends, dtype="Int64")
    df["closes_n_ayahs"] = df.closes_ayah_end - df.closes_ayah_start + 1
    df["closing_rule"] = rules
    return df


# ---------------------------------------------------------------------------
# Samples and metrics
# ---------------------------------------------------------------------------

def ayah_text(ayahs: dict, s: int, a: int) -> str:
    return " ".join(x["word"] for x in ayahs[(s, a)])


def candidate_pool(ayahs: dict) -> pd.DataFrame:
    """Deliberately broader ayah-level pool for the recall check (does not use detections)."""
    rows = []
    for (s, a), w in sorted(ayahs.items()):
        reasons = []
        last = w[-1]
        if impf(last) and last["root"] in POOL_ROOTS:
            reasons.append(f"final_cognition_verb:{last['root']}")
        lems = {x["lemma"] for x in w}
        if any(x["lemma"] == "qawom" and "l:P" in x["prefixes"] for x in w):
            reasons.append("li_qawm_any")
        if "laEal~" in lems:
            reasons.append("laalla_any")
        if any(x["lemma"] == "laA" and "A:INTG" in x["prefixes"] for x in w):
            reasons.append("a_la_any")
        if ">uwliY" in lems:
            reasons.append("uli_any")
        if reasons:
            rows.append({"surah": s, "ayah": a, "pool_reason": ";".join(reasons)})
    return pd.DataFrame(rows)


def wilson(k: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def r10(df: pd.DataFrame) -> pd.DataFrame:
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].round(10)
    return df


def _manifest(path, df, inputs, keys, desc, params, extra=None):
    ex = {"dataset_layer": "results/exploratory", "status": STATUS, "parameters": params}
    if extra:
        ex.update(extra)
    write_manifest(path, df, BUILDER, inputs, keys, desc, POLICY, extra=ex)


COLS = {
    "surah": "Surah number.",
    "ayah": "Ayah number (Tanzil).",
    "word_start": "word_position_in_ayah of the formula's first word (QAC/Tanzil words; the unannotated "
                  "surah-initial basmala occupies positions 1-4 of ayah 1).",
    "word_end": "word_position_in_ayah of the formula's last word.",
    "formula_type": "Rule family that matched; see FORMULA_RULES in the builder and docs/closing_formulas.md.",
    "formula_tier": "core (cognition / belief formulas; the Q1 default) or secondary (a_la, akthar_pcpl, ma_la, "
                    "sawfa, wa_antum: kept as context). User decision 2026-11-29; does not change detection.",
    "formula_text": "Tanzil Uthmani words word_start..word_end joined by spaces.",
    "frame_has_aya": "True if the frame noun is aya ('aAyap); False if another frame noun or none.",
    "frame_noun_lemma": "QAC lemma of the frame noun ('aAyap, Eiborap, *ikoraY`, bala`g) or empty.",
    "verb_lemma": "QAC lemma (Buckwalter) of the formula's verb, empty if the formula has no verb.",
    "verb_lemma_ar": "verb_lemma transliterated to Arabic script (display only).",
    "verb_root": "QAC root of the formula's verb.",
    "verb_person": "QAC person-gender-number of the verb stem (e.g. 3MP, 2MP, 3MS).",
    "verb_negated": "True if the verb is preceded by la inside the formula (li-qawmin la ya'lamun, akthar ... la).",
    "head_lemma": "QAC lemma of the closing content word (verb, participle, faculty noun, group noun or frame noun).",
    "head_lemma_ar": "head_lemma in Arabic script (display only).",
    "head_root": "QAC root of the head word (may be empty).",
    "head_pos": "QAC POS of the head word.",
    "n_words": "Number of words in the formula.",
    "is_ayah_final": "True if word_end is the ayah's last word. Contract: read by the passage segmentation "
                     "(A3) as 'a passage may end at this ayah'.",
    "closes_ayah_start": "HEURISTIC first ayah the formula plausibly closes (ayah-final rows only).",
    "closes_ayah_end": "Last ayah of the closed range (= ayah; ayah-final rows only).",
    "closes_n_ayahs": "closes_ayah_end - closes_ayah_start + 1.",
    "closing_rule": "Which constraint set closes_ayah_start: own_ayah_ruku_start, previous_formula, ruku_start, "
                    "rhyme_change, cap, surah_start; not_ayah_final if the formula does not end the ayah.",
}


def add_tier(df: pd.DataFrame) -> pd.DataFrame:
    """Insert formula_tier right after formula_type."""
    df = df.copy()
    df.insert(df.columns.get_loc("formula_type") + 1, "formula_tier", df.formula_type.map(formula_tier))
    return df


def tier_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Rows, ayah-final rows and distinct ayahs per formula_tier, plus ALL."""
    out = []
    for tier, g in [("core", df[df.formula_tier == "core"]), ("secondary", df[df.formula_tier == "secondary"]),
                    ("ALL", df)]:
        fin = g[g.is_ayah_final]
        out.append({"formula_tier": tier, "n_types": int(g.formula_type.nunique()),
                    "formula_types": "|".join(sorted(g.formula_type.unique())),
                    "n_rows": len(g), "n_ayah_final": len(fin),
                    "n_distinct_ayahs": len(set(zip(g.surah, g.ayah))),
                    "n_distinct_ayahs_ayah_final": len(set(zip(fin.surah, fin.ayah))),
                    "n_surahs_ayah_final": int(fin.surah.nunique()),
                    "n_verb_2MP": int((g.verb_person == "2MP").sum()),
                    "n_verb_3MP": int((g.verb_person == "3MP").sum())})
    return pd.DataFrame(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ayahs = load_words()
    atlas = load_atlas()
    df = add_tier(add_ranges(detect(ayahs), atlas))
    params = {"cap_n": CAP_N, "persons": list(PERSONS), "frame_nouns": list(FRAME_NOUNS),
              "uli_faculties": list(ULI_FACULTIES), "formula_rules": FORMULA_RULES,
              "frame_rule": FRAME_RULE, "rule_priority": list(RULE_PRIORITY),
              "atlas_columns_read": ATLAS_COLS, "tier_decision": TIER_DECISION}
    inputs = [MORPH, ATLAS_CSV]

    p = OUT / "closing_formulas.csv"
    r10(df).to_csv(p, index=False)
    _manifest(p, df, inputs, ["surah", "ayah", "word_start", "word_end", "formula_type"], COLS, params)

    # --- type counts ----------------------------------------------------------
    tc = (df.groupby("formula_type")
            .agg(n_rows=("ayah", "size"), n_ayah_final=("is_ayah_final", "sum"),
                 n_distinct_ayahs=("ayah", lambda x: len(set(zip(df.loc[x.index, "surah"], x)))),
                 n_frame_has_aya=("frame_has_aya", "sum"),
                 n_verb_2MP=("verb_person", lambda x: int((x == "2MP").sum())),
                 n_verb_3MP=("verb_person", lambda x: int((x == "3MP").sum())))
            .reset_index())
    tot = {"formula_type": "ALL", "n_rows": len(df), "n_ayah_final": int(df.is_ayah_final.sum()),
           "n_distinct_ayahs": len(set(zip(df.surah, df.ayah))),
           "n_frame_has_aya": int(df.frame_has_aya.sum()),
           "n_verb_2MP": int((df.verb_person == "2MP").sum()), "n_verb_3MP": int((df.verb_person == "3MP").sum())}
    tc = pd.concat([tc, pd.DataFrame([tot])], ignore_index=True)
    for c in tc.columns[1:]:
        tc[c] = tc[c].astype(int)
    tc["rule"] = tc.formula_type.map(FORMULA_RULES).fillna("all formula types")
    tc.insert(1, "formula_tier", [formula_tier(t) if t != "ALL" else "all" for t in tc.formula_type])
    p = OUT / "closing_formula_type_counts.csv"
    tc.to_csv(p, index=False)
    _manifest(p, tc, [OUT / "closing_formulas.csv"], ["formula_type"], {
        "formula_type": "Formula type, or ALL.", "formula_tier": COLS["formula_tier"] + " 'all' on the ALL row.",
        "n_rows": "Formula occurrences.",
        "n_ayah_final": "Occurrences that end their ayah.", "n_distinct_ayahs": "Distinct ayahs with the type.",
        "n_frame_has_aya": "Occurrences with the aya frame noun.", "n_verb_2MP": "Occurrences whose verb is 2MP.",
        "n_verb_3MP": "Occurrences whose verb is 3MP.", "rule": "Detection rule (plain text)."}, params)

    # --- tier counts --------------------------------------------------------------
    tt = tier_counts(df)
    p = OUT / "closing_formula_tier_counts.csv"
    tt.to_csv(p, index=False)
    _manifest(p, tt, [OUT / "closing_formulas.csv"], ["formula_tier"], {
        "formula_tier": "core, secondary, or ALL (both tiers). Q1 analyses use core by default.",
        "n_types": "Formula types in the tier.", "formula_types": "The types in the tier (|-separated).",
        "n_rows": "Formula occurrences.", "n_ayah_final": "Occurrences that end their ayah.",
        "n_distinct_ayahs": "Distinct ayahs with a formula of the tier (an ayah may hold both tiers).",
        "n_distinct_ayahs_ayah_final": "Distinct ayahs ending in a formula of the tier.",
        "n_surahs_ayah_final": "Surahs with an ayah-final formula of the tier.",
        "n_verb_2MP": "Occurrences whose verb is 2MP.", "n_verb_3MP": "Occurrences whose verb is 3MP."}, params)

    # --- verb / head counts, ayah-final rows ------------------------------------
    fin = df[df.is_ayah_final]
    vc = (fin.groupby(["formula_type", "head_lemma", "head_lemma_ar", "head_root", "verb_person"])
             .size().reset_index(name="n_ayah_final")
             .sort_values(["formula_type", "n_ayah_final", "head_lemma", "verb_person"],
                          ascending=[True, False, True, True]).reset_index(drop=True))
    p = OUT / "closing_formula_verb_counts.csv"
    vc.to_csv(p, index=False)
    _manifest(p, vc, [OUT / "closing_formulas.csv"], ["formula_type", "head_lemma", "verb_person"], {
        "formula_type": "Formula type.", "head_lemma": COLS["head_lemma"], "head_lemma_ar": COLS["head_lemma_ar"],
        "head_root": COLS["head_root"], "verb_person": COLS["verb_person"] + " Empty for non-verb heads.",
        "n_ayah_final": "Ayah-final occurrences."}, params)

    # --- span sensitivity -------------------------------------------------------
    sens = []
    for cap in CAP_SENSITIVITY:
        rng = passage_ranges(df, atlas, cap)
        lens = np.array([a - st + 1 for (s, a), (st, _) in rng.items()])
        rules = Counter(ru for _, ru in rng.values())
        row = {"cap_n": "none" if cap is None else str(cap), "n_formula_ayahs": len(lens),
               "mean_ayahs_closed": float(lens.mean()), "median_ayahs_closed": float(np.median(lens)),
               "max_ayahs_closed": int(lens.max()), "total_ayahs_covered": int(lens.sum())}
        for r in RULE_PRIORITY:
            row[f"n_rule_{r}"] = int(rules.get(r, 0))
        sens.append(row)
    sens = r10(pd.DataFrame(sens))
    p = OUT / "closing_formula_span_sensitivity.csv"
    sens.to_csv(p, index=False)
    sd = {"cap_n": "Cap N (max ayahs closed incl. the formula ayah); 'none' = no cap. The main output uses "
                   f"{CAP_N}.",
          "n_formula_ayahs": "Ayahs with an ayah-final formula.", "mean_ayahs_closed": "Mean closes_n_ayahs.",
          "median_ayahs_closed": "Median closes_n_ayahs.", "max_ayahs_closed": "Max closes_n_ayahs.",
          "total_ayahs_covered": "Sum of closes_n_ayahs (ranges do not overlap)."}
    sd.update({f"n_rule_{r}": f"Formula ayahs whose start was set by rule {r}." for r in RULE_PRIORITY})
    _manifest(p, sens, inputs, ["cap_n"], sd, params)

    # --- validation sample (precision) -----------------------------------------
    rs = np.random.default_rng(SEED_VALIDATION)
    idx = np.sort(rs.choice(len(df), size=N_SAMPLE, replace=False))
    vs = df.loc[idx, ["surah", "ayah", "word_start", "word_end", "formula_type", "formula_text",
                      "is_ayah_final", "closes_ayah_start", "closes_ayah_end"]].reset_index(drop=True)
    vs.insert(0, "review_id", [f"CFV{i + 1:02d}" for i in range(len(vs))])
    vs.insert(7, "ayah_text", [ayah_text(ayahs, s, a) for s, a in zip(vs.surah, vs.ayah)])
    vs["my_correct"] = ""
    vs["my_notes"] = ""
    p = OUT / "closing_formula_validation_sample.csv"
    vs = write_frozen_sample(p, vs, ["surah", "ayah", "word_start", "word_end"], ["my_correct", "my_notes"])
    vdesc = {k: COLS[k] for k in vs.columns if k in COLS}
    vdesc.update({"review_id": "Stable review id.", "ayah_text": "Full Tanzil ayah text (basmala words dropped).",
                  "my_correct": "HUMAN: Y if this is a genuine closing formula of the stated type with the right "
                                "span, else N.", "my_notes": "HUMAN: free notes."})
    _manifest(p, vs, [OUT / "closing_formulas.csv"], ["review_id"], vdesc,
              {**params, "seed": SEED_VALIDATION, "n": N_SAMPLE})

    # --- recall sample ---------------------------------------------------------
    pool = candidate_pool(ayahs)
    rr = np.random.default_rng(SEED_RECALL)
    pidx = np.sort(rr.choice(len(pool), size=N_SAMPLE, replace=False))
    rsmp = pool.loc[pidx].reset_index(drop=True)
    rsmp.insert(0, "review_id", [f"CFR{i + 1:02d}" for i in range(len(rsmp))])
    rsmp["ayah_text"] = [ayah_text(ayahs, s, a) for s, a in zip(rsmp.surah, rsmp.ayah)]
    rsmp["my_genuine"] = ""
    rsmp["my_notes"] = ""
    p = OUT / "closing_formula_recall_sample.csv"
    rsmp = write_frozen_sample(p, rsmp, ["surah", "ayah"], ["my_genuine", "my_notes"])
    _manifest(p, rsmp, [MORPH], ["review_id"], {
        "review_id": "Stable review id.", "surah": "Surah number.", "ayah": "Ayah number.",
        "pool_reason": "Why the ayah is in the broader pool (final cognition-root 2MP/3MP IMPF verb, or any "
                       "li+qawm, la'alla, a-la, uli). Built without the detector.",
        "ayah_text": "Full Tanzil ayah text (basmala words dropped).",
        "my_genuine": "HUMAN: Y if the ayah ENDS with a stock closing formula (any family in "
                      "docs/closing_formulas.md, or a close variant), else N.", "my_notes": "HUMAN: free notes."},
        {"seed": SEED_RECALL, "n": N_SAMPLE, "pool_size": len(pool), "pool_roots": list(POOL_ROOTS)})

    # --- metrics from the LLM judgement files (if present) ---------------------
    metrics = []
    vj_p = OUT / "closing_formula_validation_ai_judgement.csv"
    rj_p = OUT / "closing_formula_recall_ai_judgement.csv"
    if vj_p.exists():
        vj = pd.read_csv(vj_p, dtype=str)
        assert list(vj.review_id) == list(vs.review_id), "validation judgement ids out of sync"
        k = int((vj.ai_correct == "Y").sum())
        lo, hi = wilson(k, len(vj))
        metrics.append({"metric": "precision", "judge": "LLM (pending human check)", "k": k, "n": len(vj),
                        "estimate": k / len(vj), "wilson95_low": lo, "wilson95_high": hi,
                        "definition": "share of 50 sampled detected rows judged a genuine formula of the "
                                      "stated type with the right span"})
        _manifest(vj_p, vj, [OUT / "closing_formula_validation_sample.csv"], ["review_id"], {
            "review_id": "Review id in closing_formula_validation_sample.csv.",
            "ai_correct": "LLM judgement (Y/N) after reading the Arabic.", "ai_note": "LLM note."},
            {"seed": SEED_VALIDATION}, {"note": "hand-written LLM judgement; not produced by the builder"})
    if rj_p.exists():
        rj = pd.read_csv(rj_p, dtype=str)
        assert list(rj.review_id) == list(rsmp.review_id), "recall judgement ids out of sync"
        finals = set(zip(df.surah[df.is_ayah_final], df.ayah[df.is_ayah_final]))
        det = [(s, a) in finals for s, a in zip(rsmp.surah, rsmp.ayah)]
        gen = (rj.ai_genuine == "Y").tolist()
        g = sum(gen)
        k = sum(d and x for d, x in zip(det, gen))
        lo, hi = wilson(k, g)
        metrics.append({"metric": "recall", "judge": "LLM (pending human check)", "k": k, "n": g,
                        "estimate": k / g if g else float("nan"), "wilson95_low": lo, "wilson95_high": hi,
                        "definition": "of the sampled pool ayahs judged to END with a genuine closing formula, "
                                      "share with an ayah-final detected row"})
        fp = sum(d and not x for d, x in zip(det, gen))
        metrics.append({"metric": "pool_detected_not_genuine", "judge": "LLM (pending human check)", "k": fp,
                        "n": sum(det), "estimate": fp / sum(det) if sum(det) else float("nan"),
                        "wilson95_low": float("nan"), "wilson95_high": float("nan"),
                        "definition": "pool ayahs with an ayah-final detected row that the judge called not "
                                      "genuine"})
        _manifest(rj_p, rj, [OUT / "closing_formula_recall_sample.csv"], ["review_id"], {
            "review_id": "Review id in closing_formula_recall_sample.csv.",
            "ai_genuine": "LLM judgement (Y/N): the ayah ends with a stock closing formula.",
            "ai_note": "LLM note."},
            {"seed": SEED_RECALL}, {"note": "hand-written LLM judgement; not produced by the builder"})
    if metrics:
        mt = r10(pd.DataFrame(metrics))
        p = OUT / "closing_formula_validation_metrics.csv"
        mt.to_csv(p, index=False)
        _manifest(p, mt, [vj_p, rj_p, OUT / "closing_formulas.csv"], ["metric"], {
            "metric": "Metric name.", "judge": "Who judged the sample.", "k": "Successes.", "n": "Trials.",
            "estimate": "k / n.", "wilson95_low": "Wilson 95% interval, lower.",
            "wilson95_high": "Wilson 95% interval, upper.", "definition": "Definition."}, params)

    pd.set_option("display.width", 250, "display.max_colwidth", 80, "display.max_rows", 200)
    print(tc.drop(columns="rule").to_string(index=False))
    print(tt.drop(columns="formula_types").to_string(index=False))
    print(sens.to_string(index=False))
    if metrics:
        print(mt.drop(columns="definition").to_string(index=False))


if __name__ == "__main__":
    main()
