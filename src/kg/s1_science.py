"""Study S1 (prereg/S1_science_in_tafsir.md): is science in nature-verse tafsir a modern invention?"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .common import PRIVATE, PUBLIC, RESULTS, SEED, SURAH_NAME_WORDS, norm, save_json
from .study_sets import science_terms, term_regex, verse_groups

LISTS = {"old": ["old"], "modern": ["modern"], "science": ["old", "modern"],
         "placebo": ["placebo"], "modern_other": ["modern_other"]}


def entry_group(groups: list[str]) -> str:
    for g in ("nature", "other", "legal"):
        if g in groups:
            return g
    return "plain"


def load() -> pd.DataFrame:
    """One row per entry (max 3 verses) of the eligible works, with cleaned words."""
    v = verse_groups()
    v["fifth"] = pd.qcut(v.n_words.rank(method="first"), 5, labels=False)
    grp = {(s, a): g for s, a, g in zip(v.surah, v.ayah, v.group)}
    t = pd.read_parquet(PRIVATE / "tafsir.parquet")
    t = t[t.ayah_to - t.ayah_from <= 2].copy()
    t["group"] = [entry_group([grp[(s, i)] for i in range(a, b + 1)])
                  for s, a, b in zip(t.surah, t.ayah_from, t.ayah_to)]
    w = pd.read_csv(PUBLIC / "tafsir_works.csv").set_index("work")
    c = pd.crosstab(t.work, t.group)
    ok = [x for x in c.index if w.method[x] != "gloss" and c.nature[x] >= 20 and c.plain[x] >= 100]
    t = t[t.work.isin(ok)].copy()
    t["clean"] = [" ".join(x for x in norm(s).split() if x not in SURAH_NAME_WORDS) for s in t.text]
    t["words"] = t.clean.str.split().str.len()
    t["death"] = t.work.map(w.death_ah)
    t = t.reset_index(drop=True)
    t.to_parquet(PRIVATE / "study_entries.parquet")   # reused by S4
    return t


def remove_copied(t: pd.DataFrame, n: int = 8) -> pd.Series:
    """Drop runs of n+ words already seen in an EARLIER work on the same verse."""
    seen: dict[tuple, set] = {}
    out = {}
    for r in t.sort_values(["death", "work"]).itertuples():
        w = r.clean.split()
        grams = [hash(tuple(w[i:i + n])) for i in range(len(w) - n + 1)]
        old = set().union(*(seen.get((r.surah, a), set()) for a in range(r.ayah_from, r.ayah_to + 1)))
        drop = np.zeros(len(w), bool)
        for i, g in enumerate(grams):
            if g in old:
                drop[i:i + n] = True
        out[r.Index] = " ".join(x for x, d in zip(w, drop) if not d)
        for a in range(r.ayah_from, r.ayah_to + 1):
            seen.setdefault((r.surah, a), set()).update(grams)
    return pd.Series(out).reindex(t.index)


def gaps(t, label, col, words="words", other="plain") -> pd.Series:
    """Per work: log rate on nature entries minus log rate on the comparison entries."""
    d = pd.DataFrame({"work": t.work, "g": label, "k": t[col], "n": t[words]})
    s = d[d.g.isin(["nature", other])].groupby(["work", "g"])[["k", "n"]].sum().unstack("g").fillna(0)
    f = lambda g: np.log((s[("k", g)] + .5) / (s[("n", g)] + .5))
    return f("nature") - f(other)


def shuffled_labels(rng, vt):
    """Shuffle nature/plain over VERSES inside surah x length fifth."""
    lab = vt.group.to_numpy().copy()
    for ix in vt.strata:
        lab[ix] = rng.permutation(lab[ix])
    return lab


def run(reps: int = 2000, era_reps: int = 10000) -> dict:
    t = load()
    terms = science_terms()
    for name, parts in LISTS.items():
        rx = term_regex(sorted({x for p in parts for x in terms[p]}, key=len, reverse=True))
        t[name] = [len(rx.findall(x)) for x in t.clean]
    # exploratory, added after seeing hits: "al-hukama" often just means "wise men"
    rx = term_regex(sorted([x for x in terms["old"] if x != norm("الحكماء")], key=len, reverse=True))
    t["old_strict"] = [len(rx.findall(x)) for x in t.clean]
    death = t.groupby("work").death.first()
    med = death.index[(death >= 500) & (death < 1300)]
    mod = death.index[death >= 1320]
    res = {"works": len(death), "medieval": len(med), "modern": len(mod),
           "term_hits": {k: int(t[k].sum()) for k in LISTS}}

    # ---- H1a: label shuffle at verse level -------------------------------------------------------
    v = verse_groups()
    v["fifth"] = pd.qcut(v.n_words.rank(method="first"), 5, labels=False)
    v = v.set_index(["surah", "ayah"])
    np_v = v[v.group.isin(["nature", "plain"])]
    pos = {k: i for i, k in enumerate(np_v.index)}
    strata = [np.array(x) for x in pd.Series(range(len(np_v))).groupby(
        [np_v.index.get_level_values(0), np_v.fifth.to_numpy()]).apply(list) if len(x) > 1]
    e = t[t.work.isin(med) & t.group.isin(["nature", "plain"])].copy()
    # each entry points to its (max 3) verses; -1 = padding
    span = np.array([[pos.get((s, a + j), -1) if a + j <= b else -1 for j in range(3)]
                     for s, a, b in zip(e.surah, e.ayah_from, e.ayah_to)])
    wid = e.work.map({w: i for i, w in enumerate(med)}).to_numpy()
    n = e.words.to_numpy(float)
    is_nat0 = np.append((np_v.group == "nature").to_numpy(), False)

    def mean_gap(nat_verse, k):
        nat = nat_verse[span].any(1)
        a = np.bincount(wid, k * nat, len(med)); b = np.bincount(wid, n * nat, len(med))
        c = np.bincount(wid, k * ~nat, len(med)); d = np.bincount(wid, n * ~nat, len(med))
        return float(np.mean(np.log((a + .5) / (b + .5)) - np.log((c + .5) / (d + .5))))

    rng = np.random.default_rng(SEED)
    cols = {c: e[c].to_numpy(float) for c in ("old", "placebo", "old_strict")}
    obs = {c: mean_gap(is_nat0, k) for c, k in cols.items()}
    null = {c: [] for c in cols}
    for _ in range(reps):
        lab = is_nat0.copy()
        for ix in strata:
            lab[ix] = rng.permutation(lab[ix])
        for c, k in cols.items():
            null[c].append(mean_gap(lab, k))
    for c in cols:
        x = np.array(null[c])
        res[f"H1a_{c}"] = {"rate_ratio": round(float(np.exp(obs[c])), 3), "null_ratio": round(float(np.exp(x.mean())), 3),
                           "p_one_sided": (1 + int((x >= obs[c]).sum())) / (reps + 1)}

    # ---- H1b: era shuffle over works -------------------------------------------------------------
    def era_test(col, sub=t, words="words", other="plain"):
        g = gaps(sub, sub.group, col, words, other)
        g = g.reindex([*med, *mod]).dropna()
        m = g.index.isin(mod)
        d = g[m].mean() - g[~m].mean()
        r = np.random.default_rng(SEED)
        x = np.array([(lambda q: g[q].mean() - g[~q].mean())(r.permutation(m)) for _ in range(era_reps)])
        return {"medieval_ratio": round(float(np.exp(g[~m].mean())), 3), "modern_ratio": round(float(np.exp(g[m].mean())), 3),
                "ratio_of_ratios": round(float(np.exp(d)), 3), "p_one_sided": (1 + int((x >= d).sum())) / (era_reps + 1)}

    for c in ("science", "old", "placebo", "modern_other"):
        res[f"H1b_{c}"] = era_test(c)
    res["H1b_science_vs_legal"] = era_test("science", other="legal")

    # ---- control 4: copied sentences removed -----------------------------------------------------
    t["own"] = remove_copied(t)
    t["own_words"] = t.own.str.split().str.len()
    for name in ("old", "science"):
        rx = term_regex(sorted({x for p in LISTS[name] for x in terms[p]}, key=len, reverse=True))
        t["own_" + name] = [len(rx.findall(x)) for x in t.own]
    res["share_of_words_copied"] = round(1 - t.own_words.sum() / t.words.sum(), 3)
    res["H1b_science_no_copying"] = era_test("own_science", words="own_words")
    g = gaps(t, t.group, "own_old", "own_words").reindex(med)
    res["H1a_old_no_copying_ratio"] = round(float(np.exp(g.mean())), 3)

    # ---- control 5: leave one work out -----------------------------------------------------------
    g = gaps(t, t.group, "science"); go = gaps(t, t.group, "old").reindex(med)
    res["H1a_leave_one_out_ratio_range"] = [round(float(np.exp(x)), 3) for x in
                                            (min(go.drop(w).mean() for w in med), max(go.drop(w).mean() for w in med))]
    d = [g.reindex(mod.drop(w, errors="ignore")).mean() - g.reindex(med.drop(w, errors="ignore")).mean() for w in [*med, *mod]]
    res["H1b_leave_one_out_range"] = [round(float(np.exp(min(d))), 3), round(float(np.exp(max(d))), 3)]
    legal = gaps(t, t.group, "old", other="legal").reindex(med)
    res["H1a_old_vs_legal_ratio"] = round(float(np.exp(legal.mean())), 3)

    # per-work table for the plot (public: numbers only)
    tab = pd.DataFrame({"death_ah": death})
    for gname in ("nature", "plain"):
        s = t[t.group == gname].groupby("work")[["old", "modern", "words"]].sum()
        for c in ("old", "modern"):
            tab[f"{c}_{gname}_per_10k"] = (1e4 * s[c] / s.words).round(3)
        tab[f"words_{gname}"] = s.words
    tab["science_gap_log"] = g.round(4)
    out = RESULTS / "S1"; out.mkdir(parents=True, exist_ok=True)
    tab.sort_values("death_ah").to_csv(out / "per_work.csv")
    save_json(res, out / "results.json")
    # which terms, and 60 random hits for a human to check (private: quotes tafsir text)
    rows = []
    for name in ("old", "modern"):
        rx = term_regex(sorted(terms[name], key=len, reverse=True))
        for r in t[t.group.isin(["nature", "plain"]) & (t[name] > 0)].itertuples():
            for m in rx.finditer(r.clean):
                rows.append((name, m.group(), r.work, r.death, r.group, f"{r.surah}:{r.ayah_from}",
                             r.clean[max(0, m.start() - 90): m.end() + 90]))
    h = pd.DataFrame(rows, columns=["list", "term", "work", "death_ah", "group", "verse", "context"])
    h.groupby(["list", "term"]).size().sort_values(ascending=False).reset_index(name="hits").to_csv(out / "term_counts.csv", index=False)
    (PRIVATE / "review").mkdir(exist_ok=True)
    h.groupby("list").sample(30, random_state=SEED).assign(is_about_science="", notes="").to_csv(PRIVATE / "review/S1_term_hits.csv", index=False)
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=1))
