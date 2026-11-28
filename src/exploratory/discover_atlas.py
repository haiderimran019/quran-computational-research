"""Exploratory discovery run on the Ayah Atlas.  EXPLORATORY ONLY.

All four questions were chosen before looking at their outcomes, are
reported in full (including nulls), and share one Holm correction family
across their primary tests. Nothing here is confirmatory.

Q1  Do rhyme (fasila) changes coincide with ruku boundaries more than chance?
    Ruku divisions are a later editorial segmentation by meaning; rhyme is a
    property of the text. Unit: ayah transitions within surahs with >=2 rukus.
    Statistic: number of ruku starts that coincide with a rhyme change.
    Nulls (within surah): N1 uniform re-placement of the same number of
    boundaries; N2 circular shift (preserves spacing). Controls: page starts
    (print layout), hizb-quarter starts.

Q2  How well do non-lexical stylometric features vs lemma usage recover the
    traditional surah-level Meccan/Medinan label, which surahs are misfits,
    and does the predicted score track traditional chronology *within* each
    class after controlling for ayah length?  GroupKFold by surah (no surah
    in both train and test); TF-IDF/SVD refit inside folds.

Q3  Is qira'at variant density (variant words per word) different between
    Meccan and Medinan surahs, and does it track chronology?  Surah-level
    rates; permutation test on labels; Spearman with revelation order.

Q4  Are mushaf-adjacent surahs lexically closer than random orderings, and
    is that explained by length similarity?  Same for chronological
    neighbours.  Null: 10,000 random surah orderings; length control via OLS
    residuals of pairwise cosine on length terms.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.multitest import multipletests

from src.atlas.common import ATLAS, EXPLORATORY, PROCESSED, ROOT

OUT = EXPLORATORY / "atlas_discovery"
# Per-surah predicted probabilities with period and order, keyed by surah. Joinable to
# nature data, so kept out of results/ (and out of git) until the pre-registration
# (Step 12) is committed. Nothing else reads this file.
RESTRICTED_OUT = ROOT / "data/restricted/atlas_discovery"
RNG = np.random.default_rng(20261126)
N_PERM = 5000


def q1_rhyme_vs_ruku(a):
    d = a[a.ayah > 1].copy()
    rows, null_store = [], {}
    for boundary in ["ruku_global_start", "hizb_quarter_start", "page_start"]:
        sub = d.groupby("surah").filter(lambda g: g[boundary].sum() >= 1 and len(g) >= 3)
        groups = [(g.rhy_rhyme_change_from_previous.to_numpy(bool), g[boundary].to_numpy(bool))
                  for _, g in sub.groupby("surah")]
        obs = sum((y & x).sum() for y, x in groups)
        n_b = sum(x.sum() for _, x in groups)
        n1 = np.zeros(N_PERM)
        n2 = np.zeros(N_PERM)
        for y, x in groups:
            n, k = len(y), x.sum()
            # N1: uniform placement of k boundaries
            idx = np.argsort(RNG.random((N_PERM, n)), axis=1)[:, :k]
            n1 += y[idx].sum(axis=1)
            # N2: circular shift
            sh = RNG.integers(0, n, N_PERM)
            pos = np.flatnonzero(x)
            n2 += y[(pos[None, :] + sh[:, None]) % n].sum(axis=1)
        rate_at = obs / n_b
        allv = np.concatenate([y for y, _ in groups]); allx = np.concatenate([x for _, x in groups])
        rate_else = allv[~allx].mean()
        rows.append({
            "boundary": boundary, "surahs": len(groups), "boundaries": int(n_b),
            "observed_coincidences": int(obs),
            "rhyme_change_rate_at_boundary": rate_at,
            "rhyme_change_rate_elsewhere": rate_else,
            "null_uniform_mean": n1.mean(), "p_uniform": (1 + (n1 >= obs).sum()) / (N_PERM + 1),
            "z_uniform": (obs - n1.mean()) / n1.std(),
            "null_circular_mean": n2.mean(), "p_circular": (1 + (n2 >= obs).sum()) / (N_PERM + 1),
            "z_circular": (obs - n2.mean()) / n2.std(),
        })
    return pd.DataFrame(rows)


def q2_meccan_medinan(a):
    y = (a.revelation_type == "Medinan").astype(int).to_numpy()
    groups = a.surah.to_numpy()
    prop = [c for c in a.columns if c.startswith("comp_") and c.endswith("_proportion")]
    rh = pd.get_dummies(a.rhy_rhyme_class).loc[:, lambda x: x.sum() >= 30].add_prefix("rh_")
    sty = pd.concat([a[prop].fillna(0),
                     np.log(a[["len_letter_count", "len_letter_bearing_word_count"]]).add_prefix("log_"),
                     a[["len_average_letters_per_letter_bearing_word"]],
                     rh.astype(float)], axis=1).to_numpy(float)
    m = pd.read_csv(PROCESSED / "morphology_word_dataset.csv", usecols=["surah", "ayah", "lemma"])
    docs = m.dropna().groupby(["surah", "ayah"]).lemma.apply(lambda x: " ".join(s.replace(" ", "_") for s in x))
    docs = a.set_index(["surah", "ayah"]).join(docs.rename("doc")).doc.fillna("").to_numpy()
    gkf = GroupKFold(n_splits=10)
    oof = {"stylometric": np.zeros(len(a)), "lexical": np.zeros(len(a)), "length_only": np.zeros(len(a))}
    L = np.log(a[["len_letter_count"]].to_numpy(float))
    for tr, te in gkf.split(sty, y, groups):
        m1 = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=3000, class_weight="balanced"))
        oof["stylometric"][te] = m1.fit(sty[tr], y[tr]).predict_proba(sty[te])[:, 1]
        m2 = make_pipeline(TfidfVectorizer(token_pattern=r"\S+", sublinear_tf=True, min_df=2),
                           TruncatedSVD(64, random_state=0), StandardScaler(),
                           LogisticRegression(C=0.1, max_iter=3000, class_weight="balanced"))
        oof["lexical"][te] = m2.fit(docs[tr], y[tr]).predict_proba(docs[te])[:, 1]
        m3 = LogisticRegression(class_weight="balanced").fit(L[tr], y[tr])
        oof["length_only"][te] = m3.predict_proba(L[te])[:, 1]
    perf = []
    s = a[["surah", "revelation_type", "revelation_order"]].copy()
    for k, p in oof.items():
        s[f"p_{k}"] = p
    sur = s.groupby("surah").agg(revelation_type=("revelation_type", "first"),
                                 revelation_order=("revelation_order", "first"),
                                 **{f"p_{k}": (f"p_{k}", "mean") for k in oof})
    sur["mean_log_ayah_letters"] = np.log(a.len_letter_count).groupby(a.surah).mean()
    sur["ayahs"] = a.groupby("surah").size()
    ys = (sur.revelation_type == "Medinan").astype(int)
    for k in oof:
        perf.append({"model": k, "ayah_auc": roc_auc_score(y, oof[k]),
                     "surah_auc": roc_auc_score(ys, sur[f"p_{k}"])})
    # chronology within class, partial on length
    chron = []
    for cls in ["Meccan", "Medinan"]:
        g = sur[sur.revelation_type == cls]
        for k in ["stylometric", "lexical"]:
            rho, p = stats.spearmanr(g[f"p_{k}"], g.revelation_order)
            # partial Spearman: rank-residualize both on length
            r = lambda v: stats.rankdata(v)
            X = np.c_[np.ones(len(g)), r(g.mean_log_ayah_letters)]
            res = lambda v: r(v) - X @ np.linalg.lstsq(X, r(v), rcond=None)[0]
            prho, pp = stats.pearsonr(res(g[f"p_{k}"]), res(g.revelation_order))
            chron.append({"class": cls, "model": k, "n_surahs": len(g), "spearman_rho": rho, "p": p,
                          "partial_rho_length_controlled": prho, "partial_p": pp})
    sur["misfit_lexical"] = np.where(ys == 1, 1 - sur.p_lexical, sur.p_lexical)
    sur["misfit_stylometric"] = np.where(ys == 1, 1 - sur.p_stylometric, sur.p_stylometric)
    return pd.DataFrame(perf), pd.DataFrame(chron), sur.reset_index()


def q3_qiraat(a):
    s = a.groupby("surah").agg(variant_words=("qiraat_variant_word_count", "sum"),
                               words=("cairo_word_count", "sum"),
                               revelation_type=("revelation_type", "first"),
                               revelation_order=("revelation_order", "first"))
    s["rate"] = s.variant_words / s.words
    lab = (s.revelation_type == "Medinan").to_numpy()
    obs = s.rate[lab].mean() - s.rate[~lab].mean()
    null = np.array([s.rate.to_numpy()[RNG.permutation(lab)].mean() - s.rate.to_numpy()[~RNG.permutation(lab)].mean()
                     for _ in range(1)])  # placeholder overwritten below
    null = np.empty(N_PERM)
    r = s.rate.to_numpy()
    for i in range(N_PERM):
        pl = RNG.permutation(lab)
        null[i] = r[pl].mean() - r[~pl].mean()
    rho, p = stats.spearmanr(s.rate, s.revelation_order)
    pooled = {"meccan": s[~lab].variant_words.sum() / s[~lab].words.sum(),
              "medinan": s[lab].variant_words.sum() / s[lab].words.sum()}
    return pd.DataFrame([{
        "meccan_mean_surah_rate": s.rate[~lab].mean(), "medinan_mean_surah_rate": s.rate[lab].mean(),
        "pooled_rate_meccan": pooled["meccan"], "pooled_rate_medinan": pooled["medinan"],
        "diff_medinan_minus_meccan": obs, "p_perm_two_sided": (1 + (np.abs(null) >= abs(obs)).sum()) / (N_PERM + 1),
        "spearman_rate_vs_revelation_order": rho, "spearman_p": p}]), s.reset_index()


def q4_lexical_continuity(a):
    sim = pd.read_csv(ATLAS / "surah_lemma_tfidf_similarity.csv")
    n = 114
    S = np.zeros((n, n))
    S[sim.surah_a - 1, sim.surah_b - 1] = sim.cosine_tfidf_lemma
    S += S.T
    lens = a.groupby("surah").len_letter_bearing_word_count.sum().to_numpy(float)
    ia, ib = sim.surah_a.to_numpy() - 1, sim.surah_b.to_numpy() - 1
    la, lb = np.log(lens[ia]), np.log(lens[ib])
    X = np.c_[np.ones(len(sim)), np.abs(la - lb), la + lb, (la + lb) ** 2]
    beta = np.linalg.lstsq(X, sim.cosine_tfidf_lemma.to_numpy(), rcond=None)[0]
    R = np.zeros((n, n))
    R[ia, ib] = sim.cosine_tfidf_lemma.to_numpy() - X @ beta
    R += R.T
    rev = a.groupby("surah").revelation_order.first().to_numpy()
    chrono = np.argsort(rev)            # surah indices in traditional chronological order
    orders = {"mushaf": np.arange(n), "chronological_tanzil": chrono}
    rows = []
    for mname, M in [("raw_cosine", S), ("length_residual", R)]:
        perms = np.array([RNG.permutation(n) for _ in range(10000)])
        nulls = M[perms[:, :-1], perms[:, 1:]].mean(axis=1)
        for oname, o in orders.items():
            obs = M[o[:-1], o[1:]].mean()
            rows.append({"similarity": mname, "ordering": oname, "observed_mean_adjacent": obs,
                         "null_mean": nulls.mean(), "null_sd": nulls.std(),
                         "z": (obs - nulls.mean()) / nulls.std(),
                         "p_one_sided": (1 + (nulls >= obs).sum()) / (len(nulls) + 1)})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = pd.read_csv(ATLAS / "ayah_atlas.csv")
    q1 = q1_rhyme_vs_ruku(a)
    perf, chron, sur = q2_meccan_medinan(a)
    q3, q3s = q3_qiraat(a)
    q4 = q4_lexical_continuity(a)
    for name, df in [("q1_rhyme_vs_boundaries", q1), ("q2_model_performance", perf),
                     ("q2_chronology_within_class", chron),
                     ("q3_qiraat_density", q3), ("q3_surah_qiraat_rates", q3s),
                     ("q4_lexical_adjacency", q4)]:
        df.to_csv(OUT / f"{name}.csv", index=False)
    RESTRICTED_OUT.mkdir(parents=True, exist_ok=True)
    sur.to_csv(RESTRICTED_OUT / "q2_surah_scores.csv", index=False)
    # one Holm family over the pre-declared primary tests
    prim = {
        "Q1 ruku vs rhyme (circular null)": float(q1.loc[q1.boundary == "ruku_global_start", "p_circular"].iloc[0]),
        "Q2 Meccan chronology, lexical, length-partial": float(chron.query("`class`=='Meccan' and model=='lexical'").partial_p.iloc[0]),
        "Q2 Medinan chronology, lexical, length-partial": float(chron.query("`class`=='Medinan' and model=='lexical'").partial_p.iloc[0]),
        "Q3 qiraat Meccan vs Medinan": float(q3.p_perm_two_sided.iloc[0]),
        "Q4 mushaf adjacency, length-residual": float(q4.query("similarity=='length_residual' and ordering=='mushaf'").p_one_sided.iloc[0]),
        "Q4 chronological adjacency, length-residual": float(q4.query("similarity=='length_residual' and ordering=='chronological_tanzil'").p_one_sided.iloc[0]),
    }
    rej, padj, *_ = multipletests(list(prim.values()), method="holm")
    fam = pd.DataFrame({"test": list(prim), "p_raw": list(prim.values()), "p_holm": padj, "reject_0.05": rej})
    fam.to_csv(OUT / "primary_tests_holm.csv", index=False)
    pd.set_option("display.width", 250)
    for t, df in [("Q1", q1), ("Q2 perf", perf), ("Q2 chron", chron), ("Q3", q3), ("Q4", q4), ("HOLM", fam)]:
        print(f"\n== {t}\n{df.to_string(index=False)}")
    print("\nTop misfits (lexical):")
    print(sur.sort_values("misfit_lexical", ascending=False).head(10)[["surah", "revelation_type", "revelation_order", "ayahs", "p_lexical", "p_stylometric"]].to_string(index=False))


if __name__ == "__main__":
    main()
