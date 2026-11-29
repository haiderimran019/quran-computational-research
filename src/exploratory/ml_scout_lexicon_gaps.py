"""ML scout, Task 1: lexicon gap finder (EXPLORATORY; looks for data gaps, not findings).

Question: which QAC roots behave like the roots already in the nature lexicon
(data/reference/nature_science_lexicon_v1.csv) but are missing from it?

Method: in-corpus distributional embeddings (no external model).
  1. Unit = QAC root. Each surah becomes a sequence of its root-bearing words
     (rootless words such as particles and pronouns are skipped).
  2. Count co-occurrences within +/-WINDOW root-bearing words, inside one surah
     (crossing ayah boundaries, because nature passages often span several ayahs).
  3. Positive PMI with context-distribution smoothing (alpha 0.75), then truncated
     SVD to DIM dimensions, rows scaled by sqrt(singular value) and L2-normalised
     (Levy, Goldberg and Dagan 2015).
  4. Roots with fewer than MIN_FREQ occurrences get no vector (too noisy).
  5. A non-lexicon root's score is its mean CSLS similarity to its K nearest
     lexicon roots (Conneau et al. 2018): CSLS(x, y) = 2 cos(x, y) - r(x) - r(y),
     where r is a root's mean cosine to its K nearest roots in the whole
     vocabulary. This removes "hubness": in a first run, ranking by raw cosine put
     very frequent general roots (Allah, kull, shay', ghayr) at the top because
     they are close to everything. Raw cosine is kept as a column. The domain
     guess is a vote among the K nearest lexicon roots by CSLS.
  6. neighbourhood_lexicon_share: share of a root's 10 nearest roots (whole
     vocabulary) that are lexicon roots. A second, simpler view.

Checks: embedding validity is measured by leave-one-out kNN domain prediction
among lexicon roots, against a label-permutation baseline. This tests whether
the vectors carry domain information at all. It is a diagnostic, not a finding.

Inputs never include revelation period or order, data/restricted/, the review
sheet, or any English gloss text. Outputs go to results/exploratory/ml_scout/.
The lexicon is NOT edited; the candidate list is input for Step 8 review.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.decomposition import TruncatedSVD

from src.atlas.common import PROCESSED, RAW, ROOT, write_manifest

LEX = ROOT / "data/reference/nature_science_lexicon_v1.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
TEXT = RAW / "quran-uthmani.txt"
OUT = ROOT / "results/exploratory/ml_scout"
BUILDER = "src/exploratory/ml_scout_lexicon_gaps.py"
LAYER = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"}
POLICY = ("Exploratory data-gap scouting. In-corpus co-occurrence embeddings over QAC roots; "
          "no revelation period/order, no restricted data, no gloss text. Not a finding.")

SEED = 20261128
WINDOW = 5          # root-bearing words on each side, within a surah
MIN_FREQ = 5        # occurrences needed for a vector
DIM = 100           # SVD dimensions
CDS_ALPHA = 0.75    # context-distribution smoothing
K = 5               # lexicon neighbours used for score and domain vote
N_CANDIDATES = 150  # rows in the review list
N_PERM = 1000       # permutations for the validity baseline

# Extended Buckwalter (QAC) -> Arabic script, for display only.
BW = {"'": "ء", ">": "أ", "<": "إ", "&": "ؤ", "}": "ئ", "|": "آ", "A": "ا", "b": "ب",
      "p": "ة", "t": "ت", "v": "ث", "j": "ج", "H": "ح", "x": "خ", "d": "د", "*": "ذ",
      "r": "ر", "z": "ز", "s": "س", "$": "ش", "S": "ص", "D": "ض", "T": "ط", "Z": "ظ",
      "E": "ع", "g": "غ", "f": "ف", "q": "ق", "k": "ك", "l": "ل", "m": "م", "n": "ن",
      "h": "ه", "w": "و", "Y": "ى", "y": "ي", "{": "ٱ", "`": "ٰ", "a": "َ", "u": "ُ",
      "i": "ِ", "o": "ْ", "~": "ّ", "F": "ً", "N": "ٌ", "K": "ٍ", "^": "ٓ", "_": "ـ",
      "[": "ۢ", "@": "۟", "#": "ٔ", ",": "ۥ", ".": "ۦ",
      "2": ""}   # '[' small high meem, '@' small high rounded zero, '#' hamza above, ',' small waw,
                 # '.' small yeh; '2' is the QAC homonym index on a lemma (not a letter), dropped for display


def ar(bw: str) -> str:
    return "".join(BW.get(ch, ch) for ch in bw)


def load():
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    morph = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "root",
                                        "lemma", "part_of_speech"])
    morph = morph[morph.root.notna()].copy()
    # One multi-root token (Amm|bny) is split so each root is counted.
    morph = morph.assign(root=morph.root.str.split("|")).explode("root").reset_index(drop=True)
    texts = {}
    with open(TEXT, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("|", 2)
            if len(p) == 3 and not line.startswith("#"):
                texts[(int(p[0]), int(p[1]))] = p[2]
    return lex, morph, texts


def lexicon_roots(lex):
    """root -> set of lexicon domains."""
    out = {}
    for r in lex.itertuples():
        for root in r.root.split("|"):
            out.setdefault(root, set()).add(r.domain)
    return out


def embed(morph):
    freq = morph.root.value_counts()
    vocab = sorted(freq[freq >= MIN_FREQ].index)
    ctx = sorted(freq.index)
    vi = {r: i for i, r in enumerate(vocab)}
    ci = {r: i for i, r in enumerate(ctx)}
    counts = Counter()
    for _, seq in morph.groupby("surah", sort=True).root:
        seq = seq.tolist()
        for i, r in enumerate(seq):
            if r not in vi:
                continue
            for j in range(max(0, i - WINDOW), min(len(seq), i + WINDOW + 1)):
                if j != i and seq[j] != r:
                    counts[(vi[r], ci[seq[j]])] += 1
    rows, cols = zip(*counts)
    m = sparse.csr_matrix((np.fromiter(counts.values(), float), (rows, cols)),
                          shape=(len(vocab), len(ctx)))
    total = m.sum()
    pw = np.asarray(m.sum(axis=1)).ravel() / total
    pc = np.asarray(m.sum(axis=0)).ravel() ** CDS_ALPHA
    pc /= pc.sum()
    coo = m.tocoo()
    pmi = np.log(coo.data / total / (pw[coo.row] * pc[coo.col]))
    keep = pmi > 0
    ppmi = sparse.csr_matrix((pmi[keep], (coo.row[keep], coo.col[keep])), shape=m.shape)
    svd = TruncatedSVD(n_components=DIM, algorithm="randomized", n_iter=10, random_state=SEED)
    u = svd.fit_transform(ppmi)                       # = U * S
    vec = u / np.sqrt(svd.singular_values_)           # = U * sqrt(S)
    vec /= np.linalg.norm(vec, axis=1, keepdims=True)
    return vocab, vec, freq, {"cooccurrence_pairs": int(len(counts)), "ppmi_nonzero": int(ppmi.nnz),
                              "explained_variance_ratio_sum": float(svd.explained_variance_ratio_.sum())}


def vote(domain_sets):
    c = Counter(d for s in domain_sets for d in s)
    top = max(c.values())
    return sorted(d for d, n in c.items() if n == top)[0], top / len(domain_sets)


def validity(vocab, vec, lexroots, rng):
    idx = [i for i, r in enumerate(vocab) if r in lexroots]
    labels = [lexroots[vocab[i]] for i in idx]
    sim = vec[idx] @ vec[idx].T
    np.fill_diagonal(sim, -np.inf)
    nn = np.argsort(-sim, axis=1)[:, :K]

    def acc(lab):
        return float(np.mean([vote([lab[j] for j in nn[a]])[0] in lab[a] for a in range(len(lab))]))

    observed = acc(labels)
    null = np.array([acc([labels[p] for p in rng.permutation(len(labels))]) for _ in range(N_PERM)])
    majority = Counter(d for s in labels for d in s).most_common(1)[0]
    return pd.DataFrame([
        {"metric": "lexicon_roots_with_vector", "value": len(idx),
         "note": f"lexicon roots with >= {MIN_FREQ} occurrences"},
        {"metric": "loo_knn_domain_accuracy", "value": observed,
         "note": f"leave-one-out {K}-NN vote; a hit if the voted domain is one of the root's domains"},
        {"metric": "permutation_null_mean", "value": float(null.mean()),
         "note": f"{N_PERM} shuffles of domain labels over the same roots and neighbours"},
        {"metric": "permutation_null_p95", "value": float(np.quantile(null, 0.95)), "note": ""},
        {"metric": "permutation_p_value", "value": float((np.sum(null >= observed) + 1) / (N_PERM + 1)),
         "note": "(extreme + 1)/(N + 1); diagnostic of embedding quality only"},
        {"metric": "majority_domain_share", "value": majority[1] / len(idx),
         "note": f"share of roots in the largest domain ({majority[0]})"},
    ])


def lexicon_token_mask(morph, lex):
    """True for words matched by a lexicon entry's root + lemma + POS (gloss rules ignored,
    so gloss-dependent entries count every candidate token: an over-count, noted)."""
    hit = np.zeros(len(morph), bool)
    for e in lex.itertuples():
        m = morph.root.isin(e.root.split("|")) & morph.lemma.isin(e.lemma.split("|"))
        if e.pos != "any":
            m &= np.array([e.pos in str(p).split("|") for p in morph.part_of_speech])
        hit |= m.to_numpy()
    return hit


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    lex, morph, texts = load()
    lexroots = lexicon_roots(lex)
    vocab, vec, freq, stats = embed(morph)
    vi = {r: i for i, r in enumerate(vocab)}

    # --- validity diagnostic
    val = validity(vocab, vec, lexroots, rng)
    val = pd.concat([val, pd.DataFrame([
        {"metric": k, "value": v, "note": "embedding build statistic"} for k, v in stats.items()] + [
        {"metric": "vocab_roots_with_vector", "value": len(vocab), "note": f">= {MIN_FREQ} occurrences"},
        {"metric": "roots_total", "value": int(freq.size), "note": "distinct QAC roots"}])],
        ignore_index=True)

    # --- per-ayah context for examples and co-occurrence lift
    morph["lex_token"] = lexicon_token_mask(morph, lex)
    ayah_key = list(zip(morph.surah, morph.ayah))
    morph["ayah_key"] = ayah_key
    lex_roots_per_ayah = (morph[morph.root.isin(lexroots)].groupby("ayah_key").root.nunique())
    ayah_has_lex = morph.groupby("ayah_key").lex_token.any()
    base_rate = float(ayah_has_lex.mean())
    lemmas = morph.groupby("root").lemma.agg(lambda s: s.value_counts().index[:4].tolist())

    # --- score every non-lexicon root with a vector
    lex_idx = np.array([vi[r] for r in vocab if r in lexroots])
    lex_names = [vocab[i] for i in lex_idx]
    is_lex = np.array([r in lexroots for r in vocab])
    allsim = vec @ vec.T
    np.fill_diagonal(allsim, -np.inf)
    order = np.argsort(-allsim, axis=1)
    hub = np.take_along_axis(allsim, order[:, :K], axis=1).mean(axis=1)     # r(x)
    rows = []
    for r in vocab:
        if r in lexroots:
            continue
        x = vi[r]
        sims = vec[lex_idx] @ vec[x]
        csls = 2 * sims - hub[x] - hub[lex_idx]
        top = np.argsort(-csls)[:K]
        dom, share = vote([lexroots[lex_names[t]] for t in top])
        own = morph[morph.root == r]
        ayahs = own.ayah_key.unique()
        rows.append({
            "root_bw": r, "root_ar": ar(r), "frequency": int(freq[r]), "n_ayahs": len(ayahs),
            "top_lemmas_bw": "|".join(lemmas[r]), "top_lemmas_ar": "|".join(ar(x) for x in lemmas[r]),
            "similarity_score": float(csls[top].mean()),
            "raw_cosine_score": float(np.sort(sims)[::-1][:K].mean()),
            "neighbourhood_lexicon_share": float(is_lex[order[x, :10]].mean()),
            "hubness_r": float(hub[x]),
            "nearest_lexicon_roots": "; ".join(f"{lex_names[t]} ({ar(lex_names[t])}) {sims[t]:.3f}" for t in top[:3]),
            "domain_guess": dom, "domain_vote_share": share,
            "ayah_cooccurrence_lift": float(ayah_has_lex.loc[ayahs].mean() / base_rate),
        })
    scores = pd.DataFrame(rows).sort_values(["similarity_score", "root_bw"], ascending=[False, True])
    scores.insert(0, "rank", range(1, len(scores) + 1))

    # --- hold-out recall: hide one lexicon root at a time and see where it would rank
    # among the non-lexicon roots, scored against the remaining lexicon.
    csls_all = 2 * (vec @ vec[lex_idx].T) - hub[:, None] - hub[lex_idx][None, :]
    non_lex = np.where(~is_lex)[0]
    ranks = []
    for h in range(len(lex_idx)):
        cols = np.delete(np.arange(len(lex_idx)), h)
        pool = np.append(non_lex, lex_idx[h])
        sc_pool = np.sort(csls_all[np.ix_(pool, cols)], axis=1)[:, -K:].mean(axis=1)
        ranks.append(int(1 + np.sum(sc_pool[:-1] > sc_pool[-1])))
    ranks = np.array(ranks)
    val = pd.concat([val, pd.DataFrame([
        {"metric": f"holdout_recall_at_{N_CANDIDATES}", "value": float(np.mean(ranks <= N_CANDIDATES)),
         "note": (f"share of held-out lexicon roots that would rank in the top {N_CANDIDATES} of "
                  f"{len(non_lex) + 1} roots; estimates how many true nature roots the list catches")},
        {"metric": "holdout_recall_at_50", "value": float(np.mean(ranks <= 50)), "note": "same, top 50"},
        {"metric": "holdout_median_rank", "value": float(np.median(ranks)), "note": "median rank of held-out roots"},
        {"metric": f"holdout_expected_recall_at_{N_CANDIDATES}_if_random",
         "value": N_CANDIDATES / (len(non_lex) + 1), "note": "baseline for random ranking"},
        {"metric": "lexicon_roots_without_vector",
         "value": int(sum(1 for r in lexroots if r not in vi)),
         "note": f"lexicon roots with < {MIN_FREQ} occurrences (or absent): cannot be embedded"},
        {"metric": "roots_without_vector", "value": int(freq.size - len(vocab)),
         "note": f"all roots with < {MIN_FREQ} occurrences: invisible to this method"},
    ])], ignore_index=True)

    # --- review list: top candidates plus 2 example ayahs each
    cand = scores.head(N_CANDIDATES).copy()
    ex_cols = {f"example_{n}_{c}": [] for n in (1, 2) for c in ("ref", "word_position", "ayah_arabic")}
    for r in cand.root_bw:
        own = morph[morph.root == r].drop_duplicates("ayah_key")
        own = own.assign(nlex=[int(lex_roots_per_ayah.get(k, 0)) for k in own.ayah_key])
        own = own.sort_values(["nlex", "surah", "ayah"], ascending=[False, True, True]).head(2)
        recs = list(own.itertuples()) + [None] * (2 - len(own))
        for n, e in enumerate(recs, start=1):
            ex_cols[f"example_{n}_ref"].append(f"{e.surah}:{e.ayah}" if e else "")
            ex_cols[f"example_{n}_word_position"].append(int(e.word_position_in_ayah) if e else pd.NA)
            ex_cols[f"example_{n}_ayah_arabic"].append(texts[(e.surah, e.ayah)] if e else "")
    for c, v in ex_cols.items():
        cand[c] = v
    cand["review_decision"] = ""   # for the human reviewer at Step 8; left blank here

    # --- lemma-level gaps inside roots the lexicon already covers
    covered = morph.lex_token
    lg = (morph[morph.root.isin(lexroots) & ~covered].groupby(["root", "lemma"]).size()
          .rename("frequency").reset_index())
    lg = lg[lg.frequency >= MIN_FREQ].sort_values(["frequency", "root", "lemma"], ascending=[False, True, True])
    lg["root_ar"] = lg.root.map(ar)
    lg["lemma_ar"] = lg.lemma.map(ar)
    lg["lexicon_domains_of_root"] = lg.root.map(lambda x: "|".join(sorted(lexroots[x])))
    lg = lg[["root", "root_ar", "lemma", "lemma_ar", "frequency", "lexicon_domains_of_root"]]

    # --- 2D map (UMAP) of every root with a vector
    import umap
    xy = umap.UMAP(n_neighbors=15, min_dist=0.1, metric="cosine", random_state=SEED).fit_transform(vec)
    cand_rank = dict(zip(cand.root_bw, cand["rank"]))
    sc = scores.set_index("root_bw")
    pts = pd.DataFrame({"root_bw": vocab, "root_ar": [ar(r) for r in vocab],
                        "frequency": [int(freq[r]) for r in vocab],
                        "umap_x": xy[:, 0], "umap_y": xy[:, 1]})
    pts["status"] = ["lexicon" if r in lexroots else ("candidate" if r in cand_rank else "other")
                     for r in vocab]
    pts["category"] = [("|".join(sorted(lexroots[r])) if r in lexroots
                        else sc.loc[r, "domain_guess"]) for r in vocab]
    pts["candidate_rank"] = pd.array([cand_rank.get(r, pd.NA) for r in vocab], dtype="Int64")
    pts["similarity_score"] = [np.nan if r in lexroots else sc.loc[r, "similarity_score"] for r in vocab]
    pts["top_lemmas_ar"] = ["|".join(ar(x) for x in lemmas[r]) for r in vocab]

    # --- write
    inputs = [MORPH, LEX, TEXT]
    files = {
        "lexicon_gap_candidates.csv": (cand, ["root_bw"]),
        "lexicon_gap_scores_all.csv": (scores, ["root_bw"]),
        "lexicon_lemma_gaps.csv": (lg, ["root", "lemma"]),
        "embedding_validity.csv": (val, ["metric"]),
        "embedding_map_points.csv": (pts, ["root_bw"]),
    }
    common = {
        "rank": "Rank by similarity_score (1 = most similar to the lexicon)",
        "root_bw": "QAC root, extended Buckwalter", "root_ar": "Root in Arabic script (display)",
        "frequency": "Occurrences of the root in the QAC word table",
        "n_ayahs": "Distinct ayahs containing the root",
        "top_lemmas_bw": "Up to 4 most frequent lemmas of the root (Buckwalter, |-separated)",
        "top_lemmas_ar": "Same lemmas in Arabic script",
        "similarity_score": (f"Ranking score: mean CSLS (hubness-corrected similarity) to the {K} nearest "
                             "lexicon roots, PPMI-SVD embedding"),
        "raw_cosine_score": f"Mean raw cosine to the {K} most cosine-similar lexicon roots (not hubness-corrected)",
        "neighbourhood_lexicon_share": "Share of the root's 10 nearest roots (whole vocabulary) that are lexicon roots",
        "hubness_r": f"r(x): mean cosine to the root's {K} nearest roots in the whole vocabulary (high = hub)",
        "nearest_lexicon_roots": "3 nearest lexicon roots by CSLS, shown with raw cosine",
        "domain_guess": f"Lexicon domain most common among the {K} nearest lexicon roots by CSLS (ties: alphabetical)",
        "domain_vote_share": "Share of the K neighbours carrying domain_guess",
        "ayah_cooccurrence_lift": ("Share of the root's ayahs containing a lexicon-matched word, divided by "
                                   "that share over all ayahs (gloss rules ignored, so an over-count)"),
        "review_decision": "Blank; for the human reviewer at Step 8 (include / exclude / note)",
    }
    for n in (1, 2):
        common[f"example_{n}_ref"] = (f"Example ayah {n} (surah:ayah): ayahs with the most distinct lexicon "
                                      "roots first, ties by mushaf order")
        common[f"example_{n}_word_position"] = f"Word position of the root in example ayah {n} (basmala = words 1-4)"
        common[f"example_{n}_ayah_arabic"] = f"Example ayah {n}, Tanzil Uthmani text"
    common.update({
        "root": "QAC root, extended Buckwalter", "lemma": "QAC lemma, extended Buckwalter",
        "lemma_ar": "Lemma in Arabic script (display)",
        "lexicon_domains_of_root": "Domains of the lexicon entries that use this root",
        "metric": "Diagnostic name", "value": "Diagnostic value", "note": "How the value was computed",
        "umap_x": "UMAP x (cosine, n_neighbors 15, min_dist 0.1, fixed seed)", "umap_y": "UMAP y",
        "status": "lexicon = root in the lexicon; candidate = in the top-N review list; other = neither",
        "category": "Lexicon domain(s) for lexicon roots; domain_guess for the rest",
        "candidate_rank": "Rank in the candidate list (blank if not a candidate)",
    })
    params = {"seed": SEED, "window": WINDOW, "min_freq": MIN_FREQ, "dim": DIM, "cds_alpha": CDS_ALPHA,
              "k": K, "n_candidates": N_CANDIDATES, "n_perm": N_PERM}
    for name, (df, keys) in files.items():
        df.to_csv(OUT / name, index=False)
        write_manifest(OUT / name, df, BUILDER, inputs, keys,
                       {c: common[c] for c in df.columns}, POLICY, extra={**LAYER, "parameters": params})

    make_map(pts, OUT / "embedding_map.html")
    print(val.to_string(index=False))
    print(f"\ncandidates: {len(cand)} of {len(scores)} scored roots; lemma gaps: {len(lg)}")
    print(cand[["rank", "root_bw", "root_ar", "frequency", "similarity_score", "domain_guess",
                "neighbourhood_lexicon_share", "top_lemmas_ar"]].head(60).to_string(index=False))


def make_map(pts, path):
    import plotly.graph_objects as go
    fig = go.Figure()
    palette = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2",
               "#7f7f7f", "#bcbd22", "#17becf", "#393b79"]
    domains = sorted({d for c in pts.category for d in c.split("|")})
    colour = {d: palette[i % len(palette)] for i, d in enumerate(domains)}

    def hover(df):
        return [f"<b>{r.root_ar}</b> ({r.root_bw})<br>freq {r.frequency}<br>{r.status}: {r.category}"
                + (f"<br>candidate #{r.candidate_rank}, score {r.similarity_score:.3f}"
                   if r.status == "candidate" else "")
                + f"<br>lemmas: {r.top_lemmas_ar}" for r in df.itertuples()]

    other = pts[pts.status == "other"]
    fig.add_trace(go.Scatter(x=other.umap_x, y=other.umap_y, mode="markers", name="other roots",
                             marker=dict(size=4, color="#c7c7c7"), text=hover(other),
                             hoverinfo="text", visible="legendonly"))
    for d in domains:
        lx = pts[(pts.status == "lexicon") & (pts.category.str.split("|").str[0] == d)]
        cd = pts[(pts.status == "candidate") & (pts.category == d)]
        fig.add_trace(go.Scatter(x=lx.umap_x, y=lx.umap_y, mode="markers+text", name=f"lexicon · {d}",
                                 legendgroup=d, marker=dict(size=9, color=colour[d]),
                                 text=lx.root_ar, textposition="top center", textfont=dict(size=9),
                                 hovertext=hover(lx), hoverinfo="text"))
        fig.add_trace(go.Scatter(x=cd.umap_x, y=cd.umap_y, mode="markers", name=f"candidate · {d}",
                                 legendgroup=d, marker=dict(size=8, color=colour[d], symbol="diamond-open",
                                                            line=dict(width=2)),
                                 hovertext=hover(cd), hoverinfo="text"))
    fig.update_layout(
        title=("Nature lexicon roots and gap candidates: UMAP of in-corpus PPMI-SVD root embeddings "
               "(EXPLORATORY; colour = lexicon domain, or guessed domain for candidates)"),
        template="plotly_white", height=850, legend=dict(itemclick="toggle", itemdoubleclick="toggleothers"),
        xaxis=dict(showticklabels=False, title=""), yaxis=dict(showticklabels=False, title=""))
    fig.write_html(path, include_plotlyjs=True, full_html=True,
                   config={"displaylogo": False, "scrollZoom": True})


if __name__ == "__main__":
    main()
