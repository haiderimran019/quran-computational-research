"""D12 (exploratory): Have English translations of nature verses drifted toward modern science?

The Arabic does not change; its English renderings do. From the 1970s the "scientific miracle"
(i'jaz 'ilmi) movement read modern science into verses such as 23:14 ('alaqa: "clot" ->
"clinging thing"), 51:47 (musi'un: "We have power" -> "We are expanding it") and 21:33 (falak:
"sphere" -> "orbit"). This script measures that drift across 28 English translations from 1734
to 2016. It studies how the text has been RECEIVED; it says nothing about the text's origin.

Two measures:
  A. Key-verse coding: for 10 contested words in nature verses, a rule decides whether each
     translator's rendering uses the classical or the modern-scientific reading.
  B. Science vocabulary: per translator, how many modern-science words (orbit, atom, embryo,
     universe, gas ...) appear per 10,000 words, in nature ayahs and in other ayahs.

Translation texts are NOT committed (data/restricted/translations/, licences vary). Only
derived counts are written. Years are first-publication years of the English translation,
from general reference knowledge; treat them as approximate (+/- a few years).

Run: python -m src.exploratory.translation_science_drift
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
TR = ROOT / "data/restricted/translations"
OUT = ROOT / "results" / "exploratory" / "translation_science_drift"

# edition -> (label, approximate first-publication year, translator background)
EDITIONS = {
    "eng_georgesale": ("George Sale", 1734, "non-Muslim"),
    "eng_johnmedowsrodwe": ("J. M. Rodwell", 1861, "non-Muslim"),
    "eng_edwardhenrypalm": ("E. H. Palmer", 1880, "non-Muslim"),
    "eng_mohammedmarmadu": ("M. Pickthall", 1930, "Muslim"),
    "eng_yusufaliorig": ("Yusuf Ali (original)", 1934, "Muslim"),
    "eng_abdulmajiddarya": ("A. M. Daryabadi", 1941, "Muslim"),
    "eng_ajarberry": ("A. J. Arberry", 1955, "non-Muslim"),
    "eng_njdawood": ("N. J. Dawood", 1956, "non-Muslim"),
    "eng_mohammadhabibsh": ("M. H. Shakir", 1968, "Muslim"),
    "eng_muhammadtaqiudd": ("Hilali & Khan", 1977, "Muslim"),
    "eng_muhammadasad": ("Muhammad Asad", 1980, "Muslim"),
    "eng_muhammadsarwar": ("M. Sarwar", 1981, "Muslim"),
    "eng_ahmedali": ("Ahmed Ali", 1984, "Muslim"),
    "eng_abulalamaududi": ("Maududi (tr. Ansari)", 1988, "Muslim"),
    "eng_ummmuhammad": ("Saheeh International", 1997, "Muslim"),
    "eng_muhammadmahmoud": ("M. M. Ghali", 1997, "Muslim"),
    "eng_safiurrahmanalm": ("Mubarakpuri (Ibn Kathir abr.)", 2000, "Muslim"),
    "eng_aliquliqarai": ("A. Q. Qarai", 2003, "Muslim"),
    "eng_abdelhaleem": ("M. A. S. Abdel Haleem", 2004, "Muslim"),
    "eng_aishabewley": ("Aisha Bewley", 2005, "Muslim"),
    "eng_aliunal": ("Ali Unal", 2006, "Muslim"),
    "eng_drlalehbakhtiar": ("Laleh Bakhtiar", 2007, "Muslim"),
    "eng_wahiduddinkhan": ("Wahiduddin Khan", 2009, "Muslim"),
    "eng_talalitani": ("Talal Itani", 2012, "Muslim"),
    "eng_thestudyquran": ("The Study Quran", 2015, "Muslim"),
    "eng_safikaskas": ("Safi Kaskas", 2015, "Muslim"),
    "eng_mustafakhattabg": ("Mustafa Khattab", 2016, "Muslim"),
}

# Contested words. modern / classical are regexes tried on the lower-cased verse.
KEY_ITEMS = [
    ("alaqa", "'alaqa (stage after the drop)", [(22, 5), (23, 14), (40, 67), (75, 38), (96, 2)],
     r"cling|leech|leach|hang|suspend|adher|attached|embryo|germ-cell", r"\bclots?\b|blood|congeal"),
    ("musiun", "musi'un (51:47)", [(51, 47)], r"\bexpand(ing|er|ers|ed|s)?\b", r"vast|ample|means|wide|potent|powerful|sustain|spacious|expanse|extent"),
    ("falak", "falak (21:33, 36:40)", [(21, 33), (36, 40)], r"orbit", r"sphere|firmament|circle|course|celestial|heaven"),
    ("mustaqarr", "li-mustaqarrin laha (36:38)", [(36, 38)], r"orbit|stability of it",
     r"resting|rest|appointed|fixed|abode|term|dwelling|halt"),
    ("dukhan", "dukhan (41:11)", [(41, 11)], r"\bgas|nebul", r"smoke|fume|vapou?r"),
    ("aqtar", "aqtar (55:33)", [(55, 33)], r"\bspace\b|outer", r"region|bound|zone|border|confines|limits|realms|side"),
    ("dahaha", "dahaha (79:30)", [(79, 30)], r"\begg|ovoid|ostrich", r"spread|extend|stretch|expand|flat"),
    ("awtad", "awtad (78:7)", [(78, 7)], r"stabili|anchor|root", r"\bpegs?\b|stakes|tent|props"),
    ("raj", "dhat al-raj' (86:11)", [(86, 11)], r"revolv|rotat|cycl", r"rain"),
    ("jibal_marr", "mountains pass like clouds (27:88)", [(27, 88)], r"rotat|motion of the earth|earth.s (rotation|movement)|orbit",
     r"pass|float|cloud"),
]

SCIENCE_WORDS = r"\b(orbit\w*|atom\w*|molecul\w*|cells?|cellular|genes?|genetic\w*|embryo\w*|zygote\w*|fetus|foetus|ovum|sperm\w*|chromosom\w*|galax\w*|universe|cosmos|cosmic|nebul\w*|gas(es|eous)?|gravit\w*|planet\w*|expan\w*|evolution\w*|oxygen|photosynth\w*|energy|matter|particles?|atmospher\w*|physic\w*|biolog\w*|scien\w*|chemical\w*|magnet\w*|electr\w*)\b"


def load_text(ed: str) -> dict:
    d = json.load(open(TR / f"{ed}.json", encoding="utf8"))["quran"]
    return {(int(v["chapter"]), int(v["verse"])): v["text"] for v in d}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    nat = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    nature_keys = set(map(tuple, nat[["surah", "ayah"]].drop_duplicates().to_numpy()))

    texts = {ed: load_text(ed) for ed in EDITIONS}

    # ---- A. key items
    rows = []
    for ed, (label, year, bg) in EDITIONS.items():
        t = texts[ed]
        for item, desc, refs, mod, cla in KEY_ITEMS:
            for ref in refs:
                s = t.get(ref, "").lower()
                m, c = bool(re.search(mod, s)), bool(re.search(cla, s))
                code = "modern" if m and not c else "classical" if c and not m else \
                       "both" if m and c else "neither"
                rows.append({"edition": ed, "translator": label, "year": year, "background": bg,
                             "item": item, "surah": ref[0], "ayah": ref[1], "code": code})
    key = pd.DataFrame(rows)
    key.to_csv(OUT / "d12_key_item_codes.csv", index=False)

    # per translator x item: modern share (both counts as half)
    key["score"] = key.code.map({"modern": 1.0, "both": 0.5, "classical": 0.0, "neither": np.nan})
    per_item = key.groupby(["translator", "year", "background", "item"]).score.mean().reset_index()
    wide = per_item.pivot_table(index=["translator", "year", "background"], columns="item",
                                values="score").reset_index().sort_values("year")
    wide["modern_index"] = wide[[i[0] for i in KEY_ITEMS]].mean(axis=1)
    wide.to_csv(OUT / "d12_modern_index_by_translator.csv", index=False)

    # ---- B. science vocabulary rate
    vrows = []
    for ed, (label, year, bg) in EDITIONS.items():
        t = texts[ed]
        for part, keys in [("nature", [k for k in t if k in nature_keys]),
                           ("other", [k for k in t if k not in nature_keys])]:
            words = hits = 0
            for k in keys:
                s = t[k].lower()
                words += len(s.split())
                hits += len(re.findall(SCIENCE_WORDS, s))
            vrows.append({"translator": label, "year": year, "background": bg, "part": part,
                          "words": words, "science_hits": hits,
                          "per_10k_words": 1e4 * hits / words})
    voc = pd.DataFrame(vrows)
    voc.to_csv(OUT / "d12_science_vocab_rates.csv", index=False)

    # ---- tests: Spearman with year (Muslim translators only, and all)
    trows = []
    for subset, w in [("all", wide), ("muslim_only", wide[wide.background == "Muslim"])]:
        rho, p = spearmanr(w.year, w.modern_index, nan_policy="omit")
        trows.append({"measure": "modern_index", "subset": subset, "n": len(w), "rho": rho, "p": p})
        for part in ["nature", "other"]:
            v = voc[(voc.part == part) & voc.translator.isin(w.translator)]
            rho, p = spearmanr(v.year, v.per_10k_words)
            trows.append({"measure": f"science_vocab_{part}", "subset": subset, "n": len(v),
                          "rho": rho, "p": p})
    # gap nature - other per translator, vs year
    g = voc.pivot_table(index=["translator", "year"], columns="part", values="per_10k_words").reset_index()
    g["gap"] = g.nature - g.other
    rho, p = spearmanr(g.year, g.gap)
    trows.append({"measure": "science_vocab_nature_minus_other", "subset": "all", "n": len(g), "rho": rho, "p": p})
    tests = pd.DataFrame(trows)
    tests.to_csv(OUT / "d12_trend_tests.csv", index=False)

    # before/after 1975 by item (share modern)
    key["era"] = np.where(key.year < 1975, "before_1975", "1975_on")
    era = key.dropna(subset=["score"]).groupby(["item", "era"]).score.mean().unstack()
    era.to_csv(OUT / "d12_item_by_era.csv")

    # first translator (by year) to use the modern reading, per item
    first = (key[key.code.isin(["modern", "both"])].sort_values("year")
             .groupby("item").first()[["translator", "year", "surah", "ayah", "code"]])
    first.to_csv(OUT / "d12_first_modern_rendering.csv")

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for bg, mk, col in [("non-Muslim", "s", "#8a8a8a"), ("Muslim", "o", "#1f6f5c")]:
        w = wide[wide.background == bg]
        ax.scatter(w.year, w.modern_index, marker=mk, color=col, label=f"{bg} translator", zorder=3)
    k = 0
    for _, r in wide.iterrows():
        if r.modern_index >= 0.3 or r.year < 1800:
            ax.annotate(r.translator, (r.year, r.modern_index), fontsize=7,
                        xytext=(4, 4 if k % 2 == 0 else -10), textcoords="offset points")
            k += 1
    ax.axvline(1976, color="#c05a2b", lw=1, ls="--")
    ax.text(1972, 0.53, "Bucaille 1976", fontsize=7, color="#c05a2b", ha="right")
    ax.set_xlabel("first publication of the English translation (approx.)")
    ax.set_ylabel("share of 10 contested words\nrendered with the modern-science reading")
    ax.set_ylim(-0.03, 0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "d12_modern_index_by_year.png", dpi=160)

    pd.set_option("display.width", 250)
    print(wide.round(2).to_string())
    print(era.round(2).to_string())
    print(tests.round(4).to_string())
    print(voc.pivot_table(index=["year", "translator"], columns="part", values="per_10k_words").round(1).to_string())


if __name__ == "__main__":
    main()
