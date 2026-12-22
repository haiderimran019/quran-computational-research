"""S1: did science replace the early authorities, or join them?  Plan: prereg/S1_displacement.md

Run:  .venv-embed/bin/python -m src.kg.studies.s1_displacement
"""
from __future__ import annotations

import re
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd
import statsmodels.api as sm

from ..common import RESULTS, SEED, norm, save_json
from .tafsir_text import entries, nature_verses, surah_sizes

NAMES = """ابن عباس،مجاهد،قتاده،عكرمه،الضحاك،السدي،سعيد بن جبير،الحسن البصري،ابن مسعود،ابن زيد،مقاتل،عطاء،ابن جريج،
الربيع بن انس،ابو العاليه،الشعبي،ابن عمر،ابي بن كعب"""
SHII = "الصادق،الباقر،ابي جعفر،ابي عبد الله"
SCIENCE = """العلم الحديث،العلوم الحديثه،الجاذبيه،الكهرباء،الاكسجين،الهيدروجين،الكيمياء،الفيزياء،الجيولوجيا،المجموعه الشمسيه،
الغلاف الجوي،المجرات،التلسكوب،المجهر،الميكروب،الاكتشافات"""


def rx(names: str) -> re.Pattern:
    """Any of these names, whole words, with or without a one-letter prefix (and, so, by, for, like)."""
    return re.compile(r"\b[وفبلك]?(?:" + "|".join(norm(n) for n in names.replace("\n", "").split("،")) + r")\b")


RX = {"auth": rx(NAMES), "auth_shii": rx(NAMES + "،" + SHII), "science": rx(SCIENCE)}


def count(text: str) -> tuple[int, int, int]:
    return tuple(sum(1 for _ in r.finditer(text)) for r in RX.values())


def slope(d: pd.DataFrame, y: str) -> float:
    """How much more often (log scale) y occurs per word when an entry is fully about nature verses."""
    X = np.column_stack([np.ones(len(d)), d.nature, np.log(d.n_verses), d.g1, d.g2])
    X = X[:, [i == 0 or X[:, i].std() > 0 for i in range(X.shape[1])]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(sm.GLM(d[y].to_numpy(), X, family=sm.families.Poisson(), offset=np.log(d.words.to_numpy())).fit().params[1])


def gap(g: pd.Series, modern: pd.Series, rng, stat=np.mean, n: int = 10_000) -> dict:
    x, m = g.to_numpy(), modern.to_numpy()
    f = lambda k: stat(x[k]) - stat(x[~k])
    obs = f(m)
    null = np.array([f(rng.permutation(m)) for _ in range(n)])
    a, b = x[m], x[~m]
    boot = [stat(rng.choice(a, len(a))) - stat(rng.choice(b, len(b))) for _ in range(4000)]
    return {"difference": round(float(obs), 3), "ci95": [round(float(z), 3) for z in np.percentile(boot, [2.5, 97.5])],
            "p": round((1 + int((np.abs(null) >= abs(obs) - 1e-12).sum())) / (n + 1), 5),
            "modern_gap": round(float(stat(a)), 3), "older_gap": round(float(stat(b)), 3), "n_modern": len(a), "n_older": len(b)}


def main() -> None:
    rng = np.random.default_rng(SEED)
    e = entries()
    e = e[(e.method != "gloss") & (e.verses_covered >= 4000) & (e.work != "sabuni_ibnkathir")
          & ((e.death_ah >= 1300) | (e.death_ah < 1250))].reset_index(drop=True)
    with Pool(4) as pool:
        c = np.array(pool.map(count, e.text, chunksize=300))
    e["auth"] = np.where(e.tradition == "shii", c[:, 1], c[:, 0]); e["science"] = c[:, 2]
    e = e.drop(columns="text")
    nat = nature_verses()
    e["n_verses"] = e.ayah_to - e.ayah_from + 1
    e["nature"] = [np.mean([(s, a) in nat for a in range(f, l + 1)]) for s, f, l in zip(e.surah, e.ayah_from, e.ayah_to)]
    third = pd.qcut(surah_sizes(), 3, labels=False)
    e["g1"], e["g2"] = (e.surah.map(third) == 1).astype(float), (e.surah.map(third) == 2).astype(float)

    w = e.groupby("work").agg(death_ah=("death_ah", "first"), tradition=("tradition", "first"), entries=("words", "size"),
                              words=("words", "sum"), auth=("auth", "sum"), science=("science", "sum"))
    ok = w[(w.entries >= 300) & (w.auth >= 200)].copy()
    groups = {k: g for k, g in e.groupby("work")}
    ok["gap"] = [slope(groups[k], "auth") for k in ok.index]
    ok["modern"] = ok.death_ah >= 1300
    short = {}
    for k in ok.index:
        d = groups[k][groups[k].n_verses <= 5]
        if len(d) >= 200 and d.auth.sum() >= 100:
            short[k] = slope(d, "auth")
    ok["gap_short_entries"] = pd.Series(short)
    ok["auth_per_1000"] = (1000 * ok.auth / ok.words).round(3); ok["science_per_1000"] = (1000 * ok.science / ok.words).round(4)

    out = {"main": gap(ok.gap, ok.modern, rng), "median": gap(ok.gap, ok.modern, rng, np.median)}
    s = ok[ok.tradition == "sunni"]; out["sunni_only"] = gap(s.gap, s.modern, rng)
    s = ok.drop(ok.words.idxmax()); out["without_longest_work"] = gap(s.gap, s.modern, rng)
    s = ok.dropna(subset=["gap_short_entries"]); out["entries_of_5_verses_or_fewer"] = gap(s.gap_short_entries, s.modern, rng)
    # manipulation check: science words at nature verses, modern works (all of them, also those with few authorities)
    chk = {k: slope(groups[k], "science") for k in w[(w.death_ah >= 1300) & (w.science >= 20)].index}
    v = np.array(list(chk.values()))
    out["check_science_words"] = {"works": len(v), "mean_slope": round(float(v.mean()), 3), "works_above_zero": int((v > 0).sum()),
                                  "older_works_total_hits": int(w[w.death_ah < 1250].science.sum()),
                                  "modern_works_total_hits": int(w[w.death_ah >= 1300].science.sum())}
    out["left_out_too_few_citations"] = sorted(set(w.index) - set(ok.index))
    save_json(out, RESULTS / "S1" / "result.json")
    ok.round(4).to_csv(RESULTS / "S1" / "works.csv")
    for k, x in out.items():
        print(k, x)


if __name__ == "__main__":
    main()
