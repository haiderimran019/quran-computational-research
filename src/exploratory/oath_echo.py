"""D11 (exploratory): Do the things the Qur'an swears by come back later in the same surah?

Classical writers on the Qur'an's oaths (Ibn al-Qayyim, *al-Tibyān fī aqsām al-Qur'ān*; al-Farāhī,
*Imʿān fī aqsām al-Qur'ān*) argue that what is sworn by is chosen as *evidence* for what follows:
the oath sets up the surah's theme. A simple, testable trace of that idea: the roots of the
sworn-by objects should reappear in the rest of the surah more than the roots sworn by in
OTHER surahs do.

Test: swap permutation. Every surah with a divine oath keeps its own text; the set of sworn-by
roots is shuffled between surahs. If the own-surah echo is higher than for shuffled sets, the
oath objects are tied to their surah's content. Oaths by "Allah" and "your Lord" are dropped
(those words recur everywhere). Oath ayahs themselves are excluded from the echo count.

Exploratory, not pre-registered. Uses only the oath detector output and QAC roots.
Run: python -m src.exploratory.oath_echo
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "exploratory" / "oath_echo"
SEED = 20261220
N_PERM = 20000
DROP_ROOTS = {"Alh", "rbb"}


def build():
    o = pd.read_csv(ROOT / "results/exploratory/oaths/oath_objects.csv")
    s = pd.read_csv(ROOT / "results/exploratory/oaths/oath_series.csv")
    o = o[(o.oath_status == "oath") & (o.speaker_final == "divine")]
    s = s[(s.oath_status == "oath") & (s.speaker_final == "divine")]
    o = o[o.object_root.notna() & ~o.object_root.isin(DROP_ROOTS)]
    roots = o.groupby("surah")["object_root"].apply(lambda x: frozenset(x))
    nat = o.groupby("surah")["object_in_strict_nature_lexicon"].any()
    oath_ayahs = {}
    for r in s.itertuples():
        if r.surah in roots.index:
            oath_ayahs.setdefault(r.surah, set()).update(range(r.ayah_start, r.ayah_end + 1))
    jawab = s[s.surah.isin(roots.index)].groupby("surah")["jawab_ayah"].apply(
        lambda x: set(int(v) for v in x.dropna()))

    occ = pd.read_csv(ROOT / "data/processed/unified_root_occurrences.csv",
                      usecols=["surah", "ayah", "root"])
    occ = occ[occ.root.notna()]
    surahs = list(roots.index)
    rest, jaw = {}, {}
    for su in surahs:
        t = occ[occ.surah == su]
        rest[su] = t[~t.ayah.isin(oath_ayahs[su])].root.to_numpy()
        jaw[su] = t[t.ayah.isin(jawab.get(su, set())) & ~t.ayah.isin(oath_ayahs[su])].root.to_numpy()
    return surahs, roots, nat, rest, jaw, oath_ayahs


def echo_matrix(surahs, roots, tokens):
    """M[i, j] = share of surah i's non-oath root tokens that belong to surah j's oath roots."""
    n = len(surahs)
    M = np.full((n, n), np.nan)
    for i, si in enumerate(surahs):
        toks = tokens[si]
        if len(toks) == 0:
            continue
        for j, sj in enumerate(surahs):
            M[i, j] = np.isin(toks, list(roots[sj])).mean()
    return M


def swap_test(M, rng, keep):
    idx = np.where(keep)[0]
    sub = M[np.ix_(idx, idx)]
    obs = np.nanmean(np.diag(sub))
    n = len(idx)
    perm = np.empty(N_PERM)
    for k in range(N_PERM):
        p = rng.permutation(n)
        perm[k] = np.nanmean(sub[np.arange(n), p])
    off = sub[~np.eye(n, dtype=bool)]
    return {"n_surahs": n, "own_echo_mean": obs, "other_echo_mean": np.nanmean(off),
            "ratio": obs / np.nanmean(off),
            "perm_p_one_sided": (np.sum(perm >= obs) + 1) / (N_PERM + 1)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    surahs, roots, nat, rest, jaw, oath_ayahs = build()
    M = echo_matrix(surahs, roots, rest)
    J = echo_matrix(surahs, roots, jaw)
    has_rest = np.array([len(rest[s]) >= 20 for s in surahs])
    has_jaw = np.array([len(jaw[s]) > 0 for s in surahs])
    isnat = np.array([bool(nat[s]) for s in surahs])

    rows = []
    for name, mat, keep in [
        ("rest_of_surah_all", M, has_rest),
        ("rest_of_surah_nature_oaths", M, has_rest & isnat),
        ("rest_of_surah_non_nature_oaths", M, has_rest & ~isnat),
        ("jawab_ayah_all", J, has_jaw),
    ]:
        r = swap_test(mat, rng, keep)
        r["test"] = name
        rows.append(r)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "d11_swap_tests.csv", index=False)

    per = []
    for i, su in enumerate(surahs):
        others = np.delete(M[i], i)
        per.append({"surah": su, "oath_roots": " ".join(sorted(roots[su])),
                    "nature_oath": bool(nat[su]), "oath_ayahs": len(oath_ayahs[su]),
                    "rest_tokens": len(rest[su]), "own_echo": M[i, i],
                    "mean_other_echo": np.nanmean(others),
                    "rank_of_own_among_all": int((np.sum(others > M[i, i]) + 1))
                    if not np.isnan(M[i, i]) else None,
                    "n_candidates": len(surahs)})
    per = pd.DataFrame(per).sort_values("own_echo", ascending=False)
    per.to_csv(OUT / "d11_per_surah.csv", index=False)
    # Semantic version: cosine between the oath block's mean LSA vector and the mean LSA
    # vector of the rest of the surah (lemma LSA, 32 dims), swap-tested the same way.
    lsa = pd.read_csv(ROOT / "data/processed/atlas/ayah_lemma_lsa.csv")
    cols = [c for c in lsa.columns if c.startswith("lsa_")]
    def mean_vec(su, ayahs, inside):
        t = lsa[lsa.surah == su]
        t = t[t.ayah.isin(ayahs)] if inside else t[~t.ayah.isin(ayahs)]
        v = t[cols].to_numpy().mean(axis=0) if len(t) else np.full(len(cols), np.nan)
        return v / np.linalg.norm(v)
    A = np.array([mean_vec(su, oath_ayahs[su], True) for su in surahs])
    B = np.array([mean_vec(su, oath_ayahs[su], False) for su in surahs])
    S = B @ A.T  # S[i, j] = cos(rest of surah i, oath block of surah j)
    r = swap_test(S, rng, has_rest)
    r["test"] = "semantic_lsa_rest_vs_oath_block"
    res = pd.concat([res, pd.DataFrame([r])], ignore_index=True)
    res.to_csv(OUT / "d11_swap_tests.csv", index=False)
    print(res.round(4).to_string())
    print(per.round(4).to_string())


if __name__ == "__main__":
    main()
