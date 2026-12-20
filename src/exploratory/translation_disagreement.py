"""D13 (exploratory): Where do translators disagree most? A "difficulty map" of the Qur'an.

For every ayah, compare 24 English translations (1930 onward) pairwise. Disagreement =
1 - mean Jaccard overlap of their content-word sets (lower-cased, simple stemming, stop words
and bracketed additions removed). High disagreement = translators chose different words for the
same Arabic, a sign of real ambiguity, rare vocabulary or theological choice.

Questions:
  1. Are nature ayahs harder (more disagreement) than other ayahs of the same surah and length?
  2. Which nature domains are hardest?
  3. Which nature ayahs are the hardest of all (for human reading)?

Exploratory. Translation texts are not committed.
Run: python -m src.exploratory.translation_disagreement
"""
from __future__ import annotations

import json
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[2]
TR = ROOT / "data/restricted/translations"
OUT = ROOT / "results" / "exploratory" / "translation_disagreement"

EDITIONS = ["eng_mohammedmarmadu", "eng_yusufaliorig", "eng_abdulmajiddarya", "eng_ajarberry",
            "eng_njdawood", "eng_mohammadhabibsh", "eng_muhammadtaqiudd", "eng_muhammadasad",
            "eng_muhammadsarwar", "eng_ahmedali", "eng_abulalamaududi", "eng_ummmuhammad",
            "eng_muhammadmahmoud", "eng_safiurrahmanalm", "eng_aliquliqarai", "eng_abdelhaleem",
            "eng_aishabewley", "eng_aliunal", "eng_drlalehbakhtiar", "eng_wahiduddinkhan",
            "eng_talalitani", "eng_thestudyquran", "eng_safikaskas", "eng_mustafakhattabg"]

STOP = set("""a an the and or but if then so of to in on at by for with from into onto upon unto
as is are was were be been being am do does did done have has had having it its it's this that
these those there here who whom whose which what when where why how all any each every some such
no not nor only own same than too very can will shall would should could may might must i me my
we us our ours you your yours he him his she her hers they them their theirs o oh thee thou thy
thine ye hath doth unto verily indeed surely truly also even just yet still ever one which whoso
whoever whatever said say says""".split())

BRACKETS = re.compile(r"\([^)]*\)|\[[^\]]*\]|˹[^˺]*˺|\{[^}]*\}|⌊[^⌋]*⌋|\d+")
WORD = re.compile(r"[a-z]+")


def stem(w: str) -> str:
    for suf in ("ings", "ing", "edly", "ed", "es", "s", "ly", "eth", "est"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def bag(text: str) -> frozenset:
    t = BRACKETS.sub(" ", text.lower().replace("’", "'"))
    return frozenset(stem(w) for w in WORD.findall(t) if w not in STOP and len(w) > 1)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    texts = {}
    for ed in EDITIONS:
        d = json.load(open(TR / f"{ed}.json", encoding="utf8"))["quran"]
        texts[ed] = {(int(v["chapter"]), int(v["verse"])): bag(v["text"]) for v in d}

    ayah = pd.read_csv(ROOT / "data/processed/master_ayah_dataset.csv",
                       usecols=["surah", "ayah", "word_count", "relative_position"])
    rows = []
    pairs = list(combinations(EDITIONS, 2))
    for s, a in zip(ayah.surah, ayah.ayah):
        bags = [texts[e].get((s, a), frozenset()) for e in EDITIONS]
        js = []
        for i, j in combinations(range(len(bags)), 2):
            u = len(bags[i] | bags[j])
            if u:
                js.append(len(bags[i] & bags[j]) / u)
        # how many content words the translators agree on (in >= 75% of versions)
        cnt = {}
        for b in bags:
            for w in b:
                cnt[w] = cnt.get(w, 0) + 1
        core = sum(1 for w, c in cnt.items() if c >= 0.75 * len(bags))
        vocab = len(cnt)
        rows.append({"surah": s, "ayah": a, "disagreement": 1 - np.mean(js) if js else np.nan,
                     "distinct_english_words": vocab, "core_words": core,
                     "mean_english_words": np.mean([len(b) for b in bags])})
    df = ayah.merge(pd.DataFrame(rows), on=["surah", "ayah"])

    nat = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    na = nat.groupby(["surah", "ayah"]).agg(domains=("domain", lambda x: sorted(set(x))),
                                             concepts=("concept_id", lambda x: sorted(set(x)))).reset_index()
    df = df.merge(na, on=["surah", "ayah"], how="left")
    df["nature"] = df.domains.notna().astype(int)
    df["domains"] = df.domains.apply(lambda d: d if isinstance(d, list) else [])
    df["concepts"] = df.concepts.apply(lambda d: d if isinstance(d, list) else [])
    df["log_len"] = np.log(df.word_count)

    # residual disagreement after length + surah (a per-ayah "difficulty" score)
    m0 = smf.ols("disagreement ~ log_len + I(log_len**2) + C(surah)", data=df).fit()
    df["difficulty_resid"] = m0.resid

    res = []
    m = smf.ols("disagreement ~ nature + log_len + I(log_len**2) + relative_position + C(surah)",
                data=df).fit(cov_type="cluster", cov_kwds={"groups": df.surah})
    res.append({"test": "nature_vs_other", "coef": m.params["nature"],
                "ci_low": m.conf_int().loc["nature", 0], "ci_high": m.conf_int().loc["nature", 1],
                "p": m.pvalues["nature"], "n_flag": int(df.nature.sum()),
                "mean_flag": df.loc[df.nature == 1, "disagreement"].mean(),
                "mean_other": df.loc[df.nature == 0, "disagreement"].mean()})
    doms = sorted({d for ds in df.domains for d in ds})
    for d in doms:
        df["f"] = df.domains.apply(lambda ds, d=d: int(d in ds))
        sub = df[(df.f == 1) | (df.nature == 0)]
        m = smf.ols("disagreement ~ f + log_len + I(log_len**2) + relative_position + C(surah)",
                    data=sub).fit(cov_type="cluster", cov_kwds={"groups": sub.surah})
        res.append({"test": f"domain_{d}", "coef": m.params["f"], "ci_low": m.conf_int().loc["f", 0],
                    "ci_high": m.conf_int().loc["f", 1], "p": m.pvalues["f"], "n_flag": int(df.f.sum()),
                    "mean_flag": df.loc[df.f == 1, "disagreement"].mean(),
                    "mean_other": df.loc[df.nature == 0, "disagreement"].mean()})
    res = pd.DataFrame(res)
    k = len(res) - 1
    dm = res.test.str.startswith("domain_")
    order = res.loc[dm, "p"].rank(method="first")
    res.loc[dm, "holm_p"] = np.minimum(1, (res.loc[dm, "p"] * (k - order + 1)))
    res.to_csv(OUT / "d13_tests.csv", index=False)

    # concept-level difficulty (mean residual), concepts with >= 8 ayahs
    crow = []
    for c in sorted({c for cs in df.concepts for c in cs}):
        sel = df.concepts.apply(lambda cs, c=c: c in cs)
        if sel.sum() >= 8:
            crow.append({"concept": c, "n_ayahs": int(sel.sum()),
                         "mean_difficulty_resid": df.loc[sel, "difficulty_resid"].mean(),
                         "se": df.loc[sel, "difficulty_resid"].std() / np.sqrt(sel.sum())})
    conc = pd.DataFrame(crow).sort_values("mean_difficulty_resid", ascending=False)
    conc.to_csv(OUT / "d13_concept_difficulty.csv", index=False)

    out = df.drop(columns=["f"]).copy()
    out["domains"] = out.domains.apply(" ".join)
    out["concepts"] = out.concepts.apply(" ".join)
    out.to_csv(OUT / "d13_ayah_disagreement.csv", index=False)
    top = out[out.nature == 1].sort_values("difficulty_resid", ascending=False).head(30)
    top[["surah", "ayah", "word_count", "disagreement", "difficulty_resid", "concepts"]].to_csv(
        OUT / "d13_hardest_nature_ayahs.csv", index=False)
    easy = out[out.nature == 1].sort_values("difficulty_resid").head(15)
    easy[["surah", "ayah", "word_count", "disagreement", "difficulty_resid", "concepts"]].to_csv(
        OUT / "d13_easiest_nature_ayahs.csv", index=False)

    pd.set_option("display.width", 220)
    print(res.round(4).to_string())
    print(conc.head(15).round(4).to_string())
    print(conc.tail(10).round(4).to_string())
    print(top.head(20)[["surah", "ayah", "word_count", "disagreement", "difficulty_resid", "concepts"]].round(3).to_string())


if __name__ == "__main__":
    main()
