"""D8 (EXPLORATORY, Q2): does the same verb lean toward the imperfect near nature words?

Implements exactly the spec in docs/nature_discovery.md, section D8, committed (a741477)
before this code was written or run.

Units: every verb token (first QAC stem with POS V in a word), aspect PERF or IMPF. A token is
"near nature" when another word of the same ayah within +-WINDOW positions is a strict nature
mention (data/processed/natural_world_mentions.csv). Statistic: CMH common odds ratio of IMPF,
near vs far, stratified by lemma; p from shuffling near/far labels within lemma (two-sided);
surah-bootstrap CI as robustness.

No revelation period or order, no data/restricted/, no glosses or tafsir are read. Reruns are
byte-identical (seed 20261216).

Run: python -m src.exploratory.verb_aspect
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.atlas.common import EXPLORATORY, PROCESSED, write_manifest

MORPH = PROCESSED / "morphology_word_dataset.csv"
MENTIONS = PROCESSED / "natural_world_mentions.csv"
VERB_CLASSES = EXPLORATORY / "verb_classes" / "verb_class_candidates.csv"
OUT = EXPLORATORY / "verb_aspect"
BUILDER = "src/exploratory/verb_aspect.py"
SEED = 20261216
N_PERM = 10000
N_PERM_DESC = 2000   # descriptive per-class tests
N_BOOT = 2000
WINDOW = 5
SHIFT_MIN = 10       # tokens on each side for the lemma-shift table
POLICY = ("Exploratory within-lemma comparison of verb aspect near and far from strict nature "
          "mentions, QAC v0.4. No revelation period or order, no access-limited data, no glosses "
          "or tafsir. Observations about the text, not evidence of origin. Not a finding.")
STATUS = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)",
          "spec_commit": "a741477"}
PARAMS = {"seed": SEED, "n_perm": N_PERM, "n_perm_descriptive": N_PERM_DESC, "n_boot": N_BOOT,
          "window": WINDOW, "shift_min": SHIFT_MIN}


# ----------------------------------------------------------------------------- tokens
def _stem_verb(raw: str):
    for seg in str(raw).split(" || "):
        t = seg.split("|")
        if t[0] == "STEM" and "POS:V" in t:
            return t[1:]
    return None


def verb_tokens() -> pd.DataFrame:
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "lemma",
                                    "part_of_speech", "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].reset_index(drop=True)
    # Narrative cue, unchanged from Task 2 / D2b.
    m["_pn"] = (m.part_of_speech == "PN") & (m.lemma != "{ll~ah")
    m["_idh"] = m.lemma == "<i*"
    narr = m.groupby(["surah", "ayah"])[["_pn", "_idh"]].any()
    narr = (narr._pn | narr._idh).to_dict()

    men = pd.read_csv(MENTIONS, usecols=["surah", "ayah", "word_position_in_ayah"])
    men_pos: dict = {}
    for s, a, p in men.drop_duplicates().itertuples(index=False):
        men_pos.setdefault((s, a), []).append(p)
    men_set = set(zip(men.surah, men.ayah, men.word_position_in_ayah))

    rows = []
    for s, a, pos, raw in zip(m.surah, m.ayah, m.word_position_in_ayah, m.raw_morphology_analysis):
        t = _stem_verb(raw)
        if t is None:
            continue
        aspect = next((x for x in ("PERF", "IMPF", "IMPV") if x in t), "")
        lemma = next((x[4:] for x in t if x.startswith("LEM:")), "")
        mood = next((x[5:] for x in t if x.startswith("MOOD:")), "IND" if aspect == "IMPF" else "")
        pgn = next((x for x in t if x and x[0] in "123" and len(x) <= 3), "")
        others = [p for p in men_pos.get((s, a), []) if p != pos]
        d = min((abs(p - pos) for p in others), default=None)
        rows.append({"surah": s, "ayah": a, "pos": pos, "lemma": lemma, "aspect": aspect,
                     "mood": mood, "passive": "PASS" in t, "person": pgn[:1],
                     "dist": d if d is not None else 10**6,
                     "ayah_has_other_mention": bool(others),
                     "is_mention": (s, a, pos) in men_set,
                     "narrative": bool(narr[(s, a)])})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- statistics
def _tables(strata, impf, near, w=None):
    """Per-stratum 2x2 counts a=impf&near, b=perf&near, c=impf&far, d=perf&far."""
    k = int(strata.max()) + 1 if len(strata) else 0
    w = np.ones(len(strata)) if w is None else w
    a = np.bincount(strata, w * (impf & near), k)
    b = np.bincount(strata, w * (~impf & near), k)
    c = np.bincount(strata, w * (impf & ~near), k)
    d = np.bincount(strata, w * (~impf & ~near), k)
    return a, b, c, d


def cmh(strata, impf, near, w=None) -> float:
    a, b, c, d = _tables(strata, impf, near, w)
    n = a + b + c + d
    ok = n > 0
    num = np.sum(a[ok] * d[ok] / n[ok])
    den = np.sum(b[ok] * c[ok] / n[ok])
    return float(num / den) if den > 0 else float("inf")


def _prepare(df: pd.DataFrame, near: np.ndarray, stratum_cols: list[str]):
    """Keep strata with both aspects and both near states; return arrays."""
    d = df.assign(_near=near, _impf=(df.aspect == "IMPF"))
    key = d[stratum_cols].astype(str).agg("\x1f".join, axis=1)
    g = d.assign(_k=key).groupby("_k")
    keep = (g._near.transform("nunique") == 2) & (g._impf.transform("nunique") == 2)
    d = d[keep.to_numpy()].assign(_k=key[keep.to_numpy()])
    codes, _ = pd.factorize(d._k, sort=True)
    return d, codes.astype(np.int64), d._impf.to_numpy(), d._near.to_numpy()


def perm_p(strata, impf, near, obs, n_perm, rng) -> float:
    base = np.argsort(strata, kind="stable")
    lo = abs(np.log(obs)) if np.isfinite(obs) and obs > 0 else np.inf
    hits = 0
    for _ in range(n_perm):
        order = np.lexsort((rng.random(len(strata)), strata))
        pn = np.empty_like(near)
        pn[base] = near[order]
        v = cmh(strata, impf, pn)
        if np.isfinite(v) and v > 0 and abs(np.log(v)) >= lo - 1e-12:
            hits += 1
        elif not (np.isfinite(v) and v > 0):
            hits += 1
    return float((hits + 1) / (n_perm + 1))


def boot_ci(strata, impf, near, surah, rng, n_boot=N_BOOT):
    surahs = np.unique(surah)
    idx = np.searchsorted(surahs, surah)
    vals = np.empty(n_boot)
    for i in range(n_boot):
        draw = rng.choice(len(surahs), len(surahs), replace=True)
        w = np.bincount(draw, minlength=len(surahs)).astype(float)[idx]
        vals[i] = cmh(strata, impf, near, w)
    vals = vals[np.isfinite(vals)]
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def run_test(df, near, stratum_cols, name, role, rng, n_perm=N_PERM, boot=False):
    d, s, impf, nr = _prepare(df, near, stratum_cols)
    obs = cmh(s, impf, nr)
    p = perm_p(s, impf, nr, obs, n_perm, rng)
    lo, hi = boot_ci(s, impf, nr, d.surah.to_numpy(), rng) if boot else (np.nan, np.nan)
    if role == "primary":
        verdict = ("supported" if p < 0.05 and obs > 1 else
                   "reversed" if p < 0.05 and obs < 1 else "not supported")
    else:
        verdict = ""
    return {"test": name, "role": role, "strata": int(s.max() + 1) if len(s) else 0,
            "tokens": int(len(s)), "tokens_near": int(nr.sum()),
            "impf_share_near": float(impf[nr].mean()), "impf_share_far": float(impf[~nr].mean()),
            "cmh_odds_ratio": obs, "perm_p_two_sided": p, "n_perm": n_perm,
            "boot_ci_low": lo, "boot_ci_high": hi, "verdict": verdict}


def tests(v: pd.DataFrame, rng) -> pd.DataFrame:
    pf = v[v.aspect.isin(["PERF", "IMPF"])].reset_index(drop=True)
    near = (pf.dist <= WINDOW).to_numpy()
    rows = [run_test(pf, near, ["lemma"], "H12_within_lemma_window5", "primary", rng, boot=True),
            run_test(pf, near, ["lemma", "narrative"], "confound_lemma_x_narrative", "planned_confound_check", rng, boot=True)]
    sens = [
        ("a_window2", pf, (pf.dist <= 2).to_numpy()),
        ("b_window10", pf, (pf.dist <= 10).to_numpy()),
        ("c_ayah_level", pf, pf.ayah_has_other_mention.to_numpy()),
    ]
    ind = pf[(pf.aspect == "PERF") | (pf.mood == "IND")].reset_index(drop=True)
    sens.append(("d_indicative_imperfect_only", ind, (ind.dist <= WINDOW).to_numpy()))
    for name, mask in [("e_verb_not_a_mention", ~pf.is_mention), ("f_active_only", ~pf.passive),
                       ("g_third_person_only", pf.person == "3")]:
        sub = pf[mask.to_numpy()].reset_index(drop=True)
        sens.append((name, sub, (sub.dist <= WINDOW).to_numpy()))
    for name, sub, nr in sens:
        rows.append(run_test(sub, nr, ["lemma"], name, "planned_sensitivity", rng))
    return pd.DataFrame(rows)


def class_profile(v: pd.DataFrame, rng) -> pd.DataFrame:
    vc = pd.read_csv(VERB_CLASSES, usecols=["lemma_bw", "proposed_class"])
    cls = dict(zip(vc.lemma_bw, vc.proposed_class))
    v = v.assign(cls=v.lemma.map(cls).fillna("unclassed (not in A4 list)"))
    rows = []
    for c, g in v.groupby("cls", sort=True):
        near = g.dist <= WINDOW
        row = {"verb_class": c, "lemmas": int(g.lemma.nunique()), "tokens": int(len(g))}
        for side, gs in (("near", g[near]), ("far", g[~near])):
            n_pf = int(gs.aspect.isin(["PERF", "IMPF"]).sum())
            row[f"{side}_perf"] = int((gs.aspect == "PERF").sum())
            row[f"{side}_impf"] = int((gs.aspect == "IMPF").sum())
            row[f"{side}_impv"] = int((gs.aspect == "IMPV").sum())
            row[f"{side}_impf_share"] = row[f"{side}_impf"] / n_pf if n_pf else np.nan
        pf = g[g.aspect.isin(["PERF", "IMPF"])].reset_index(drop=True)
        nr = (pf.dist <= WINDOW).to_numpy()
        d, s, impf, nn = _prepare(pf, nr, ["lemma"])
        if len(s):
            obs = cmh(s, impf, nn)
            row.update({"within_lemma_strata": int(s.max() + 1), "cmh_odds_ratio": obs,
                        "perm_p_two_sided": perm_p(s, impf, nn, obs, N_PERM_DESC, rng)})
        else:
            row.update({"within_lemma_strata": 0, "cmh_odds_ratio": np.nan, "perm_p_two_sided": np.nan})
        row["status"] = "descriptive only (A4 classes are LLM proposals; whole-text class aspect was public before D8)"
        rows.append(row)
    return pd.DataFrame(rows)


def lemma_shifts(v: pd.DataFrame) -> pd.DataFrame:
    pf = v[v.aspect.isin(["PERF", "IMPF"])]
    rows = []
    for lem, g in pf.groupby("lemma", sort=True):
        near = g.dist <= WINDOW
        if near.sum() < SHIFT_MIN or (~near).sum() < SHIFT_MIN:
            continue
        sn = float((g[near].aspect == "IMPF").mean())
        sf = float((g[~near].aspect == "IMPF").mean())
        rows.append({"lemma": lem, "tokens_near": int(near.sum()), "tokens_far": int((~near).sum()),
                     "impf_share_near": sn, "impf_share_far": sf, "difference": sn - sf})
    out = pd.DataFrame(rows)
    return out.sort_values(["difference", "lemma"], ascending=[False, True]).reset_index(drop=True)


# ----------------------------------------------------------------------------- output
DESC = {
    "test": "Test name (H12 primary, planned confound check, planned sensitivities a-g)",
    "role": "primary / planned_confound_check / planned_sensitivity",
    "strata": "Strata (lemma, or lemma x narrative) with both aspects and both near/far states",
    "tokens": "PERF/IMPF verb tokens in those strata",
    "tokens_near": "Tokens near a nature mention",
    "impf_share_near": "Share imperfect among near tokens (pooled, not stratified)",
    "impf_share_far": "Share imperfect among far tokens (pooled, not stratified)",
    "cmh_odds_ratio": "Mantel-Haenszel common odds ratio of imperfect, near vs far, within stratum",
    "perm_p_two_sided": "Two-sided permutation p: near/far labels shuffled within stratum",
    "n_perm": "Permutations",
    "boot_ci_low": "2.5% quantile of the OR over surah bootstrap resamples (primary and confound only)",
    "boot_ci_high": "97.5% quantile of the OR over surah bootstrap resamples (primary and confound only)",
    "verdict": "Decision rule of the spec, primary test only",
    "verb_class": "A4 proposed verb class (LLM proposal, unreviewed); 'unclassed' = lemma not in the A4 list",
    "lemmas": "Distinct verb lemmas in the class",
    "near_perf": "Perfect tokens near a nature mention", "near_impf": "Imperfect tokens near",
    "near_impv": "Imperative tokens near", "near_impf_share": "Imperfect share of PERF+IMPF tokens near",
    "far_perf": "Perfect tokens far from nature mentions", "far_impf": "Imperfect tokens far",
    "far_impv": "Imperative tokens far", "far_impf_share": "Imperfect share of PERF+IMPF tokens far",
    "within_lemma_strata": "Lemmas of the class usable for the within-lemma OR",
    "status": "Status of the row",
    "lemma": "QAC verb lemma (Buckwalter)",
    "tokens_far": "Tokens far from nature mentions",
    "difference": "impf_share_near minus impf_share_far",
}


def write(df, name, keys, inputs):
    out = OUT / name
    df.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.6g")
    write_manifest(out, df, BUILDER, inputs, keys, {c: DESC[c] for c in df.columns}, POLICY,
                   extra={**STATUS, "parameters": PARAMS})


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    v = verb_tokens()
    t = tests(v, rng)
    c = class_profile(v, rng)
    s = lemma_shifts(v)
    base = [MORPH, MENTIONS]
    write(t, "aspect_tests.csv", ["test"], base)
    write(c, "aspect_class_profile.csv", ["verb_class"], base + [VERB_CLASSES])
    write(s, "aspect_lemma_shifts.csv", ["lemma"], base)
    print(t[["test", "tokens", "impf_share_near", "impf_share_far", "cmh_odds_ratio",
             "perm_p_two_sided", "boot_ci_low", "boot_ci_high", "verdict"]].to_string())


if __name__ == "__main__":
    main()
