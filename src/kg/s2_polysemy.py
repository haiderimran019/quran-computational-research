"""Study S2 (prereg/S2_polysemy_nature.md): are the Qur'an's nature words richer in meanings?"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .common import PUBLIC, RAW, RESULTS, SEED, norm, save_json
from .spelling import words_with_modern
from .study_sets import LEGAL_ROOTS, core_roots

BINS = [0, 1, 3, 10, 30, 10**6]


def strata(r: pd.DataFrame) -> pd.Series:
    """Qur'an frequency band x size of the Lisan al-Arab entry (thirds)."""
    f = pd.cut(r.quran_tokens, BINS, labels=False)
    size = pd.qcut(r.n_lisan.fillna(0).rank(method="first"), 3, labels=False)
    return f * 10 + size


def shuffle_within(rng, x, groups):
    y = x.copy()
    for ix in groups:
        y[ix] = rng.permutation(y[ix])
    return y


def diff_test(value, flag, stratum, reps=10000):
    """Mean(value | flag) - mean(value | not flag); two-sided p from shuffles inside strata."""
    value, flag = np.asarray(value, float), np.asarray(flag, bool)
    groups = [g.to_numpy() for _, g in pd.Series(range(len(flag))).groupby(np.asarray(stratum))]
    rng = np.random.default_rng(SEED)
    stat = lambda q: value[q].mean() - value[~q].mean()
    d = stat(flag)
    x = np.array([stat(shuffle_within(rng, flag, groups)) for _ in range(reps)])
    c = x.mean()       # what frequency and entry size alone would give
    return {"n_flag": int(flag.sum()), "n_other": int((~flag).sum()), "mean_flag": round(value[flag].mean(), 3),
            "mean_other": round(value[~flag].mean(), 3), "adjusted_difference": round(d - c, 3), "null_sd": round(float(x.std()), 4),
            "p_two_sided": (1 + int((np.abs(x - c) >= abs(d - c)).sum())) / (reps + 1)}


def rho_test(a, b, reps=10000):
    a, b = pd.Series(a).rank().to_numpy(), pd.Series(b).rank().to_numpy()
    rng = np.random.default_rng(SEED)
    r = np.corrcoef(a, b)[0, 1]
    x = np.array([np.corrcoef(rng.permutation(a), b)[0, 1] for _ in range(reps)])
    return {"n": len(a), "rho": round(float(r), 3), "p_one_sided": (1 + int((x >= r).sum())) / (reps + 1)}


def poetry_frequency() -> pd.Series:
    """Root counts in the pre-Islamic diwans, using word forms known from the Qur'an.
    Poetry has no root labels, so forms missing from the Qur'an are not counted (a stated limit)."""
    w = words_with_modern()
    w = w[w.root.notna()]
    w = pd.concat([w.assign(x=w.form), w.assign(x=w.modern)])       # old and modern spelling
    form = w.assign(f=[re.sub("^(ال)", "", x) for x in w.x]).groupby("f").root.agg(lambda s: s.mode()[0]).to_dict()
    n: dict[str, int] = {}
    for p in (RAW / "openiti").glob("*Diwan*"):
        for x in norm(p.read_text(encoding="utf-8")).split():
            for y in (x, x[1:]):              # allow one prefix letter
                r = form.get(re.sub("^(ال)", "", y))
                if r:
                    n[r] = n.get(r, 0) + 1
                    break
    return pd.Series(n)


def run() -> dict:
    r = pd.read_csv(PUBLIC / "root_polysemy.csv")
    w = pd.read_csv(PUBLIC / "wujuh_counts.csv").dropna(subset=["root", "n_wujuh"])
    wj = {b: g.groupby("root").n_wujuh.mean() for b, g in w.groupby("work")}
    jawzi = wj[next(k for k in wj if "jawzi" in k)]; askari = wj[next(k for k in wj if "askari" in k)]
    r["jawzi"], r["askari"] = r.root.map(jawzi), r.root.map(askari)
    r["poetry"] = r.root.map(poetry_frequency()).fillna(0)
    r["nature"], r["legal"] = r.root.isin(core_roots()), r.root.isin(LEGAL_ROOTS)
    r["stratum"] = strata(r)
    a = r[r.asl_ibn_faris.notna()]
    j = r[r.jawzi.notna()]
    res = {"H2a": rho_test(j.quran_tokens, j.jawzi),
           "H2a_control_poetry_frequency": rho_test(j.poetry, j.jawzi),
           "H2a_control_ibn_faris": rho_test(a.quran_tokens, a.asl_ibn_faris),
           "H2a_control_askari": rho_test(*r[r.askari.notna()][["quran_tokens", "askari"]].T.values),
           "H2b": diff_test(a.asl_ibn_faris, a.nature, a.stratum)}
    q = a[a.nature | a.legal]
    res["H2b_control_vs_legal"] = {"nature_mean": round(q[q.nature].asl_ibn_faris.mean(), 3),
                                   "legal_mean": round(q[q.legal].asl_ibn_faris.mean(), 3), "n_legal": int(q.legal.sum())}
    for c in ("jawzi", "askari"):
        x = r[r[c].notna()]
        res[f"H2b_control_{c}"] = diff_test(x[c], x.nature, x.stratum)
    # random root sets with the same strata: how often does the test wrongly say "yes"?
    rng = np.random.default_rng(SEED + 1)
    groups = [g.to_numpy() for _, g in pd.Series(range(len(a))).groupby(a.stratum.to_numpy())]
    v, f = a.asl_ibn_faris.to_numpy(float), a.nature.to_numpy()
    base = np.array([(lambda z: v[z].mean() - v[~z].mean())(shuffle_within(rng, f, groups)) for _ in range(1000)])
    res["H2b_random_sets"] = {"sd_of_difference": round(float(base.std()), 3),
                              "smallest_difference_likely_seen_80pct": round(float(2.8 * base.std()), 3)}
    out = RESULTS / "S2"; out.mkdir(parents=True, exist_ok=True)
    save_json(res, out / "results.json")
    r[["root", "root_ar", "quran_tokens", "poetry", "asl_ibn_faris", "jawzi", "askari", "nature", "legal", "stratum"]].to_csv(out / "roots.csv", index=False)
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=1))
