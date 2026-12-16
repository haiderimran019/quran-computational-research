"""Nature discovery pack (build D1-D7). EXPLORATORY, not pre-registered.

Four descriptive analyses of how the Qur'an handles nature words, each with a null
model. All use the STRICT lexicon (data/reference/nature_science_lexicon_v1.csv minus
the 15 gloss-dependent entries, matched on root + lemma + POS as in the ML scout).
No revelation period or order, no data/restricted/, no glosses or tafsir text are read.
See docs/nature_discovery.md for what was looked at before each test was fixed.

D1  Pair order (Q8). For every pair of nature concepts that co-occur in an ayah, which
    comes first? Binomial test per pair (BH-adjusted), a surah-level sign count so that
    a stock phrase repeated inside one surah is not counted many times, and a global
    "how linear is the order" score against a null that shuffles concept order inside
    each ayah. Post hoc: the earth-before-sky reversals (the usual order is sky first)
    are compared with sky-first ayahs on second-person address ("for you").

D2  Divine voice switches (Q3). Inside an ayah, the persons (1P "We" / 3MS "He") of
    active verbs of divine action (classes from the A4 verb-class candidates; "other"
    and praise_prostrate left out) form a sequence. Tests: (a) is a person switch more
    frequent in nature ayahs? (b) inside ayahs that mix 1P and 3MS, are the 1P verbs
    the water/vegetation verbs (send_down, bring_forth, revive_give_life) more often
    than a within-ayah shuffle of person labels gives?

D3  Number and tone (Q6). For strict-lexicon noun lemmas with both singular and plural
    tokens (QAC number feature), is the plural more often in blessing contexts and the
    singular in punishment contexts? Cue lists are the Task 2 lists fixed on 2026-11-28
    (src/exploratory/ml_scout_categories.py CUES), used unchanged; an extended list
    (adds rahma, bushra) is a sensitivity check. Every wind (riyH) token is listed.

D4  Closing formula (Q1). Does the nature content of the ayahs a closing formula closes
    predict the formula's verb root, beyond the formula's frame type? Grouped (surah)
    cross-validated logistic regression: frame only vs frame + content, with a null that
    shuffles content rows within frame type.

D5  Ordering tendencies (Q8). Adjacent "N wa-N" noun pairs (same case, different lemma):
    does the majority order follow short-first, frequent-first, masculine-first or
    singular-first? Spec committed before running (docs/nature_discovery.md, D5).

D6  Semantic ordering constraints on the D5 binomials: animate-first, concrete-first
    (WordNet class of each lemma) and positive-first (blind lemma-level valence coding).
    Spec committed before running (docs/nature_discovery.md, D6).

D7  Pair-level relations on the D5 binomials: is the earlier, causing or greater member first?
    Blind pair coding by two LLM coders (consensus), with a Quranic-order guesser as a
    memorisation probe. Spec committed before any coding (docs/nature_discovery.md, D7).

Outputs: results/exploratory/nature_discovery/*.csv, each with a manifest.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import binomtest, fisher_exact
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import GroupKFold
from statsmodels.stats.multitest import multipletests

from src.atlas.common import EXPLORATORY, PROCESSED, RAW, write_manifest
from src.exploratory.closing_formulas import write_frozen_sample
from src.exploratory.ml_scout_categories import CUES
from src.exploratory.ml_scout_lexicon_gaps import LEX

MORPH = PROCESSED / "morphology_word_dataset.csv"
TEXT = RAW / "quran-uthmani.txt"
VERB_CLASSES = EXPLORATORY / "verb_classes" / "verb_class_candidates.csv"
CLOSING = EXPLORATORY / "closing_formulas" / "closing_formulas.csv"
OUT = EXPLORATORY / "nature_discovery"
BUILDER = "src/exploratory/nature_discovery.py"
STATUS = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"}
POLICY = ("Exploratory descriptive analysis of strict-lexicon nature words in QAC v0.4 morphology "
          "and the Tanzil Uthmani text. No revelation period or order, no access-limited data, no "
          "glosses or tafsir. Observations about the text, not evidence of origin. Not a finding.")

SEED = 20261206
N_PERM = 10000
PAIR_MIN_N = 8            # co-occurrences (both orders) for a pair to be tested
ORDER_MIN_N = 3           # pairs entering the global-order score
WATER_PLANT = {"send_down", "bring_forth", "revive_give_life"}
ACTION_EXCLUDE = {"other", "praise_prostrate"}
LEMMA_MIN = 10            # active 1P+3MS tokens for a lemma in the D2 lemma scan
RANK_MIN_INSTANCES = 20   # ranking rows flagged well supported from here
NUMBER_MIN = 3            # singular and plural tokens each, for D3
CLOSING_MIN_ROOT = 10     # verb roots with fewer units are pooled as "other"
CLOSING_MIN_CONCEPT = 5   # concepts present in fewer units are not features
CLOSING_PERM = 1000
CLOSING_FOLDS = 5

PGN_RE = re.compile(r"^[123][MF]?[SDP]$")
PLURAL = {"MP", "FP", "P"}
DUAL = {"MD", "FD", "D"}
SINGULAR = {"M", "F", "MS", "FS"}

PUNISH = set(CUES["warning_punishment"]["lemma"])
BLESS = set(CUES["blessing_provision"]["lemma"])
# Sensitivity only: words of mercy and good news, which the Task 2 list does not hold.
BLESS_EXT = BLESS | {"raHomap", "r~aHima", "raHiym", "bu$oraY`", "ba$~ara", "mub~a$~ira"}
PUNISH_EXT = PUNISH | {">ahoraqa", "dam~ara", "Eaqiym", "SaroSar", "EaASif", "gariqa", ">agoraqa"}

PARAMS = {"seed": SEED, "n_perm": N_PERM, "pair_min_n": PAIR_MIN_N, "order_min_n": ORDER_MIN_N,
          "water_plant_classes": sorted(WATER_PLANT), "action_exclude": sorted(ACTION_EXCLUDE),
          "number_min": NUMBER_MIN, "lemma_min": LEMMA_MIN, "rank_min_instances": RANK_MIN_INSTANCES, "closing_min_root": CLOSING_MIN_ROOT,
          "closing_min_concept": CLOSING_MIN_CONCEPT, "closing_perm": CLOSING_PERM,
          "closing_folds": CLOSING_FOLDS}


# ----------------------------------------------------------------------------- loading
def load_text():
    texts = {}
    with open(TEXT, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("|", 2)
            if len(p) == 3 and not line.startswith("#"):
                texts[(int(p[0]), int(p[1]))] = p[2]
    return texts


def strict_lexicon():
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    return lex[lex.gloss_regex == ""].reset_index(drop=True)


def load_words():
    """QAC words (basmala rows dropped) with strict concept ids per word."""
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "lemma", "root",
                                    "part_of_speech", "grammatical_features",
                                    "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].reset_index(drop=True)
    strict = strict_lexicon()
    concepts = [[] for _ in range(len(m))]
    pos_lists = [str(p).split("|") for p in m.part_of_speech]
    for e in strict.itertuples():
        hit = m.root.isin(e.root.split("|")) & m.lemma.isin(e.lemma.split("|"))
        if e.pos != "any":
            hit &= np.array([e.pos in pl for pl in pos_lists])
        for i in np.flatnonzero(hit.to_numpy()):
            if e.concept_id not in concepts[i]:
                concepts[i].append(e.concept_id)
    m["concepts"] = concepts
    feats = m.grammatical_features.fillna("").str.split("|")
    m["pgn"] = [next((t for t in f if PGN_RE.match(t)), "") for f in feats]
    m["passive"] = [("PASS" in f) for f in feats]
    m["second_person"] = [any(t.startswith("2") and PGN_RE.match(t) or t.startswith("PRON:2")
                              for t in f) for f in feats]
    m["number"] = ["plural" if set(f) & PLURAL else "dual" if set(f) & DUAL
                   else "singular" if set(f) & SINGULAR else "" for f in feats]
    prev_pos = m.groupby(["surah", "ayah"]).part_of_speech.shift(1).fillna("")
    m["after_relative"] = [("REL" in str(x).split("|")) for x in prev_pos]
    domain = dict(zip(strict.concept_id, strict.domain))
    return m, domain


def ayah_concept_sequences(m):
    """{(surah, ayah): concepts in order of first mention}."""
    seqs = {}
    nat = m[m.concepts.str.len() > 0]
    for (s, a), g in nat.groupby(["surah", "ayah"], sort=True):
        seq = []
        for cs in g.concepts:
            for c in cs:
                if c not in seq:
                    seq.append(c)
        seqs[(s, a)] = seq
    return seqs


def bh(p):
    p = np.asarray(p, float)
    return multipletests(p, method="fdr_bh")[1] if len(p) else p


# ----------------------------------------------------------------------------- D1 order
def pair_counts(seqs):
    cnt, surahs = Counter(), defaultdict(Counter)
    for (s, _), seq in seqs.items():
        for i, j in combinations(range(len(seq)), 2):
            cnt[(seq[i], seq[j])] += 1
            surahs[(seq[i], seq[j])][s] += 1
    return cnt, surahs


def d1_pair_order(seqs, domain):
    cnt, surahs = pair_counts(seqs)
    rows = []
    for a, b in sorted({tuple(sorted(k)) for k in cnt}):
        n_ab, n_ba = cnt.get((a, b), 0), cnt.get((b, a), 0)
        n = n_ab + n_ba
        if n < PAIR_MIN_N:
            continue
        first, second, n_first = (a, b, n_ab) if n_ab >= n_ba else (b, a, n_ba)
        sa, sb = surahs[(first, second)], surahs[(second, first)]
        s_major = sum(1 for s in set(sa) | set(sb) if sa[s] > sb[s])
        s_minor = sum(1 for s in set(sa) | set(sb) if sb[s] > sa[s])
        s_tie = sum(1 for s in set(sa) | set(sb) if sa[s] == sb[s])
        rows.append({
            "usual_first": first, "usual_second": second,
            "domain_first": domain[first], "domain_second": domain[second],
            "n_ayahs": n, "n_usual_order": n_first, "n_reversed": n - n_first,
            "share_usual_order": n_first / n,
            "binom_p": binomtest(n_first, n, 0.5).pvalue,
            "n_surahs_usual": s_major, "n_surahs_reversed": s_minor, "n_surahs_tied": s_tie,
            "surah_sign_p": binomtest(s_major, s_major + s_minor, 0.5).pvalue if s_major + s_minor else 1.0,
        })
    df = pd.DataFrame(rows)
    df["binom_q"] = bh(df.binom_p)
    df["surah_sign_q"] = bh(df.surah_sign_p)
    return df.sort_values(["n_ayahs", "usual_first", "usual_second"], ascending=[False, True, True]) \
             .reset_index(drop=True)


def order_score(seqs_list):
    """Share of pairwise ayah instances agreeing with their pair's majority direction,
    over pairs with >= ORDER_MIN_N instances; and the number of 3-cycles in the majority
    tournament of those pairs."""
    cnt = Counter()
    for seq in seqs_list:
        for i, j in combinations(range(len(seq)), 2):
            cnt[(seq[i], seq[j])] += 1
    agree = total = 0
    beats = defaultdict(set)
    for a, b in {tuple(sorted(k)) for k in cnt}:
        n_ab, n_ba = cnt.get((a, b), 0), cnt.get((b, a), 0)
        if n_ab + n_ba < ORDER_MIN_N:
            continue
        agree += max(n_ab, n_ba)
        total += n_ab + n_ba
        if n_ab > n_ba:
            beats[a].add(b)
        elif n_ba > n_ab:
            beats[b].add(a)
    cycles = 0
    nodes = sorted(beats)
    for a in nodes:
        for b in beats[a]:
            for c in beats.get(b, ()):
                if a in beats.get(c, ()) and a < b and a < c:
                    cycles += 1
    return (agree / total if total else np.nan), total, cycles


def d1_order_null(seqs, rng):
    keys = sorted(seqs)
    obs, total, cyc = order_score([seqs[k] for k in keys])
    null_s, null_c = np.empty(N_PERM // 10), np.empty(N_PERM // 10)
    for i in range(len(null_s)):
        shuffled = [list(rng.permutation(seqs[k])) for k in keys]
        null_s[i], _, null_c[i] = order_score(shuffled)
    n = len(null_s)
    return pd.DataFrame([
        {"metric": "majority_agreement_observed", "value": obs,
         "note": f"share of {total} ordered pair instances (pairs with >= {ORDER_MIN_N}) in the majority direction"},
        {"metric": "majority_agreement_null_mean", "value": float(null_s.mean()),
         "note": f"{n} shuffles of concept order inside each ayah (concept sets kept)"},
        {"metric": "majority_agreement_null_p99", "value": float(np.quantile(null_s, 0.99)), "note": ""},
        {"metric": "majority_agreement_p_value", "value": float((np.sum(null_s >= obs) + 1) / (n + 1)),
         "note": "(extreme + 1)/(N + 1), one-sided"},
        {"metric": "three_cycles_observed", "value": float(cyc),
         "note": "intransitive triads (A>B, B>C, C>A) in the majority tournament"},
        {"metric": "three_cycles_null_mean", "value": float(null_c.mean()), "note": "same shuffles"},
        {"metric": "three_cycles_p_value_low", "value": float((np.sum(null_c <= cyc) + 1) / (n + 1)),
         "note": "share of shuffles with as few or fewer cycles"},
        {"metric": "nature_ayahs", "value": float(len(keys)), "note": "strict nature ayahs"},
        {"metric": "ayahs_with_2plus_concepts", "value": float(sum(len(seqs[k]) > 1 for k in keys)),
         "note": ""},
    ])


def d1_earth_sky(seqs, m, texts):
    """Every ayah holding both earth and sky, with order and address features. Post hoc."""
    words = m.groupby(["surah", "ayah"])
    rows = []
    for (s, a), seq in sorted(seqs.items()):
        if "earth" not in seq or "sky" not in seq:
            continue
        g = words.get_group((s, a))
        rows.append({
            "surah": s, "ayah": a,
            "order": "earth_first" if seq.index("earth") < seq.index("sky") else "sky_first",
            "has_second_person": bool(g.second_person.any()),
            "has_lakum": any(r.startswith("PREFIX|l:P+ || STEM|POS:PRON|2MP") for r in g.raw_morphology_analysis),
            "text": texts[(s, a)],
        })
    return pd.DataFrame(rows)


def d1_earth_sky_tests(es):
    rows = []
    for feat in ["has_second_person", "has_lakum"]:
        ef = es[es.order == "earth_first"][feat]
        sf = es[es.order == "sky_first"][feat]
        table = [[int(ef.sum()), int((~ef).sum())], [int(sf.sum()), int((~sf).sum())]]
        odds, p = fisher_exact(table)
        rows.append({"feature": feat, "earth_first_with": table[0][0], "earth_first_n": len(ef),
                     "sky_first_with": table[1][0], "sky_first_n": len(sf),
                     "share_earth_first": table[0][0] / len(ef), "share_sky_first": table[1][0] / len(sf),
                     "odds_ratio": odds, "fisher_p": p,
                     "status": "post hoc (hypothesis formed after reading the earth-first ayahs)"})
    return pd.DataFrame(rows)


HEAVENS = {"cosmology_astronomy"}
TERRESTRIAL = {"earth_science", "botany", "zoology"}


def majority_pairs(seqs):
    cnt, _ = pair_counts(seqs)
    out = []
    for a, b in sorted({tuple(sorted(k)) for k in cnt}):
        n_ab, n_ba = cnt.get((a, b), 0), cnt.get((b, a), 0)
        if n_ab + n_ba >= ORDER_MIN_N:
            out.append((a, b, n_ab, n_ba))
    return out


def d1_ranking(seqs, domain, n_iter=2000):
    """Bradley-Terry 'comes first' strength from pair counts (pairs with >= ORDER_MIN_N),
    fitted by the MM algorithm with 0.5 pseudo-counts each way. Higher = mentioned earlier."""
    pairs = majority_pairs(seqs)
    nodes = sorted({x for a, b, _, _ in pairs for x in (a, b)})
    ix = {c: i for i, c in enumerate(nodes)}
    W = np.zeros((len(nodes), len(nodes)))
    for a, b, n_ab, n_ba in pairs:
        W[ix[a], ix[b]] += n_ab + 0.5
        W[ix[b], ix[a]] += n_ba + 0.5
    N = W + W.T
    p = np.ones(len(nodes))
    for _ in range(n_iter):
        denom = (N / (p[:, None] + p[None, :])).sum(1)
        p_new = W.sum(1) / denom
        p_new /= np.exp(np.mean(np.log(p_new)))
        if np.max(np.abs(p_new - p)) < 1e-12:
            p = p_new
            break
        p = p_new
    wins = W.sum(1) - 0.5 * (N > 0).sum(1)
    games = N.sum(1) - (N > 0).sum(1)
    df = pd.DataFrame({"concept": nodes, "domain": [domain[c] for c in nodes], "bt_log_strength": np.log(p),
                       "n_partners": (N > 0).sum(1), "n_instances": games.astype(int),
                       "share_first": wins / games})
    df = df.sort_values(["bt_log_strength", "concept"], ascending=[False, True]).reset_index(drop=True)
    df.insert(0, "rank", np.arange(1, len(df) + 1))
    df["well_supported"] = (df.n_instances >= RANK_MIN_INSTANCES) & (df.n_partners >= 3)
    return df


def d1_above_below(seqs, domain):
    """Pairs of one heavens concept and one terrestrial concept (>= ORDER_MIN_N co-occurrences):
    how many have the heavens concept first in the majority? Partly post hoc (sky > earth was seen)."""
    rows = []
    for a, b, n_ab, n_ba in majority_pairs(seqs):
        da, db = domain[a], domain[b]
        if da in HEAVENS and db in TERRESTRIAL:
            up, down, n_up = a, b, n_ab
        elif db in HEAVENS and da in TERRESTRIAL:
            up, down, n_up = b, a, n_ba
        else:
            continue
        rows.append({"heavens_concept": up, "terrestrial_concept": down, "n_ayahs": n_ab + n_ba,
                     "n_heavens_first": n_up, "share_heavens_first": n_up / (n_ab + n_ba)})
    df = pd.DataFrame(rows).sort_values(["n_ayahs", "heavens_concept"], ascending=[False, True]).reset_index(drop=True)
    return df


def d1_above_below_tests(ab):
    out = []
    for name, sub in [("all_pairs", ab), ("without_sky_earth", ab[~((ab.heavens_concept == "sky") &
                                                                   (ab.terrestrial_concept == "earth"))]),
                      ("without_sky", ab[ab.heavens_concept != "sky"])]:
        up = int((sub.share_heavens_first > 0.5).sum())
        down = int((sub.share_heavens_first < 0.5).sum())
        inst_up, inst = int(sub.n_heavens_first.sum()), int(sub.n_ayahs.sum())
        out.append({"subset": name, "pairs": len(sub), "pairs_heavens_first": up, "pairs_terrestrial_first": down,
                    "pairs_tied": len(sub) - up - down,
                    "pair_sign_p": binomtest(up, up + down, 0.5).pvalue if up + down else np.nan,
                    "instances": inst, "instances_heavens_first": inst_up,
                    "instance_binom_p": binomtest(inst_up, inst, 0.5).pvalue if inst else np.nan,
                    "status": "partly post hoc: sky-before-earth was seen before this test was written"})
    return pd.DataFrame(out)


def d1_replication(seqs, m, po, rng):
    """D1c (specified in docs/nature_discovery.md before running): in pairs other than sky/earth,
    do reversed-order instances carry lakum / 2nd person more often? CMH odds ratio stratified by
    pair; p from shuffling reversed/usual labels within pair."""
    g = m.groupby(["surah", "ayah"])
    lakum = {k: any(r.startswith("PREFIX|l:P+ || STEM|POS:PRON|2MP") for r in grp.raw_morphology_analysis)
             for k, grp in g}
    second = {k: bool(grp.second_person.any()) for k, grp in g}
    inst = []
    for r in po.itertuples():
        if {r.usual_first, r.usual_second} == {"sky", "earth"} or r.n_reversed == 0:
            continue
        for k, seq in seqs.items():
            if r.usual_first in seq and r.usual_second in seq:
                rev = seq.index(r.usual_second) < seq.index(r.usual_first)
                inst.append((f"{r.usual_first}>{r.usual_second}", rev, lakum[k], second[k], k))
    pairs = sorted({x[0] for x in inst})
    by = {p: [x for x in inst if x[0] == p] for p in pairs}

    def cmh(feature_idx, labels):
        num = den = 0.0
        for p in pairs:
            xs, ls = by[p], labels[p]
            n = len(xs)
            a = sum(1 for x, l in zip(xs, ls) if l and x[feature_idx])
            b = sum(1 for x, l in zip(xs, ls) if l and not x[feature_idx])
            c = sum(1 for x, l in zip(xs, ls) if not l and x[feature_idx])
            d = n - a - b - c
            num += a * d / n
            den += b * c / n
        return num / den if den else np.inf

    obs_labels = {p: [x[1] for x in by[p]] for p in pairs}
    rows = []
    for name, idx in [("has_lakum", 2), ("has_second_person", 3)]:
        obs = cmh(idx, obs_labels)
        null = np.empty(N_PERM)
        for i in range(N_PERM):
            null[i] = cmh(idx, {p: list(rng.permutation(obs_labels[p])) for p in pairs})
        fin = null[np.isfinite(null)]
        rev = [x for x in inst if x[1]]
        usu = [x for x in inst if not x[1]]
        rows.append({"feature": name, "pairs": len(pairs), "instances": len(inst),
                     "distinct_ayahs": len({x[4] for x in inst}),
                     "reversed_instances": len(rev), "reversed_with": sum(x[idx] for x in rev),
                     "usual_instances": len(usu), "usual_with": sum(x[idx] for x in usu),
                     "cmh_odds_ratio": obs, "null_median": float(np.median(fin)) if len(fin) else np.nan,
                     "perm_p_one_sided": float((np.sum(null >= obs) + 1) / (N_PERM + 1)),
                     "status": "planned: specified and committed before running (D1c)"})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- D2 voice
def action_lemmas():
    vc = pd.read_csv(VERB_CLASSES)
    return {l: c for l, c in zip(vc.lemma_bw, vc.proposed_class) if c not in ACTION_EXCLUDE}


def d2_voice(m, seqs, texts, rng):
    cls = action_lemmas()
    v = m[(m.part_of_speech == "V") & ~m.passive & m.pgn.isin(["1P", "3MS"]) & m.lemma.isin(cls)].copy()
    v["verb_class"] = v.lemma.map(cls)
    nat = set(seqs)
    trans, mixed = [], []
    for (s, a), g in v.groupby(["surah", "ayah"], sort=True):
        seq = list(zip(g.word_position_in_ayah, g.pgn, g.lemma, g.verb_class))
        for (w1, p1, l1, c1), (w2, p2, l2, c2) in zip(seq, seq[1:]):
            trans.append({"surah": s, "ayah": a, "word_from": w1, "word_to": w2, "person_from": p1,
                          "person_to": p2, "lemma_from": l1, "lemma_to": l2, "class_from": c1,
                          "class_to": c2, "is_switch": p1 != p2, "nature_ayah": (s, a) in nat})
        persons = {p for _, p, _, _ in seq}
        if persons == {"1P", "3MS"}:
            mixed.append(([p for _, p, _, _ in seq], [c in WATER_PLANT for *_, c in seq], (s, a)))
    t = pd.DataFrame(trans)
    sw = t[t.is_switch].copy()
    sw["text"] = [texts[(s, a)] for s, a in zip(sw.surah, sw.ayah)]
    sw = sw.reset_index(drop=True)

    tests = []
    # (a) switch rate, nature vs other ayahs
    tab = pd.crosstab(t.nature_ayah, t.is_switch).reindex(index=[True, False], columns=[True, False],
                                                             fill_value=0)
    odds, p = fisher_exact(tab.values)
    tests.append({"test": "switch_rate_nature_vs_other", "observed": tab.loc[True, True] / tab.loc[True].sum(),
                  "comparison": tab.loc[False, True] / tab.loc[False].sum(), "statistic": odds, "p_value": p,
                  "n": int(tab.values.sum()),
                  "note": "share of consecutive action-verb pairs that change person; comparison = non-nature "
                          "ayahs; statistic = Fisher odds ratio; two-sided"})
    # (b) within mixed ayahs: are 1P verbs the water/plant verbs?
    def stat(lists):
        return sum(sum(1 for p, w in zip(ps, ws) if p == "1P" and w) for ps, ws in lists)
    obs = stat([(ps, ws) for ps, ws, _ in mixed])
    null = np.empty(N_PERM)
    for i in range(N_PERM):
        null[i] = stat([(list(rng.permutation(ps)), ws) for ps, ws, _ in mixed])
    n_wp = sum(sum(ws) for _, ws, _ in mixed)
    n_1p = sum(ps.count("1P") for ps, _, _ in mixed)
    tests.append({"test": "water_plant_verbs_take_1P_within_mixed_ayahs", "observed": obs,
                  "comparison": float(null.mean()), "statistic": float((obs - null.mean()) / null.std()),
                  "p_value": float((np.sum(null >= obs) + 1) / (N_PERM + 1)), "n": len(mixed),
                  "note": f"count of 1P verbs of class {sorted(WATER_PLANT)} in ayahs mixing 1P and 3MS action "
                          f"verbs ({n_wp} water/plant verbs, {n_1p} 1P verbs); comparison = mean of {N_PERM} "
                          "within-ayah shuffles of person labels; statistic = z; one-sided; direction taken from "
                          "the classical reading of 6:99 / 27:60, but chosen after the switch list was seen"})
    # (b') same restricted to nature ayahs
    mixed_n = [(ps, ws) for ps, ws, k in mixed if k in nat]
    obs_n = stat(mixed_n)
    null_n = np.array([stat([(list(rng.permutation(ps)), ws) for ps, ws in mixed_n]) for _ in range(N_PERM)])
    tests.append({"test": "water_plant_verbs_take_1P_within_mixed_nature_ayahs", "observed": obs_n,
                  "comparison": float(null_n.mean()),
                  "statistic": float((obs_n - null_n.mean()) / null_n.std()) if null_n.std() else np.nan,
                  "p_value": float((np.sum(null_n >= obs_n) + 1) / (N_PERM + 1)), "n": len(mixed_n),
                  "note": "as above, nature ayahs only"})
    # (c) direction: where a switch lands on a water/plant verb, is it into 1P?
    land = sw[sw.class_to.isin(WATER_PLANT)]
    k = int((land.person_to == "1P").sum())
    tests.append({"test": "switches_landing_on_water_plant_verb_are_into_1P", "observed": k,
                  "comparison": len(land) / 2, "statistic": k / len(land) if len(land) else np.nan,
                  "p_value": binomtest(k, len(land), 0.5).pvalue if len(land) else np.nan, "n": len(land),
                  "note": "binomial against 0.5 (3MS->1P vs 1P->3MS); statistic = share into 1P; two-sided"})
    prof = []
    for c, g in v.groupby("verb_class", sort=True):
        n1, n3 = int((g.pgn == "1P").sum()), int((g.pgn == "3MS").sum())
        nn = g[[(x, y) in nat for x, y in zip(g.surah, g.ayah)]]
        prof.append({"verb_class": c, "n_1P": n1, "n_3MS": n3, "share_1P": n1 / (n1 + n3),
                     "n_1P_nature": int((nn.pgn == "1P").sum()), "n_3MS_nature": int((nn.pgn == "3MS").sum()),
                     "share_1P_nature": (nn.pgn == "1P").mean() if len(nn) else np.nan,
                     "top_lemmas_1P": ", ".join(f"{l} {k}" for l, k in g[g.pgn == "1P"].lemma.value_counts().head(5).items())})
    prof = pd.DataFrame(prof)
    wp = v.verb_class.isin(WATER_PLANT)
    tab = [[int((wp & (v.pgn == "1P")).sum()), int((wp & (v.pgn == "3MS")).sum())],
           [int((~wp & (v.pgn == "1P")).sum()), int((~wp & (v.pgn == "3MS")).sum())]]
    odds, p = fisher_exact(tab)
    tests.append({"test": "water_plant_verbs_1P_share_overall", "observed": tab[0][0] / sum(tab[0]),
                  "comparison": tab[1][0] / sum(tab[1]), "statistic": odds, "p_value": p, "n": int(np.sum(tab)),
                  "note": "share of 1P among all active 1P/3MS action verbs: water/plant classes vs other action classes "
                          "(whole text); statistic = Fisher odds ratio; two-sided; base rate behind the within-ayah test"})
    overall = float((v.pgn == "1P").mean())
    overall_nr = float((v[~v.after_relative].pgn == "1P").mean())
    lem = []
    for l, g in v.groupby("lemma", sort=True):
        n1, n3 = int((g.pgn == "1P").sum()), int((g.pgn == "3MS").sum())
        if n1 + n3 < LEMMA_MIN:
            continue
        gr = g[~g.after_relative]
        r1, r3 = int((gr.pgn == "1P").sum()), int((gr.pgn == "3MS").sum())
        lem.append({"lemma": l, "verb_class": g.verb_class.iloc[0], "n_1P": n1, "n_3MS": n3,
                    "share_1P": n1 / (n1 + n3), "binom_p": binomtest(n1, n1 + n3, overall).pvalue,
                    "n_after_relative": int(g.after_relative.sum()),
                    "share_1P_not_after_relative": r1 / (r1 + r3) if r1 + r3 else np.nan,
                    "binom_p_not_after_relative": binomtest(r1, r1 + r3, overall_nr).pvalue if r1 + r3 else 1.0})
    lem = pd.DataFrame(lem)
    lem["binom_q"] = bh(lem.binom_p)
    lem["binom_q_not_after_relative"] = bh(lem.binom_p_not_after_relative)
    lem["overall_share_1P"] = overall
    lem = lem.sort_values(["share_1P", "lemma"], ascending=[False, True]).reset_index(drop=True)
    return t, sw, pd.DataFrame(tests), prof, lem


def cmh_or(strata):
    """Mantel-Haenszel common odds ratio over a list of (a, b, c, d) tables."""
    num = sum(a * d / (a + b + c + d) for a, b, c, d in strata)
    den = sum(b * c / (a + b + c + d) for a, b, c, d in strata)
    return num / den if den else np.inf


def d2b_narrative(m, rng):
    """D2b (specified before running): within lemma, is 1P more frequent in narrative ayahs?"""
    cls = action_lemmas()
    g = m.groupby(["surah", "ayah"])
    narr = {k: bool(((grp.part_of_speech == "PN") & (grp.lemma != "{ll~ah")).any() or (grp.lemma == "<i*").any())
            for k, grp in g}
    v = m[(m.part_of_speech == "V") & ~m.passive & m.pgn.isin(["1P", "3MS"]) & m.lemma.isin(cls)].copy()
    v["narrative"] = [narr[(s_, a_)] for s_, a_ in zip(v.surah, v.ayah)]
    v["is_1p"] = v.pgn == "1P"
    rows = []
    for name, sub in [("all_tokens", v), ("not_after_relative", v[~v.after_relative])]:
        groups = []
        for lemma, gg in sub.groupby("lemma", sort=True):
            if gg.is_1p.nunique() == 2 and gg.narrative.nunique() == 2:
                groups.append((gg.is_1p.to_numpy(), gg.narrative.to_numpy()))

        def tables(gs):
            return [(int(np.sum(p & n)), int(np.sum(~p & n)), int(np.sum(p & ~n)), int(np.sum(~p & ~n))) for p, n in gs]
        obs = cmh_or(tables(groups))
        null = np.empty(N_PERM)
        for i in range(N_PERM):
            null[i] = cmh_or(tables([(p, rng.permutation(n)) for p, n in groups]))
        allp = np.concatenate([p for p, _ in groups])
        alln = np.concatenate([n for _, n in groups])
        rows.append({"subset": name, "lemmas": len(groups), "tokens": int(len(allp)),
                     "narrative_tokens": int(alln.sum()), "share_1P_narrative": float(allp[alln].mean()),
                     "share_1P_not_narrative": float(allp[~alln].mean()), "cmh_odds_ratio": obs,
                     "null_median": float(np.median(null[np.isfinite(null)])),
                     "perm_p_one_sided": float((np.sum(null >= obs) + 1) / (N_PERM + 1)),
                     "status": "planned: specified and committed before running (D2b)"})
    return pd.DataFrame(rows)


REFERENT_LEMMAS = [">aHoyaA", ">amaAta", "sax~ara", "qadara", "Ea*~aba", "bada>a",
                   ">arosala", ">aholaka", ">awoHaY`^", "A^taY", ">ugoriqu", ">anjaY`"]
REFERENT_PER_LEMMA = 8
REFERENT_HUMAN = ["referent_is_god", "referent_if_not", "notes"]


def referent_sample(m, texts, rng):
    """Review sheet for the 3MS referent of the D2 lemmas (B6 validation). Up to
    REFERENT_PER_LEMMA active 3MS tokens per lemma, drawn with the fixed seed. Human columns
    stay blank; the sheet is frozen once written (write_frozen_sample)."""
    v = m[(m.part_of_speech == "V") & ~m.passive & (m.pgn == "3MS") & m.lemma.isin(REFERENT_LEMMAS)]
    rows = []
    for lemma in REFERENT_LEMMAS:
        g = v[v.lemma == lemma].sort_values(["surah", "ayah", "word_position_in_ayah"])
        take = sorted(rng.choice(len(g), size=min(REFERENT_PER_LEMMA, len(g)), replace=False))
        for i in take:
            r = g.iloc[i]
            rows.append({"surah": int(r.surah), "ayah": int(r.ayah), "word": int(r.word_position_in_ayah),
                         "lemma": lemma, "after_relative": bool(r.after_relative),
                         "text": texts[(int(r.surah), int(r.ayah))]})
    df = pd.DataFrame(rows)
    df.insert(0, "review_id", [f"VR{i + 1:03d}" for i in range(len(df))])
    for c in REFERENT_HUMAN:
        df[c] = ""
    return df


# ----------------------------------------------------------------------------- D3 number & tone
def ayah_cue_flags(m, punish, bless):
    lem = m.groupby(["surah", "ayah"]).lemma.apply(set)
    return {k: (bool(v & punish), bool(v & bless)) for k, v in lem.items()}


def window_flags(flags, s, a, w):
    p = b = False
    for x in range(a - w, a + w + 1):
        f = flags.get((s, x))
        if f:
            p |= f[0]
            b |= f[1]
    return p, b


def d3_number_tone(m, texts):
    nouns = m[(m.concepts.str.len() > 0) & m.part_of_speech.isin(["N"]) & m.number.isin(["singular", "plural"])]
    variants = {"task2_cues_ayah": (PUNISH, BLESS, 0), "task2_cues_window1": (PUNISH, BLESS, 1),
                "extended_cues_ayah": (PUNISH_EXT, BLESS_EXT, 0)}
    flagsets = {name: ayah_cue_flags(m, pu, bl) for name, (pu, bl, _) in variants.items()}
    rows = []
    for lemma, g in nouns.groupby("lemma", sort=True):
        ns = g.number.value_counts()
        if ns.get("singular", 0) < NUMBER_MIN or ns.get("plural", 0) < NUMBER_MIN:
            continue
        concept = g.concepts.iloc[0][0]
        for name, (_, _, w) in variants.items():
            fl = flagsets[name]
            rec = {"lemma": lemma, "concept": concept, "cue_variant": name}
            for num in ["singular", "plural"]:
                gg = g[g.number == num]
                f = [window_flags(fl, s, a, w) for s, a in zip(gg.surah, gg.ayah)]
                rec[f"n_{num}"] = len(gg)
                rec[f"{num}_punish"] = sum(x[0] for x in f)
                rec[f"{num}_bless"] = sum(x[1] for x in f)
            for cue in ["punish", "bless"]:
                tab = [[rec[f"singular_{cue}"], rec["n_singular"] - rec[f"singular_{cue}"]],
                       [rec[f"plural_{cue}"], rec["n_plural"] - rec[f"plural_{cue}"]]]
                rec[f"{cue}_odds_sing_vs_plur"], rec[f"{cue}_fisher_p"] = fisher_exact(tab)
            rows.append(rec)
    df = pd.DataFrame(rows)
    for name in variants:
        idx = df.cue_variant == name
        for cue in ["punish", "bless"]:
            df.loc[idx, f"{cue}_fisher_q"] = bh(df.loc[idx, f"{cue}_fisher_p"])
    # wind cases
    fl0, flx = flagsets["task2_cues_ayah"], flagsets["extended_cues_ayah"]
    wind = m[m.lemma == "riyH"].copy()
    wind_rows = []
    for r in wind.itertuples():
        wind_rows.append({"surah": r.surah, "ayah": r.ayah, "word": r.word_position_in_ayah,
                          "number": r.number, "punish_cue_task2": fl0[(r.surah, r.ayah)][0],
                          "bless_cue_task2": fl0[(r.surah, r.ayah)][1],
                          "punish_cue_ext": flx[(r.surah, r.ayah)][0],
                          "bless_cue_ext": flx[(r.surah, r.ayah)][1],
                          "text": texts[(r.surah, r.ayah)]})
    return df, pd.DataFrame(wind_rows)


# ----------------------------------------------------------------------------- D4 closing
def d4_closing(seqs, domain, rng):
    c = pd.read_csv(CLOSING)
    c = c[c.formula_tier == "core"].copy()
    units = []
    for r in c.itertuples():
        if r.closes_ayah_start == r.closes_ayah_start:
            span = range(int(r.closes_ayah_start), int(r.closes_ayah_end) + 1)
        else:
            span = [r.ayah]
        cs = set()
        for a in span:
            cs |= set(seqs.get((r.surah, a), []))
        if cs and isinstance(r.verb_root, str):
            units.append({"surah": r.surah, "ayah": r.ayah, "formula_type": r.formula_type,
                          "verb_root": r.verb_root, "concepts": cs})
    u = pd.DataFrame(units)
    top = u.verb_root.value_counts()
    keep = set(top[top >= CLOSING_MIN_ROOT].index)
    u["label"] = [r if r in keep else "other" for r in u.verb_root]
    ccount = Counter(x for cs in u.concepts for x in cs)
    feats_c = sorted(k for k, v in ccount.items() if v >= CLOSING_MIN_CONCEPT)
    feats_d = sorted({domain[x] for cs in u.concepts for x in cs})
    X_content = np.array([[x in cs for x in feats_c] + [any(domain[y] == d for y in cs) for d in feats_d]
                          for cs in u.concepts], float)
    types = sorted(u.formula_type.unique())
    X_frame = np.array([[t == ft for ft in types] for t in u.formula_type], float)
    y = u.label.to_numpy()
    labels = sorted(set(y))
    groups = u.surah.to_numpy()
    cv = GroupKFold(n_splits=CLOSING_FOLDS)
    splits = list(cv.split(X_frame, y, groups))

    def cv_loss(X):
        prob = np.zeros((len(y), len(labels)))
        for tr, te in splits:
            clf = LogisticRegression(C=1.0, max_iter=2000)
            clf.fit(X[tr], y[tr])
            p = clf.predict_proba(X[te])
            for j, lab in enumerate(clf.classes_):
                prob[te, labels.index(lab)] = p[:, j]
            missing = prob[te].sum(1) == 0
            prob[te[missing]] = 1 / len(labels)
        prob = np.clip(prob, 1e-6, 1)
        prob /= prob.sum(1, keepdims=True)
        return log_loss(y, prob, labels=labels), float(np.mean(np.array(labels)[prob.argmax(1)] == y))

    prior = np.array([np.mean(y == lab) for lab in labels])
    base_loss = log_loss(y, np.tile(prior, (len(y), 1)), labels=labels)
    frame_loss, frame_acc = cv_loss(X_frame)
    content_loss, content_acc = cv_loss(X_content)
    both_loss, both_acc = cv_loss(np.hstack([X_frame, X_content]))
    gain = frame_loss - both_loss
    null = np.empty(CLOSING_PERM)
    strata = defaultdict(list)
    for i, t in enumerate(u.formula_type):
        strata[t].append(i)
    for i in range(CLOSING_PERM):
        perm = np.arange(len(y))
        for idx in strata.values():
            perm[idx] = rng.permutation(idx)
        null[i] = frame_loss - cv_loss(np.hstack([X_frame, X_content[perm]]))[0]
    metrics = pd.DataFrame([
        {"metric": "units", "value": float(len(u)), "note": "core closing formulas whose closed ayahs hold a strict nature concept"},
        {"metric": "classes", "value": float(len(labels)), "note": ", ".join(labels)},
        {"metric": "logloss_prior", "value": base_loss, "note": "class frequencies only (in-sample)"},
        {"metric": "logloss_frame", "value": frame_loss, "note": f"formula type only, {CLOSING_FOLDS}-fold surah-grouped CV"},
        {"metric": "logloss_content", "value": content_loss, "note": "nature concepts + domains only"},
        {"metric": "logloss_frame_content", "value": both_loss, "note": "both"},
        {"metric": "accuracy_frame", "value": frame_acc, "note": ""},
        {"metric": "accuracy_content", "value": content_acc, "note": ""},
        {"metric": "accuracy_frame_content", "value": both_acc, "note": ""},
        {"metric": "content_gain_logloss", "value": gain, "note": "logloss_frame - logloss_frame_content (> 0 = content helps)"},
        {"metric": "content_gain_null_mean", "value": float(null.mean()), "note": f"{CLOSING_PERM} shuffles of content rows within formula type"},
        {"metric": "content_gain_null_p95", "value": float(np.quantile(null, 0.95)), "note": ""},
        {"metric": "content_gain_p_value", "value": float((np.sum(null >= gain) + 1) / (CLOSING_PERM + 1)), "note": "one-sided"},
    ])
    # enrichment table: concept/domain x label
    rows = []
    for kind, names, col0 in [("concept", feats_c, 0), ("domain", feats_d, len(feats_c))]:
        for j, name in enumerate(names):
            has = X_content[:, col0 + j] > 0
            for lab in labels:
                a = int(np.sum(has & (y == lab)))
                tab = [[a, int(has.sum()) - a], [int(np.sum(~has & (y == lab))), int(np.sum(~has & (y != lab)))]]
                odds, p = fisher_exact(tab)
                rows.append({"feature_kind": kind, "feature": name, "verb_root": lab, "n_with_feature": int(has.sum()),
                             "n_with_feature_and_root": a, "n_root": int(np.sum(y == lab)),
                             "lift": (a / has.sum()) / np.mean(y == lab) if has.sum() else np.nan,
                             "odds_ratio": odds, "fisher_p": p})
    enr = pd.DataFrame(rows)
    enr["fisher_q"] = bh(enr.fisher_p)
    enr = enr.sort_values(["fisher_p", "feature", "verb_root"]).reset_index(drop=True)
    return metrics, enr


# ----------------------------------------------------------------------------- D5
# Spec committed before running: docs/nature_discovery.md, section D5 (commit 3374891).
D5_SEED = SEED + 2
D5_BOOT = 2000
D5_PERM = 1000
D5_FOLDS = 5
LETTER_DROP = set("aiuo~FNK`^#_2[@.,")
CASES = ("NOM", "ACC", "GEN")
CONSTRAINTS = [("H1_short_first", "syll"), ("H2_frequent_first", "freq"),
               ("H3_masculine_first", "masc"), ("H4_singular_first", "sing")]


def syllables(lemma):
    """Vowel nuclei in a Buckwalter lemma: a, i, u and dagger alif."""
    return sum(ch in "aiu`" for ch in lemma)


def letters(lemma):
    return sum(ch not in LETTER_DROP for ch in lemma)


def tok_gender(f):
    for t in f:
        if t in ("M", "MS", "MD", "MP"):
            return "M"
        if t in ("F", "FS", "FD", "FP"):
            return "F"
    return ""


def tok_number(f):
    s = set(f)
    return "plural" if s & PLURAL else "dual" if s & DUAL else "singular"


def d5_binomials(m):
    """Adjacent N + w:CONJ N tokens in one ayah, same case, different lemmas."""
    feats = m.grammatical_features.fillna("").str.split("|").tolist()
    lem = m.lemma.fillna("").tolist()
    pos = m.part_of_speech.fillna("").tolist()
    key = list(zip(m.surah, m.ayah))
    wpos = m.word_position_in_ayah.tolist()
    case = [next((c for c in CASES if c in f), "") for f in feats]
    freq = Counter(x for x in lem if x)
    gcount = defaultdict(Counter)
    for x, f in zip(lem, feats):
        g = tok_gender(f)
        if x and g:
            gcount[x][g] += 1
    gender = {x: ("M" if c["M"] > c["F"] else "F" if c["F"] > c["M"] else "") for x, c in gcount.items()}
    nature = set(m.lemma[m.concepts.str.len() > 0])
    rows = []
    for i in range(len(m) - 1):
        j = i + 1
        if key[i] != key[j] or wpos[j] != wpos[i] + 1 or pos[i] != "N" or pos[j] != "N":
            continue
        if "w:CONJ+" not in feats[j] or not lem[i] or not lem[j] or lem[i] == lem[j]:
            continue
        if not case[i] or case[i] != case[j]:
            continue
        rows.append({"surah": key[i][0], "ayah": key[i][1], "word_first": int(wpos[i]),
                     "lemma_first": lem[i], "lemma_second": lem[j], "case": case[i],
                     "number_first": tok_number(feats[i]), "number_second": tok_number(feats[j])})
    b = pd.DataFrame(rows)
    b["type"] = [" + ".join(sorted(t)) for t in zip(b.lemma_first, b.lemma_second)]
    for side in ("first", "second"):
        L = b["lemma_" + side]
        b["syll_" + side] = L.map(syllables)
        b["letters_" + side] = L.map(letters)
        b["freq_" + side] = L.map(freq)
        b["gender_" + side] = L.map(lambda x: gender.get(x, ""))
    b["nature_pair"] = b.lemma_first.isin(nature) & b.lemma_second.isin(nature)
    return b


def d5_types(b):
    """One row per type in its majority order (ties dropped)."""
    out = []
    for t, g in b.groupby("type", sort=True):
        c = Counter(g.lemma_first)
        n = len(g)
        top, n_top = max(c.items(), key=lambda kv: (kv[1], kv[0]))
        if n_top * 2 == n:
            continue
        maj = g[g.lemma_first == top]
        r = maj.iloc[0]
        out.append({"type": t, "first": top, "second": r.lemma_second, "n_tokens": n, "n_majority": n_top,
                    "nature_pair": bool(r.nature_pair),
                    "syll_first": r.syll_first, "syll_second": r.syll_second,
                    "letters_first": r.letters_first, "letters_second": r.letters_second,
                    "freq_first": r.freq_first, "freq_second": r.freq_second,
                    "gender_first": r.gender_first, "gender_second": r.gender_second,
                    "number_first": Counter(maj.number_first).most_common(1)[0][0],
                    "number_second": Counter(maj.number_second).most_common(1)[0][0]})
    return pd.DataFrame(out)


def constraint_agree(df, kind, length="syll"):
    """+1 order agrees with the constraint, -1 goes against it, 0 constraint undecided."""
    if kind == "syll":
        return np.sign(df[length + "_second"].to_numpy() - df[length + "_first"].to_numpy())
    if kind == "freq":
        return np.sign(df.freq_first.to_numpy() - df.freq_second.to_numpy())
    if kind == "masc":
        a, b = df.gender_first.to_numpy(), df.gender_second.to_numpy()
        ok = np.isin(a, ["M", "F"]) & np.isin(b, ["M", "F"]) & (a != b)
        return np.where(ok, np.where(a == "M", 1, -1), 0)
    a, b = df.number_first.to_numpy(), df.number_second.to_numpy()
    ok = np.isin(a, ["singular", "plural"]) & np.isin(b, ["singular", "plural"]) & (a != b)
    return np.where(ok, np.where(a == "singular", 1, -1), 0)


def d5_tests(b, ty, rng):
    rows = []

    def add(subset, test, agree):
        agree = np.asarray(agree)
        k, n = int((agree > 0).sum()), int((agree != 0).sum())
        rows.append({"subset": subset, "test": test, "unit": "type", "n_decided": n, "n_agree": k,
                     "share_agree": k / n if n else np.nan,
                     "binom_p": binomtest(k, n, 0.5).pvalue if n else np.nan})

    for sub, d in [("all_nouns", ty), ("all_nouns_types_n2plus", ty[ty.n_tokens >= 2]),
                   ("nature_pairs", ty[ty.nature_pair])]:
        for name, kind in CONSTRAINTS:
            add(sub, name, constraint_agree(d, kind))
    add("all_nouns", "H1_short_first_letters", constraint_agree(ty, "syll", "letters"))
    t = pd.DataFrame(rows)
    prim = ((t.subset == "all_nouns") & t.test.isin([c[0] for c in CONSTRAINTS])).to_numpy()
    t["q_primary"] = np.nan
    t.loc[prim, "q_primary"] = bh(t.loc[prim, "binom_p"])
    t["role"] = np.where(prim, "primary", np.where(t.subset == "nature_pairs", "secondary_descriptive",
                                                   "sensitivity"))
    t["boot_ci_low"] = np.nan
    t["boot_ci_high"] = np.nan

    tarr = b.type.to_numpy()
    types = np.unique(tarr)
    idx = {x: np.flatnonzero(tarr == x) for x in types}
    draws = [np.concatenate([idx[x] for x in rng.choice(types, len(types))]) for _ in range(D5_BOOT)]
    boot = []
    for name, kind in CONSTRAINTS:
        ag = np.asarray(constraint_agree(b, kind))
        dec = ag != 0
        sims = []
        for pick in draws:
            a2 = ag[pick]
            d2 = a2 != 0
            sims.append((a2[d2] > 0).mean() if d2.any() else np.nan)
        lo, hi = np.nanpercentile(sims, [2.5, 97.5])
        boot.append({"subset": "all_nouns", "test": name, "unit": "token", "n_decided": int(dec.sum()),
                     "n_agree": int((ag[dec] > 0).sum()), "share_agree": (ag[dec] > 0).mean(),
                     "binom_p": np.nan, "q_primary": np.nan, "role": "sensitivity",
                     "boot_ci_low": lo, "boot_ci_high": hi})
    t = pd.concat([t, pd.DataFrame(boot)], ignore_index=True)
    t["decision"] = ""
    pm = t.role == "primary"
    t.loc[pm, "decision"] = np.where(t.loc[pm, "q_primary"] < 0.05,
                                     np.where(t.loc[pm, "share_agree"] > 0.5, "followed", "reversed"),
                                     "no evidence either way")
    return t


def d5_features(b, flip):
    def pick(col, a_side):
        f, s = b[col + "_first"].to_numpy(), b[col + "_second"].to_numpy()
        return np.where(flip, s, f) if a_side else np.where(flip, f, s)
    return pd.DataFrame({
        "d_syllables": pick("syll", True) - pick("syll", False),
        "d_log_freq": np.log(pick("freq", True).astype(float)) - np.log(pick("freq", False).astype(float)),
        "d_masculine": (pick("gender", True) == "M").astype(int) - (pick("gender", False) == "M").astype(int),
        "d_singular": ((pick("number", True) == "singular").astype(int)
                       - (pick("number", False) == "singular").astype(int)),
    })


def d5_ml(b, rng):
    from sklearn.metrics import roc_auc_score
    flip = rng.random(len(b)) < 0.5
    X = d5_features(b, flip)
    y = (~flip).astype(int)             # 1 = the member shown as A comes first
    groups = b.type.to_numpy()
    folds = list(GroupKFold(D5_FOLDS).split(X, y, groups))

    def cv_auc(yy):
        aucs = []
        for tr, te in folds:
            mdl = LogisticRegression(max_iter=1000).fit(X.iloc[tr], yy[tr])
            aucs.append(roc_auc_score(yy[te], mdl.predict_proba(X.iloc[te])[:, 1]))
        return float(np.mean(aucs))

    obs = cv_auc(y)
    ug, inv = np.unique(groups, return_inverse=True)
    null = np.array([cv_auc(np.where((rng.random(len(ug)) < 0.5)[inv], 1 - y, y)) for _ in range(D5_PERM)])
    full = LogisticRegression(max_iter=1000).fit(X, y)
    rows = [{"metric": "cv_auc_observed", "value": obs},
            {"metric": "cv_auc_null_mean", "value": float(null.mean())},
            {"metric": "cv_auc_null_p95", "value": float(np.percentile(null, 95))},
            {"metric": "cv_auc_perm_p", "value": (1 + int((null >= obs).sum())) / (1 + len(null))},
            {"metric": "n_tokens", "value": len(b)}, {"metric": "n_types", "value": len(ug)}]
    rows += [{"metric": "coef_" + c, "value": float(v)} for c, v in zip(X.columns, full.coef_[0])]
    rows.append({"metric": "intercept", "value": float(full.intercept_[0])})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- D6
# Spec committed before running: docs/nature_discovery.md, section D6 (commit 7b7c5e0).
D6_SEED = SEED + 3
SEMDOM = PROCESSED / "world" / "word_semantic_domains.csv"
LEMMA_SEM = PROCESSED.parent / "reference" / "binomial_lemma_semantics_v1.csv"
# Added after the run (not in the spec): blind class coding, because the WordNet classes proved noisy.
LEMMA_ANIM = PROCESSED.parent / "reference" / "binomial_lemma_animacy_v1.csv"
ANIMATE = {"noun.person", "noun.animal"}
CONCRETE = {"noun.artifact", "noun.body", "noun.food", "noun.object", "noun.location", "noun.plant",
            "noun.substance", "noun.phenomenon"}
ABSTRACT = {"noun.act", "noun.attribute", "noun.communication", "noun.state", "noun.cognition", "noun.event",
            "noun.feeling", "noun.quantity", "noun.possession", "noun.process", "noun.relation", "noun.time",
            "noun.motive", "noun.shape"}
SEM_TESTS = [("H5_animate_first", "animate"), ("H6_concrete_first", "concrete"),
             ("H7_positive_first", "valence")]
D6_POLICY = POLICY.replace("no glosses or tafsir", "D6 uses the repo's automatic WordNet class per lemma "
                           "and a blind lemma-level valence/vertical coding; no tafsir")
VERT = {"high": 1, "none": 0, "low": -1}


def d6_lemma_semantics(lemmas):
    """Majority WordNet lexname per lemma (ties: alphabetical), class, level, blind valence/vertical."""
    w = pd.read_csv(SEMDOM, usecols=["lemma", "lexname"], keep_default_na=False)
    w = w[w.lemma.isin(lemmas) & (w.lexname != "")]
    cnt = w.groupby(["lemma", "lexname"]).size().reset_index(name="n")
    cnt = cnt.sort_values(["lemma", "n", "lexname"], ascending=[True, False, True])
    top = cnt.drop_duplicates("lemma").set_index("lemma")
    code = pd.read_csv(LEMMA_SEM, keep_default_na=False).set_index("lemma")
    rows = []
    for x in sorted(lemmas):
        lx = top.lexname.get(x, "")
        cls = ("animate" if lx in ANIMATE else "concrete" if lx in CONCRETE else
               "abstract" if lx in ABSTRACT else "unclassified")
        rows.append({"lemma": x, "lexname": lx, "lexname_share": (top.n.get(x, 0) /
                     max(1, int(cnt.n[cnt.lemma == x].sum()))) if lx else np.nan,
                     "sem_class": cls, "animacy_level": {"animate": 3, "concrete": 2, "abstract": 1}.get(cls, 0),
                     "gloss_used": code.gloss_used.get(x, ""), "valence": int(code.valence.get(x, 0)),
                     "vertical": code.vertical.get(x, "none")})
    out = pd.DataFrame(rows)
    anim = pd.read_csv(LEMMA_ANIM, keep_default_na=False).set_index("lemma").sem_class
    out["sem_class_blind"] = out.lemma.map(anim).fillna("")
    out["animacy_level_blind"] = out.sem_class_blind.map({"animate": 3, "concrete": 2, "abstract": 1}).fillna(0).astype(int)
    return out


def sem_agree(df, sem, kind):
    """+1 order agrees, -1 against, 0 undecided; df has first/second lemma columns."""
    s = sem.set_index("lemma")
    a, b = df.iloc[:, 0].to_numpy(), df.iloc[:, 1].to_numpy()
    if kind in ("animate", "concrete", "animate_blind", "concrete_blind"):
        col = "animacy_level_blind" if kind.endswith("_blind") else "animacy_level"
        la, lb = s[col].reindex(a).to_numpy(), s[col].reindex(b).to_numpy()
        if kind.startswith("animate"):
            ok = ((la == 3) & np.isin(lb, [1, 2])) | ((lb == 3) & np.isin(la, [1, 2]))
        else:
            ok = ((la == 2) & (lb == 1)) | ((la == 1) & (lb == 2))
        return np.where(ok, np.sign(la - lb), 0).astype(int)
    if kind == "valence":
        return np.sign(s.valence.reindex(a).to_numpy() - s.valence.reindex(b).to_numpy()).astype(int)
    va = s.vertical.reindex(a).map(VERT).to_numpy()
    vb = s.vertical.reindex(b).map(VERT).to_numpy()
    if kind == "vertical_strict":
        return np.where(np.abs(va - vb) == 2, np.sign(va - vb), 0).astype(int)
    return np.sign(va - vb).astype(int)


def d6_tests(b, ty, sem, rng):
    rows = []

    def add(subset, test, agree, role):
        agree = np.asarray(agree)
        k, n = int((agree > 0).sum()), int((agree != 0).sum())
        rows.append({"subset": subset, "test": test, "unit": "type", "n_decided": n, "n_agree": k,
                     "share_agree": k / n if n else np.nan,
                     "binom_p": binomtest(k, n, 0.5).pvalue if n else np.nan, "role": role})

    tcols = ["first", "second"]
    for sub, d, role in [("all_nouns", ty, "primary"), ("types_under5_tokens", ty[ty.n_tokens < 5], "sensitivity"),
                         ("nature_pairs", ty[ty.nature_pair], "secondary_descriptive")]:
        for name, kind in SEM_TESTS:
            add(sub, name, sem_agree(d[tcols], sem, kind), role)
        add(sub, "H8_high_first_strict", sem_agree(d[tcols], sem, "vertical_strict"), "secondary_descriptive")
        add(sub, "H8_high_first_ordinal", sem_agree(d[tcols], sem, "vertical"), "secondary_descriptive")
    for sub, d in [("all_nouns", ty), ("types_under5_tokens", ty[ty.n_tokens < 5])]:
        add(sub, "H5_animate_first_blindclass", sem_agree(d[tcols], sem, "animate_blind"), "exploratory_recoded")
        add(sub, "H6_concrete_first_blindclass", sem_agree(d[tcols], sem, "concrete_blind"), "exploratory_recoded")
    t = pd.DataFrame(rows)
    prim = (t.role == "primary").to_numpy()
    t["q_primary"] = np.nan
    t.loc[prim, "q_primary"] = bh(t.loc[prim, "binom_p"])
    t["boot_ci_low"] = np.nan
    t["boot_ci_high"] = np.nan
    bcols = ["lemma_first", "lemma_second"]
    tarr = b.type.to_numpy()
    types = np.unique(tarr)
    idx = {x: np.flatnonzero(tarr == x) for x in types}
    draws = [np.concatenate([idx[x] for x in rng.choice(types, len(types))]) for _ in range(D5_BOOT)]
    boot = []
    for name, kind in SEM_TESTS + [("H8_high_first_strict", "vertical_strict")]:
        ag = sem_agree(b[bcols], sem, kind)
        dec = ag != 0
        sims = []
        for pick in draws:
            a2 = ag[pick]
            d2 = a2 != 0
            sims.append((a2[d2] > 0).mean() if d2.any() else np.nan)
        lo, hi = np.nanpercentile(sims, [2.5, 97.5])
        boot.append({"subset": "all_nouns", "test": name, "unit": "token", "n_decided": int(dec.sum()),
                     "n_agree": int((ag[dec] > 0).sum()), "share_agree": (ag[dec] > 0).mean(),
                     "binom_p": np.nan, "role": "sensitivity", "q_primary": np.nan,
                     "boot_ci_low": lo, "boot_ci_high": hi})
    t = pd.concat([t, pd.DataFrame(boot)], ignore_index=True)
    t["decision"] = ""
    pm = t.role == "primary"
    t.loc[pm, "decision"] = np.where(t.loc[pm, "q_primary"] < 0.05,
                                     np.where(t.loc[pm, "share_agree"] > 0.5, "followed", "reversed"),
                                     "no evidence either way")
    return t


def d6_ml(b, sem, rng):
    from sklearn.metrics import roc_auc_score
    flip = rng.random(len(b)) < 0.5
    X = d5_features(b, flip)
    s = sem.set_index("lemma")
    A = np.where(flip, b.lemma_second, b.lemma_first)
    B = np.where(flip, b.lemma_first, b.lemma_second)
    la, lb = s.animacy_level.reindex(A).to_numpy(), s.animacy_level.reindex(B).to_numpy()
    X["d_animacy"] = np.where((la > 0) & (lb > 0), la - lb, 0)
    X["d_valence"] = s.valence.reindex(A).to_numpy() - s.valence.reindex(B).to_numpy()
    X["d_vertical"] = s.vertical.reindex(A).map(VERT).to_numpy() - s.vertical.reindex(B).map(VERT).to_numpy()
    y = (~flip).astype(int)
    groups = b.type.to_numpy()
    folds = list(GroupKFold(D5_FOLDS).split(X, y, groups))
    ug, inv = np.unique(groups, return_inverse=True)
    null_flips = [(rng.random(len(ug)) < 0.5)[inv] for _ in range(D5_PERM)]
    rows = []
    for label, cols in [("form_plus_semantic", list(X.columns)),
                        ("semantic_only", ["d_animacy", "d_valence", "d_vertical"])]:
        Xs = X[cols]

        def cv_auc(yy):
            aucs = []
            for tr, te in folds:
                mdl = LogisticRegression(max_iter=1000).fit(Xs.iloc[tr], yy[tr])
                aucs.append(roc_auc_score(yy[te], mdl.predict_proba(Xs.iloc[te])[:, 1]))
            return float(np.mean(aucs))

        obs = cv_auc(y)
        null = np.array([cv_auc(np.where(f, 1 - y, y)) for f in null_flips])
        full = LogisticRegression(max_iter=1000).fit(Xs, y)
        rows += [{"model": label, "metric": "cv_auc_observed", "value": obs},
                 {"model": label, "metric": "cv_auc_null_mean", "value": float(null.mean())},
                 {"model": label, "metric": "cv_auc_null_p95", "value": float(np.percentile(null, 95))},
                 {"model": label, "metric": "cv_auc_perm_p", "value": (1 + int((null >= obs).sum())) / (1 + len(null))}]
        rows += [{"model": label, "metric": "coef_" + c, "value": float(v)} for c, v in zip(cols, full.coef_[0])]
    rows += [{"model": "all", "metric": "n_tokens", "value": len(b)}, {"model": "all", "metric": "n_types", "value": len(ug)}]
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- D7
# Spec committed before any coding: docs/nature_discovery.md, section D7 (commit 8f6c52a).
D7_SEED = SEED + 4
REF = PROCESSED.parent / "reference"
PAIR_IN = REF / "binomial_pair_relations_v1_input.csv"
PAIR_A = REF / "binomial_pair_relations_v1_coderA.csv"
PAIR_B = REF / "binomial_pair_relations_v1_coderB.csv"
PAIR_G = REF / "binomial_pair_relations_v1_guess.csv"
# Added after the v1 run (post hoc): v1 glosses leaked order through "and ..." word forms; v2 = head gloss only.
PAIR_IN2 = REF / "binomial_pair_relations_v2_clean_input.csv"
PAIR_A2 = REF / "binomial_pair_relations_v2_coderA.csv"
PAIR_B2 = REF / "binomial_pair_relations_v2_coderB.csv"
PAIR_G2 = REF / "binomial_pair_relations_v2_guess.csv"
RELATIONS = [("H9_earlier_first", "earlier"), ("H10_cause_first", "cause"), ("H11_greater_first", "greater")]
KAPPA_MIN = 0.4
D7_POLICY = POLICY.replace("no glosses or tafsir", "D7 uses blind pair-level LLM coding of English glosses "
                           "(two coders plus a Quranic-order guesser); no tafsir")


def d7_pairs(ty):
    """One row per majority-order type: coder answers mapped to the member named (first / second / neither)."""
    inp = pd.read_csv(PAIR_IN, keep_default_na=False)
    a = pd.read_csv(PAIR_A, keep_default_na=False).set_index("pair_id")
    b = pd.read_csv(PAIR_B, keep_default_na=False).set_index("pair_id")
    g = pd.read_csv(PAIR_G, keep_default_na=False).set_index("pair_id").guess
    d = ty[["type", "first", "second", "n_tokens", "n_majority", "nature_pair"]].merge(
        inp[["type", "pair_id", "lemma_A", "lemma_B"]], on="type", how="left", validate="one_to_one")
    a_first = (d.lemma_A == d["first"]).to_numpy()

    def side(x):
        x = np.asarray(x)
        return np.where(x == "neither", "neither", np.where((x == "A") == a_first, "first", "second"))

    out = d[["type", "first", "second", "n_tokens", "n_majority", "nature_pair", "pair_id"]].copy()
    for _, rel in RELATIONS:
        ca, cb = side(a[rel].reindex(d.pair_id)), side(b[rel].reindex(d.pair_id))
        out["coderA_" + rel] = ca
        out["coderB_" + rel] = cb
        out["consensus_" + rel] = np.where((ca == cb) & (ca != "neither"), ca, "undecided")
    gg = g.reindex(d.pair_id).to_numpy()
    out["guess"] = np.where(gg == "unknown", "unknown", side(gg))
    a2 = pd.read_csv(PAIR_A2, keep_default_na=False).set_index("pair_id")
    b2 = pd.read_csv(PAIR_B2, keep_default_na=False).set_index("pair_id")
    for _, rel in RELATIONS:
        ca, cb = side(a2[rel].reindex(d.pair_id)), side(b2[rel].reindex(d.pair_id))
        out["v2_consensus_" + rel] = np.where((ca == cb) & (ca != "neither"), ca, "undecided")
    g2 = pd.read_csv(PAIR_G2, keep_default_na=False).set_index("pair_id").guess.reindex(d.pair_id).to_numpy()
    out["v2_guess"] = np.where(g2 == "unknown", "unknown", side(g2))
    return out


def rel_agree(col):
    col = np.asarray(col)
    return np.where(col == "first", 1, np.where(col == "second", -1, 0))


def d7_tests(bt, pr, rng):
    from sklearn.metrics import cohen_kappa_score
    a = pd.read_csv(PAIR_A, keep_default_na=False).set_index("pair_id").sort_index()
    b = pd.read_csv(PAIR_B, keep_default_na=False).set_index("pair_id").sort_index()
    kappa = {rel: float(cohen_kappa_score(a[rel], b[rel].reindex(a.index))) for _, rel in RELATIONS}
    va = pd.read_csv(PAIR_A2, keep_default_na=False).set_index("pair_id").sort_index()
    vb = pd.read_csv(PAIR_B2, keep_default_na=False).set_index("pair_id").sort_index()
    kappa2 = {rel: float(cohen_kappa_score(va[rel], vb[rel].reindex(va.index))) for _, rel in RELATIONS}
    rows = []

    def add(subset, test, agree, role):
        agree = np.asarray(agree)
        k, n = int((agree > 0).sum()), int((agree != 0).sum())
        rows.append({"subset": subset, "test": test, "unit": "type", "coding": subset if subset.startswith("coder") else
                     "v2_clean_consensus" if subset.startswith("v2") else "consensus", "n_types": len(agree), "n_decided": n,
                     "n_agree": k, "share_agree": k / n if n else np.nan,
                     "binom_p": binomtest(k, n, 0.5).pvalue if n else np.nan, "role": role})

    subsets = [("all_types", pr, "primary"), ("single_token_types", pr[pr.n_tokens == 1], "sensitivity"),
               ("guess_unknown_types", pr[pr.guess == "unknown"], "sensitivity"),
               ("single_token_and_guess_unknown", pr[(pr.n_tokens == 1) & (pr.guess == "unknown")], "sensitivity"),
               ("nature_pairs", pr[pr.nature_pair], "secondary_descriptive")]
    for sub, d, role in subsets:
        for name, rel in RELATIONS:
            add(sub, name, rel_agree(d["consensus_" + rel]), role)
    for coder in ("coderA", "coderB"):
        for name, rel in RELATIONS:
            add(coder + "_alone", name, rel_agree(pr[coder + "_" + rel]), "sensitivity")
    for sub, d in [("v2_all_types", pr), ("v2_single_token_types", pr[pr.n_tokens == 1]),
                   ("v2_guess_unknown_types", pr[pr.v2_guess == "unknown"])]:
        for name, rel in RELATIONS:
            add(sub, name, rel_agree(d["v2_consensus_" + rel]), "exploratory_recoded")
    # any-relation score: >= 1 decided consensus relation and no conflict between relations
    m = np.column_stack([rel_agree(pr["consensus_" + rel]) for _, rel in RELATIONS])
    has = (m != 0).any(axis=1)
    conflict = (m > 0).any(axis=1) & (m < 0).any(axis=1)
    sc = np.where(has & ~conflict, np.sign(m.sum(axis=1)), 0)
    add("all_types", "any_relation_first", sc, "secondary_descriptive")
    add("single_token_types", "any_relation_first", sc[(pr.n_tokens == 1).to_numpy()], "secondary_descriptive")
    t = pd.DataFrame(rows)
    prim = (t.role == "primary").to_numpy()
    t["q_primary"] = np.nan
    t.loc[prim, "q_primary"] = bh(t.loc[prim, "binom_p"])
    t["boot_ci_low"] = np.nan
    t["boot_ci_high"] = np.nan

    # token level: each token agrees if its first lemma is the member the consensus names
    member = {}
    for _, rel in RELATIONS:
        c = pr["consensus_" + rel].to_numpy()
        member[rel] = dict(zip(pr.type, np.where(c == "first", pr["first"], np.where(c == "second", pr["second"], ""))))
    tarr = bt.type.to_numpy()
    types = np.unique(tarr)
    idx = {x: np.flatnonzero(tarr == x) for x in types}
    draws = [np.concatenate([idx[x] for x in rng.choice(types, len(types))]) for _ in range(D5_BOOT)]
    boot = []
    for name, rel in RELATIONS:
        mem = np.array([member[rel].get(x, "") for x in tarr], dtype=object)
        ag = np.where(mem == "", 0, np.where(bt.lemma_first.to_numpy() == mem, 1, -1))
        dec = ag != 0
        sims = []
        for pick in draws:
            a2 = ag[pick]
            d2 = a2 != 0
            sims.append((a2[d2] > 0).mean() if d2.any() else np.nan)
        lo, hi = np.nanpercentile(sims, [2.5, 97.5])
        boot.append({"subset": "all_types", "test": name, "unit": "token", "coding": "consensus",
                     "n_types": len(tarr), "n_decided": int(dec.sum()), "n_agree": int((ag[dec] > 0).sum()),
                     "share_agree": (ag[dec] > 0).mean() if dec.any() else np.nan, "binom_p": np.nan,
                     "role": "sensitivity", "q_primary": np.nan, "boot_ci_low": lo, "boot_ci_high": hi})
    t = pd.concat([t, pd.DataFrame(boot)], ignore_index=True)
    t["kappa_AB"] = t.test.map({n: kappa[r] for n, r in RELATIONS})
    v2 = t.coding == "v2_clean_consensus"
    t.loc[v2, "kappa_AB"] = t.loc[v2, "test"].map({n: kappa2[r] for n, r in RELATIONS})
    t["reliability"] = np.where(t.kappa_AB.isna(), "", np.where(t.kappa_AB < KAPPA_MIN, "unreliable (kappa < 0.4)", "ok"))
    t["decision"] = ""
    pm = t.role == "primary"
    t.loc[pm, "decision"] = np.where(t.loc[pm, "q_primary"] < 0.05,
                                     np.where(t.loc[pm, "share_agree"] > 0.5, "followed", "reversed"),
                                     "no evidence either way")

    # metrics: reliability, leakage probe, coverage
    mt = []
    for _, rel in RELATIONS:
        agree = float((a[rel] == b[rel].reindex(a.index)).mean())
        mt += [{"metric": "kappa_AB", "subset": rel, "value": kappa[rel], "n": len(a)},
               {"metric": "raw_agreement_AB", "subset": rel, "value": agree, "n": len(a)},
               {"metric": "consensus_decided", "subset": rel,
                "value": int((pr["consensus_" + rel] != "undecided").sum()), "n": len(pr)}]
    for _, rel in RELATIONS:
        mt += [{"metric": "v2_kappa_AB", "subset": rel, "value": kappa2[rel], "n": len(va)},
               {"metric": "v2_consensus_decided", "subset": rel,
                "value": int((pr["v2_consensus_" + rel] != "undecided").sum()), "n": len(pr)},
               {"metric": "v1_v2_consensus_same_member", "subset": rel,
                "value": int(((pr["consensus_" + rel] == pr["v2_consensus_" + rel]) &
                              (pr["consensus_" + rel] != "undecided")).sum()),
                "n": int((pr["consensus_" + rel] != "undecided").sum())}]
    for pre, gcol in (("", "guess"), ("v2_", "v2_guess")):
        for sub, d in [("all_types", pr), ("single_token_types", pr[pr.n_tokens == 1]),
                       ("types_5plus_tokens", pr[pr.n_tokens >= 5])]:
            ans = d[d[gcol] != "unknown"]
            k = int((ans[gcol] == "first").sum())
            mt += [{"metric": pre + "guess_answered", "subset": sub, "value": len(ans), "n": len(d)},
                   {"metric": pre + "guess_accuracy", "subset": sub, "value": k / len(ans) if len(ans) else np.nan, "n": len(ans)},
                   {"metric": pre + "guess_accuracy_binom_p", "subset": sub,
                    "value": binomtest(k, len(ans), 0.5).pvalue if len(ans) else np.nan, "n": len(ans)}]
    mt += [{"metric": "types_with_any_decided_relation", "subset": "all_types", "value": int(has.sum()), "n": len(pr)},
           {"metric": "types_with_conflicting_relations", "subset": "all_types", "value": int(conflict.sum()), "n": len(pr)}]
    return t, pd.DataFrame(mt)


# Human replication sheet (D7h). Drawn after the D7 run; the spec for scoring it is in
# docs/nature_discovery.md, section D7h, committed with the sheet before any human coding.
D7H_SEED = SEED + 5
D7H_HUMAN = ["earlier", "cause", "greater", "recognise", "notes"]


def d7_human_sheet(pr):
    """Every type with a decided relation in v1 or v2, plus as many random undecided types as
    controls. Head glosses only; rows shuffled and A/B redrawn, so the sheet shows neither the
    Quranic order nor which pairs the LLM coders decided."""
    rng = np.random.default_rng(D7H_SEED)
    rels = [r for _, r in RELATIONS]
    p = pr.sort_values("pair_id").reset_index(drop=True)
    dec = ((p[["consensus_" + r for r in rels]] != "undecided").any(axis=1) |
           (p[["v2_consensus_" + r for r in rels]] != "undecided").any(axis=1)).to_numpy()
    ctrl = rng.choice(np.flatnonzero(~dec), size=int(dec.sum()), replace=False)
    pick = np.sort(np.concatenate([np.flatnonzero(dec), ctrl]))
    d = p.iloc[pick].reset_index(drop=True)
    d["set"] = np.where(dec[pick], "llm_decided", "control")
    gl = pd.read_csv(PAIR_IN2, keep_default_na=False).set_index("pair_id")
    swap = rng.random(len(d)) < 0.5
    ga, gb = gl.gloss_A.reindex(d.pair_id).to_numpy(), gl.gloss_B.reindex(d.pair_id).to_numpy()
    d["word_A"] = np.where(swap, gb, ga)
    d["word_B"] = np.where(swap, ga, gb)
    d["a_is_input_A"] = ~swap
    d = d.iloc[rng.permutation(len(d))].reset_index(drop=True)
    d["review_id"] = [f"RP{i + 1:03d}" for i in range(len(d))]
    sheet = d[["review_id", "word_A", "word_B"]].copy()
    for c in D7H_HUMAN:
        sheet[c] = ""
    key = d[["review_id", "pair_id", "set", "a_is_input_A"]].copy()
    return sheet, key


# ----------------------------------------------------------------------------- writing
DESC = {
    "binomial_tokens": {
        "surah": "Surah", "ayah": "Ayah", "word_first": "Word position of the first noun",
        "lemma_first": "QAC lemma of the first noun (Buckwalter)", "lemma_second": "QAC lemma of the second noun (w:CONJ prefix)",
        "case": "Shared case (NOM / ACC / GEN)", "number_first": "Number of the first noun token (singular / dual / plural)",
        "number_second": "Number of the second noun token", "type": "Unordered lemma pair",
        "syll_first": "Syllables (a, i, u, dagger alif) in the first lemma", "syll_second": "Syllables in the second lemma",
        "letters_first": "Letters in the first lemma (diacritics removed)", "letters_second": "Letters in the second lemma",
        "freq_first": "Corpus token count of the first lemma", "freq_second": "Corpus token count of the second lemma",
        "gender_first": "Majority M/F tag of the first lemma (blank if tied or none)", "gender_second": "Majority M/F tag of the second lemma",
        "nature_pair": "Both lemmas are in the strict nature lexicon"},
    "binomial_types": {
        "type": "Unordered lemma pair", "first": "Lemma first in the majority order", "second": "Lemma second in the majority order",
        "n_tokens": "Tokens of the type (both orders)", "n_majority": "Tokens in the majority order",
        "nature_pair": "Both lemmas are in the strict nature lexicon",
        "syll_first": "Syllables of the first lemma", "syll_second": "Syllables of the second lemma",
        "letters_first": "Letters of the first lemma", "letters_second": "Letters of the second lemma",
        "freq_first": "Corpus count of the first lemma", "freq_second": "Corpus count of the second lemma",
        "gender_first": "Majority gender of the first lemma", "gender_second": "Majority gender of the second lemma",
        "number_first": "Majority number of the first member in majority-order tokens",
        "number_second": "Majority number of the second member in majority-order tokens"},
    "binomial_lemma_semantics": {
        "lemma": "QAC noun lemma in a D5 binomial", "lexname": "Majority WordNet lexicographer class over the lemma's tokens",
        "lexname_share": "Share of the lemma's classified tokens with that class", "sem_class": "animate, concrete, abstract or unclassified (D6 spec)",
        "animacy_level": "3 animate, 2 concrete, 1 abstract, 0 unclassified", "gloss_used": "Blind coder's short gloss",
        "valence": "Blind coding: +1 positive, 0 neutral, -1 negative", "vertical": "Blind coding: high, low or none",
        "sem_class_blind": "Second blind coding of animate / concrete / abstract (added after the run)",
        "animacy_level_blind": "3 animate, 2 concrete, 1 abstract from sem_class_blind"},
    "binomial_semantic_tests": {
        "subset": "all_nouns, types_under5_tokens or nature_pairs", "test": "Semantic constraint tested",
        "unit": "type (one per type, majority order) or token", "n_decided": "Units where the constraint tells the members apart",
        "n_agree": "Units whose order agrees with the constraint", "share_agree": "n_agree / n_decided",
        "binom_p": "Two-sided exact binomial p vs 0.5 (type unit only)", "q_primary": "BH q over the three primary tests (H5-H7)",
        "role": "primary, sensitivity, secondary_descriptive or exploratory_recoded (blind classes, added after the run)", "boot_ci_low": "Token unit: 2.5 % bootstrap (types resampled)",
        "boot_ci_high": "Token unit: 97.5 % bootstrap (types resampled)", "decision": "Primary rows: followed / reversed / no evidence either way"},
    "binomial_pair_relations": {
        "type": "Unordered lemma pair", "first": "Lemma first in the majority order", "second": "Lemma second in the majority order",
        "n_tokens": "Tokens of the type (both orders)", "n_majority": "Tokens in the majority order",
        "nature_pair": "Both lemmas are in the strict nature lexicon", "pair_id": "Row id in the blind coding input",
        "coderA_earlier": "Coder A: member that comes earlier (first / second in majority order, or neither)",
        "coderB_earlier": "Coder B: member that comes earlier", "consensus_earlier": "Member both coders name, else undecided",
        "coderA_cause": "Coder A: member that causes or is the source of the other", "coderB_cause": "Coder B: causing member",
        "consensus_cause": "Member both coders name, else undecided",
        "coderA_greater": "Coder A: member greater in rank, power, size or scope", "coderB_greater": "Coder B: greater member",
        "consensus_greater": "Member both coders name, else undecided",
        "guess": "Coder G's guess of the Quranic first member (first / second in majority order, or unknown)",
        "v2_consensus_earlier": "v2 clean recheck (head gloss only, added after the run): consensus member, else undecided",
        "v2_consensus_cause": "v2 clean recheck: consensus causing member", "v2_consensus_greater": "v2 clean recheck: consensus greater member",
        "v2_guess": "v2 guesser G2 on head glosses: first / second / unknown"},
    "binomial_relation_tests": {
        "subset": "all_types, single_token_types, guess_unknown_types, single_token_and_guess_unknown, nature_pairs, coderA_alone, coderB_alone, or v2_* (clean recheck)",
        "test": "Relation tested (H9-H11) or any_relation_first", "unit": "type (majority order) or token",
        "coding": "consensus of coders A and B, one coder alone, or v2_clean_consensus (head-gloss recheck, added after the run)", "n_types": "Units in the subset",
        "n_decided": "Units where the relation names a member", "n_agree": "Units whose order puts that member first",
        "share_agree": "n_agree / n_decided", "binom_p": "Two-sided exact binomial p vs 0.5 (type unit only)",
        "role": "primary, sensitivity, secondary_descriptive or exploratory_recoded (v2, added after the run)", "q_primary": "BH q over the three primary tests (H9-H11)",
        "boot_ci_low": "Token unit: 2.5 % bootstrap (types resampled)", "boot_ci_high": "Token unit: 97.5 % bootstrap",
        "kappa_AB": "Cohen's kappa between coders A and B for the relation (three classes)",
        "reliability": "unreliable when kappa < 0.4 (spec rule)", "decision": "Primary rows: followed / reversed / no evidence either way"},
    "binomial_relation_metrics": {"metric": "Metric name", "subset": "Relation or subset of types",
                                  "value": "Value", "n": "Units the value is computed on"},
    "binomial_semantic_ml": {"model": "form_plus_semantic (spec) or semantic_only (added, descriptive)",
                             "metric": "Metric name", "value": "Value"},
    "binomial_tests": {
        "subset": "all_nouns, all_nouns_types_n2plus or nature_pairs", "test": "Constraint tested",
        "unit": "type (one per type, majority order) or token", "n_decided": "Units where the constraint tells the members apart",
        "n_agree": "Units whose order agrees with the constraint", "share_agree": "n_agree / n_decided",
        "binom_p": "Two-sided exact binomial p vs 0.5 (type unit only)", "q_primary": "BH q over the four primary tests",
        "role": "primary, sensitivity or secondary_descriptive", "boot_ci_low": "Token unit: 2.5 % bootstrap (types resampled)",
        "boot_ci_high": "Token unit: 97.5 % bootstrap (types resampled)", "decision": "Primary rows: followed / reversed / no evidence either way"},
    "pair_order": {
        "usual_first": "Concept id that comes first in most co-occurrences", "usual_second": "The other concept id",
        "domain_first": "Lexicon domain of usual_first", "domain_second": "Lexicon domain of usual_second",
        "n_ayahs": "Ayahs holding both concepts", "n_usual_order": "Ayahs where usual_first is mentioned first",
        "n_reversed": "Ayahs where usual_second is mentioned first", "share_usual_order": "n_usual_order / n_ayahs",
        "binom_p": "Two-sided binomial p against 0.5 (ayahs treated as independent; stock phrases repeat)",
        "n_surahs_usual": "Surahs where the usual order is in the majority",
        "n_surahs_reversed": "Surahs where the reversed order is in the majority",
        "n_surahs_tied": "Surahs with equal counts", "surah_sign_p": "Two-sided sign test over surahs (ties dropped)",
        "binom_q": "Benjamini-Hochberg q of binom_p over the pairs listed", "surah_sign_q": "BH q of surah_sign_p"},
    "ranking": {"rank": "Rank by Bradley-Terry strength (1 = tends to be mentioned first)", "concept": "Concept id",
                "domain": "Lexicon domain", "bt_log_strength": "log Bradley-Terry strength (geometric mean 0)",
                "n_partners": "Concepts it is paired with (pairs with >= 3 co-occurrences)",
                "n_instances": "Ordered pair instances it takes part in", "share_first": "Share of those where it comes first",
                "well_supported": "n_instances >= 20 and n_partners >= 3 (strength of the others rests on few ayahs)"},
    "voice_lemma": {"lemma": "QAC verb lemma (Buckwalter)", "verb_class": "A4 proposed class", "n_1P": "Active 1P tokens",
                    "n_3MS": "Active 3MS tokens", "share_1P": "n_1P / (n_1P + n_3MS)",
                    "binom_p": "Two-sided binomial p against overall_share_1P", "binom_q": "BH q over listed lemmas",
                    "overall_share_1P": "1P share over all active 1P/3MS action verbs",
                    "n_after_relative": "Tokens right after a relative pronoun (alladhi, man ...), where 3rd person is forced",
                    "share_1P_not_after_relative": "1P share with those tokens dropped (sensitivity)",
                    "binom_p_not_after_relative": "Two-sided binomial p of the sensitivity share against the overall 1P share "
                                                  "with after-relative tokens dropped",
                    "binom_q_not_after_relative": "BH q of binom_p_not_after_relative"},
    "above_below": {"heavens_concept": "Concept of domain cosmology_astronomy", "terrestrial_concept":
                    "Concept of domain earth_science, botany or zoology", "n_ayahs": "Ayahs holding both",
                    "n_heavens_first": "Ayahs where the heavens concept comes first",
                    "share_heavens_first": "n_heavens_first / n_ayahs"},
    "above_below_tests": {"subset": "Pairs included", "pairs": "Pairs", "pairs_heavens_first": "Pairs with heavens first in the majority",
                          "pairs_terrestrial_first": "Pairs with the terrestrial concept first in the majority",
                          "pairs_tied": "Tied pairs", "pair_sign_p": "Two-sided sign test over pairs (ties dropped)",
                          "instances": "Ayah instances summed over pairs", "instances_heavens_first": "Instances with heavens first",
                          "instance_binom_p": "Two-sided binomial p over instances (not independent)", "status": "Planning status"},
    "replication": {"feature": "Address feature tested", "pairs": "Pairs used (sky/earth excluded, >= 1 reversal)",
                    "instances": "Ordered pair instances", "distinct_ayahs": "Distinct ayahs behind them",
                    "reversed_instances": "Instances in the less usual order", "reversed_with": "Reversed instances with the feature",
                    "usual_instances": "Instances in the usual order", "usual_with": "Usual instances with the feature",
                    "cmh_odds_ratio": "Mantel-Haenszel common odds ratio, stratified by pair",
                    "null_median": "Median odds ratio over within-pair label shuffles (finite values)",
                    "perm_p_one_sided": "Share of shuffles with an odds ratio >= observed, (k+1)/(N+1)",
                    "status": "Planning status"},
    "narrative": {"subset": "Tokens included", "lemmas": "Lemma strata (both persons and both narrative states)",
                  "tokens": "Verb tokens in those strata", "narrative_tokens": "Tokens in narrative ayahs",
                  "share_1P_narrative": "Pooled 1P share in narrative ayahs", "share_1P_not_narrative": "Pooled 1P share elsewhere",
                  "cmh_odds_ratio": "Mantel-Haenszel odds ratio (1P vs narrative), stratified by lemma",
                  "null_median": "Median odds ratio over within-lemma shuffles of the narrative label",
                  "perm_p_one_sided": "(k+1)/(N+1), shuffles with odds ratio >= observed", "status": "Planning status"},
    "voice_profile": {"verb_class": "A4 proposed verb class", "n_1P": "Active 1P tokens", "n_3MS": "Active 3MS tokens",
                      "share_1P": "n_1P / (n_1P + n_3MS)", "n_1P_nature": "1P tokens in nature ayahs",
                      "n_3MS_nature": "3MS tokens in nature ayahs", "share_1P_nature": "1P share in nature ayahs",
                      "top_lemmas_1P": "Most frequent 1P lemmas (QAC Buckwalter) with counts"},
    "metric": {"metric": "Metric name", "value": "Value", "note": "How it was computed"},
    "earth_sky": {"surah": "Surah", "ayah": "Ayah", "order": "earth_first or sky_first (first mention)",
                  "has_second_person": "A word in the ayah carries a 2nd-person verb or pronoun (QAC features)",
                  "has_lakum": "The ayah holds the preposition l(i)- with a 2MP pronoun ('for you')",
                  "text": "Tanzil Uthmani text of the ayah"},
    "earth_sky_tests": {"feature": "Feature tested", "earth_first_with": "Earth-first ayahs with the feature",
                        "earth_first_n": "Earth-first ayahs", "sky_first_with": "Sky-first ayahs with the feature",
                        "sky_first_n": "Sky-first ayahs", "share_earth_first": "Share among earth-first",
                        "share_sky_first": "Share among sky-first", "odds_ratio": "Fisher odds ratio",
                        "fisher_p": "Two-sided Fisher exact p", "status": "Whether the test was planned"},
    "voice_transitions": {"surah": "Surah", "ayah": "Ayah", "word_from": "Word position of the first verb",
                          "word_to": "Word position of the next action verb", "person_from": "Person of the first verb (1P/3MS)",
                          "person_to": "Person of the next verb", "lemma_from": "QAC lemma of the first verb",
                          "lemma_to": "QAC lemma of the next verb", "class_from": "A4 proposed class of the first verb",
                          "class_to": "A4 proposed class of the next verb", "is_switch": "person_from != person_to",
                          "nature_ayah": "The ayah holds a strict nature concept"},
    "tests": {"test": "Test name", "observed": "Observed value", "comparison": "Null mean or comparison value",
              "statistic": "Test statistic (see note)", "p_value": "p value (see note for sidedness)",
              "n": "Units in the test", "note": "Definition"},
    "number_tone": {"lemma": "QAC noun lemma", "concept": "Strict concept id", "cue_variant": "Cue list and context window",
                    "n_singular": "Singular tokens", "singular_punish": "Singular tokens with a punishment cue in context",
                    "singular_bless": "Singular tokens with a blessing cue in context", "n_plural": "Plural tokens",
                    "plural_punish": "Plural tokens with a punishment cue", "plural_bless": "Plural tokens with a blessing cue",
                    "punish_odds_sing_vs_plur": "Fisher odds ratio, punishment cue, singular vs plural",
                    "punish_fisher_p": "Two-sided Fisher p", "bless_odds_sing_vs_plur": "Fisher odds ratio, blessing cue",
                    "bless_fisher_p": "Two-sided Fisher p", "punish_fisher_q": "BH q within cue variant",
                    "bless_fisher_q": "BH q within cue variant"},
    "wind": {"surah": "Surah", "ayah": "Ayah", "word": "Word position", "number": "singular / plural (QAC)",
             "punish_cue_task2": "Ayah has a Task 2 punishment cue", "bless_cue_task2": "Ayah has a Task 2 blessing cue",
             "punish_cue_ext": "Ayah has an extended punishment cue", "bless_cue_ext": "Ayah has an extended blessing cue",
             "text": "Tanzil Uthmani text"},
    "enrichment": {"feature_kind": "concept or domain", "feature": "Concept id or domain",
                   "verb_root": "Closing verb root (rare roots pooled as other)", "n_with_feature": "Units with the feature",
                   "n_with_feature_and_root": "Units with the feature and this root", "n_root": "Units with this root",
                   "lift": "P(root | feature) / P(root)", "odds_ratio": "Fisher odds ratio", "fisher_p": "Two-sided Fisher p",
                   "fisher_q": "BH q over the whole table"},
}


def write(df, name, keys, desc_key, inputs, extra=None, policy=None):
    out = OUT / name
    df.to_csv(out, index=False, float_format="%.10g")
    desc = dict(DESC["voice_transitions" if desc_key == "voice_switches" else desc_key])
    if "text" in df.columns and "text" not in desc:
        desc["text"] = "Tanzil Uthmani text of the ayah"
    write_manifest(out, df, BUILDER, inputs, keys, desc, policy or POLICY,
                   extra={**STATUS, "parameters": PARAMS, **(extra or {})})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    texts = load_text()
    m, domain = load_words()
    seqs = ayah_concept_sequences(m)
    base = [MORPH, LEX, TEXT]

    po = d1_pair_order(seqs, domain)
    write(po, "pair_order.csv", ["usual_first", "usual_second"], "pair_order", base)
    write(d1_order_null(seqs, rng), "order_linearity.csv", ["metric"], "metric", base)
    es = d1_earth_sky(seqs, m, texts)
    write(es, "earth_sky_ayahs.csv", ["surah", "ayah"], "earth_sky", base)
    write(d1_earth_sky_tests(es), "earth_sky_tests.csv", ["feature"], "earth_sky_tests", base)
    write(d1_replication(seqs, m, po, rng), "earth_sky_replication.csv", ["feature"], "replication", base)
    rank = d1_ranking(seqs, domain)
    write(rank, "order_ranking.csv", ["concept"], "ranking", base)
    ab = d1_above_below(seqs, domain)
    write(ab, "above_below_pairs.csv", ["heavens_concept", "terrestrial_concept"], "above_below", base)
    write(d1_above_below_tests(ab), "above_below_tests.csv", ["subset"], "above_below_tests", base)

    t, sw, vt, prof, lem = d2_voice(m, seqs, texts, rng)
    write(t, "voice_transitions.csv", ["surah", "ayah", "word_from"], "voice_transitions", base + [VERB_CLASSES])
    write(sw, "voice_switches.csv", ["surah", "ayah", "word_from"], "voice_switches", base + [VERB_CLASSES])
    write(vt, "voice_tests.csv", ["test"], "tests", base + [VERB_CLASSES])
    write(prof, "voice_class_profile.csv", ["verb_class"], "voice_profile", base + [VERB_CLASSES])
    write(lem, "voice_lemma_profile.csv", ["lemma"], "voice_lemma", base + [VERB_CLASSES])
    write(d2b_narrative(m, rng), "voice_narrative_test.csv", ["subset"], "narrative", base + [VERB_CLASSES])

    review = OUT.parents[2] / "docs/review/voice_referent_sample.csv"
    rs = write_frozen_sample(review, referent_sample(m, texts, np.random.default_rng(SEED + 1)),
                             ["surah", "ayah", "word", "lemma"], REFERENT_HUMAN)
    write_manifest(review, rs, BUILDER, base, ["review_id"], {
        "review_id": "Row id", "surah": "Surah", "ayah": "Ayah", "word": "Word position of the 3MS verb",
        "lemma": "QAC verb lemma (Buckwalter)", "after_relative": "Verb follows a relative pronoun",
        "text": "Tanzil Uthmani text of the ayah",
        "referent_is_god": "HUMAN: yes / no / unclear: is the subject of this 3MS verb God?",
        "referent_if_not": "HUMAN: who or what the subject is, if not God", "notes": "HUMAN: free notes"},
        POLICY, extra={**STATUS, "note": "review sheet; human columns blank until labelled; frozen once written",
                       "parameters": {"lemmas": REFERENT_LEMMAS, "per_lemma": REFERENT_PER_LEMMA, "seed": SEED + 1}})

    nt, wind = d3_number_tone(m, texts)
    write(nt, "number_tone.csv", ["lemma", "cue_variant"], "number_tone", base)
    write(wind, "wind_cases.csv", ["surah", "ayah", "word"], "wind", base)

    cm, enr = d4_closing(seqs, domain, rng)
    write(cm, "closing_content_model.csv", ["metric"], "metric", base + [CLOSING])
    write(enr, "closing_content_enrichment.csv", ["feature_kind", "feature", "verb_root"], "enrichment",
          base + [CLOSING])

    d5_rng = np.random.default_rng(D5_SEED)
    d5x = {"d5_parameters": {"seed": D5_SEED, "bootstrap": D5_BOOT, "perm": D5_PERM, "folds": D5_FOLDS,
                             "spec_commit": "3374891"}}
    bt = d5_binomials(m)
    ty = d5_types(bt)
    write(bt, "binomial_tokens.csv", ["surah", "ayah", "word_first"], "binomial_tokens", base, d5x)
    write(ty, "binomial_types.csv", ["type"], "binomial_types", base, d5x)
    bts = d5_tests(bt, ty, d5_rng)
    write(bts, "binomial_tests.csv", ["subset", "test", "unit"], "binomial_tests", base, d5x)
    bml = d5_ml(bt, d5_rng)
    write(bml, "binomial_ml.csv", ["metric"], "metric", base, d5x)

    d6_rng = np.random.default_rng(D6_SEED)
    d6x = {"d6_parameters": {"seed": D6_SEED, "bootstrap": D5_BOOT, "perm": D5_PERM, "folds": D5_FOLDS,
                             "spec_commit": "7b7c5e0"}}
    sem = d6_lemma_semantics(set(bt.lemma_first) | set(bt.lemma_second))
    d6in = base + [SEMDOM, LEMMA_SEM, LEMMA_ANIM]
    write(sem, "binomial_lemma_semantics.csv", ["lemma"], "binomial_lemma_semantics", d6in, d6x, D6_POLICY)
    s6 = d6_tests(bt, ty, sem, d6_rng)
    write(s6, "binomial_semantic_tests.csv", ["subset", "test", "unit"], "binomial_semantic_tests", d6in, d6x, D6_POLICY)
    m6 = d6_ml(bt, sem, d6_rng)
    write(m6, "binomial_semantic_ml.csv", ["model", "metric"], "binomial_semantic_ml", d6in, d6x, D6_POLICY)

    d7_rng = np.random.default_rng(D7_SEED)
    d7x = {"d7_parameters": {"seed": D7_SEED, "bootstrap": D5_BOOT, "kappa_min": KAPPA_MIN, "spec_commit": "8f6c52a"}}
    d7in = base + [PAIR_IN, PAIR_A, PAIR_B, PAIR_G, PAIR_IN2, PAIR_A2, PAIR_B2, PAIR_G2]
    pr = d7_pairs(ty)
    write(pr, "binomial_pair_relations.csv", ["type"], "binomial_pair_relations", d7in, d7x, D7_POLICY)
    t7, mt7 = d7_tests(bt, pr, d7_rng)
    write(t7, "binomial_relation_tests.csv", ["subset", "test", "unit"], "binomial_relation_tests", d7in, d7x, D7_POLICY)
    write(mt7, "binomial_relation_metrics.csv", ["metric", "subset"], "binomial_relation_metrics", d7in, d7x, D7_POLICY)
    sheet_p = OUT.parents[2] / "docs/review/d7_pair_relations_human.csv"
    key_p = OUT.parents[2] / "docs/review/d7_pair_relations_human_key.csv"
    hs, hk = d7_human_sheet(pr)
    hs = write_frozen_sample(sheet_p, hs, ["word_A", "word_B"], D7H_HUMAN)
    hk = write_frozen_sample(key_p, hk, ["pair_id", "set", "a_is_input_A"], [])
    hpar = {**STATUS, "note": "D7h human coding sheet; human columns blank until coded; frozen once written",
            "parameters": {"seed": D7H_SEED, "spec": "docs/nature_discovery.md section D7h"}}
    write_manifest(sheet_p, hs, BUILDER, d7in, ["review_id"], {
        "review_id": "Row id (RP001...)", "word_A": "English meaning of the first word shown",
        "word_B": "English meaning of the second word shown",
        "earlier": "HUMAN: A, B or neither: which typically comes first in time or in a sequence",
        "cause": "HUMAN: A, B or neither: which typically causes or is the source of the other",
        "greater": "HUMAN: A, B or neither: which is clearly greater in rank, power, size or scope",
        "recognise": "HUMAN: yes / no: do you recognise this pair as a phrase from a text you know",
        "notes": "HUMAN: free notes"}, D7_POLICY, extra=hpar)
    write_manifest(key_p, hk, BUILDER, d7in, ["review_id"], {
        "review_id": "Row id in the human sheet", "pair_id": "pair_id in the D7 coding inputs",
        "set": "llm_decided (a relation decided in v1 or v2) or control (random undecided type)",
        "a_is_input_A": "True if word_A is the coding input's A member"}, D7_POLICY, extra=hpar)

    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_colwidth", 60)
    print(po.head(25).to_string())
    print(pd.read_csv(OUT / "order_linearity.csv").to_string())
    print(pd.read_csv(OUT / "earth_sky_tests.csv").drop(columns="status").to_string())
    print(vt.drop(columns="note").to_string())
    print(prof.to_string())
    print(lem.to_string())
    print(rank[rank.well_supported].to_string())
    print(pd.read_csv(OUT / "above_below_tests.csv").drop(columns="status").to_string())
    print(nt[nt.cue_variant == "task2_cues_ayah"].drop(columns="cue_variant").to_string())
    print(cm.to_string())
    print(enr.head(15).to_string())
    print(bts.to_string())
    print(bml.to_string())
    print(sem.sem_class.value_counts().to_string())
    print(s6.to_string())
    print(m6.to_string())
    print(t7.to_string())
    print(mt7.to_string())


if __name__ == "__main__":
    main()
