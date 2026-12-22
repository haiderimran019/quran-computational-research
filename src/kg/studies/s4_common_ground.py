"""S4: are nature verses common ground between Sunni and Shii commentators?  Plan: prereg/S4_common_ground.md

Run:  .venv-embed/bin/python -m src.kg.studies.s4_common_ground
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.confirmatory.natural_world_period import ruling_frame

from ..build_tafsir import verse_table
from ..common import RESULTS, SEED, norm, save_json
from .tafsir_text import entries, nature_verses

IMAMS = "علي الحسن الحسين الصادق الباقر جعفر الرضا الكاظم فاطمه الشيعه الايمه الامام"


def distances(e: pd.DataFrame, v: pd.DataFrame, works: list[str], drop: str = "") -> np.ndarray:
    """D[verse, work, work] = 1 - cosine of the two comments on that verse (NaN where one is missing)."""
    first = [" ".join(t.split()[:300]) for t in e.text]
    vec = TfidfVectorizer(token_pattern=r"\S+", min_df=5, max_df=0.30, dtype=np.float32, lowercase=False,
                          stop_words=drop.split() or None)
    X = vec.fit_transform(first).tocsr()
    row = {k: i for i, k in enumerate(zip(v.surah, v.ayah))}
    at = np.full((len(v), len(works)), -1)
    wi = {w: i for i, w in enumerate(works)}
    for i, (w, s, f, l) in enumerate(zip(e.work, e.surah, e.ayah_from, e.ayah_to)):
        for a in range(f, l + 1):
            at[row[(s, a)], wi[w]] = i
    D = np.full((len(v), len(works), len(works)), np.nan, np.float32)
    for r, text in enumerate(v.norm):
        have = np.flatnonzero(at[r] >= 0)
        M = X[at[r, have]]
        own = [vec.vocabulary_[t] for t in set(text.split()) if t in vec.vocabulary_]    # the verse's own words
        if own:
            keep = ~np.isin(M.indices, own); M = M.copy(); M.data = M.data * keep
        n = np.sqrt(np.asarray(M.multiply(M).sum(1)).ravel()); good = n > 0
        S = (M @ M.T).toarray()
        with np.errstate(all="ignore"):
            d = 1 - S / np.outer(n, n)
        d[~good] = np.nan; d[:, ~good] = np.nan
        D[r][np.ix_(have, have)] = d
    return D


def contrast(D: np.ndarray, cell: np.ndarray, group: np.ndarray, other: np.ndarray) -> np.ndarray:
    """For every pair of works: distance at group verses minus other verses, inside cells."""
    num = np.zeros(D.shape[1:]); den = np.zeros(D.shape[1:])
    for c in np.unique(cell):
        a, b = D[(cell == c) & group], D[(cell == c) & other]
        if len(a) and len(b):
            na, nb = (~np.isnan(a)).sum(0), (~np.isnan(b)).sum(0)
            ok = (na > 0) & (nb > 0); wt = np.where(ok, np.minimum(na, nb), 0)
            d = np.nansum(a, 0) / np.maximum(na, 1) - np.nansum(b, 0) / np.maximum(nb, 1)
            num += wt * d; den += wt
    return np.where(den > 0, num / np.maximum(den, 1), np.nan)


def test(C: np.ndarray, shii: np.ndarray, rng, mask: np.ndarray | None = None, n: int = 10_000) -> dict:
    iu = np.triu_indices(len(C), 1)
    ok = ~np.isnan(C[iu]) & (True if mask is None else mask[iu])
    i, j, c = iu[0][ok], iu[1][ok], C[iu][ok]

    def stat(s):
        x = s[i] != s[j]
        return c[x].mean() - c[~x].mean() if x.any() and (~x).any() else 0.0
    obs = stat(shii)
    null = np.array([stat(rng.permutation(shii)) for _ in range(n)])
    x = shii[i] != shii[j]
    # interval: redraw works; a pair counts as often as both its works were drawn
    boot = []
    for _ in range(2000):
        k = np.bincount(np.concatenate([rng.choice(np.flatnonzero(g), g.sum()) for g in (shii, ~shii)]), minlength=len(shii))
        w = k[i] * k[j]
        if w[x].sum() and w[~x].sum():
            boot.append(np.average(c[x], weights=w[x]) - np.average(c[~x], weights=w[~x]))
    return {"T": round(float(obs), 5), "ci95": [round(float(z), 5) for z in np.percentile(boot, [2.5, 97.5])],
            "p": round((1 + int((np.abs(null) >= abs(obs) - 1e-15).sum())) / (n + 1), 5),
            "cross_school_pairs": int(x.sum()), "same_school_pairs": int((~x).sum()),
            "mean_c_cross": round(float(c[x].mean()), 5), "mean_c_same": round(float(c[~x].mean()), 5)}


def main() -> None:
    rng = np.random.default_rng(SEED)
    e = entries()
    e = e[(e.method != "gloss") & (e.verses_covered >= 4000) & e.tradition.isin(["sunni", "shii"])
          & (e.work != "sabuni_ibnkathir")].reset_index(drop=True)
    info = e.drop_duplicates("work").set_index("work").sort_index()
    works = list(info.index); shii = (info.tradition == "shii").to_numpy()
    v = verse_table(); v["norm"] = v.text.map(norm); v["n"] = v.norm.str.split().str.len()
    cell = (v.surah * 2 + (v.n > v.groupby("surah").n.transform("median"))).to_numpy()
    keys = list(zip(v.surah, v.ayah)); nat = nature_verses(); r = ruling_frame(); rul = set(r.index[r.astype(bool)])
    nature = np.array([k in nat for k in keys]); ruling = np.array([k in rul for k in keys])

    D = distances(e, v, works)
    C = contrast(D, cell, nature, ~nature)
    out = {"works": {"sunni": int((~shii).sum()), "shii": int(shii.sum())}, "main": test(C, shii, rng)}
    m, y = info.method.to_numpy(), info.death_ah.to_numpy()
    out["same_method_pairs"] = test(C, shii, rng, m[:, None] == m[None])
    out["within_300_years"] = test(C, shii, rng, np.abs(y[:, None] - y[None]) <= 300)
    out["rulings_instead_of_nature"] = test(contrast(D, cell, ruling & ~nature, ~ruling & ~nature), shii, rng)
    mean = np.nanmean(D, 0); iu = np.triu_indices(len(works), 1); x = shii[iu[0]] != shii[iu[1]]
    out["overall_distance"] = {"cross_school": round(float(mean[iu][x].mean()), 4), "same_school": round(float(mean[iu][~x].mean()), 4)}
    del D
    out["without_imam_names"] = test(contrast(distances(e, v, works, IMAMS), cell, nature, ~nature), shii, rng)
    save_json(out, RESULTS / "S4" / "result.json")
    pd.DataFrame({"work_a": np.array(works)[iu[0]], "work_b": np.array(works)[iu[1]], "cross_school": x,
                  "nature_minus_other": C[iu].round(5), "mean_distance": mean[iu].round(4)}).to_csv(RESULTS / "S4" / "pairs.csv", index=False)
    for k, z in out.items():
        print(k, z)


if __name__ == "__main__":
    main()
