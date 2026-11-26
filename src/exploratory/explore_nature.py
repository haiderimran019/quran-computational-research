"""Nature exploration engine, run 1.  EXPLORATORY ONLY.

Built on data/processed/world/ (lexicon v1, pending expert review).
Unit: ayah. Concept presence is binary per ayah.

N1  Concept association within ayah.
    Null: each concept's ayahs are re-placed uniformly within the SAME surah
    (preserves how often each concept occurs in each surah, so surah-level
    topic is controlled). Co-occurrence then follows a sum over surahs of
    independent hypergeometric variables; the exact upper-tail p-value is
    computed by convolving the per-surah pmfs. BH-FDR over all tested pairs.
    Pairs tested: concepts present in >= 8 ayahs.

N2  Motifs: connected components of the positive association graph
    (BH q < 0.05, lift >= 2).

N3  Within-ayah order for associated pairs: which concept's first word comes
    first; two-sided sign test, BH within the tested pairs.

N4  Domain rates per 1,000 words by surah: Meccan vs Medinan (permutation of
    surah labels, 10,000) and Spearman with Tanzil revelation order. BH over
    domains x 2 tests.

N5  Densest passages: ayahs ranked by distinct natural domains, then concepts.
    Descriptive only (candidate list for domain research programmes).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.atlas.common import ATLAS, EXPLORATORY, ROOT

WORLD = ROOT / "data/processed/world"
OUT = EXPLORATORY / "nature_engine"
RNG = np.random.default_rng(7)
MIN_AYAHS = 8


def hypergeom_sum_sf(obs, params):
    """P(sum_s X_s >= obs), X_s ~ Hypergeom(N_s, Ka_s, Kb_s) independent."""
    pmf = np.array([1.0])
    for N, ka, kb in params:
        lo, hi = max(0, ka + kb - N), min(ka, kb)
        k = np.arange(lo, hi + 1)
        p = stats.hypergeom.pmf(k, N, ka, kb)
        full = np.zeros(hi + 1)
        full[lo:] = p
        pmf = np.convolve(pmf, full)
    return float(pmf[obs:].sum()) if obs < len(pmf) else 0.0, pmf


def n1_association(conc, base):
    X = conc.pivot_table(index=["surah", "ayah"], columns="concept_id", values="n", aggfunc="size", fill_value=0)
    X = base.set_index(["surah", "ayah"]).join(X).fillna(0).gt(0)
    keep = X.columns[X.sum() >= MIN_AYAHS]
    X = X[keep]
    surah = X.index.get_level_values(0).to_numpy()
    Ns = pd.Series(surah).value_counts().sort_index()
    K = X.groupby(level=0).sum()             # per-surah counts per concept
    rows = []
    cols = list(keep)
    A = X.to_numpy()
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            obs = int((A[:, i] & A[:, j]).sum())
            ka, kb = K[cols[i]], K[cols[j]]
            both = (ka > 0) & (kb > 0)
            params = [(int(Ns[s]), int(ka[s]), int(kb[s])) for s in ka.index[both]]
            exp = sum(a * b / n for n, a, b in params)
            if not params:
                p, exp = 1.0, 0.0
            else:
                p, _ = hypergeom_sum_sf(obs, params)
            n_a, n_b = int(A[:, i].sum()), int(A[:, j].sum())
            rows.append({"concept_a": cols[i], "concept_b": cols[j], "ayahs_a": n_a, "ayahs_b": n_b,
                         "cooccur_ayahs": obs, "expected_within_surah": exp,
                         "lift_within_surah": obs / exp if exp > 0 else np.nan,
                         "expected_global": n_a * n_b / len(A), "p_upper": min(p, 1.0)})
    r = pd.DataFrame(rows)
    r["q_bh"] = multipletests(r.p_upper, method="fdr_bh")[1]
    return r.sort_values("p_upper"), X


def n2_motifs(r, lex):
    sig = r[(r.q_bh < 0.05) & (r.lift_within_surah >= 2)]
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for a, b in zip(sig.concept_a, sig.concept_b):
        parent[find(a)] = find(b)
    comp = {}
    for c in set(sig.concept_a) | set(sig.concept_b):
        comp.setdefault(find(c), []).append(c)
    dmap = lex.set_index("concept_id").domain.to_dict()
    out = []
    for k, members in sorted(comp.items(), key=lambda kv: -len(kv[1])):
        edges = sig[sig.concept_a.isin(members) & sig.concept_b.isin(members)]
        out.append({"motif_size": len(members), "n_edges": len(edges),
                    "domains": " ".join(sorted({dmap[m] for m in members})),
                    "concepts": " ".join(sorted(members)),
                    "strongest_edge": f"{edges.iloc[0].concept_a}~{edges.iloc[0].concept_b}" if len(edges) else ""})
    return pd.DataFrame(out)


def n3_order(r, words):
    first = words.groupby(["surah", "ayah", "concept_id"]).word_position_in_ayah.min()
    sig = r[(r.q_bh < 0.05) & (r.lift_within_surah >= 2)]
    rows = []
    for a, b in zip(sig.concept_a, sig.concept_b):
        fa = first.xs(a, level=2)
        fb = first.xs(b, level=2)
        j = pd.concat([fa.rename("a"), fb.rename("b")], axis=1, join="inner")
        a_first, b_first = int((j.a < j.b).sum()), int((j.b < j.a).sum())
        n = a_first + b_first
        p = stats.binomtest(a_first, n).pvalue if n else 1.0
        rows.append({"concept_a": a, "concept_b": b, "a_first": a_first, "b_first": b_first,
                     "share_a_first": a_first / n if n else np.nan, "p_sign": p})
    o = pd.DataFrame(rows)
    if len(o):
        o["q_bh"] = multipletests(o.p_sign, method="fdr_bh")[1]
    return o.sort_values("p_sign")


def n4_domains(dom, atlas):
    words = atlas.groupby("surah").len_letter_bearing_word_count.sum()
    meta = atlas.groupby("surah")[["revelation_type", "revelation_order"]].first()
    dcols = [c for c in dom.columns if c.startswith("nat_") and c not in ("nat_concepts_distinct", "nat_domains_distinct")]
    rate = dom.groupby("surah")[dcols].sum().div(words, axis=0) * 1000
    lab = (meta.revelation_type == "Medinan").to_numpy()
    rows = []
    for c in dcols:
        v = rate[c].to_numpy()
        obs = v[lab].mean() - v[~lab].mean()
        null = np.empty(10000)
        for i in range(10000):
            pl = RNG.permutation(lab)
            null[i] = v[pl].mean() - v[~pl].mean()
        rho, ps = stats.spearmanr(v, meta.revelation_order)
        pooled = dom.groupby("surah")[c].sum()
        rows.append({"domain": c[4:], "rate_meccan_per1000": v[~lab].mean(), "rate_medinan_per1000": v[lab].mean(),
                     "pooled_meccan_per1000": pooled[~lab].sum() / words[~lab].sum() * 1000,
                     "pooled_medinan_per1000": pooled[lab].sum() / words[lab].sum() * 1000,
                     "p_perm_label": (1 + (np.abs(null) >= abs(obs)).sum()) / 10001,
                     "spearman_vs_revelation_order": rho, "p_spearman": ps})
    d = pd.DataFrame(rows)
    q = multipletests(np.r_[d.p_perm_label, d.p_spearman], method="fdr_bh")[1]
    d["q_label"], d["q_spearman"] = q[:len(d)], q[len(d):]
    return d


def n5_dense(dom, conc):
    cl = conc.groupby(["surah", "ayah"]).concept_id.agg(lambda s: " ".join(sorted(s)))
    d = dom.set_index(["surah", "ayah"]).join(cl.rename("concepts"))
    d = d[d.nat_domains_distinct > 0].sort_values(["nat_domains_distinct", "nat_concepts_distinct"], ascending=False)
    return d.reset_index()[["surah", "ayah", "nat_domains_distinct", "nat_concepts_distinct", "concepts"]].head(60)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lex = pd.read_csv(ROOT / "data/reference/nature_science_lexicon_v1.csv")
    conc = pd.read_csv(WORLD / "ayah_nature_concepts.csv")
    conc = conc[conc.domain != "mathematics_number"]
    words = pd.read_csv(WORLD / "nature_word_matches.csv")
    dom = pd.read_csv(WORLD / "ayah_nature_domains.csv")
    atlas = pd.read_csv(ATLAS / "ayah_atlas.csv", usecols=["surah", "ayah", "len_letter_bearing_word_count",
                                                           "revelation_type", "revelation_order"])
    base = atlas[["surah", "ayah"]]
    r, X = n1_association(conc, base)
    motifs = n2_motifs(r, lex)
    order = n3_order(r, words)
    d4 = n4_domains(dom, atlas)
    dense = n5_dense(dom, conc)
    for n, df in [("n1_concept_association", r), ("n2_motifs", motifs), ("n3_order", order),
                  ("n4_domain_rates", d4), ("n5_dense_ayahs", dense)]:
        df.to_csv(OUT / f"{n}.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 120)
    print(f"concepts tested: {X.shape[1]}, pairs: {len(r)}, BH<0.05 & lift>=2: "
          f"{int(((r.q_bh < .05) & (r.lift_within_surah >= 2)).sum())}")
    print(r.head(40)[["concept_a", "concept_b", "ayahs_a", "ayahs_b", "cooccur_ayahs", "expected_within_surah",
                      "lift_within_surah", "q_bh"]].to_string(index=False))
    print("\n== MOTIFS\n", motifs.to_string(index=False))
    print("\n== ORDER (q<0.1)\n", order[order.q_bh < 0.1].to_string(index=False))
    print("\n== DOMAINS\n", d4.round(4).to_string(index=False))
    print("\n== DENSEST\n", dense.head(25).to_string(index=False))


if __name__ == "__main__":
    main()
