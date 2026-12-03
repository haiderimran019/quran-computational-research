"""Oath detector (build A2). EXPLORATORY, not pre-registered.

Serves research question Q7 (oaths by natural phenomena) and Q8 (oath series
are ordered sequences of sworn-by objects). See docs/oath_detector.md.

QAC v0.4 tags only the FIRST oath waw of a series as ``w:P`` (91:1 w:P, but
91:2 w:CONJ; 51:1 and 52:1 are not tagged at all). This script rebuilds oath
series from the morphology with documented, rule-based steps:

  (a) openers: QAC ``w:P``; ``ta+`` on Allah; ``(wa/fa-)la uqsimu``; ``la-ʿamru``;
      a wa- + rabb + pronoun after an answer/negation particle or as fa-wa-rabbi;
      the verbs aqsama / halafa (oaths reported of people);
  (b) surah-opening oaths: the first non-disconnected-letter word of a surah
      carries wa- and is a genitive noun (nothing precedes it to be joined to);
  (c) re-opened oaths: an ayah-initial wa-/fa- + genitive noun shortly after an
      earlier series in the same surah, after a non-genitive ayah ending;
  continuations across ayahs (wa-/fa- + genitive noun, demonstrative, or
  relative ma), with at most MAX_GAP descriptive ayahs in between, stopping at
  an ayah that opens with an answer (jawab) marker; attached objects in the
  same ayah (a chain of wa- + genitive noun / relative ma right after an object).

Speaker (divine / human / unclear) is a heuristic from verb person and
quotation context (see speaker_for). No dating or sequence-of-descent data is read.

Human decisions (hand-made input results/exploratory/oaths/oath_series_human_decisions.csv,
decided by the user) are applied ON TOP of the rule output: `speaker` stays the heuristic,
and `speaker_final`, `oath_status`, `decision_reason`, `decided_by` carry the decisions.
A decision naming a missing series, an unknown field or an unknown value stops the build.

Outputs (results/exploratory/oaths/, each with a manifest):
  oath_objects.csv, oath_series.csv, oath_qac_disagreements.csv, oath_counts.csv.
oath_qac_disagreements.csv carries blank human columns my_verdict / my_notes, kept on rerun
(write_frozen_sample from closing_formulas.py).
The hand check results/exploratory/oaths/oath_series_ai_check.csv and the decisions file are
hand-made inputs; this script only validates them and writes the check's manifest.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

from src.atlas.common import EXPLORATORY, PROCESSED, write_manifest
from src.exploratory.closing_formulas import write_frozen_sample
from src.exploratory.ml_scout_lexicon_gaps import LEX, lexicon_token_mask

MORPH = PROCESSED / "morphology_word_dataset.csv"
OUT = EXPLORATORY / "oaths"
AI_CHECK = OUT / "oath_series_ai_check.csv"
DECISIONS = OUT / "oath_series_human_decisions.csv"
BUILDER = "src/exploratory/oath_detector.py"
STATUS = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"}
POLICY = ("Exploratory rule-based oath detection on QAC v0.4 morphology and Tanzil word forms. "
          "No dating data, no access-limited data, no glosses or third-party text. "
          "Speaker attribution is heuristic. Not a finding.")

MAX_GAP = 2          # descriptive ayahs without an object allowed inside a series
JAWAB_WINDOW = 3     # ayahs after the last object searched for an answer marker
REOPEN_WINDOW = 5    # max ayahs after an earlier series for a re-opened oath
NEAR = 2             # words after the last object (or object-less oath verb) checked for a negation
PARAMS = {"MAX_GAP": MAX_GAP, "JAWAB_WINDOW": JAWAB_WINDOW, "REOPEN_WINDOW": REOPEN_WINDOW, "NEAR": NEAR}

ALLAH, RABB, AQSAMA, HALAFA, QALA, AMR = "{ll~ah", "rab~", ">aqosamu", "Halafo", "qaAla", "Eamor"
QSM_VERBS = {AQSAMA, "qaAsama", "taqaAsamu"}   # swear, forms IV, III, VI (not tasotaqosimu 'divide')
CROSS_AYAH_TYPES = {"waw_series", "kalla_waw", "la_uqsimu"}
NOMINAL = {"N", "PN", "ADJ"}

HEURISTIC_SPEAKERS = ("divine", "human", "unclear")             # what speaker_for can return
SPEAKERS = HEURISTIC_SPEAKERS + ("other_created_being",)        # allowed in speaker_final
OATH_STATUSES = ("oath", "not_an_oath", "reported_human_oath")
DEFAULT_OATH_STATUS = "oath"      # every detected series, unless a human decision says otherwise
DECISION_FIELDS = {"speaker": SPEAKERS, "oath_status": OATH_STATUSES}
DECISION_COLS = ["series_id", "decision_field", "decided_value", "reason", "decided_by", "decided_on"]
DIS_KEYS = ["surah", "ayah", "word_position_in_ayah", "kind"]
DIS_HUMAN = ["my_verdict", "my_notes"]
VERDICTS = ("detector", "qac", "unsure")


# ---------------------------------------------------------------------------
# Word parsing
# ---------------------------------------------------------------------------

@dataclass
class Word:
    surah: int
    ayah: int
    pos_in_ayah: int
    surface: str
    raw: str
    lemma: str = ""
    root: str = ""
    pos: str = ""
    prefixes: list = field(default_factory=list)
    feats: list = field(default_factory=list)
    suffixes: list = field(default_factory=list)

    @property
    def gen(self) -> bool:
        return "GEN" in self.feats

    @property
    def pgn(self) -> str:
        for f in self.feats:
            if re.fullmatch(r"[123][MF]?[SDP]", f):
                return f
        return ""

    def wf_tag(self) -> str:
        """QAC tag of the first wa-/fa- prefix ('' if none)."""
        for p in self.prefixes:
            if p[:2] in ("w:", "f:"):
                return p
        return ""

    def has(self, tag: str) -> bool:
        return tag in self.prefixes


def parse(raw: str) -> dict:
    """Split a QAC raw analysis into prefixes, first stem (pos, lemma, root, features), suffixes."""
    out = {"prefixes": [], "suffixes": [], "pos": "", "lemma": "", "root": "", "feats": []}
    stem_seen = False
    for seg in raw.split(" || "):
        kind, _, body = seg.partition("|")
        if kind == "PREFIX":
            out["prefixes"].append(body.rstrip("+"))
        elif kind == "SUFFIX":
            out["suffixes"].append(body)
        elif kind == "STEM" and not stem_seen:
            stem_seen = True
            for f in body.split("|"):
                if f.startswith("POS:"):
                    out["pos"] = f[4:]
                elif f.startswith("LEM:"):
                    out["lemma"] = f[4:]
                elif f.startswith("ROOT:"):
                    out["root"] = f[5:]
                else:
                    out["feats"].append(f)
    return out


def load_words():
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "raw_morphology_analysis", "morphology_alignment_status"])
    m = (m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
         .sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(drop=True))
    ayahs: dict[tuple, list[Word]] = {}
    for r in m.itertuples(index=False):
        raw = r.raw_morphology_analysis if isinstance(r.raw_morphology_analysis, str) else ""
        w = Word(int(r.surah), int(r.ayah), int(r.word_position_in_ayah), r.original_word, raw, **parse(raw))
        ayahs.setdefault((w.surah, w.ayah), []).append(w)
    return ayahs


# ---------------------------------------------------------------------------
# Rule predicates
# ---------------------------------------------------------------------------

def joined_object(words: list[Word], i: int) -> bool:
    """wa-/fa- (not circumstantial) + genitive nominal, demonstrative + genitive noun, or relative ma.
    Only Al+ may follow the wa-/fa- prefix (no bi-, la-, ka-, sa-)."""
    w = words[i]
    tag = w.wf_tag()
    if not tag or tag == "w:CIRC":
        return False
    if any(p[:2] not in ("w:", "f:") and p != "Al" for p in w.prefixes):
        return False
    if w.pos in NOMINAL and w.gen:
        return True
    if w.pos == "REL" and w.lemma == "maA":
        return True
    if w.pos == "DEM" and i + 1 < len(words):
        n = words[i + 1]
        return n.pos in NOMINAL and n.gen
    return False


def jawab_first_word(w: Word) -> str:
    """Answer-of-oath marker on an ayah's first word ('' if none)."""
    if w.lemma in ("<in~", "<in~amaA"):
        return "inna"
    if w.has("l:EMPH"):
        return "la"
    if w.lemma == "qad":
        return "qad"
    if w.pos == "NEG" and w.lemma in ("maA", "<in"):
        return "ma" if w.lemma == "maA" else "in"
    return ""


def jawab_in_ayah(w: Word) -> str:
    """Answer marker inside the oath ayah, after the last object (NEG is handled separately)."""
    if w.lemma in ("<in~", "<in~amaA"):
        return "inna"
    if w.has("l:EMPH"):
        return "la"
    if w.lemma == "qad":
        return "qad"
    return ""


def is_la_uqsimu(words: list[Word], i: int) -> bool:
    w = words[i]
    return w.lemma == AQSAMA and w.pgn == "1S" and i > 0 and words[i - 1].lemma == "laA"


def head_of(words: list[Word], i: int) -> int:
    """Index of the word carrying the object's lemma: a demonstrative passes to the next noun."""
    if words[i].pos == "DEM" and i + 1 < len(words) and words[i + 1].pos in NOMINAL:
        return i + 1
    return i


def has_first_person(words: list[Word], skip: set[int]) -> bool:
    for j, w in enumerate(words):
        if j in skip:
            continue
        if w.pos == "V" and w.pgn in ("1S", "1P"):
            return True
        if any(s in ("PRON:1S", "PRON:1P") for s in w.suffixes):
            return True
    return False


# ---------------------------------------------------------------------------
# Detection
# ---------------------------------------------------------------------------

def find_openers(ayahs):
    """Return opener dicts: (surah, ayah, idx, oath_type, particle, object idx or None, rule)."""
    ops = []
    for (s, a), words in ayahs.items():
        for i, w in enumerate(words):
            prev = words[i - 1] if i > 0 else None
            if w.has("w:P"):
                if w.lemma == RABB:
                    t = "rabb"
                elif w.lemma == ALLAH:
                    t = "waw_allah"
                elif prev is not None and prev.lemma == "kal~aA":
                    t = "kalla_waw"
                else:
                    t = "waw_series"
                ops.append(dict(s=s, a=a, i=i, type=t, particle="w", obj=i, rule="qac_wP"))
            elif w.has("ta") and w.lemma == ALLAH:
                ops.append(dict(s=s, a=a, i=i, type="ta_allah", particle="t", obj=i, rule="ta_on_allah"))
            elif (w.lemma == RABB and w.wf_tag() in ("w:CONJ", "w:REM") and w.suffixes
                  and ((prev is not None and prev.pos in ("ANS", "NEG"))
                       or (i == 0 and w.prefixes[0].startswith("f:")))):
                ops.append(dict(s=s, a=a, i=i, type="rabb", particle="w", obj=i,
                                rule="waw_rabb_after_answer_particle"))
            elif w.lemma == AMR and w.has("l:EMPH"):
                ops.append(dict(s=s, a=a, i=i, type="amr", particle="la", obj=i, rule="la_amr"))
            elif w.lemma == AQSAMA and is_la_uqsimu(words, i):
                obj = i + 1 if i + 1 < len(words) and words[i + 1].has("bi") else None
                ops.append(dict(s=s, a=a, i=i, type="la_uqsimu", particle="bi", obj=obj, rule="la_uqsimu"))
            elif (w.lemma in QSM_VERBS or w.lemma == HALAFA) and w.pos == "V":
                obj = None
                for j in range(i + 1, min(i + 4, len(words))):
                    if words[j].has("bi") and words[j].pos in NOMINAL:
                        obj = j
                        break
                t = "human_aqsama" if w.lemma in QSM_VERBS else "human_halafa"
                ops.append(dict(s=s, a=a, i=i, type=t, particle="bi", obj=obj, rule=f"verb_{t[6:]}"))
    # (b) surah-opening wa- + genitive, untagged by QAC
    for s in sorted({k[0] for k in ayahs}):
        for a in (1, 2):
            words = ayahs.get((s, a), [])
            rest = [i for i, w in enumerate(words) if w.pos != "INL"]
            if not rest:
                continue           # ayah made only of disconnected letters: look at the next ayah
            i = rest[0]
            w = words[i]
            if w.wf_tag().startswith("w:") and not w.has("w:P") and w.pos in NOMINAL and w.gen:
                ops.append(dict(s=s, a=a, i=i, type="waw_series", particle="w", obj=i,
                                rule="surah_opening_waw_genitive"))
            break
    return sorted(ops, key=lambda o: (o["s"], o["a"], o["i"]))


def attached_chain(words: list[Word], start: int) -> list[int]:
    """Indices of attached objects: consecutive joined_object words right after an object."""
    out, j = [], start + 1
    while j < len(words) and words[j].wf_tag().startswith("w:") and joined_object(words, j):
        out.append(j)
        j += 1
    return out


def build_series(ayahs):
    ops = find_openers(ayahs)
    used: set[tuple] = set()          # (surah, ayah) holding an ayah-initial series object
    series = []
    for o in ops:
        s, a, words = o["s"], o["a"], ayahs[(o["s"], o["a"])]
        if o["type"] in CROSS_AYAH_TYPES and (s, a) in used:
            continue                  # already absorbed as a continuation (e.g. 75:2 wa-la uqsimu)
        objs = []                     # (surah, ayah, idx, particle, role, rule)
        if o["obj"] is not None:
            objs.append((s, a, o["obj"], o["particle"], "primary", o["rule"]))
            for j in attached_chain(words, o["obj"]):
                objs.append((s, a, j, "w", "attached", "attached_waw_chain"))
        ser = dict(o, objs=objs)
        if o["type"] in CROSS_AYAH_TYPES:
            used.add((s, a))
            extend(ayahs, ser, used)
        series.append(ser)
    reopen(ayahs, series, used)
    series.sort(key=lambda x: (x["s"], x["a"], x["i"]))
    for ser in series:
        finish(ayahs, ser)
    return series


def extend(ayahs, ser, used):
    """Continue a series across consecutive ayahs (stop rule in the module docstring)."""
    s, a, gap = ser["s"], ser["a"] + 1, 0
    while (s, a) in ayahs:
        words = ayahs[(s, a)]
        first = words[0]
        if ser["type"] == "la_uqsimu" and len(words) > 1 and is_la_uqsimu(words, 1):
            obj = 2 if len(words) > 2 and words[2].has("bi") else None
            if obj is not None:
                ser["objs"].append((s, a, obj, "bi", "primary", "la_uqsimu_repeat"))
                ser["objs"] += [(s, a, j, "w", "attached", "attached_waw_chain") for j in attached_chain(words, obj)]
            used.add((s, a))
            gap, a = 0, a + 1
            continue
        if joined_object(words, 0):
            ser["objs"].append((s, a, 0, first.wf_tag()[0], "primary", "continuation_joined_ayah"))
            ser["objs"] += [(s, a, j, "w", "attached", "attached_waw_chain") for j in attached_chain(words, 0)]
            used.add((s, a))
            gap, a = 0, a + 1
            continue
        if jawab_first_word(first) or gap >= MAX_GAP:
            break
        gap, a = gap + 1, a + 1


def reopen(ayahs, series, used):
    """(c) re-opened oath: ayah-initial wa-/fa- + genitive common noun within REOPEN_WINDOW ayahs
    after an earlier cross-ayah series of the same surah; the previous ayah does not end in a genitive."""
    changed = True
    while changed:
        changed = False
        ends = {}
        for ser in series:
            if ser["type"] in CROSS_AYAH_TYPES and ser["objs"]:
                ends.setdefault(ser["s"], []).append(max(o[1] for o in ser["objs"]))
        for (s, a), words in sorted(ayahs.items()):
            if (s, a) in used or s not in ends or (s, a - 1) not in ayahs:
                continue
            w = words[0]
            if any(x.has("w:P") for x in words):
                continue              # QAC-tagged openers are handled by find_openers
            if not (w.wf_tag() in ("w:CONJ", "w:REM", "f:CONJ", "f:REM") and w.pos in ("N", "ADJ") and w.gen):
                continue
            if any(p not in ("Al",) and p[:2] not in ("w:", "f:") for p in w.prefixes):
                continue
            if not any(1 <= a - e <= REOPEN_WINDOW for e in ends[s]):
                continue
            if ayahs[(s, a - 1)][-1].gen:
                continue
            ser = dict(s=s, a=a, i=0, type="waw_series", particle="w", obj=0, rule="reopened_after_series",
                       objs=[(s, a, 0, "w", "primary", "reopened_after_series")])
            ser["objs"] += [(s, a, j, "w", "attached", "attached_waw_chain") for j in attached_chain(words, 0)]
            used.add((s, a))
            extend(ayahs, ser, used)
            series.append(ser)
            changed = True
            break


def speaker_for(ayahs, ser):
    """Heuristic speaker: returns (speaker, rule)."""
    s, a, i = ser["s"], ser["a"], ser["i"]
    words = ayahs[(s, a)]
    op = words[i]
    if ser["type"] in ("human_aqsama", "human_halafa"):
        return "human", f"reported_oath_verb_person_{op.pgn}"
    if ser["type"] == "rabb":
        for suf in op.suffixes:
            if suf in ("PRON:1S", "PRON:1P"):
                return "human", f"oath_by_{'my' if suf.endswith('1S') else 'our'}_lord"
    for w in reversed(words[:i]):
        if w.lemma == QALA:
            return "human", "qul_command_same_ayah" if "IMPV" in w.feats else "speech_verb_same_ayah"
    prev = ayahs.get((s, a - 1), [])
    if any(w.lemma == QALA for w in prev):
        if has_first_person(words, {i}):     # the opener itself (e.g. 1S uqsimu) does not count
            return "human", "speech_verb_prev_ayah_and_first_person"
        return "unclear", "speech_verb_prev_ayah_no_first_person"
    return "divine", "default_no_quotation_context"


def finish(ayahs, ser):
    """Speaker, span, and the answer (jawab) heuristic."""
    ser["speaker"], ser["speaker_rule"] = speaker_for(ayahs, ser)
    s = ser["s"]
    objs = ser["objs"]
    ser["ayah_end"] = max([o[1] for o in objs] + [ser["a"]])
    marker, where = "", None
    # anchor: the last object, or the oath verb itself when the series has no object
    la, li = (objs[-1][1], objs[-1][2]) if objs else (ser["a"], ser["i"])
    words = ayahs[(s, la)]
    near = words[li + 1:li + 1 + NEAR]      # e.g. 6:23 wa-llahi rabbina ma ...
    if words[li].pos != "REL" and any(w.pos == "NEG" for w in near):
        marker, where = "neg", la
    else:
        for w in (words[li + 1:] if objs else near):
            if jawab_in_ayah(w):
                marker, where = jawab_in_ayah(w), la
                break
    if not marker and ser["type"] in CROSS_AYAH_TYPES:
        for k in range(la + 1, la + 1 + JAWAB_WINDOW):
            if (s, k) not in ayahs:
                break
            mk = jawab_first_word(ayahs[(s, k)][0])
            if mk:
                marker, where = mk, k
                break
    ser["jawab_marker"], ser["jawab_ayah"] = marker, where


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

def series_id(ser, opener: Word) -> str:
    return f"oath_{ser['s']:03d}_{ser['a']:03d}_{opener.pos_in_ayah:02d}"


def object_form(h: Word) -> str:
    """Form of the object head: relative_ma / al / proper_noun / indefinite / pronoun_suffix / construct."""
    if h.pos == "REL":
        return "relative_ma"
    if "Al" in h.prefixes:
        return "al"
    if h.pos == "PN":
        return "proper_noun"
    if "INDEF" in h.feats:
        return "indefinite"
    if any(x.startswith("PRON:") for x in h.suffixes):
        return "pronoun_suffix"
    return "construct"


def tables(ayahs, series):
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    strict = lex[lex.gloss_regex == ""]
    obj_rows, ser_rows = [], []
    for ser in series:
        op = ayahs[(ser["s"], ser["a"])][ser["i"]]
        sid = series_id(ser, op)
        for k, (s, a, j, particle, role, rule) in enumerate(ser["objs"], start=1):
            words = ayahs[(s, a)]
            w, h = words[j], words[head_of(words, j)]
            tag = w.wf_tag() if particle in ("w", "f") else {"t": "ta", "bi": "bi", "la": "l:EMPH"}[particle]
            if particle == "w" and w.has("w:P"):
                tag = "w:P"
            obj_rows.append({
                "series_id": sid, "surah": s, "ayah": a, "word_position_in_ayah": w.pos_in_ayah,
                "surface": w.surface, "object_head_position": h.pos_in_ayah,
                "object_lemma": h.lemma, "object_root": h.root, "object_pos": h.pos,
                "object_form": object_form(h),
                "oath_particle": particle, "oath_type": ser["type"], "speaker": ser["speaker"],
                "position_in_series": k, "object_role": role, "qac_tag_on_word": tag or "none",
                "detector_rule": rule, "_lemma": h.lemma, "_root": h.root, "_pos": h.pos,
            })
        ser_rows.append({
            "series_id": sid, "surah": ser["s"], "ayah_start": ser["a"], "ayah_end": ser["ayah_end"],
            "n_objects": len(ser["objs"]), "oath_type": ser["type"], "speaker": ser["speaker"],
            "speaker_rule": ser["speaker_rule"], "opener_word_position": op.pos_in_ayah,
            "opener_surface": op.surface, "opener_rule": ser["rule"],
            "opener_qac_wP": op.has("w:P"),
            "jawab_ayah": ser["jawab_ayah"] if ser["jawab_ayah"] is not None else pd.NA,
            "jawab_marker": ser["jawab_marker"] or "none",
        })
    objs = pd.DataFrame(obj_rows)
    probe = pd.DataFrame({"root": objs._root.replace("", None), "lemma": objs._lemma,
                          "part_of_speech": objs._pos})
    objs["object_in_strict_nature_lexicon"] = lexicon_token_mask(probe, strict)
    objs = objs.drop(columns=["_lemma", "_root", "_pos"])
    objs = objs.sort_values(["surah", "ayah", "word_position_in_ayah", "series_id"]).reset_index(drop=True)
    ser_df = pd.DataFrame(ser_rows).sort_values(["surah", "ayah_start", "opener_word_position"])
    ser_df["jawab_ayah"] = ser_df["jawab_ayah"].astype("Int64")
    return objs, ser_df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Human decisions (applied on top of the rule output)
# ---------------------------------------------------------------------------

def load_decisions(path=DECISIONS) -> pd.DataFrame:
    """Read the hand-made decisions file (empty frame with the right columns if absent)."""
    if not path.exists():
        return pd.DataFrame(columns=DECISION_COLS)
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(d.columns) != DECISION_COLS:
        raise ValueError(f"{path.name}: columns must be {DECISION_COLS}, got {list(d.columns)}")
    return d


def apply_decisions(ser: pd.DataFrame, objs: pd.DataFrame, dec: pd.DataFrame):
    """Add speaker_final, oath_status, decision_reason, decided_by to series and objects.

    The rule output (speaker, speaker_rule) is kept unchanged. Fails loudly (ValueError) on a
    decision for a missing series, an unknown field or value, a blank reason / decided_by /
    decided_on, or two decisions on the same series and field.
    """
    known = set(ser.series_id)
    for r in dec.itertuples(index=False):
        if r.series_id not in known:
            raise ValueError(f"decision for missing series {r.series_id!r}")
        if r.decision_field not in DECISION_FIELDS:
            raise ValueError(f"unknown decision_field {r.decision_field!r} ({r.series_id})")
        if r.decided_value not in DECISION_FIELDS[r.decision_field]:
            raise ValueError(f"unknown {r.decision_field} value {r.decided_value!r} ({r.series_id}); "
                             f"allowed: {DECISION_FIELDS[r.decision_field]}")
        for c in ("reason", "decided_by", "decided_on"):
            if not getattr(r, c).strip():
                raise ValueError(f"decision for {r.series_id} has a blank {c}")
    dup = dec.duplicated(["series_id", "decision_field"], keep=False)
    if dup.any():
        raise ValueError(f"two decisions on the same series and field: {sorted(set(dec.series_id[dup]))}")
    ser = ser.copy()
    ser["speaker_final"] = ser.speaker
    ser["oath_status"] = DEFAULT_OATH_STATUS
    ser["decision_reason"] = ""
    ser["decided_by"] = ""
    idx = {sid: i for i, sid in zip(ser.index, ser.series_id)}
    for r in dec.sort_values(["series_id", "decision_field"]).itertuples(index=False):
        i = idx[r.series_id]
        ser.at[i, "speaker_final" if r.decision_field == "speaker" else "oath_status"] = r.decided_value
        note = f"{r.decision_field}={r.decided_value}: {r.reason}"
        ser.at[i, "decision_reason"] = "; ".join(x for x in (ser.at[i, "decision_reason"], note) if x)
        if r.decided_by not in ser.at[i, "decided_by"].split(";"):
            ser.at[i, "decided_by"] = ";".join(x for x in (ser.at[i, "decided_by"], r.decided_by) if x)
    cols = ["speaker_final", "oath_status", "decision_reason", "decided_by"]
    objs = objs.merge(ser[["series_id", *cols]], on="series_id", how="left", validate="many_to_one")
    return ser, objs


def write_review_file(path, new: pd.DataFrame, key_cols: list, human_cols: list) -> pd.DataFrame:
    """Write a file with blank human columns without ever discarding human work.

    Rows unchanged: existing human cells are kept (write_frozen_sample). Rows changed (or the
    human columns are new): rewritten only if every existing human cell is blank; otherwise
    stop with an error, so filled verdicts are never re-paired or lost.
    """
    if path.exists():
        old = pd.read_csv(path, dtype=str, keep_default_na=False)
        present = [c for c in human_cols if c in old.columns]
        filled = any((old[c].str.strip() != "").any() for c in present)
        same = (set(key_cols) <= set(old.columns) and len(old) == len(new)
                and old[key_cols].reset_index(drop=True).equals(new[key_cols].astype(str).reset_index(drop=True)))
        if filled and (not same or len(present) < len(human_cols)):
            raise SystemExit(f"{path.name}: rows changed but human columns {present} hold entries; move the "
                             "file aside deliberately (and carry the verdicts over by hand) before rebuilding.")
        if not filled and (not same or len(present) < len(human_cols)):
            path.unlink()      # every human cell is blank: nothing to lose
    return write_frozen_sample(path, new, key_cols, human_cols, id_col=None)


DISAGREE_REASON = {
    "surah_opening_waw_genitive": "surah_opening_oath_untagged",
    "reopened_after_series": "reopened_oath_untagged",
    "waw_rabb_after_answer_particle": "rabb_oath_untagged",
    "attached_waw_chain": "attached_object_waw_conj",
}


def disagreements(ayahs, objs):
    """Every word where detector (oath object carried by a wa-/fa- particle) and QAC w:P disagree."""
    rows = []
    det = objs[objs.oath_particle.isin(["w", "f"])]
    detected = set(zip(det.surah, det.ayah, det.word_position_in_ayah))
    for r in det.itertuples(index=False):
        if r.qac_tag_on_word == "w:P":
            continue
        if r.detector_rule == "continuation_joined_ayah":
            reason = ("series_continuation_fa_no_fa_oath_tag" if r.oath_particle == "f"
                      else "series_continuation_waw_tagged_conj")
        else:
            reason = DISAGREE_REASON.get(r.detector_rule, r.detector_rule)
        rows.append({"surah": r.surah, "ayah": r.ayah, "word_position_in_ayah": r.word_position_in_ayah,
                     "surface": r.surface, "series_id": r.series_id, "detector_says": "oath_object",
                     "qac_tag_on_word": r.qac_tag_on_word, "kind": "detector_oath_qac_not_wP",
                     "reason": reason})
    for (s, a), words in sorted(ayahs.items()):
        for w in words:
            if w.has("w:P") and (s, a, w.pos_in_ayah) not in detected:
                rows.append({"surah": s, "ayah": a, "word_position_in_ayah": w.pos_in_ayah,
                             "surface": w.surface, "series_id": "", "detector_says": "not_oath",
                             "qac_tag_on_word": "w:P", "kind": "qac_wP_detector_not_oath",
                             "reason": "qac_wP_not_detected"})
    cols = ["surah", "ayah", "word_position_in_ayah", "surface", "series_id", "detector_says",
            "qac_tag_on_word", "kind", "reason"]
    return pd.DataFrame(rows, columns=cols).sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(drop=True)


def counts(objs, ser, dis, ayahs):
    rows = []

    def add(metric, value, note=""):
        rows.append({"metric": metric, "value": int(value), "note": note})

    add("series_total", len(ser), "all detected oath series / oath acts")
    add("objects_total", len(objs), "sworn-by objects")
    for t in sorted(ser.oath_type.unique()):
        add(f"series_type_{t}", (ser.oath_type == t).sum())
        add(f"objects_type_{t}", (objs.oath_type == t).sum())
    for sp in HEURISTIC_SPEAKERS:
        add(f"series_speaker_heuristic_{sp}", (ser.speaker == sp).sum(), "rule output (column speaker)")
        add(f"objects_speaker_heuristic_{sp}", (objs.speaker == sp).sum(), "rule output (column speaker)")
    for sp in SPEAKERS:
        add(f"series_speaker_final_{sp}", (ser.speaker_final == sp).sum(), "after human decisions (speaker_final)")
        add(f"objects_speaker_final_{sp}", (objs.speaker_final == sp).sum(), "after human decisions (speaker_final)")
    for st in OATH_STATUSES:
        add(f"series_oath_status_{st}", (ser.oath_status == st).sum(), "after human decisions (oath_status)")
        add(f"objects_oath_status_{st}", (objs.oath_status == st).sum(), "after human decisions (oath_status)")
    add("series_with_human_decision", (ser.decided_by != "").sum(), "oath_series_human_decisions.csv")
    add("series_speaker_changed_by_decision", (ser.speaker != ser.speaker_final).sum(), "speaker_final != speaker")
    add("series_without_object", (ser.n_objects == 0).sum(), "oath verb with no bi- object (reported oaths)")
    add("objects_role_primary", (objs.object_role == "primary").sum())
    add("objects_role_attached", (objs.object_role == "attached").sum())
    add("objects_in_strict_nature_lexicon", objs.object_in_strict_nature_lexicon.sum(),
        "strict lexicon, gloss-dependent entries excluded")
    add("objects_in_strict_nature_lexicon_divine_heuristic", (objs.object_in_strict_nature_lexicon
                                                               & (objs.speaker == "divine")).sum(),
        "rule output (column speaker)")
    add("objects_in_strict_nature_lexicon_divine_final", (objs.object_in_strict_nature_lexicon
                                                           & (objs.speaker_final == "divine")
                                                           & (objs.oath_status == "oath")).sum(),
        "speaker_final divine and oath_status oath")
    add("series_with_jawab_marker", (ser.jawab_marker != "none").sum(), "heuristic answer marker found")
    add("qac_wP_tokens", sum(w.has("w:P") for ws in ayahs.values() for w in ws), "QAC prefix w:P")
    add("disagreements_total", len(dis))
    for k in sorted(dis.reason.unique()):
        add(f"disagreement_{k}", (dis.reason == k).sum())
    return pd.DataFrame(rows)


DESC_OBJ = {
    "series_id": "oath_<surah>_<ayah>_<word> of the series opener",
    "surah": "Surah number", "ayah": "Ayah number",
    "word_position_in_ayah": "Word position (Tanzil words; basmala counts as positions 1-4 of ayah 1)",
    "surface": "Tanzil Uthmani word carrying the oath particle (or the bi- object)",
    "object_head_position": "Word position carrying the object lemma (differs when the particle word is a demonstrative)",
    "object_lemma": "QAC lemma (Buckwalter) of the sworn-by object", "object_root": "QAC root (empty if none)",
    "object_pos": "QAC part of speech of the object head",
    "object_form": "al (definite article) / indefinite (QAC INDEF) / proper_noun / pronoun_suffix / construct (head of a genitive construct) / relative_ma",
    "oath_particle": "w (wa-), f (fa- joining a series), t (ta-), bi (after uqsimu/aqsama/halafa), la (la-ʿamru)",
    "oath_type": "waw_series / kalla_waw / waw_allah / ta_allah / la_uqsimu / rabb / amr / human_aqsama / human_halafa",
    "speaker": "divine / human / unclear: HEURISTIC rule output (see speaker_rule in oath_series.csv); not changed by decisions",
    "position_in_series": "1-based order of the object within its series",
    "object_role": "primary (first object of an ayah, or the bi- object) / attached (wa- chain in the same ayah)",
    "qac_tag_on_word": "QAC tag of the particle on this word: w:P / w:CONJ / w:REM / f:CONJ / f:REM / ta / bi / l:EMPH / none",
    "detector_rule": "Rule that produced the row",
    "object_in_strict_nature_lexicon": "Object head matches nature lexicon v1 (root+lemma+POS; gloss-dependent entries excluded)",
    "speaker_final": "speaker after the user's decisions in oath_series_human_decisions.csv (= speaker when no "
                     "decision): divine / human / unclear / other_created_being",
    "oath_status": "oath (default for every detected series) / not_an_oath / reported_human_oath; set only by "
                   "a human decision",
    "decision_reason": "'field=value: reason' of each human decision on the series (blank if none)",
    "decided_by": "Who decided (blank if no decision)",
}
DESC_SER = {
    "series_id": DESC_OBJ["series_id"], "surah": "Surah number",
    "ayah_start": "Ayah of the opener (a passage may start here)",
    "ayah_end": "Last ayah holding an object of the series (opener ayah if none)",
    "n_objects": "Number of sworn-by objects (0 for oath verbs without a bi- object)",
    "oath_type": DESC_OBJ["oath_type"], "speaker": DESC_OBJ["speaker"],
    "speaker_rule": "Heuristic rule that set the speaker",
    "opener_word_position": "Word position of the opener (particle word or oath verb)",
    "opener_surface": "Tanzil word of the opener", "opener_rule": "Rule that detected the opener",
    "opener_qac_wP": "True if QAC tags the opener w:P",
    "jawab_ayah": "Ayah of the first answer (jawab) marker found (heuristic; empty if none)",
    "jawab_marker": "inna / la / qad / ma / in / neg / none (heuristic)",
    "speaker_final": DESC_OBJ["speaker_final"], "oath_status": DESC_OBJ["oath_status"],
    "decision_reason": DESC_OBJ["decision_reason"], "decided_by": DESC_OBJ["decided_by"],
}
DESC_DIS = {
    "surah": "Surah number", "ayah": "Ayah number", "word_position_in_ayah": "Word position",
    "surface": "Tanzil word", "series_id": "Detector series (empty if the detector found none)",
    "detector_says": "oath_object / not_oath", "qac_tag_on_word": "QAC tag on the wa-/fa- prefix",
    "kind": "detector_oath_qac_not_wP / qac_wP_detector_not_oath", "reason": "Why they disagree (rule family)",
    "my_verdict": "HUMAN: detector / qac / unsure (who is right on this word); blank until reviewed, kept on rerun",
    "my_notes": "HUMAN: free notes; blank until reviewed, kept on rerun",
}
DESC_CNT = {"metric": "Count name", "value": "Computed count", "note": "Definition"}
DESC_DEC = {"series_id": "Series id from oath_series.csv (must exist)",
            "decision_field": "speaker or oath_status",
            "decided_value": "speaker: divine / human / unclear / other_created_being; "
                             "oath_status: oath / not_an_oath / reported_human_oath",
            "reason": "Why (the user's words)", "decided_by": "Who decided", "decided_on": "Date (YYYY-MM-DD)"}
DESC_AI = {"series_id": "Series id from oath_series.csv",
           "ai_ok": "AI reader judged the detection right: opener, objects, span and type (True/False)",
           "ai_speaker_ok": "AI reader's view of the speaker label: yes / no / uncertain",
           "ai_jawab_ok": "AI reader's view of jawab_ayah/jawab_marker: yes / partly / no / uncertain / na",
           "ai_note": "AI reader's note after reading the Arabic (no third-party text)"}


def write(df, name, keys, desc, inputs, extra_params=None, frozen=False):
    out = OUT / name
    if frozen:
        df = write_review_file(out, df, DIS_KEYS, DIS_HUMAN)
    else:
        df.to_csv(out, index=False, float_format="%.10f", lineterminator="\n")
    write_manifest(out, df, BUILDER, inputs, keys, desc, POLICY,
                   extra={**STATUS, "parameters": {**PARAMS, **(extra_params or {})}})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ayahs = load_words()
    series = build_series(ayahs)
    objs, ser = tables(ayahs, series)
    dis = disagreements(ayahs, objs)
    dec = load_decisions()
    ser, objs = apply_decisions(ser, objs, dec)
    cnt = counts(objs, ser, dis, ayahs)
    inputs = [MORPH, LEX] + ([DECISIONS] if DECISIONS.exists() else [])
    dparams = {"speakers_allowed": list(SPEAKERS), "oath_statuses": list(OATH_STATUSES),
               "default_oath_status": DEFAULT_OATH_STATUS, "n_human_decisions": len(dec)}
    write(objs, "oath_objects.csv", ["series_id", "position_in_series"], DESC_OBJ, inputs, dparams)
    write(ser, "oath_series.csv", ["series_id"], DESC_SER, inputs, dparams)
    dis = dis.assign(my_verdict="", my_notes="")
    write(dis, "oath_qac_disagreements.csv", ["surah", "ayah", "word_position_in_ayah"], DESC_DIS, [MORPH, LEX],
          {"my_verdict_values": list(VERDICTS)}, frozen=True)
    if AI_CHECK.exists():
        ai = pd.read_csv(AI_CHECK)
        missing = sorted(set(ser.series_id) - set(ai.series_id))
        extra = sorted(set(ai.series_id) - set(ser.series_id))
        if missing or extra:
            print(f"WARNING ai_check out of date: missing={missing} extra={extra}")
        rows = cnt.to_dict("records")
        rows.append({"metric": "ai_check_series_ok", "value": int(ai.ai_ok.sum()), "note": "hand check by AI reader"})
        rows.append({"metric": "ai_check_series_not_ok", "value": int((~ai.ai_ok).sum()), "note": "hand check"})
        for col in ("ai_speaker_ok", "ai_jawab_ok"):
            for v in sorted(ai[col].unique()):
                rows.append({"metric": f"{col}_{v}", "value": int((ai[col] == v).sum()), "note": "hand check"})
        cnt = pd.DataFrame(rows)
        write_manifest(AI_CHECK, ai, "hand-made (AI reader); validated by " + BUILDER, [OUT / "oath_series.csv"],
                       ["series_id"], DESC_AI, "Hand judgement after reading the Arabic of every series. "
                       "Not authoritative; for human review.", extra=STATUS)
    if DECISIONS.exists():
        write_manifest(DECISIONS, dec, "hand-made (user decisions); validated and applied by " + BUILDER,
                       [OUT / "oath_series.csv"], ["series_id", "decision_field"], DESC_DEC,
                       "The user's decisions on the rule output. Applied on top of it; the rule output stays "
                       "visible in speaker / speaker_rule.", extra={**STATUS, "note": "hand-made input, not "
                       "produced by the builder"})
    write(cnt, "oath_counts.csv", ["metric"], DESC_CNT, inputs)
    pd.set_option("display.width", 250, "display.max_rows", 500)
    print(cnt.to_string(index=False))


if __name__ == "__main__":
    main()
