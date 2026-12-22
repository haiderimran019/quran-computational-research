"""S2: are rulings worded with less ambiguous roots than nature verses?  Plan: prereg/S2_ruling_polysemy.md

Run:  .venv-embed/bin/python -m src.kg.studies.s2_ruling_polysemy
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.confirmatory.natural_world_period import ruling_frame

from ..common import PUBLIC, RESULTS, ROOT, SEED, save_json

N = 10_000


def load(measure: str = "asl", correct: bool = True) -> pd.DataFrame:
    """One row per verse: group flags and the average 'leftover' ambiguity of its words."""
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", dtype=str, keep_default_na=False,
                    usecols=["surah", "ayah", "word_position_in_ayah", "ayah_word_count", "root", "raw_morphology_analysis"])
    for c in ("surah", "ayah", "word_position_in_ayah", "ayah_word_count"):
        w[c] = w[c].astype(int)
    m = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    nature_words = set(zip(m.surah, m.ayah, m.word_position_in_ayah))
    nature = set(zip(m.surah, m.ayah))
    r = ruling_frame()
    ruling = set(r.index[r.astype(bool)])

    # ambiguity of each root, minus what is usual for roots of the same frequency
    p = pd.read_csv(PUBLIC / "root_polysemy.csv")
    if measure == "asl":
        p = p[p.asl_ibn_faris.notna()].copy()
        p["y"] = (p.asl_ibn_faris >= 2).astype(float)
    else:                                       # does Ibn al-Jawzi list several senses for this root?
        j = pd.read_csv(PUBLIC / "wujuh_counts.csv")
        p["y"] = p.root.isin(j[j.work.str.startswith("ibn_jawzi")].root.dropna()).astype(float)
    p["bin"] = pd.qcut(p.quran_tokens.rank(method="first"), 10, labels=False)
    left = p.y - p.groupby("bin").y.transform("mean") if correct else p.y
    score = dict(zip(p.root, left))

    verse = w.drop_duplicates(["surah", "ayah"])[["surah", "ayah", "ayah_word_count"]].copy()
    imperative = w.raw_morphology_analysis.str.contains(r"IMPV[^ ]*\|2MP|2MP\|[^ ]*IMPV|IMPV\|2MP", regex=True)
    is_nature_word = [k in nature_words for k in zip(w.surah, w.ayah, w.word_position_in_ayah)]
    keep = w[(w.root != "") & (w.root != "Amn") & ~imperative & ~np.array(is_nature_word)].copy()
    keep["left"] = keep.root.map(score)
    y = keep.dropna(subset=["left"]).groupby(["surah", "ayah"]).left.mean().rename("y")
    verse = verse.merge(y.reset_index(), on=["surah", "ayah"])
    key = list(zip(verse.surah, verse.ayah))
    verse["nature"] = [k in nature for k in key]
    verse["ruling"] = [k in ruling for k in key]
    half = verse.ayah_word_count > verse.groupby("surah").ayah_word_count.transform("median")
    verse["cell"] = verse.surah * 2 + half.astype(int)
    return verse


def effect(cell, a, y) -> float:
    """Mean of group a minus the other group, inside cells, weighted by na*nb/(na+nb)."""
    n = np.bincount(cell); na = np.bincount(cell, a); nb = n - na
    sa = np.bincount(cell, a * y); sb = np.bincount(cell, (1 - a) * y)
    ok = (na > 0) & (nb > 0)
    wt = na[ok] * nb[ok] / n[ok]
    return float(np.sum(wt * (sa[ok] / na[ok] - sb[ok] / nb[ok])) / wt.sum())


def test(v: pd.DataFrame, a: np.ndarray, seed: int = SEED, n_perm: int = N) -> dict:
    rng = np.random.default_rng(seed)
    cell = pd.factorize(v.cell)[0]; a = np.asarray(a, float); y = v.y.to_numpy()
    order = np.argsort(cell, kind="stable"); cell, a, y = cell[order], a[order], y[order]
    surah = v.surah.to_numpy()[order]
    obs = effect(cell, a, y)
    null = np.empty(n_perm)
    for i in range(n_perm):                     # shuffle labels, but only inside each cell
        null[i] = effect(cell, a[np.lexsort((rng.random(len(a)), cell))], y)
    idx = {s: np.flatnonzero(surah == s) for s in np.unique(surah)}
    names = list(idx); boot = []
    for _ in range(2000):                       # redraw whole surahs
        pick = rng.choice(names, len(names))
        ii = np.concatenate([idx[s] for s in pick])
        cc = np.concatenate([cell[idx[s]] + k * (cell.max() + 1) for k, s in enumerate(pick)])
        cc = np.unique(cc, return_inverse=True)[1]
        boot.append(effect(cc, a[ii], y[ii]))
    both = pd.Series(a).groupby(cell).agg(["sum", "size"])
    used = both[(both["sum"] > 0) & (both["sum"] < both["size"])].index
    return {"effect": round(obs, 4), "ci95": [round(float(x), 4) for x in np.percentile(boot, [2.5, 97.5])],
            "p": round((1 + int(np.sum(np.abs(null) >= abs(obs) - 1e-12))) / (n_perm + 1), 5),
            "n_a": int(a.sum()), "n_b": int((1 - a).sum()),
            "n_a_used": int(a[np.isin(cell, used)].sum()), "n_b_used": int((1 - a)[np.isin(cell, used)].sum())}


def main() -> None:
    out = {}
    for name, measure, correct in [("main", "asl", True), ("no_frequency_correction", "asl", False),
                                   ("ibn_al_jawzi_listed", "wujuh", True)]:
        v = load(measure, correct)
        d = v[v.nature ^ v.ruling]
        out[name] = test(d, d.ruling)
        if name == "main":
            rest = ~(v.nature | v.ruling)
            r = v[(v.ruling & ~v.nature) | rest]; out["ruling_vs_all_other"] = test(r, r.ruling)
            n = v[(v.nature & ~v.ruling) | rest]; out["nature_vs_all_other"] = test(n, n.nature)
    save_json(out, RESULTS / "S2" / "result.json")
    for k, x in out.items():
        print(k, x)


if __name__ == "__main__":
    main()
