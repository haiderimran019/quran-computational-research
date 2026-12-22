"""Study S4 (prereg/S4_can_old_predict_new.md): can early tafsir tell which verse a later author explains?

python -m src.kg.s4_predict score main      (also: nocopy, shuffled, equal)  -> one success per query
python -m src.kg.s4_predict test            -> the registered test and controls
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from .common import PRIVATE, PUBLIC, RESULTS, SEED, save_json
from .spelling import words_with_modern
from .study_sets import verse_groups

OUT = PRIVATE / "s4"


def verses() -> pd.DataFrame:
    v = verse_groups()
    v["tenth"] = pd.qcut(v.n_words.rank(method="first"), 10, labels=False)
    v["fifth"] = pd.qcut(v.n_words.rank(method="first"), 5, labels=False)
    return v


def score(variant: str) -> None:
    v = verses()
    at = {k: i for i, k in enumerate(zip(v.surah, v.ayah))}
    w = words_with_modern()
    vw: list[list[str]] = [[] for _ in range(len(v))]
    for s, a, x, y in zip(w.surah, w.ayah, w.form, w.modern):      # hide both spellings of the verse
        vw[at[(s, a)]].extend(x.split() + y.split())
    t = pd.read_parquet(PRIVATE / "study_entries.parquet", columns=["work", "surah", "ayah_from", "ayah_to", "clean", "death"])
    old, new = t[t.death <= 400], t[t.death > 400].reset_index(drop=True)

    pool: list[list[str]] = [[] for _ in range(len(v))]
    for s, a, b, x in zip(old.surah, old.ayah_from, old.ayah_to, old.clean):
        for y in range(a, b + 1):
            pool[at[(s, y)]].extend(x.split())
    if variant == "equal":
        pool = [p[:300] if len(p) >= 300 else [] for p in pool]
    full = np.array([len(p) >= 20 for p in pool])
    voc: dict[str, int] = {}
    ix, jx, cx = [], [], []
    for i, p in enumerate(pool):
        c: dict[int, int] = {}
        for x in p:
            j = voc.setdefault(x, len(voc)); c[j] = c.get(j, 0) + 1
        ix += [i] * len(c); jx += c.keys(); cx += c.values()
    P = csr_matrix((1 + np.log(cx), (ix, jx)), shape=(len(v), len(voc)))
    idf = np.log(len(v) / np.maximum(1, np.bincount(P.indices, minlength=len(voc))))
    P = P.multiply(idf).tocsr()
    grams = None
    if variant == "nocopy":
        grams = [{hash(tuple(p[i:i + 5])) for i in range(len(p) - 4)} for p in pool]
    rng = np.random.default_rng(SEED)
    moved = np.arange(len(v))
    if variant == "shuffled":                       # give each verse another verse's early commentary
        f = np.flatnonzero(full); moved[f] = rng.permutation(f)
    Psq = P.multiply(P).tocsr()
    row_sq = np.asarray(Psq.sum(1)).ravel()
    sur, ay, ten = v.surah.to_numpy(), v.ayah.to_numpy(), v.tenth.to_numpy()
    by_ten = [np.flatnonzero((ten == k) & full) for k in range(10)]
    mask_ids = [np.array(sorted({voc[x] for x in ws if x in voc}), int) for ws in vw]
    q_vec, m_vec = np.zeros(len(voc)), np.zeros(len(voc))
    rows = []
    limit = 100 if variant == "equal" else 400
    for work, s, a, text in zip(new.work, new.surah, new.ayah_from, new.clean):
        i = at[(s, a)]
        if not full[i]:
            continue
        ws = text.split()[:limit]
        if grams is not None and len(ws) >= 5:
            drop = np.zeros(len(ws), bool)
            for k in range(len(ws) - 4):
                if hash(tuple(ws[k:k + 5])) in grams[i]:
                    drop[k:k + 5] = True
            ws = [x for x, d in zip(ws, drop) if not d]
        cand = by_ten[ten[i]]
        cand = cand[(sur[cand] != s) | (np.abs(ay[cand] - a) > 10)]
        cand = np.append(rng.choice(cand, 19, replace=False), i)
        hide = {x for c in cand for x in vw[c]}
        ws = [x for x in ws if x not in hide]
        if len(ws) < 30:
            continue
        c: dict[int, int] = {}
        for x in ws:
            j = voc.get(x)
            if j is not None:
                c[j] = c.get(j, 0) + 1
        if not c:
            continue
        qi = np.fromiter(c.keys(), int); q_vec[qi] = (1 + np.log(np.fromiter(c.values(), float))) * idf[qi]
        mi = np.concatenate([mask_ids[c] for c in cand]); m_vec[mi] = 1
        d = moved[cand]
        cos = (P[d] @ q_vec) / np.sqrt(np.maximum(row_sq[d] - Psq[d] @ m_vec, 1e-9))
        q_vec[qi] = 0; m_vec[mi] = 0
        best = np.flatnonzero(cos == cos.max())
        rows.append((work, i, float(19 in best) / len(best)))
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows, columns=["work", "verse", "ok"]).to_parquet(OUT / f"{variant}.parquet")
    print(variant, len(rows))


def analyse(variant: str, v: pd.DataFrame, reps: int, group="nature", other="plain", works=None):
    d = pd.read_parquet(OUT / f"{variant}.parquet")
    g = v.group.to_numpy()
    d = d[np.isin(g[d.verse], [group, other])]
    if works is not None:
        d = d[d.work.isin(works)]
    names = sorted(d.work.unique())
    wid = d.work.map({x: i for i, x in enumerate(names)}).to_numpy()
    fifth = v.fifth.to_numpy()[d.verse]; cell = wid * 5 + fifth; ok = d.ok.to_numpy(); pos = d.verse.to_numpy()
    W = len(names)

    def per_work(is_nat):
        q = is_nat[pos]
        n1 = np.bincount(cell[q], minlength=5 * W).reshape(W, 5).astype(float); s1 = np.bincount(cell[q], ok[q], 5 * W).reshape(W, 5)
        n0 = np.bincount(cell[~q], minlength=5 * W).reshape(W, 5).astype(float); s0 = np.bincount(cell[~q], ok[~q], 5 * W).reshape(W, 5)
        both = (n1 > 0) & (n0 > 0)
        wt = np.where(both, n1, 0)                     # nature length mix, in lengths both groups have
        tot = wt.sum(1); tot[tot == 0] = np.nan
        a = (wt * np.divide(s1, n1, out=np.zeros_like(s1), where=both)).sum(1) / tot
        b = (wt * np.divide(s0, n0, out=np.zeros_like(s0), where=both)).sum(1) / tot
        return a, b
    a, b = per_work(g == group)
    obs = float(np.nanmean(a - b))
    res = {"works": W, "queries": len(d), f"success_{group}": round(float(np.nanmean(a)), 4), f"success_{other}": round(float(np.nanmean(b)), 4), "gap": round(obs, 4)}
    if reps:
        rng = np.random.default_rng(SEED)
        sub = np.flatnonzero(np.isin(g, [group, other]))
        cells = [sub[x] for x in pd.Series(range(len(sub))).groupby([v.surah.to_numpy()[sub], v.fifth.to_numpy()[sub]]).apply(np.array) if len(x) > 1]
        x = []
        for _ in range(reps):
            lab = g == group
            for c in cells:
                lab[c] = rng.permutation(lab[c])
            p, q = per_work(lab); x.append(np.nanmean(p - q))
        x = np.array(x)
        # the null is not centred on 0 (surahs differ), so distance is measured from its own mean
        res |= {"null_mean": round(float(x.mean()), 4), "null_sd": round(float(x.std()), 4),
                "p_two_sided": (1 + int((np.abs(x - x.mean()) >= abs(obs - x.mean())).sum())) / (reps + 1)}
    return res, pd.DataFrame({"work": names, f"success_{group}": a.round(4), f"success_{other}": b.round(4)})


def test() -> dict:
    v = verses()
    res = {}
    res["H4_main"], tab = analyse("main", v, 2000)
    res["H4_no_copying"], tab2 = analyse("nocopy", v, 2000)
    res["control_shuffled_pool"], _ = analyse("shuffled", v, 0)
    res["control_equal_length"], _ = analyse("equal", v, 2000)
    res["control_vs_legal"], _ = analyse("nocopy", v, 2000, other="legal")
    w = pd.read_csv(PUBLIC / "tafsir_works.csv").set_index("work")
    tab = tab.merge(tab2, on="work", suffixes=("", "_no_copying"))
    tab["death_ah"], tab["method"] = tab.work.map(w.death_ah), tab.work.map(w.method)
    tab["gap_no_copying"] = tab.success_nature_no_copying - tab.success_plain_no_copying
    cen = pd.cut(tab.death_ah, [400, 700, 1000, 1300, 1500], labels=["401-700", "701-1000", "1001-1300", "1301+"])
    res["by_era_no_copying"] = tab.groupby(cen, observed=True)[["success_nature_no_copying", "success_plain_no_copying", "gap_no_copying"]].mean().round(3).to_dict("index")
    res["by_method_gap_no_copying"] = {k: [int(len(g)), round(float(g.gap_no_copying.mean()), 3)] for k, g in tab.groupby("method")}
    res["works_with_negative_gap_no_copying"] = [int((tab.gap_no_copying < 0).sum()), len(tab)]
    out = RESULTS / "S4"; out.mkdir(parents=True, exist_ok=True)
    tab.sort_values("death_ah").to_csv(out / "per_work.csv", index=False)
    save_json(res, out / "results.json")
    return res


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        print(json.dumps(test(), indent=1))
