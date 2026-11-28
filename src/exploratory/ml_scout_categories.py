"""ML scout, Task 2: category discovery (EXPLORATORY; looks for data gaps, not findings).

Question: when nature ayahs are clustered by their *framing* (the words around the
nature words), what groups appear, and how well do they line up with the
planned rhetorical_function categories of the annotation guide?

Unit: a "nature ayah" is an ayah with at least one word matched by a lexicon
entry (data/reference/nature_science_lexicon_v1.csv) on root + lemma + POS.
The 15 gloss-dependent entries are left out (their senses await the human
review), so the unit is strict. How many ayahs they would add is reported.

Features ("frame tokens"), per ayah, from the QAC analysis:
  * every non-nature word: its lemma, POS, verb aspect (PERF/IMPF/IMPV) and
    person-gender-number;
  * every word (nature words included): its prefixes (e.g. oath w:P, simile ka,
    interrogative A:INTG) and suffix pronouns.
  The stems of nature words are removed, so clusters reflect framing, not which
  nature word is present.
TF-IDF (sublinear, min_df 5) -> LSA (truncated SVD, 100 dims) -> L2 -> k-means.
k is chosen from 4..15 by bootstrap stability (mean adjusted Rand index of
80% subsample fits against the full fit); silhouette is reported alongside.
Two solutions are reported: "primary" (most stable k overall) and "secondary"
(most stable k >= 6, a granularity comparable to the 7 planned categories).
The secondary rule was added after seeing that the primary k was 4.

Mapping to rhetorical_function: no annotations exist yet, so each planned
category gets a transparent CUE list (lemmas / prefixes / POS, defined below
before any clustering was run). Cues are crude proxies, not labels: an ayah
can carry several cues or none. Reported: cue share and lift per cluster, and
normalised mutual information between clusters and single-cue ayahs vs a
label-permutation baseline.

Never read: revelation period or order, data/restricted/, the review sheet, gloss
text. Outputs: results/exploratory/ml_scout/category_*.csv (+ manifests).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.preprocessing import normalize

from src.atlas.common import PROCESSED, RAW, ROOT, write_manifest
from src.exploratory.ml_scout_lexicon_gaps import LEX, ar, lexicon_token_mask

MORPH = PROCESSED / "morphology_word_dataset.csv"
TEXT = RAW / "quran-uthmani.txt"
OUT = ROOT / "results/exploratory/ml_scout"
BUILDER = "src/exploratory/ml_scout_categories.py"
LAYER = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"}
POLICY = ("Exploratory data-gap scouting. Clusters nature ayahs by framing tokens; maps clusters to "
          "planned rhetorical_function categories via cue proxies. No period/order, restricted data, "
          "review labels or gloss text. Not a finding.")

SEED = 20261128
MIN_DF = 5
DIM = 100
K_RANGE = range(4, 16)
N_BOOT = 20
BOOT_FRAC = 0.8
N_PERM = 1000
N_EXAMPLES = 4
N_TOP_TOKENS = 12
SECONDARY_MIN_K = 6   # secondary solution: granularity comparable to the 7 planned categories

# Cue proxies for the planned rhetorical_function categories (Step 10). Fixed before
# clustering. "lemma" = QAC lemma (Buckwalter); "prefix" = QAC prefix tag; "pos" = QAC POS.
CUES = {
    "sign_ayah": {"lemma": ["'aAyap", "yatafak~aru", "fak~ara", "Eaqalu"]},
    "oath": {"prefix": ["w:P"], "lemma": [">aqosamu"]},
    "analogy_parable": {"lemma": ["maval", "ka>an~", "ka>an~|maA"], "prefix": ["ka"]},
    "warning_punishment": {"lemma": ["Ea*aAb", "Ea*~aba", "na*iyr", ">an*ara", "mun*ir", ">aholaka",
                                     "wayol"]},
    "blessing_provision": {"lemma": ["niEomap", "niEoma", ">anoEama", "razaqa", "rizoq", "mata`E",
                                     "m~at~aEo", "$akara", "$aAkir", "$akuwr"]},
    "narrative": {"pn_not_allah": True, "lemma": ["<i*"]},
    "eschatological": {"lemma": ["qiya`map", "saAEap", "baEava", "m~aboEuwvuwn", "jahan~am", "jan~ap",
                                 "HisaAb", "A^xir"]},
}


def parse_tokens(raw: str, nature: bool) -> tuple[list[str], set[str]]:
    """Frame tokens of one word, plus its prefix tags."""
    toks, prefixes = [], set()
    if not isinstance(raw, str):
        return toks, prefixes
    for seg in raw.split(" || "):
        parts = seg.split("|")
        kind = parts[0]
        if kind == "PREFIX":
            tag = parts[1].rstrip("+")
            prefixes.add(tag)
            if tag != "Al":
                toks.append(f"PFX_{tag}")
        elif kind == "SUFFIX":
            toks.append(f"SFX_{'|'.join(parts[1:])}")
        elif kind == "STEM" and not nature:
            for p in parts[1:]:
                if p.startswith("POS:"):
                    toks.append(f"POS_{p[4:]}")
                elif p.startswith("LEM:"):
                    toks.append(f"LEM_{p[4:]}")
                elif p in ("PERF", "IMPF", "IMPV"):
                    toks.append(f"ASP_{p}")
                elif p[:1] in "123" and len(p) <= 3:
                    toks.append(f"PGN_{p}")
    return toks, prefixes


def show(tok: str) -> str:
    return f"{ar(tok[4:])} ({tok[4:]})" if tok.startswith("LEM_") else tok


def main():
    rng = np.random.default_rng(SEED)
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    strict = lex[lex.gloss_regex == ""]
    morph = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "root", "lemma",
                                        "part_of_speech", "raw_morphology_analysis"])
    morph = morph[morph.raw_morphology_analysis.notna()].reset_index(drop=True)   # drops basmala rows
    morph["nature"] = lexicon_token_mask(morph, strict)
    with_gloss = lexicon_token_mask(morph, lex)
    texts = {}
    with open(TEXT, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("|", 2)
            if len(p) == 3 and not line.startswith("#"):
                texts[(int(p[0]), int(p[1]))] = p[2]
    domain_of = {}
    for e in strict.itertuples():
        for r in e.root.split("|"):
            for lm in e.lemma.split("|"):
                domain_of.setdefault((r, lm), set()).add(e.domain)

    # --- per-ayah frame tokens, cues and nature domains
    rows = []
    for (s, a), g in morph.groupby(["surah", "ayah"], sort=True):
        if not g.nature.any():
            continue
        toks, prefixes, lemmas, domains = [], set(), set(g.lemma.dropna()), set()
        for w in g.itertuples():
            t, p = parse_tokens(w.raw_morphology_analysis, w.nature)
            toks += t
            prefixes |= p
            if w.nature:
                domains |= domain_of.get((w.root, w.lemma), set())
        pn = set(g[g.part_of_speech.astype(str).str.split("|").map(lambda x: "PN" in x)].lemma.dropna())
        cue = {}
        for f, spec in CUES.items():
            hit = bool(set(spec.get("lemma", [])) & lemmas) or bool(set(spec.get("prefix", [])) & prefixes)
            if spec.get("pn_not_allah"):
                hit |= bool(pn - {"{ll~ah"})
            cue[f"cue_{f}"] = hit
        rows.append({"surah": s, "ayah": a, "n_words": len(g), "n_nature_words": int(g.nature.sum()),
                     "nature_domains": "|".join(sorted(domains)), "tokens": toks, **cue})
    ay = pd.DataFrame(rows)
    cue_cols = [f"cue_{f}" for f in CUES]

    # --- vectorise, reduce
    vect = TfidfVectorizer(analyzer=lambda x: x, min_df=MIN_DF, sublinear_tf=True)
    X = vect.fit_transform(ay.tokens)
    vocab = np.array(vect.get_feature_names_out())
    svd = TruncatedSVD(n_components=DIM, algorithm="randomized", n_iter=10, random_state=SEED)
    Z = normalize(svd.fit_transform(X))

    # --- choose k by bootstrap stability
    ksel = []
    fits = {}
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit(Z)
        fits[k] = km
        aris = []
        for b in range(N_BOOT):
            idx = rng.choice(len(Z), int(BOOT_FRAC * len(Z)), replace=False)
            kb = KMeans(n_clusters=k, n_init=5, random_state=SEED + b + 1).fit(Z[idx])
            aris.append(adjusted_rand_score(km.labels_, kb.predict(Z)))
        ksel.append({"k": k, "silhouette": float(silhouette_score(Z, km.labels_, metric="cosine")),
                     "stability_ari_mean": float(np.mean(aris)), "stability_ari_sd": float(np.std(aris)),
                     "smallest_cluster": int(np.bincount(km.labels_).min())})
    ksel = pd.DataFrame(ksel)
    best_k = int(ksel.sort_values(["stability_ari_mean", "k"], ascending=[False, True]).k.iloc[0])
    fine = ksel[ksel.k >= SECONDARY_MIN_K]
    sec_k = int(fine.sort_values(["stability_ari_mean", "k"], ascending=[False, True]).k.iloc[0])
    ksel["solution"] = ["primary" if k == best_k else ("secondary" if k == sec_k else "") for k in ksel.k]

    Xd = X.toarray()
    overall_mean = Xd.mean(axis=0)
    base_cue = ay[cue_cols].mean()
    single_mask = (ay[cue_cols].sum(axis=1) == 1).to_numpy()
    single_f = ay.loc[single_mask, cue_cols].idxmax(axis=1).to_numpy()
    summ, examples, mapping, qual_sol = [], [], [], []
    for sol, k in (("primary", best_k), ("secondary", sec_k)):
        km = fits[k]
        # Relabel clusters by size (0 = largest) so ids are stable and readable.
        order = np.argsort(-np.bincount(km.labels_), kind="stable")
        relabel = {old: new for new, old in enumerate(order)}
        lab = np.array([relabel[c] for c in km.labels_])
        cen = normalize(km.cluster_centers_[order])
        sim = np.einsum("ij,ij->i", Z, cen[lab])
        ay[f"cluster_{sol}"] = lab
        ay[f"centroid_similarity_{sol}"] = sim
        for c in range(k):
            m = lab == c
            diff = Xd[m].mean(axis=0) - overall_mean
            top = vocab[np.argsort(-diff)[:N_TOP_TOKENS]]
            doms = pd.Series([d for x in ay.nature_domains[m] for d in x.split("|") if d]).value_counts()
            shares = ay.loc[m, cue_cols].mean()
            lift = shares / base_cue
            best = lift.idxmax()
            summ.append({
                "solution": sol, "k": k, "cluster": c, "n_ayahs": int(m.sum()),
                "share_of_nature_ayahs": float(m.mean()), "median_words": float(ay.n_words[m].median()),
                "top_frame_tokens": "; ".join(show(t) for t in top),
                "top_nature_domains": "; ".join(f"{d} {n / m.sum():.0%}" for d, n in doms.head(4).items()),
                "share_with_any_cue": float(ay.loc[m, cue_cols].any(axis=1).mean()),
                "top_cue": best.removeprefix("cue_"), "top_cue_share": float(shares[best]),
                "top_cue_lift": float(lift[best]),
            })
            for f in cue_cols:
                mapping.append({"solution": sol, "k": k, "cluster": c, "function": f.removeprefix("cue_"),
                                "cue_share": float(shares[f]), "cue_lift": float(lift[f]), "n_ayahs": int(m.sum())})
            ex = ay[m].assign(sim_tmp=sim[m]).sort_values(["sim_tmp", "surah", "ayah"], ascending=[False, True, True])
            for i, e in enumerate(ex.head(N_EXAMPLES).itertuples(), start=1):
                examples.append({"solution": sol, "k": k, "cluster": c, "example_rank": i,
                                 "ref": f"{e.surah}:{e.ayah}", "centroid_similarity": float(e.sim_tmp),
                                 "cues": "|".join(f.removeprefix("cue_") for f in cue_cols if getattr(e, f)),
                                 "ayah_arabic": texts[(e.surah, e.ayah)]})
        nmi = normalized_mutual_info_score(single_f, lab[single_mask])
        null = np.array([normalized_mutual_info_score(single_f, rng.permutation(lab[single_mask]))
                         for _ in range(N_PERM)])
        qual_sol += [
            {"metric": f"{sol}_k", "value": k, "note": ("highest bootstrap stability (ties: smaller k)"
                                                     if sol == "primary" else
                                                     f"highest stability among k >= {SECONDARY_MIN_K}")},
            {"metric": f"{sol}_nmi_cluster_vs_single_cue_function", "value": float(nmi),
             "note": "single-cue ayahs only; 0 = unrelated, 1 = identical"},
            {"metric": f"{sol}_nmi_permutation_mean", "value": float(null.mean()),
             "note": f"{N_PERM} cluster-label shuffles"},
            {"metric": f"{sol}_nmi_permutation_p_value", "value": float((np.sum(null >= nmi) + 1) / (N_PERM + 1)),
             "note": "diagnostic only"},
        ]
    summ, examples, mapping = pd.DataFrame(summ), pd.DataFrame(examples), pd.DataFrame(mapping)

    qual = [
        {"metric": "nature_ayahs_strict", "value": len(ay),
         "note": "ayahs with >= 1 lexicon match, gloss-dependent entries excluded"},
        {"metric": "extra_ayahs_if_gloss_entries_included",
         "value": int(len({(s, a) for s, a, h in zip(morph.surah, morph.ayah, with_gloss) if h})) - len(ay),
         "note": "ayahs that only the 15 gloss-dependent entries would add (all candidate tokens)"},
        {"metric": "frame_vocabulary", "value": len(vocab), "note": f"frame tokens with df >= {MIN_DF}"},
        {"metric": "lsa_explained_variance", "value": float(svd.explained_variance_ratio_.sum()), "note": ""},
        {"metric": "share_with_no_cue", "value": float((ay[cue_cols].sum(axis=1) == 0).mean()),
         "note": "nature ayahs that none of the 7 cue lists touches"},
        {"metric": "share_with_one_cue", "value": float(single_mask.mean()), "note": ""},
        {"metric": "share_with_2plus_cues", "value": float((ay[cue_cols].sum(axis=1) >= 2).mean()), "note": ""},
    ] + qual_sol + [{"metric": f"base_share_{f.removeprefix('cue_')}", "value": float(base_cue[f]),
                     "note": "share of all nature ayahs with this cue"} for f in cue_cols]
    qual = pd.DataFrame(qual)

    assign = ay.drop(columns=["tokens"])

    # --- write
    desc = {
        "k": "Number of k-means clusters", "silhouette": "Mean silhouette (cosine) on LSA vectors",
        "stability_ari_mean": f"Mean adjusted Rand index of {N_BOOT} {BOOT_FRAC:.0%}-subsample fits vs the full fit",
        "stability_ari_sd": "SD of the same", "smallest_cluster": "Ayahs in the smallest cluster",
        "solution": "primary = most stable k; secondary = most stable k >= 6",
        "cluster": "Cluster id within its solution (0 = largest)",
        "cluster_primary": "Cluster id in the primary solution",
        "cluster_secondary": "Cluster id in the secondary solution",
        "centroid_similarity_primary": "Cosine similarity to the primary-solution centroid",
        "centroid_similarity_secondary": "Cosine similarity to the secondary-solution centroid", "n_ayahs": "Nature ayahs in the cluster",
        "share_of_nature_ayahs": "n_ayahs / all nature ayahs", "median_words": "Median words per ayah",
        "top_frame_tokens": (f"{N_TOP_TOKENS} frame tokens most over-represented (mean TF-IDF minus overall "
                             "mean). LEM_ = lemma (Arabic, Buckwalter); PFX_/SFX_ = prefix/suffix tag; "
                             "POS_/ASP_/PGN_ = QAC part of speech, aspect, person-gender-number"),
        "top_nature_domains": "Most frequent lexicon domains of the nature words, share of cluster ayahs",
        "share_with_any_cue": "Share of cluster ayahs with at least one rhetorical-function cue",
        "top_cue": "Cue with the highest lift in this cluster", "top_cue_share": "Share of cluster ayahs with it",
        "top_cue_lift": "Its share in the cluster / its share in all nature ayahs",
        "function": "Planned rhetorical_function category (cue proxy)",
        "cue_share": "Share of cluster ayahs carrying the cue", "cue_lift": "cue_share / share over all nature ayahs",
        "example_rank": "1 = closest to the cluster centroid", "ref": "surah:ayah",
        "centroid_similarity": "Cosine similarity of the ayah's LSA vector to its cluster centroid",
        "cues": "Cues present in the ayah", "ayah_arabic": "Tanzil Uthmani text",
        "metric": "Diagnostic name", "value": "Diagnostic value", "note": "How the value was computed",
        "surah": "Surah number", "ayah": "Ayah number", "n_words": "QAC-analysed words in the ayah",
        "n_nature_words": "Words matched by a strict lexicon entry",
        "nature_domains": "Lexicon domains of the matched words (|-separated)",
    }
    for f in CUES:
        desc[f"cue_{f}"] = f"Ayah carries a {f} cue (proxy; see CUES in the builder)"
    params = {"seed": SEED, "min_df": MIN_DF, "dim": DIM, "k_range": [min(K_RANGE), max(K_RANGE)],
              "n_boot": N_BOOT, "boot_frac": BOOT_FRAC, "n_perm": N_PERM, "cues": CUES}
    inputs = [MORPH, LEX, TEXT]
    for name, df, keys in [("category_k_selection.csv", ksel, ["k"]),
                           ("category_cluster_summary.csv", summ, ["solution", "cluster"]),
                           ("category_cluster_examples.csv", examples, ["solution", "cluster", "example_rank"]),
                           ("category_cue_mapping.csv", mapping, ["solution", "cluster", "function"]),
                           ("category_mapping_quality.csv", qual, ["metric"]),
                           ("category_cluster_assignments.csv", assign, ["surah", "ayah"])]:
        # Round floats so multi-threaded BLAS (last-digit noise) cannot change the file bytes.
        df = df.round({c: 10 for c in df.columns if df[c].dtype.kind == "f"})
        df.to_csv(OUT / name, index=False)
        write_manifest(OUT / name, df, BUILDER, inputs, keys, {c: desc[c] for c in df.columns}, POLICY,
                       extra={**LAYER, "parameters": params})

    pd.set_option("display.width", 250, "display.max_colwidth", 140)
    print(ksel.to_string(index=False))
    print(qual.to_string(index=False))
    print(summ.drop(columns=["top_frame_tokens"]).to_string(index=False))
    for r in summ.itertuples():
        exs = ", ".join(examples[(examples.solution == r.solution) & (examples.cluster == r.cluster)].ref)
        print(f"\n[{r.solution} {r.cluster}] n={r.n_ayahs}  {r.top_frame_tokens}\n   examples: {exs}")
    for sol in ("primary", "secondary"):
        print(f"\ncue lift, {sol}")
        print(mapping[mapping.solution == sol].pivot(index="cluster", columns="function",
                                                      values="cue_lift").round(2).to_string())


if __name__ == "__main__":
    main()
