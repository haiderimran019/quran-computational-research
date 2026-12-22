"""D11 (EXPLORATORY): Ibn Kathir's Qur'an-to-Qur'an citations as a network.

Implements docs/citation_network.md (specification written before this code was run). Tracked
outputs hold ayah references and numbers only. No revelation period or order is read.

Run: python -m src.exploratory.citation_network
"""
from __future__ import annotations

import re
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from src.atlas.common import EXPLORATORY, write_manifest
from src.exploratory.kathir_citations import KATHIR, TEXT, extract
from src.exploratory.nature_questions import MENTIONS, MORPH, SB, run_test
from src.exploratory.open_meaning import TAFSIR, TRANSLATIONS, holm, load, surah_test, tokens

OUT = EXPLORATORY / "citation_network"
BUILDER = "src/exploratory/citation_network.py"
SEED = 20261221
N_PERM = 10000
TOP = 62
COMMON_ROOT_AYAHS = 100
POLICY = ("Exploratory. Describes how commentators link ayahs, not what the text intends or where it "
          "came from. References only, no commentary text. No revelation period or order is read.")


def build_edges(cit: pd.DataFrame, pas: pd.DataFrame, index: dict) -> pd.DataFrame:
    """Distinct verified arrows passage -> ayah index, own ayahs removed."""
    own = {p: {index[x] for x in a} for p, a in zip(pas.passage, pas.ayahs)}
    e = {(p, index[s, x]) for p, s, xs, ok in zip(cit.passage, cit.t_surah, cit.t_ayahs, cit.verified) if ok for x in xs}
    return pd.DataFrame(sorted(x for x in e if x[1] not in own[x[0]]), columns=["passage", "target"])


def passage_similarity(x, members: list[list[int]]) -> np.ndarray:
    """Best cosine between any ayah of the passage and every ayah (rows passages)."""
    out = np.empty((len(members), x.shape[0]), dtype=np.float32)
    for p, m in enumerate(members):
        s = x[m] @ x.T
        out[p] = (np.asarray(s.todense()) if hasattr(s, "todense") else s).max(0)
    return out


def percentile(sim, edges, p_surah, surah, band) -> np.ndarray:
    """Mid-rank percentile of each target among same-band ayahs outside the passage's surah."""
    out = np.empty(len(edges))
    for k, (p, t) in enumerate(edges):
        pool = sim[p][(surah != p_surah[p]) & (band == band[t])]
        out[k] = (np.sum(pool < sim[p, t]) + 0.5 * np.sum(pool == sim[p, t])) / len(pool)
    return out


def ranks(sim, edges, p_surah, surah) -> np.ndarray:
    """Pessimistic rank of each target among all ayahs outside the passage's surah."""
    return np.array([np.sum(sim[p][surah != p_surah[p]] >= sim[p, t]) for p, t in edges])


def returned(src: np.ndarray, dst_passage: np.ndarray, n: int) -> float:
    code = np.unique(src * n + dst_passage)
    s, d = code // n, code % n
    keep = s != d
    return float(np.isin(d[keep] * n + s[keep], code).mean())


def other_references(taf: pd.DataFrame, valid: set) -> list[tuple]:
    """(work, citing ayah index, candidate targets). Jalalayn prints 2:273 as 2273: keep every valid split."""
    out = []
    for work, pat in (("kashani", r"\bQ\.?\s*(\d{1,3}):(\d{1,3})"), ("jalalayn", r"\bQ\.?\s*(\d{2,6})\b")):
        for i, text in enumerate(taf[work]):
            for m in re.finditer(pat, text):
                if work == "kashani":
                    c = {(int(m[1]), int(m[2]))}
                else:
                    c = {(int(m[1][:k]), int(m[1][k:])) for k in (1, 2, 3) if m[1][k:] and m[1][k] != "0"}
                c &= valid
                if c:
                    out.append((work, i, frozenset(c)))
    return out


def analyse():
    rng = np.random.default_rng(SEED)
    a, t, taf, _, roots = load()
    keys = list(zip(a.surah, a.ayah))
    index = {k: i for i, k in enumerate(keys)}
    cit, pas = extract()
    members = [[index[x] for x in m] for m in pas.ayahs]
    edges = build_edges(cit, pas, index)
    surah, band = a.surah.to_numpy(), a.length_band.to_numpy()
    p_surah = np.array([surah[m[0]] for m in members])
    P, T = edges.passage.to_numpy(), edges.target.to_numpy()
    a["times_cited"] = np.bincount(T, minlength=len(a))
    a["cited"] = a.times_cited > 0

    x_root = TfidfVectorizer(analyzer=lambda s: sorted(s)).fit_transform(roots)
    joined = [" ".join(r) for r in t.to_numpy()]
    x_tr = TfidfVectorizer(analyzer=tokens, sublinear_tf=True, min_df=2).fit_transform(joined)
    x_lsa = normalize(TruncatedSVD(100, random_state=SEED).fit_transform(x_tr))
    cross = p_surah[P] != surah[T]
    ce = list(zip(P[cross], T[cross]))
    rows, recall, rk = [], [], {}
    for name, x in (("roots", x_root), ("translations", x_tr), ("latent_semantic", x_lsa)):
        sim = passage_similarity(x, members)
        pc = percentile(sim, ce, p_surah, surah, band)
        rk[name] = ranks(sim, ce, p_surah, surah)
        recall.append({"method": name, "arrows": len(ce), "mean_percentile": pc.mean(), "median_rank": np.median(rk[name]),
                       **{f"recall_at_{k}": np.mean(rk[name] <= k) for k in (1, 10, 100, 1000)}})
        if name == "roots":
            rows.append({"test": "N1_shared_roots", "role": "planned", "n": len(ce), "observed": pc.mean(), "expected": .5,
                         **surah_test(pc - .5, p_surah[P[cross]], rng)})
    best = np.min([rk[k] for k in rk], axis=0)
    recall.append({"method": "any_of_three", "arrows": len(ce), "mean_percentile": np.nan, "median_rank": np.median(best),
                   **{f"recall_at_{k}": np.mean(best <= k) for k in (1, 10, 100, 1000)}})

    # N2: concentration
    def concentration(counts, top=TOP):
        return np.sort(counts)[::-1][:top].sum() / counts.sum()
    # one commentary passage often cites a run of consecutive ayahs; N2 also checked on runs' first ayah
    for tag, tt in (("", T), ("_run_heads_only", edges.groupby("passage").target.transform(
            lambda s: s.where(s.diff() != 1)).dropna().astype(int).to_numpy())):
        counts = np.bincount(tt, minlength=len(a))
        rate = pd.Series(counts).groupby(band).transform("mean").to_numpy()
        pr = rate / rate.sum()
        obs, null = concentration(counts), np.array([concentration(rng.multinomial(len(tt), pr)) for _ in range(N_PERM)])
        rows.append({"test": "N2_key_verses" + tag, "role": "sensitivity" if tag else "planned", "n": len(tt), "observed": obs,
                     "expected": null.mean(), "estimate": obs - null.mean(), "p": (np.sum(null >= obs) + 1) / (N_PERM + 1)})

    def odds(name, role, d, cols):
        r = run_test(d, "cited", cols, name, role, rng, n_perm=N_PERM, boot=True)
        return {"test": name, "role": role, "n": r["ayahs"], "observed": r["share_nature"], "expected": r["share_other"],
                "estimate": r["cmh_odds_ratio"], "ci_low": r["boot_ci_low"], "ci_high": r["boot_ci_high"], "p": r["perm_p_two_sided"]}
    rows.append(odds("N3_nature_cited", "planned", a, SB))
    rows.append(odds("N3_exact_length", "sensitivity", a, ["surah", "ayah_word_count"]))
    rows.append(odds("N3_without_sky_earth_only", "sensitivity", a[~a.only_sky_earth].reset_index(drop=True), SB))
    # post hoc: are nature ayahs general evidence, or do nature passages cite nature?
    nat = a.nature.to_numpy()
    p_nat = np.array([nat[m].any() for m in members])
    for tag, mask in (("_explaining_nature_passages", p_nat[P]), ("_explaining_other_passages", ~p_nat[P])):
        a["cited"] = np.bincount(T[mask], minlength=len(a)) > 0
        rows.append(odds("N3" + tag, "post_hoc", a, SB))
    a["cited"] = np.bincount(T[cross], minlength=len(a)) > 0
    rows.append(odds("N3_cited_from_other_surahs", "sensitivity", a, SB))
    a["cited"] = a.times_cited > 0

    # N4: reciprocity on passages; shuffling keeps how often each passage cites and is cited
    owner = np.empty(len(a), int)
    for p, m in enumerate(members):
        owner[m] = p
    n = len(members)
    for tag, mask in (("", np.ones(len(P), bool)), ("_cross_surah", cross)):
        s, d = P[mask], owner[T[mask]]
        obs = returned(s, d, n)
        null = np.array([returned(s, rng.permutation(d), n) for _ in range(2000)])
        rows.append({"test": "N4_mutual" + tag, "role": "sensitivity" if tag else "planned", "n": len(s), "observed": obs,
                     "expected": null.mean(), "estimate": obs / null.mean(), "p": (np.sum(null >= obs) + 1) / 2001})

    e_pairs = set(zip(P, owner[T]))
    mutual = np.array([p != owner[x] and (owner[x], p) in e_pairs for p, x in zip(P, T)])

    # N5: agreement with other commentators
    made = {p: set() for p in range(n)}
    for p, x in zip(P, T):
        made[p].add(keys[x])
    refs = other_references(taf, set(keys))
    refs = [(w, i, c) for w, i, c in refs if not c & {keys[k] for k in members[owner[i]]}]

    def agree(rs, src):
        return float(np.mean([bool(c & made[owner[i]]) for (_, _, c), i in zip(rs, src)]))
    for tag, rs in (("", refs), ("_jalalayn", [r for r in refs if r[0] == "jalalayn"]), ("_kashani", [r for r in refs if r[0] == "kashani"])):
        src, w = np.array([r[1] for r in rs]), np.array([r[0] for r in rs])
        obs, null = agree(rs, src), []
        for _ in range(N_PERM if not tag else 2000):
            q = src.copy()
            for k in np.unique(w):
                q[w == k] = rng.permutation(q[w == k])
            null.append(agree(rs, q))
        null = np.array(null)
        rows.append({"test": "N5_other_commentators" + tag, "role": "sensitivity" if tag else "planned", "n": len(rs), "observed": obs,
                     "expected": null.mean(), "estimate": obs - null.mean(), "p": (np.sum(null >= obs) + 1) / (len(null) + 1)})
    r = pd.DataFrame(rows)
    pl = r.role.eq("planned")
    r.loc[pl, "holm_p"] = holm(r.p[pl].to_numpy())

    freq = Counter(z for s in roots for z in s)
    e = pd.DataFrame({"passage_surah": p_surah[P], "passage_first_ayah": [keys[members[p][0]][1] for p in P],
                      "passage_last_ayah": [keys[members[p][-1]][1] for p in P], "cited_surah": surah[T],
                      "cited_ayah": a.ayah.to_numpy()[T], "passage": P, "target": T})
    proots = [set().union(*(roots[i] for i in m)) for m in members]
    e["shared_content_roots"] = [sum(freq[z] <= COMMON_ROOT_AYAHS for z in proots[p] & roots[x]) for p, x in zip(P, T)]
    e["shared_roots"] = [len(proots[p] & roots[x]) for p, x in zip(P, T)]
    e["mutual"] = mutual
    for k in rk:
        e.loc[cross, f"rank_{k}"] = rk[k]
    by = edges.groupby("passage").target.agg(sorted)
    pairs = Counter((x, y) for s in by for x, y in combinations(s, 2) if abs(x - y) > 3 or surah[x] != surah[y])
    co = pd.DataFrame([(*keys[x], *keys[y], k, len(roots[x] & roots[y])) for (x, y), k in pairs.most_common() if k >= 3],
                      columns=["surah_a", "ayah_a", "surah_b", "ayah_b", "passages", "shared_roots"])
    return a, cit, pas, e, r, pd.DataFrame(recall), co


def write(df, name, keys, desc):
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / name, index=False, float_format="%.6g")
    src = [MORPH, MENTIONS, TRANSLATIONS, TAFSIR, TEXT] + sorted(KATHIR.glob("*.json"))
    write_manifest(OUT / name, df, BUILDER, src, keys, desc, POLICY,
                   {"dataset_layer": "results/exploratory", "status": "exploratory (planned, not pre-registered)",
                    "parameters": {"seed": SEED, "n_perm": N_PERM, "top": TOP, "common_root_ayahs": COMMON_ROOT_AYAHS}})


def main() -> None:
    a, cit, pas, e, r, rec, co = analyse()
    write(r, "citation_network_tests.csv", ["test"], {
        "test": "Test name (docs/citation_network.md).", "role": "planned | sensitivity | post_hoc.", "n": "Arrows, ayahs or references.",
        "observed": "Observed share or mean.", "expected": "Null mean, 0.5, or the other group's share.",
        "estimate": "Difference (N1, N2, N5), odds ratio (N3) or ratio (N4).", "ci_low": "Surah-bootstrap 2.5 %.",
        "ci_high": "Surah-bootstrap 97.5 %.", "p": "Permutation or sign-flip p (N2, N4, N5 one-sided as predicted).",
        "holm_p": "Holm over the five planned tests."})
    write(rec, "link_recovery.csv", ["method"], {
        "method": "Similarity used.", "arrows": "Cross-surah arrows.", "mean_percentile": "Mean percentile among same-length ayahs.",
        "median_rank": "Median rank among all other-surah ayahs.", **{f"recall_at_{k}": f"Share ranked in the top {k}." for k in (1, 10, 100, 1000)}})
    write(e.drop(columns=["passage", "target"]), "citations.csv", ["passage_surah", "passage_first_ayah", "cited_surah", "cited_ayah"], {
        "passage_surah": "Surah explained.", "passage_first_ayah": "First ayah explained.", "passage_last_ayah": "Last ayah explained.",
        "cited_surah": "Cited surah.", "cited_ayah": "Cited ayah.", "shared_content_roots": "Shared roots found in at most 100 ayahs.",
        "shared_roots": "All shared roots.", "mutual": "The cited ayah's passage cites this passage back.", **{f"rank_{k}": f"Rank of the cited ayah by {k} similarity (other surahs)." for k in ("roots", "translations", "latent_semantic")}})
    write(a[["surah", "ayah", "ayah_word_count", "nature", "times_cited"]].sort_values("times_cited", ascending=False, kind="stable"),
          "key_verses.csv", ["surah", "ayah"], {"surah": "Surah.", "ayah": "Ayah.", "ayah_word_count": "Words.",
          "nature": "Strict nature mention.", "times_cited": "Passages citing this ayah."})
    write(co, "cited_together.csv", ["surah_a", "ayah_a", "surah_b", "ayah_b"], {
        "surah_a": "First ayah.", "ayah_a": "First ayah.", "surah_b": "Second ayah.", "ayah_b": "Second ayah.",
        "passages": "Passages citing both (3 or more).", "shared_roots": "Roots the two share."})
    pd.set_option("display.width", 250)
    print(len(cit), cit.verified.sum(), len(e), "cited ayahs", int((a.times_cited > 0).sum()))
    print(r.round(4).to_string()); print(rec.round(3).to_string())
    x = e[e.passage_surah != e.cited_surah]
    print("no shared root", (x.shared_roots == 0).mean(), "hidden bridges", (x.shared_content_roots == 0).mean())
    print("mutual and beyond rank 500 in every method, no shared root of <=100 ayahs",
          int((x.mutual & (x.filter(like="rank_").min(axis=1) > 500) & (x.shared_content_roots == 0)).sum()))
    print(a.nlargest(25, "times_cited")[["surah", "ayah", "times_cited", "nature"]].T.to_string())
    print(len(co), co.head(25).to_string())


if __name__ == "__main__":
    main()
