"""Atmosphere pilot AP-1: independent verification (preregistered).

Does NOT read nature_word_matches.csv or import atmosphere_pilot.py.
Stage words are re-identified directly in morphology_word_dataset.csv from
(root, lemma) sets typed here separately from the lexicon file, passages are
re-derived, and the null is computed EXACTLY: per passage, C-D under a uniform
permutation has an exact distribution (enumerated over k! orders, k <= 4);
the total is the convolution of the per-passage distributions.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations

import pandas as pd

from src.atlas.common import EXPLORATORY, PROCESSED

OUT = EXPLORATORY / "atmosphere_pilot"

# (root, lemma) -> stage, typed independently (QAC Buckwalter)
S = {
    ("rwH", "riyH"): 1, ("ESr", "<iEoSaAr"): 1,
    ("sHb", "saHaAb"): 2, ("gmm", "gama`m"): 2, ("mzn", "muzon"): 2, ("ESr", "muEoSira`t"): 2,
    ("mTr", "m~aTar"): 3, ("mTr", ">umoTirato"): 3, ("mTr", "m~umoTir"): 3, ("gyv", "gayov"): 3,
    ("gyv", "yugaAvu2"): 3, ("wdq", "wadoq"): 3, ("brd", "barad"): 3, ("Tll", "Tal~"): 3,
    ("nbt", ">an[bata"): 4, ("nbt", "nabaAt"): 4, ("nbt", "tan[butu"): 4,
    ("zrE", "zaroE"): 4, ("zrE", "tazoraEu"): 4, ("zrE", "z~a`riEuwn"): 4, ("zrE", "z~ur~aAE"): 4,
    ("vmr", "vamara`t"): 4, ("vmr", "vamar"): 4, ("vmr", "vamarap"): 4, ("vmr", ">avomara"): 4,
    ("xDr", "xuDor"): 4, ("xDr", ">axoDar"): 4, ("xDr", "muxoDar~ap"): 4, ("xDr", "xaDir"): 4,
    ("Hbb", "Hab~"): 4, ("Hbb", "Hab~ap"): 4,
}
WATER = ("mwh", "maA^'")
EARTH = ("ArD", ">aroD")
GIVE_LIFE = {("Hyy", ">aHoyaA"), ("Hyy", "muHoY")}
GLOSS_REQUIRED = {("Hbb", "Hab~"), ("Hbb", "Hab~ap")}   # grain/seed sense only (lexicon gloss rule)


def main():
    m = pd.read_csv(PROCESSED / "morphology_word_dataset.csv",
                    usecols=["surah", "ayah", "word_position_in_ayah", "lemma", "root"])
    g = pd.read_csv(PROCESSED / "world/word_semantic_domains.csv",
                    usecols=["surah", "ayah", "word_position_in_ayah", "gloss_en"])
    m = m.merge(g, on=["surah", "ayah", "word_position_in_ayah"], how="left")
    key = list(zip(m.root, m.lemma))
    nzl = set(zip(m.surah[m.root == "nzl"], m.ayah[m.root == "nzl"]))
    earth = {(s, a) for (s, a, k) in zip(m.surah, m.ayah, key) if k == EARTH}
    stage = []
    for s, a, k, gl in zip(m.surah, m.ayah, key, m.gloss_en.fillna("")):
        st = S.get(k)
        if k in GLOSS_REQUIRED and not any(w in gl.lower() for w in ("grain", "seed")):
            st = None
        if k == WATER and (s, a) in nzl:
            st = 3
        if k in GIVE_LIFE and (s, a) in earth:
            st = 4
        stage.append(st)
    m["stage"] = stage
    sm = m.dropna(subset=["stage"]).astype({"stage": int})

    passages = []
    for s, gs in sm.groupby("surah"):
        ays = sorted(gs.ayah.unique())
        run = [ays[0]]
        for a in ays[1:] + [10**9]:
            if a - run[-1] <= 2:
                run.append(a)
                continue
            seg = gs[gs.ayah.between(run[0], run[-1])].sort_values(["ayah", "word_position_in_ayah"])
            order = seg.drop_duplicates("stage").stage.tolist()
            if len(set(order)) >= 2 and ({2, 3} & set(order)):
                passages.append((s, run[0], run[-1], tuple(order)))
            run = [a]

    def cd(o):
        return sum(1 if o[i] < o[j] else -1 for i, j in combinations(range(len(o)), 2))

    T = sum(cd(o) for *_, o in passages)
    dist = Counter({0: 1.0})
    for *_, o in passages:
        k = len(o)
        per = Counter(cd(p) for p in permutations(range(k)))
        tot = sum(per.values())
        new = Counter()
        for v1, p1 in dist.items():
            for v2, c2 in per.items():
                new[v1 + v2] += p1 * c2 / tot
        dist = new
    p_exact = sum(pr for v, pr in dist.items() if v >= T)

    prim = pd.read_csv(OUT / "ap1_passages.csv")
    a_set = {(r.surah, r.ayah_start, r.ayah_end, r.stage_order) for r in prim.itertuples()}
    b_set = {(s, a0, a1, "-".join(map(str, o))) for s, a0, a1, o in passages}
    res = pd.DataFrame([{
        "n_passages_verify": len(passages), "n_passages_primary": len(prim),
        "passage_sets_identical": a_set == b_set,
        "only_in_primary": "; ".join(map(str, sorted(a_set - b_set))),
        "only_in_verify": "; ".join(map(str, sorted(b_set - a_set))),
        "T_verify": T, "p_exact_one_sided": p_exact,
    }])
    res.to_csv(OUT / "ap1_verification.csv", index=False)
    pd.set_option("display.width", 250)
    print(res.T.to_string())


if __name__ == "__main__":
    main()
