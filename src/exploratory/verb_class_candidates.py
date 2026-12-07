"""A4: verb-class CANDIDATE list (EXPLORATORY; not pre-registered; serves Q2 and Q4).

Which QAC verb lemmas occur near strict nature-lexicon words, and what kind of action
does each one name? The list is input for the human who builds Step 8's separate
"natural processes / divine action" category. Nothing here is final.

Method
  * Nature words: tokens matched by the STRICT lexicon (gloss-dependent entries
    excluded), using lexicon_token_mask from ml_scout_lexicon_gaps. Verb tokens are
    not used as nature anchors (the lexicon holds one verb entry; using verbs as
    anchors would make "create" co-occur with itself).
  * Verbs: QAC tokens with part of speech V. Basmala rows (no morphology) are dropped.
  * n_total: all tokens of the lemma. n_in_nature_ayahs: tokens in ayahs with at
    least one nature word. n_in_window: tokens within +/-K words of a nature word in
    the same ayah (word_position_in_ayah). QAC has no syntax, so the window only
    approximates "governs": the verb may belong to a different clause.
  * Kept: lemmas with n_in_window >= MIN_WINDOW.
  * Aspect and person come from the verb's STEM segment (PERF/IMPF/IMPV; 1P, 3MS).
  * proposed_class, basis, confidence and gloss are proposals by an LLM from the
    Arabic meaning (table VERB_PROPOSALS below). QAC v0.4 has no glosses and
    uncleared gloss sources are not used, so gloss_qac stays empty.

  * Class-level human decisions (hand-made input verb_class_human_decisions.csv, decided by
    the user) are applied on top of the LLM proposals: llm_proposed_class keeps the proposal,
    proposed_class is the class after the decisions, class_decision_id names the decision.
    Per-lemma review (review_class, review_notes) stays blank for the human.

Not read: any date or order of the surahs, protected data folders, review labels, gloss text.
Output: results/exploratory/verb_classes/.
"""
from __future__ import annotations

import re
from collections import Counter

import numpy as np
import pandas as pd

from src.atlas.common import PROCESSED, RAW, ROOT, write_manifest
from src.exploratory.ml_scout_lexicon_gaps import LEX, MORPH, ar, lexicon_token_mask

TEXT = RAW / "quran-uthmani.txt"
GAPS = ROOT / "results/exploratory/ml_scout/lexicon_gap_candidates.csv"
OUT = ROOT / "results/exploratory/verb_classes"
DECISIONS = OUT / "verb_class_human_decisions.csv"
BUILDER = "src/exploratory/verb_class_candidates.py"
POLICY = ("Exploratory verb-class candidates. QAC morphology and Tanzil text only; classes, glosses and "
          "confidence are LLM proposals awaiting human review. No glosses from outside sources, no "
          "protected data, no ordering or dating of surahs. Not a finding.")
GLOSS_SOURCE = "llm:claude-sonnet-5-5 (own gloss; QAC v0.4 has no glosses)"

K = 5            # window: +/- K words in the same ayah
MIN_WINDOW = 5   # keep lemmas with at least this many tokens in a window

# Classes the LLM proposer used (VERB_PROPOSALS below is kept exactly as proposed).
LLM_CLASSES = ["create", "send_down", "bring_forth", "sustain_provide", "subjugate", "destroy_punish",
               "praise_prostrate", "revive_give_life", "move_flow", "other"]
# revive_give_life (give life / cause death / raise) and move_flow (flow, run, enter, pass through)
# were added by the proposer because a few very frequent nature-linked verbs (ahya, mata, jara, wlj,
# slk) fit none of the seven requested classes and would otherwise sit in "other".
# Classes after the user's decisions (2026-11-29, verb_class_human_decisions.csv): revive_give_life
# kept; move_flow folded into natural_process ("natural processes / divine action", Step 8).
CLASSES = ["create", "send_down", "bring_forth", "sustain_provide", "subjugate", "destroy_punish",
           "praise_prostrate", "revive_give_life", "natural_process", "other"]
DECISION_COLS = ["decision_id", "action", "class_from", "class_to", "decision", "reason", "decided_by",
                 "decided_on"]
ACTIONS = ("keep_class", "rename_class")

# lemma_bw | class | confidence | brief own gloss | basis (own words)
VERB_PROPOSALS = """
kaAna|other|high|to be|copula and auxiliary, no action of its own
qaAla|other|high|to say|speech verb
jaEala|create|medium|to make, to set|God makes or sets something as a state of the world; also a general making verb
xalaqa|create|high|to create|creation proper
ra'aA|other|high|to see|perception
Ealima|other|high|to know|cognition
$aA^'a|other|high|to will|volition
jarayo|move_flow|high|to flow, to run|water, ships and sun run or flow
kafara|other|high|to disbelieve|moral stance of people
>axoraja|bring_forth|high|to bring out|brings out plants, people, water from a source
'aAmana|other|high|to believe|moral stance of people
>anzala|send_down|high|to send down|rain, scripture and provision come down from above
>ataY|other|high|to come|motion of coming
>akala|other|high|to eat|human or animal eating
>aHoyaA|revive_give_life|high|to give life|revives the dead land and the dead
n~aZara|other|high|to look, to consider|perception and reflection
>araAda|other|high|to want, to intend|volition
jaA^'a|other|high|to come|motion of coming
>arosala|send_down|medium|to send|sends winds, rain, messengers
daEaA|other|high|to call, to invoke|human prayer or summons
wajada|other|high|to find|perception of a state
Eamila|other|high|to do, to work|human deeds
naz~ala|send_down|high|to send down by stages|intensive form of sending down
sab~aHa|praise_prostrate|high|to glorify|glorification of God, also by creatures
sax~ara|subjugate|high|to subject|makes sun, moon, sea and animals serve
A^taY|sustain_provide|medium|to give|gives gifts, provision and wealth; also a general giving verb
{t~axa*a|other|high|to take, to adopt|taking an ally or a god
Daraba|other|medium|to strike, to set (a parable)|mostly striking and setting parables
xaraja|bring_forth|medium|to go out, to emerge|intransitive partner of bringing out
razaqa|sustain_provide|high|to provide sustenance|provision
rajaEa|other|medium|to return|motion of returning
>udoxila|other|medium|to be made to enter|passive of entering, mostly Garden or Fire
saAra|move_flow|medium|to travel, to move|travel through the land; mountains set moving
hadaY|other|high|to guide|guidance of people
taraka|other|high|to leave|leaving behind
>an[bata|bring_forth|high|to cause to grow|makes plants grow
{sotawaY`^|other|low|to settle, to rise over|mostly the throne, also levelling; a divine process
sa>ala|other|high|to ask|human asking
>aloqaY`^|other|low|to throw, to cast|also casting mountains into the earth
l~ayosa|other|high|not to be|negation copula
>aSaAba|destroy_punish|medium|to befall, to strike|calamity, punishment or rain strikes
balaga|other|high|to reach|reaching a point or age
m~aAta|revive_give_life|high|to die|death, one end of the life cycle
>afosadu|other|medium|to spread corruption|mostly people corrupting the land
labiva|other|high|to stay|staying for a time
>arayo|other|medium|to show|causes someone to see
Hamala|other|medium|to carry, to bear|ships and beasts carry; bearing
{t~aqaY`|other|high|to be mindful of God|moral stance
{t~abaEa|other|high|to follow|following a path or a person
>an$a>a|create|high|to bring into being|origination of creation and plants
qaDaY`^|other|medium|to decree, to judge|decree or ruling
Zalama|other|high|to wrong|moral wrongdoing
Har~ama|other|high|to forbid|prohibition
>amara|other|medium|to command|command, sometimes to creation
sajada|praise_prostrate|high|to prostrate|prostration by people and creatures
xaAfa|other|high|to fear|human fear
TabaEa|other|medium|to seal|sealing of hearts
m~a$a|move_flow|medium|to walk|walking of people and creatures
{sotakobara|other|high|to be arrogant|moral stance
zay~ana|other|medium|to adorn, to make attractive|adorning the sky or deeds
qaAma|other|high|to stand, to rise|standing
yuwliju|move_flow|high|to cause to enter|night enters into day and the reverse
ka*~aba|other|high|to deny|denial
daxala|other|high|to enter|entering
mas~a|other|medium|to touch, to afflict|touch of harm or fire
$ahida|other|high|to witness|witnessing
gar~a|other|high|to deceive|deception
{sotaTaAEa|other|high|to be able|ability
mak~a|sustain_provide|medium|to establish, to empower|establishing people in the land
*akara|other|high|to mention, to remember|remembrance
{botagaY`|other|high|to seek|seeking
gafara|other|high|to forgive|forgiveness
>asolama|other|medium|to submit|submission of people
waEada|other|high|to promise|promise
qatala|other|high|to kill|killing by people
$akara|praise_prostrate|medium|to give thanks|gratitude to God
bi}osa|other|high|to be bad|evaluative verb
kaAda|other|high|to be about to|near-aspect auxiliary
bada>a|create|medium|to begin, to originate|beginning of creation
yafoqahu|other|high|to understand|cognition
jazaY`|other|medium|to recompense|reward or punishment
Eaqalu|other|high|to reason|cognition
samiEa|other|high|to hear|perception
Zan~a|other|high|to think|cognition
zaAda|other|medium|to increase|increase of belief, error or provision
>uEiydu|other|low|to be restored|passive; return of creation
qad~ara|create|medium|to measure out, to ordain|fixing measures, such as the moon's stations
*ahaba|other|low|to go away|going away
sakana|other|high|to dwell|dwelling
>aboSara|other|high|to see|perception
faD~ala|sustain_provide|medium|to favour|giving preference or favour
ga$iya|other|low|to cover, to overwhelm|covering by night or by a punishment
baEava|revive_give_life|medium|to raise, to send|raising the dead; also sending
>aSobaHa|other|high|to become, to enter the morning|state change auxiliary
>awoHaY`^|send_down|high|to reveal, to inspire|divine communication
ya*ara|other|high|to leave alone|leaving
>umoTirato|destroy_punish|medium|to be rained upon|rain of punishment, passive
{Toma>an~a|other|high|to be at ease|calm of the heart
m~at~aEo|sustain_provide|high|to give enjoyment|provision of use and enjoyment
waqaY`|sustain_provide|medium|to protect, to guard|protection
*aAqu|other|high|to taste|tasting
waDaEa|create|low|to set down, to lay down|setting down the earth; also giving birth
taAba|other|high|to repent|repentance
r~aDiYa|other|high|to be pleased|approval
>anjaY`|sustain_provide|medium|to rescue|deliverance
nab~a>a|other|high|to inform|informing
malakato|other|high|to own|possession
>aHal~a|other|high|to permit|permission
Ea*~aba|destroy_punish|high|to punish|punishment
Hakama|other|high|to judge|judgement
Hasiba|other|high|to suppose|cognition
Eabada|praise_prostrate|high|to worship|worship
bay~anu|other|high|to make clear|clarification
bagaY`|other|medium|to transgress, to seek|two senses mixed in one lemma
>anfaqa|other|medium|to spend|spending of wealth
xasafa|destroy_punish|high|to cause to sink|earth swallowing as punishment
mad~a|create|low|to stretch out, to extend|stretching the earth; also granting respite or supply
>asoqayo|sustain_provide|high|to give to drink|watering
Ha$ara|other|medium|to gather|gathering for judgement
salaka|move_flow|medium|to make go through|channels water through the earth
>asomaEa|other|high|to make hear|causes hearing
>aHosana|other|low|to do well|doing good; also making excellent
saEaY`|other|medium|to strive, to hasten|human effort
banaY`|create|medium|to build|building of the sky
>amaAta|revive_give_life|high|to cause death|causes death
kasaba|other|high|to earn|earning of deeds
qaT~aEa|other|medium|to cut|cutting
>atam~a|other|medium|to complete|completing
nasiYa|other|high|to forget|forgetting
kataba|other|medium|to write, to prescribe|writing and decreeing
>a$oraka|other|high|to associate partners|moral stance
kal~ama|other|high|to speak to|speech
balawo|other|high|to test|testing
>aholaka|destroy_punish|high|to destroy|destruction of peoples and towns
>aDal~a|other|high|to lead astray|misguidance
rafaEa|create|medium|to raise|raises the sky and mountains; also raising in rank
zaAga|other|high|to deviate|deviation
yunqaSu|other|low|to be diminished|passive of reducing
wal~aY`|other|medium|to turn away, to take as ally|two senses
Sabara|other|high|to be patient|patience
{sotagofara|other|high|to seek forgiveness|prayer
{n$aq~a|other|low|to split|the sky splitting at the end
ba`raka|sustain_provide|medium|to bless|blessing of land and sustenance
{fotadaY`|other|high|to ransom|ransom
>adoraka|other|high|to overtake, to perceive|reaching
wariva|other|high|to inherit|inheritance
>ugoriqu|destroy_punish|high|to be drowned|drowning, passive
>aTaAEa|other|high|to obey|obedience
faEala|other|high|to do|general doing verb
bav~a|bring_forth|medium|to scatter, to spread|spreads creatures across the earth
tawaf~aY`|revive_give_life|medium|to take the soul, to cause death|taking of souls
>amosaka|sustain_provide|medium|to hold, to hold back|holds the sky or rain
naAdaY`|other|high|to call out|calling out
laEana|other|medium|to curse|cursing
nahaY`|other|high|to forbid|prohibition
>a*aAqa|destroy_punish|medium|to make taste|makes people taste punishment
qadara|create|medium|to measure out, to be able|fixing measure; also ability
qal~abu|other|high|to turn over|turning over
>aEad~a|other|high|to prepare|preparing Garden or Fire
*ara>a|create|medium|to multiply, to scatter|spreads and multiplies creatures
>al~afa|other|low|to unite|joining hearts
>aqosamu|other|high|to swear|oath verb (oath detector territory)
galabu|other|high|to overcome|overcoming
fuj~irato|other|low|to burst forth|bursting of the seas at the end
saqaY`|sustain_provide|medium|to water|watering
faTara|create|high|to originate|creation proper
suy~irato|move_flow|medium|to be set moving|mountains set in motion, passive
ta*ak~ara|other|high|to take heed|reflection
taEa`laY`|praise_prostrate|medium|to be exalted|exaltation of God
taEova|other|medium|to act wickedly|spreading corruption
tabaAraka|praise_prostrate|medium|to be blessed|blessing and exaltation of God
talaY`|other|high|to recite, to follow|recitation
>awoqadu|other|medium|to kindle|kindling of fire
>a*ohaba|destroy_punish|low|to take away|7 of 11 uses are benign removal (grief, impurity, wrong-doing, anger); 4 are threats of replacing people; reviewer decides
>aqaAma|other|medium|to establish, to set up|establishing prayer or a matter
>axa*a|other|medium|to take, to seize|taking; seizing by punishment is a minor sense
"""


def load_proposals() -> pd.DataFrame:
    rows = [ln.split("|") for ln in VERB_PROPOSALS.strip().splitlines()]
    bad = [r for r in rows if len(r) != 5]
    if bad:
        raise ValueError(f"malformed proposal rows: {bad[:3]}")
    df = pd.DataFrame(rows, columns=["lemma_bw", "proposed_class", "confidence", "proposed_gloss_en",
                                     "proposed_class_basis"])
    if df.lemma_bw.duplicated().any():
        raise ValueError("duplicate lemma in VERB_PROPOSALS")
    if not set(df.proposed_class) <= set(LLM_CLASSES):
        raise ValueError("unknown class")
    return df


def load_decisions(path=DECISIONS) -> pd.DataFrame:
    """Read the hand-made class decisions (empty frame with the right columns if absent)."""
    if not path.exists():
        return pd.DataFrame(columns=DECISION_COLS)
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(d.columns) != DECISION_COLS:
        raise ValueError(f"{path.name}: columns must be {DECISION_COLS}, got {list(d.columns)}")
    return d


def apply_decisions(prop: pd.DataFrame, dec: pd.DataFrame) -> pd.DataFrame:
    """llm_proposed_class = the proposal; proposed_class = class after the decisions.

    Fails loudly (ValueError) on an unknown action, a class_from the proposer never used, a
    class_to outside CLASSES, keep_class with class_from != class_to, a blank reason / decided_by /
    decided_on, a duplicate decision_id or two decisions on one class_from. After the decisions
    every class must be in CLASSES.
    """
    for r in dec.itertuples(index=False):
        if r.action not in ACTIONS:
            raise ValueError(f"{r.decision_id}: unknown action {r.action!r}")
        if r.class_from not in LLM_CLASSES:
            raise ValueError(f"{r.decision_id}: unknown class_from {r.class_from!r}")
        if r.class_to not in CLASSES:
            raise ValueError(f"{r.decision_id}: unknown class_to {r.class_to!r}")
        if r.action == "keep_class" and r.class_from != r.class_to:
            raise ValueError(f"{r.decision_id}: keep_class must keep the class name")
        for c in ("reason", "decided_by", "decided_on"):
            if not getattr(r, c).strip():
                raise ValueError(f"{r.decision_id}: blank {c}")
    if dec.decision_id.duplicated().any() or dec.class_from.duplicated().any():
        raise ValueError("duplicate decision_id or two decisions on one class")
    out = prop.rename(columns={"proposed_class": "llm_proposed_class"}).copy()
    to = dict(zip(dec.class_from, dec.class_to))
    ids = dict(zip(dec.class_from, dec.decision_id))
    out["proposed_class"] = out.llm_proposed_class.map(lambda c: to.get(c, c))
    out["class_decision_id"] = out.llm_proposed_class.map(lambda c: ids.get(c, ""))
    bad = sorted(set(out.proposed_class) - set(CLASSES))
    if bad:
        raise ValueError(f"classes left without a decision that are not in CLASSES: {bad}")
    return out


PGN = re.compile(r"^[123][MF]?[SDP]$")


def stem_features(raw: str):
    """(aspect, person-gender-number) from the STEM segment of a verb's raw analysis."""
    for seg in raw.split(" || "):
        if seg.startswith("STEM|"):
            parts = seg.split("|")
            asp = next((p for p in parts if p in ("PERF", "IMPF", "IMPV")), "")
            pgn = next((p for p in parts if PGN.match(p)), "")
            return asp, pgn
    return "", ""


def build():
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    strict = lex[lex.gloss_regex == ""]
    morph = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "root", "lemma",
                                        "part_of_speech", "raw_morphology_analysis"])
    morph = morph[morph.raw_morphology_analysis.notna()].reset_index(drop=True)
    is_verb = (morph.part_of_speech == "V").to_numpy()
    any_hit = lexicon_token_mask(morph, strict)
    morph["anchor"] = any_hit & ~is_verb
    morph["lex_verb"] = any_hit & is_verb
    morph["key"] = morph.surah * 1000 + morph.ayah

    anchors = {k: g.word_position_in_ayah.to_numpy() for k, g in morph[morph.anchor].groupby("key")}
    v = morph[is_verb].copy()
    v["in_nature_ayah"] = v.key.isin(anchors)
    v["in_window"] = [bool(k in anchors and (np.abs(anchors[k] - p) <= K).any())
                      for k, p in zip(v.key, v.word_position_in_ayah)]
    feats = [stem_features(r) for r in v.raw_morphology_analysis]
    v["aspect"] = [f[0] for f in feats]
    v["pgn"] = [f[1] for f in feats]

    texts = {}
    with open(TEXT, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("|", 2)
            if len(p) == 3 and not line.startswith("#"):
                texts[(int(p[0]), int(p[1]))] = p[2]

    rows = []
    for lemma, g in v.groupby("lemma", sort=True):
        nw = int(g.in_window.sum())
        if nw < MIN_WINDOW:
            continue
        rc = g.root.dropna().value_counts()
        root = sorted(rc[rc == rc.max()].index)[0] if len(rc) else ""
        win = g[g.in_window].drop_duplicates(["surah", "ayah"]).sort_values(["surah", "ayah"]).head(2)
        ex = [(f"{r.surah}:{r.ayah}", texts[(r.surah, r.ayah)]) for r in win.itertuples()]
        ex += [("", "")] * (2 - len(ex))
        n = len(g)
        rows.append({
            "lemma_bw": lemma, "lemma_ar": ar(lemma), "root": root, "n_total": n,
            "n_in_nature_ayahs": int(g.in_nature_ayah.sum()), "n_in_window": nw,
            "perf": int((g.aspect == "PERF").sum()), "impf": int((g.aspect == "IMPF").sum()),
            "impv": int((g.aspect == "IMPV").sum()),
            "share_1P": round(float((g.pgn == "1P").mean()), 10),
            "share_3MS": round(float((g.pgn == "3MS").mean()), 10),
            "lexicon_verb_entry": bool(g.lex_verb.any()),
            "example_1_ref": ex[0][0], "example_1_text": ex[0][1],
            "example_2_ref": ex[1][0], "example_2_text": ex[1][1],
        })
    df = pd.DataFrame(rows)
    prop = load_proposals()
    missing = sorted(set(df.lemma_bw) - set(prop.lemma_bw))
    if missing:
        raise ValueError(f"no proposal for kept lemmas: {missing}")
    df = df.merge(apply_decisions(prop, load_decisions()), on="lemma_bw", how="left")
    df["gloss_qac"] = ""
    df["gloss_source"] = GLOSS_SOURCE
    df["review_class"] = ""
    df["review_notes"] = ""
    df = df.sort_values(["n_in_window", "lemma_bw"], ascending=[False, True]).reset_index(drop=True)
    cols = ["lemma_bw", "lemma_ar", "root", "n_total", "n_in_nature_ayahs", "n_in_window", "perf", "impf",
            "impv", "share_1P", "share_3MS", "proposed_class", "llm_proposed_class", "class_decision_id",
            "proposed_class_basis", "confidence",
            "gloss_qac", "proposed_gloss_en", "gloss_source", "example_1_ref", "example_1_text",
            "example_2_ref", "example_2_text", "lexicon_verb_entry", "review_class", "review_notes"]
    stats = {"verb_tokens": int(len(v)), "verb_lemmas": int(v.lemma.nunique()),
             "nature_anchor_tokens": int(morph.anchor.sum()),
             "nature_ayahs": int(len(anchors)),
             "verb_tokens_in_nature_ayahs": int(v.in_nature_ayah.sum()),
             "verb_tokens_in_window": int(v.in_window.sum()),
             "lemmas_with_window_ge_1": int((v.groupby("lemma").in_window.sum() >= 1).sum()),
             "unproposed_in_table": sorted(set(prop.lemma_bw) - set(df.lemma_bw))}
    return df[cols], stats


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in CLASSES:
        g = df[df.proposed_class == c]
        if g.empty:
            continue
        asp = g.perf.sum() + g.impf.sum() + g.impv.sum()
        rows.append({
            "proposed_class": c, "n_lemmas": len(g), "n_total": int(g.n_total.sum()),
            "n_in_nature_ayahs": int(g.n_in_nature_ayahs.sum()), "n_in_window": int(g.n_in_window.sum()),
            "perf": int(g.perf.sum()), "impf": int(g.impf.sum()), "impv": int(g.impv.sum()),
            "share_perf": round(float(g.perf.sum() / asp), 10),
            "share_impf": round(float(g.impf.sum() / asp), 10),
            "share_1P": round(float((g.share_1P * g.n_total).sum() / g.n_total.sum()), 10),
            "share_3MS": round(float((g.share_3MS * g.n_total).sum() / g.n_total.sum()), 10),
            "n_conf_high": int((g.confidence == "high").sum()),
            "n_conf_medium": int((g.confidence == "medium").sum()),
            "n_conf_low": int((g.confidence == "low").sum()),
            "top_lemmas_by_window": "|".join(g.sort_values(["n_in_window", "lemma_bw"],
                                                           ascending=[False, True]).lemma_bw.head(5)),
        })
    return pd.DataFrame(rows)


def overlap(df: pd.DataFrame) -> pd.DataFrame:
    gap = pd.read_csv(GAPS, usecols=["rank", "root_bw", "frequency", "domain_guess"])
    m = df.merge(gap, left_on="root", right_on="root_bw", how="inner")
    m = m.rename(columns={"rank": "gap_rank", "frequency": "gap_root_frequency",
                          "domain_guess": "gap_domain_guess"})
    m = m[["lemma_bw", "lemma_ar", "root", "gap_rank", "gap_root_frequency", "gap_domain_guess",
           "n_in_window", "proposed_class", "confidence"]]
    return m.sort_values(["gap_rank", "lemma_bw"]).reset_index(drop=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, stats = build()
    summ = summarise(df)
    ov = overlap(df)
    params = {"window_k_words": K, "min_in_window": MIN_WINDOW, "lexicon": "strict (gloss_regex empty)",
              "anchors": "strict nature tokens with POS other than V"}
    layer = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)",
             "parameters": params}
    inputs = [MORPH, LEX, TEXT] + ([DECISIONS] if DECISIONS.exists() else [])
    params["classes"] = CLASSES
    params["class_decisions"] = load_decisions().to_dict("records")

    d1 = {
        "lemma_bw": "QAC verb lemma, extended Buckwalter", "lemma_ar": "Lemma in Arabic script (display)",
        "root": "Most frequent QAC root of the lemma", "n_total": "Verb tokens of the lemma in the QAC word table",
        "n_in_nature_ayahs": "Tokens in ayahs with at least one strict nature word (non-verb)",
        "n_in_window": f"Tokens within +/-{K} words of a strict nature word in the same ayah (approximate link; QAC has no syntax)",
        "perf": "Tokens with perfect aspect (PERF)", "impf": "Tokens with imperfect aspect (IMPF)",
        "impv": "Tokens with imperative (IMPV)",
        "share_1P": "Share of n_total whose verb person is 1P (we)",
        "share_3MS": "Share of n_total whose verb person is 3MS (he)",
        "proposed_class": "Verb class: the LLM proposal after the user's class-level decisions "
                          "(verb_class_human_decisions.csv); per-lemma review still pending",
        "llm_proposed_class": "Class as proposed by the LLM, before any decision (move_flow survives only here)",
        "class_decision_id": "decision_id in verb_class_human_decisions.csv that applies to the class (blank if none)",
        "proposed_class_basis": "Short reason in the proposer's own words",
        "confidence": "Proposer confidence in the class: high, medium or low",
        "gloss_qac": "Always empty: QAC v0.4 carries no glosses", "proposed_gloss_en": "Own brief English gloss by the proposer",
        "gloss_source": "Source of proposed_gloss_en",
        "example_1_ref": "First ayah (surah:ayah) where the verb is in a nature-word window",
        "example_1_text": "Tanzil Uthmani text of example 1", "example_2_ref": "Second such ayah",
        "example_2_text": "Tanzil Uthmani text of example 2",
        "lexicon_verb_entry": "True if some token of the lemma is itself matched by a strict lexicon entry",
        "review_class": "For the human reviewer; blank", "review_notes": "For the human reviewer; blank",
    }
    d2 = {
        "proposed_class": "Proposed class", "n_lemmas": "Kept lemmas in the class",
        "n_total": "Sum of n_total", "n_in_nature_ayahs": "Sum of n_in_nature_ayahs",
        "n_in_window": "Sum of n_in_window", "perf": "Sum of perf", "impf": "Sum of impf", "impv": "Sum of impv",
        "share_perf": "perf / (perf + impf + impv)", "share_impf": "impf / (perf + impf + impv)",
        "share_1P": "Token-weighted share of 1P", "share_3MS": "Token-weighted share of 3MS",
        "n_conf_high": "Lemmas with high confidence", "n_conf_medium": "Lemmas with medium confidence",
        "n_conf_low": "Lemmas with low confidence",
        "top_lemmas_by_window": "Up to 5 lemmas with most window tokens (|-separated)",
    }
    d3 = {c: d1.get(c, "") for c in ov.columns}
    d3.update({"gap_rank": "Rank in lexicon_gap_candidates.csv (Task 1)",
               "gap_root_frequency": "Root frequency in that file",
               "gap_domain_guess": "Task 1 domain guess for the root"})
    for name, frame, keys, desc in (("verb_class_candidates.csv", df, ["lemma_bw"], d1),
                                    ("verb_class_summary.csv", summ, ["proposed_class"], d2),
                                    ("verb_class_gap_overlap.csv", ov, ["lemma_bw"], d3)):
        path = OUT / name
        frame.to_csv(path, index=False, float_format="%.10f")
        write_manifest(path, frame, BUILDER, inputs + ([GAPS] if name.endswith("overlap.csv") else []),
                       keys, desc, POLICY, extra=layer)
    dec = load_decisions()
    if DECISIONS.exists():
        write_manifest(DECISIONS, dec, "hand-made (user decisions); validated and applied by " + BUILDER,
                       [OUT / "verb_class_candidates.csv"], ["decision_id"], {
                           "decision_id": "Stable id", "action": "keep_class or rename_class",
                           "class_from": "Class as proposed by the LLM", "class_to": "Class after the decision",
                           "decision": "What was decided", "reason": "Why",
                           "decided_by": "Who decided", "decided_on": "Date (YYYY-MM-DD)"},
                       "The user's class-level decisions on the LLM proposals; applied on top of them.",
                       extra={"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)",
                              "note": "hand-made input, not produced by the builder"})
    print(stats)
    print(summ.to_string())
    print(f"overlap rows: {len(ov)}; distinct roots: {ov.root.nunique()}")


if __name__ == "__main__":
    main()
