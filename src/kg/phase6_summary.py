"""Phase 6: joint Holm correction over the eight registered tests, one chart per study, human-check sheets."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import PRIVATE, RESULTS, SEED, norm, root_key
from .s4_predict import verses

BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#666666", "#191919"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc", "figure.dpi": 150,
                     "axes.titlelocation": "left", "axes.titlesize": 11, "axes.titleweight": "bold"})
load = lambda s: json.loads((RESULTS / s / "results.json").read_text())


def holm() -> pd.DataFrame:
    s1, s2, s3, s4, s5 = (load(f"S{i}") for i in range(1, 6))
    rows = [("H1a", s1["H1a_old"]["p_one_sided"], f"rate ratio {s1['H1a_old']['rate_ratio']}", s1["H1a_old"]["rate_ratio"] >= 1.25),
            ("H1b", s1["H1b_science"]["p_one_sided"], f"ratio of ratios {s1['H1b_science']['ratio_of_ratios']}", s1["H1b_science"]["ratio_of_ratios"] >= 1.25),
            ("H2a", s2["H2a"]["p_one_sided"], f"rho {s2['H2a']['rho']}", s2["H2a"]["rho"] >= .15),
            ("H2b", s2["H2b"]["p_two_sided"], f"difference {s2['H2b']['adjusted_difference']} meanings", abs(s2["H2b"]["adjusted_difference"]) >= .10),
            ("H3a", s3["H3a"]["p_one_sided"], f"{s3['H3a']['share_attested']:.0%} vs {s3['H3a']['null_share']:.0%} by chance", True),
            ("H3b", s3["H3b"]["p_one_sided"], f"{s3['H3b']['share_used_by_2_authors']:.0%} vs {s3['H3b']['null_share']:.0%} by chance", True),
            ("H4", s4["H4_no_copying"]["p_two_sided"], f"gap {100 * s4['H4_no_copying']['gap']:+.1f} points (nature easier)", abs(s4["H4_no_copying"]["gap"]) >= .02),
            ("H5", s5["H5"]["p_two_sided"], f"difference {100 * s5['H5']['adjusted_difference']:+.1f} points", abs(s5["H5"]["adjusted_difference"]) >= .03)]
    d = pd.DataFrame(rows, columns=["test", "p", "effect", "big_enough"]).sort_values("p")
    d["p_holm"] = np.minimum(1, np.maximum.accumulate(d.p * np.arange(len(d), 0, -1)))
    d["registered_verdict"] = np.where((d.p_holm < .05) & d.big_enough, "yes", "no")
    d = d.sort_values("test")
    d.round(5).to_csv(RESULTS / "phase6_tests.csv", index=False)
    return d


def save(fig, study):
    fig.tight_layout(); fig.savefig(RESULTS / study / "figure.png", facecolor="white"); plt.close(fig)


def figures():
    # S1: pooled rate by era, two panels because old and modern science are different measures
    p = pd.read_csv(RESULTS / "S1/per_work.csv")
    p["era"] = pd.cut(p.death_ah, [0, 500, 700, 900, 1100, 1300, 1500], labels=["to 500", "501-700", "701-900", "901-1100", "1101-1300", "1301+"])
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, c, title in zip(axes, ("old", "modern"), ("Old science terms", "Modern science terms")):
        for g, col in (("nature", BLUE), ("plain", ORANGE)):
            p["k"] = p[f"{c}_{g}_per_10k"] * p[f"words_{g}"]
            s = p.groupby("era", observed=True)[["k", f"words_{g}"]].sum()
            y = s.k / s[f"words_{g}"]
            ax.plot(range(len(y)), y, color=col, lw=2, marker="o", ms=6, label=f"{g} verses")
        ax.set_xticks(range(len(y)), y.index, rotation=30, ha="right"); ax.set_title(title); ax.set_xlabel("author's death (AH)")
    axes[0].set_ylabel("terms per 10,000 words"); axes[0].legend(frameon=False)
    save(fig, "S1")

    # S2: mean senses by frequency
    r = pd.read_csv(RESULTS / "S2/roots.csv")
    j = r[r.jawzi.notna()]
    fig, ax = plt.subplots(figsize=(6, 3.8))
    for f, col, lab in ((False, GREY, "other roots"), (True, BLUE, "nature roots")):
        q = j[j.nature == f]
        ax.scatter(q.quran_tokens, q.jawzi, s=34 if f else 22, color=col, alpha=1 if f else .45, edgecolor="white", lw=.8, label=f"{lab} ({len(q)})", zorder=3 if f else 2)
    ax.set_xscale("log"); ax.set_xlabel("uses in the Qur'an (log scale)"); ax.set_ylabel("senses listed by Ibn al-Jawzi")
    ax.set_title("Common words are listed with more senses"); ax.legend(frameon=False)
    save(fig, "S2")

    # S3: authors per claim
    c = pd.read_csv(RESULTS / "S3/claims.csv").sort_values(["authors_before_700", "id"])
    fig, ax = plt.subplots(figsize=(7.5, 7.4))
    y = np.arange(len(c)); bad = c.id.eq(5).to_numpy()
    ax.barh(y[~bad], c.authors_before_700[~bad], color=BLUE, height=.62)
    ax.barh(y[bad], c.authors_before_700[bad], color="white", edgecolor=GREY, hatch="////", height=.62)
    for yy, n, b in zip(y, c.authors_before_700, bad):
        ax.text(n + .3, yy, f"{n}  (all false matches when read)" if b else str(n), va="center", fontsize=8, color=GREY)
    ax.set_yticks(y, [f"{v}  {m}" for v, m in zip(c.verse, c.modern_claim)], fontsize=8)
    ax.set_xlabel("authors who died before 700 AH with the sense word near the verse's word")
    ax.set_title("Most of the senses are old", loc="left"); ax.set_xlim(0, 31); ax.set_ylim(-.7, len(c) - .3)
    save(fig, "S3")

    # S4: success rates in the main and equal-length versions
    s = load("S4"); names = [("H4_main", "As written"), ("H4_no_copying", "Copied text\nremoved"), ("control_equal_length", "Equal text\nlength"), ("control_shuffled_pool", "Early tafsir\nshuffled")]
    fig, ax = plt.subplots(figsize=(7, 3.8)); x = np.arange(len(names))
    for k, (g, col) in enumerate((("nature", BLUE), ("plain", ORANGE))):
        v = [100 * s[n][f"success_{g}"] for n, _ in names]
        ax.bar(x + (k - .5) * .34, v, .32, color=col, label=f"{g} verses")
        for a, b in zip(x, v):
            ax.text(a + (k - .5) * .34, b + 1.5, f"{b:.0f}", ha="center", fontsize=8, color=GREY)
    ax.axhline(5, color=GREY, lw=1, ls="--"); ax.text(3.42, 6.5, "chance\n5%", fontsize=8, color=GREY); ax.set_xlim(-.5, 3.8)
    ax.set_xticks(x, [n for _, n in names]); ax.set_ylabel("right verse picked out of 20 (%)"); ax.set_ylim(0, 112)
    ax.set_title("The small nature gap goes away at equal text length"); ax.legend(frameon=False, loc="upper right")
    save(fig, "S4")

    # S5: gap per translator
    s = load("S5"); d = pd.Series(s["each_translator"]).mul(100).sort_values()
    fig, ax = plt.subplots(figsize=(6.5, 3.6)); y = np.arange(len(d))
    ax.axvspan(-3, 3, color="#efefef", zorder=0); ax.axvline(0, color=GREY, lw=1)
    ax.scatter(d, y, s=50, color=BLUE, zorder=3)
    ax.set_yticks(y, [x.replace("ur.", "") for x in d.index]); ax.set_xlim(-6, 6)
    ax.set_xlabel("extra keeping of many-meaning roots (percentage points)\nshaded: too small to count, as registered")
    ax.set_title("No Urdu translator reaches the registered size")
    save(fig, "S5")


def sheets():
    """Private: they quote third-party text. S1, S3 and S5 sheets are written by their own scripts."""
    out = PRIVATE / "review"
    r = pd.read_csv(RESULTS / "S2/roots.csv")
    L = pd.read_parquet(PRIVATE / "lex_sense.parquet"); L = L[L.dict == "maqayis"]
    first = L.groupby("root_key").sense_text.apply(lambda s: " ".join(s)[:300])
    q = r[r.nature & r.asl_ibn_faris.notna()]
    q.assign(ibn_faris_opening=[first.get(root_key(x), "") for x in q.root_ar], count_is_right="", is_nature_root="", notes="")[
        ["root_ar", "asl_ibn_faris", "ibn_faris_opening", "count_is_right", "is_nature_root", "notes"]].to_csv(out / "S2_ibn_faris_counts.csv", index=False)
    v = verses(); d = pd.read_parquet(PRIVATE / "s4/nocopy.parquet")
    d = d[(d.ok == 0) & (v.group.to_numpy()[d.verse] == "nature")].sample(60, random_state=SEED)
    e = pd.read_parquet(PRIVATE / "study_entries.parquet", columns=["work", "surah", "ayah_from", "clean"]).drop_duplicates(["work", "surah", "ayah_from"]).set_index(["work", "surah", "ayah_from"]).clean
    k = [(w, int(v.surah[i]), int(v.ayah[i])) for w, i in zip(d.work, d.verse)]
    pd.DataFrame({"work": [x[0] for x in k], "verse": [f"{x[1]}:{x[2]}" for x in k], "comment": [" ".join(e[x].split()[:80]) for x in k],
                  "why_it_failed": "", "new_topic_or_noise": ""}).to_csv(out / "S4_failed_nature_queries.csv", index=False)
    return {p.name: len(pd.read_csv(p)) for p in sorted(out.glob("*.csv"))}


if __name__ == "__main__":
    print(holm().to_string(index=False)); figures(); print(sheets())
