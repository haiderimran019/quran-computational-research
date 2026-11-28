"""Atmosphere pilot, test AP-1 (primary implementation).

Implements results/exploratory/atmosphere_pilot/PREREGISTRATION.md (frozen in
commit ab71e13) exactly. Any deviation must be recorded in the pilot dossier.

Outputs (results/exploratory/atmosphere_pilot/):
  ap1_passages.csv      eligible passages with stage first-mention positions
  ap1_result.csv        primary statistic, null, p, decision
  ap1_sensitivity.csv   SA1-SA5
  ap1_calibration.csv   formulaic-pair ordering (interpretive)
  ap1_posthoc_formula.csv  POST-HOC diagnostic (not preregistered)
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

from src.atlas.common import EXPLORATORY, PROCESSED, ROOT

OUT = EXPLORATORY / "atmosphere_pilot"
WORLD = ROOT / "data/processed/world"
SEED = 20261126
N_MC = 200_000

STAGES = {
    1: {"wind", "whirlwind"},
    2: {"cloud_sahab", "cloud_ghamam", "cloud_muzn", "cloud_mu'sirat"},
    3: {"rain_mataar", "rain_ghayth", "rain_wadq", "hail", "drizzle"},   # + water if nzl in ayah
    4: {"plant_growth", "crop", "fruit", "green", "grain_seed"},          # + give_life if earth in ayah
}
PILOT_AYAHS = {(24, 43), (30, 48)}


def stage_mentions():
    m = pd.read_csv(WORLD / "nature_word_matches.csv")
    morph = pd.read_csv(PROCESSED / "morphology_word_dataset.csv", usecols=["surah", "ayah", "root"])
    nzl_ayahs = set(map(tuple, morph[morph.root == "nzl"][["surah", "ayah"]].drop_duplicates().to_numpy()))
    earth_ayahs = set(map(tuple, m[m.concept_id == "earth"][["surah", "ayah"]].drop_duplicates().to_numpy()))
    rows = []
    for r in m.itertuples():
        key = (r.surah, r.ayah)
        st = next((s for s, cs in STAGES.items() if r.concept_id in cs), None)
        if st is None and r.concept_id == "water" and key in nzl_ayahs:
            st = 3
        if st is None and r.concept_id == "give_life" and key in earth_ayahs:
            st = 4
        if st is not None:
            rows.append((r.surah, r.ayah, r.word_position_in_ayah, st, r.concept_id))
    return pd.DataFrame(rows, columns=["surah", "ayah", "word_position_in_ayah", "stage", "concept_id"])


def build_passages(sm, single_ayah=False):
    out = []
    for s, g in sm.groupby("surah"):
        ayahs = sorted(g.ayah.unique())
        runs, cur = [], [ayahs[0]]
        for a in ayahs[1:]:
            if not single_ayah and a - cur[-1] <= 2:
                cur.append(a)
            else:
                runs.append(cur)
                cur = [a]
        runs.append(cur)
        for run in runs:
            seg = g[g.ayah.between(run[0], run[-1])].sort_values(["ayah", "word_position_in_ayah"])
            first = seg.drop_duplicates("stage")      # first mention of each stage, in text order
            stages_in_order = first.stage.tolist()
            st = set(stages_in_order)
            if len(st) >= 2 and (2 in st or 3 in st):
                out.append({"surah": s, "ayah_start": run[0], "ayah_end": run[-1],
                            "k": len(st), "stage_order": "-".join(map(str, stages_in_order)),
                            "first_mentions": "; ".join(f"S{r.stage}:{r.concept_id}@{r.ayah}.{r.word_position_in_ayah}"
                                                        for r in first.itertuples()),
                            "contains_pilot_ayah": any((s, a) in PILOT_AYAHS for a in range(run[0], run[-1] + 1))})
    return pd.DataFrame(out)


def cd(order):
    """C - D for a stage order listed in text order (rank must increase)."""
    c = d = 0
    for i, j in combinations(range(len(order)), 2):
        if order[i] < order[j]:
            c += 1
        else:
            d += 1
    return c - d


def evaluate(p, rng, n=N_MC, drop_stage=None):
    orders = [list(map(int, o.split("-"))) for o in p.stage_order]
    if drop_stage:
        orders = [[x for x in o if x != drop_stage] for o in orders]
        orders = [o for o in orders if len(o) >= 2]
    if not orders:
        return dict(n_passages=0, T=np.nan, pairs=0, tau_bar=np.nan, null_mean=np.nan, p=np.nan)
    T = sum(cd(o) for o in orders)
    pairs = sum(len(o) * (len(o) - 1) // 2 for o in orders)
    null = np.zeros(n)
    for o in orders:
        k = len(o)
        perms = np.argsort(rng.random((n, k)), axis=1)
        s = np.zeros(n)
        for i, j in combinations(range(k), 2):
            s += np.where(perms[:, i] < perms[:, j], 1, -1)
        null += s
    pval = (1 + (null >= T).sum()) / (n + 1)
    return dict(n_passages=len(orders), T=int(T), pairs=int(pairs), tau_bar=T / pairs,
                null_mean=float(null.mean()), p=float(pval))


def decision(r):
    if r["p"] < 0.01 and r["tau_bar"] >= 0.5:
        return "supported"
    if r["p"] < 0.05:
        return "inconclusive"
    return "not_supported"


def calibration():
    m = pd.read_csv(WORLD / "nature_word_matches.csv")
    rows = []
    for a, b, label in [("sky", "earth", "sky before earth"), ("night", "day_nahar", "night before day")]:
        fa = m[m.concept_id == a].groupby(["surah", "ayah"]).word_position_in_ayah.min()
        fb = m[m.concept_id == b].groupby(["surah", "ayah"]).word_position_in_ayah.min()
        j = pd.concat([fa.rename("a"), fb.rename("b")], axis=1, join="inner")
        c, d = int((j.a < j.b).sum()), int((j.a > j.b).sum())
        rows.append({"pair": label, "ayahs": len(j), "a_first": c, "b_first": d, "tau_bar": (c - d) / (c + d)})
    return pd.DataFrame(rows)


def posthoc_formula(p):
    """POST-HOC diagnostic (not preregistered; not part of the AP-1 decision).
    Splits passages by whether S3 is the 'water sent down' formula."""
    q = p.copy()
    q["s3_concept"] = q.first_mentions.str.extract(r"S3:([^@]+)@")[0]
    q["water_formula"] = q.s3_concept.eq("water")
    rows = []
    for lab, sub in [("water_formula", q[q.water_formula]), ("non_formula", q[~q.water_formula])]:
        orders = [list(map(int, o.split("-"))) for o in sub.stage_order]
        T = sum(cd(o) for o in orders)
        pairs = sum(len(o) * (len(o) - 1) // 2 for o in orders)
        rows.append({"subset": lab, "n_passages": len(sub), "T": T, "pairs": pairs,
                     "tau_bar": T / pairs if pairs else float("nan"),
                     "label": "POST-HOC diagnostic; not preregistered"})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    sm = stage_mentions()
    p = build_passages(sm)
    p.to_csv(OUT / "ap1_passages.csv", index=False)

    prim = evaluate(p, rng)
    prim["decision"] = decision(prim)
    pd.DataFrame([{"analysis": "AP-1 primary", **prim}]).to_csv(OUT / "ap1_result.csv", index=False)

    sens = []
    sens.append({"analysis": "SA1 exclude 24:43 & 30:48 passages", **evaluate(p[~p.contains_pilot_ayah], rng)})
    sens.append({"analysis": "SA2 single-ayah units", **evaluate(build_passages(sm, single_ayah=True), rng)})
    sens.append({"analysis": "SA3 drop S4 (atmospheric order only)", **evaluate(p, rng, drop_stage=4)})
    loo = [evaluate(p[p.surah != s], rng, n=20_000)["tau_bar"] for s in sorted(p.surah.unique())]
    sens.append({"analysis": "SA4 leave-one-surah-out", "n_passages": len(p) - 1, "T": np.nan, "pairs": np.nan,
                 "tau_bar": float(np.mean(loo)), "null_mean": np.nan, "p": np.nan,
                 "note": f"tau_bar min={min(loo):.3f} max={max(loo):.3f}"})
    sens.append({"analysis": "SA5 one passage per surah", **evaluate(p.drop_duplicates("surah"), rng)})
    s = pd.DataFrame(sens)
    s["decision_if_primary_rule"] = [decision(r) if not np.isnan(r["p"]) else "" for r in sens]
    s.to_csv(OUT / "ap1_sensitivity.csv", index=False)

    cal = calibration()
    cal.to_csv(OUT / "ap1_calibration.csv", index=False)
    posthoc_formula(p).to_csv(OUT / "ap1_posthoc_formula.csv", index=False)

    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 110)
    print(f"stage mentions: {len(sm)}  eligible passages: {len(p)}")
    print(p.stage_order.value_counts().to_string())
    print("\nPRIMARY:", prim)
    print(s.to_string(index=False))
    print(cal.to_string(index=False))


if __name__ == "__main__":
    main()
