"""D14 (exploratory): 51:47 around the world. How do translations in 30 languages render
*wa-innā la-mūsiʿūn*?

Codes (assigned by reading each rendering; table: data/reference/musiun_51_47_codes.csv):
  P  power / ability   ("We are able", the reading of Tafsir al-Jalalayn: mūsiʿūn = qādirūn)
  W  static vastness   ("We made it vast", "gave it expanse": a finished act or a quality)
  A  agent noun        ("We are its wideners": literal, leaves the time open)
  E  ongoing expansion ("We are expanding it", "We keep widening it", "constantly", "always")
Duplicate texts, transliterations and machine-like texts are left uncoded.

This is about reception: how translators read the verse. It says nothing about cosmology.
Run: python -m src.exploratory.musiun_world
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "exploratory" / "musiun_world"
ORDER = ["P", "W", "A", "E"]
NAMES = {"P": "power / ability", "W": "made it vast (static)", "A": "'wideners' (literal)",
         "E": "is expanding it (ongoing)"}
LANG = {"ara": "Arabic tafsir", "aze": "Azerbaijani", "bos": "Bosnian", "bul": "Bulgarian",
        "ces": "Czech", "deu": "German", "eng": "English", "fas": "Persian", "fin": "Finnish",
        "fra": "French", "hrv": "Croatian", "hun": "Hungarian", "ind": "Indonesian",
        "ita": "Italian", "kaz": "Kazakh", "mkd": "Macedonian", "msa": "Malay", "nld": "Dutch",
        "nor": "Norwegian", "pol": "Polish", "por": "Portuguese", "ron": "Romanian",
        "rus": "Russian", "spa": "Spanish", "sqi": "Albanian", "srp": "Serbian",
        "swe": "Swedish", "tgk": "Tajik", "tur": "Turkish", "ukr": "Ukrainian", "urd": "Urdu",
        "uzb": "Uzbek"}


def year_num(y):
    if pd.isna(y):
        return None
    s = str(y)
    digits = "".join(ch for ch in s[:4] if ch.isdigit())
    if len(digits) == 4:
        return int(digits)
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(ROOT / "data/reference/musiun_51_47_codes.csv")
    c = c[c.code.isin(ORDER)].copy()
    c["lang"] = c.edition.str[:3].map(LANG)
    c["year"] = c.year_approx.apply(year_num)

    tab = c.groupby("lang").code.value_counts().unstack(fill_value=0).reindex(columns=ORDER, fill_value=0)
    tab["n"] = tab.sum(axis=1)
    tab["share_E"] = tab.E / tab.n
    tab["share_P"] = tab.P / tab.n
    tab = tab.sort_values(["share_E", "n"], ascending=[False, False])
    tab.to_csv(OUT / "d14_by_language.csv")

    dated = c[c.year.notna()]
    era = dated.assign(era=pd.cut(dated.year, [0, 1974, 1999, 2100],
                                  labels=["before 1975", "1975-1999", "2000 on"]))
    era_t = era.groupby("era", observed=True).code.value_counts(normalize=True).unstack(fill_value=0)
    era_n = era.groupby("era", observed=True).size().rename("n")
    era_t = era_t.reindex(columns=ORDER, fill_value=0).join(era_n)
    era_t.to_csv(OUT / "d14_by_era_dated_only.csv")
    overall = c.code.value_counts().reindex(ORDER)
    overall.to_csv(OUT / "d14_overall.csv")

    # figure: stacked bars per language (languages with >= 3 coded renderings)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = tab[tab.n >= 3].copy()
    t = t.sort_values("share_E")
    share = t[ORDER].div(t.n, axis=0)
    colors = {"P": "#3b5b92", "W": "#9fb3d1", "A": "#e6c27a", "E": "#c05a2b"}
    fig, ax = plt.subplots(figsize=(8, 0.34 * len(t) + 1.4))
    left = pd.Series(0.0, index=share.index)
    for k in ORDER:
        ax.barh(share.index, share[k], left=left, color=colors[k], label=NAMES[k], height=0.72)
        left += share[k]
    for i, (lang, n) in enumerate(t.n.items()):
        ax.text(1.01, i, f"n={n}", va="center", fontsize=7)
    ax.set_xlim(0, 1.08)
    ax.set_xlabel("share of translations")
    ax.set_title("51:47 wa-innā la-mūsiʿūn: how translations render it", fontsize=10)
    ax.legend(ncol=2, fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.04))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "d14_musiun_by_language.png", dpi=160)

    pd.set_option("display.width", 200)
    print(overall.to_string())
    print(tab.to_string())
    print(era_t.round(2).to_string())


if __name__ == "__main__":
    main()
