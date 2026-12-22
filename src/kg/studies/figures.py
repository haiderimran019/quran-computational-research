"""One picture per study, drawn only from results/kg/S*/.  Run: .venv-embed/bin/python -m src.kg.studies.figures"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ..common import RESULTS

BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "ytick.left": False, "xtick.bottom": False})


def start(title, sub, h=3.2):
    f, ax = plt.subplots(figsize=(7.2, h)); f.subplots_adjust(left=.30, right=.96, top=1 - .78 / h, bottom=.55 / h)
    f.text(.02, 1 - .28 / h, title, fontsize=11.5, weight="bold"); f.text(.02, 1 - .52 / h, sub, fontsize=8.5, color=SOFT)
    ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
    return f, ax


def intervals(ax, rows, xlabel):
    """rows: (label, estimate, low, high, is_main)"""
    for i, (lab, e, a, b, main) in enumerate(rows[::-1]):
        c = BLUE if main else SOFT
        ax.plot([a, b], [i, i], color=c, lw=2, solid_capstyle="round"); ax.plot(e, i, "o", ms=8, color=c, mec="white", mew=1.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]]); ax.axvline(0, color=INK, lw=1); ax.set_xlabel(xlabel)
    ax.set_ylim(-.6, len(rows) - .4)


def load(s, name="result.json"):
    return json.loads((RESULTS / s / name).read_text())


def save(f, s):
    f.savefig(RESULTS / s / "figure.png", dpi=200, facecolor="white", metadata={"Software": None}); plt.close(f)


def main():
    w = pd.read_csv(RESULTS / "S1/works.csv"); r = load("S1")["main"]
    f, ax = start("S1: science did not push out the early authorities", "Each dot is one tafsir. Left of 0 = names early authorities less at nature verses.", 2.7)
    rng = np.random.default_rng(1)
    for y, (m, c, lab) in enumerate([(True, ORANGE, "Modern, died 1300 AH+"), (False, BLUE, "Older, died before 1250 AH")]):
        g = w[w.modern == m].gap
        ax.plot(g, y + rng.uniform(-.16, .16, len(g)), "o", ms=7, color=c, alpha=.75, mec="white", mew=1)
        ax.plot([g.mean()] * 2, [y - .32, y + .32], color=INK, lw=2)
        ax.text(g.mean(), y + .36, f"mean {g.mean():+.2f}", ha="center", fontsize=8)
    ax.set_yticks([0, 1], ["Modern\n(died 1300 AH or later)", "Older\n(died before 1250 AH)"]); ax.set_ylim(-.5, 1.6)
    ax.axvline(0, color=GRID, lw=1.5); ax.set_xlabel("Change in naming early authorities at nature verses (log rate)"); save(f, "S1")

    d = load("S2"); k = load("S2", "sabuni.json")["sabuni_legal_vs_nature"]
    names = [("main", "Ibn Faris' counts (main test)"), ("no_frequency_correction", "…without frequency correction"),
             ("ibn_al_jawzi_listed", "Ibn al-Jawzi's list")]
    rows = [(l, d[n]["effect"], *d[n]["ci95"], n == "main") for n, l in names] + [("al-Sabuni's legal verses (n = 39)", k["effect"], *k["ci95"], False)]
    f, ax = start("S2: the answer changes with the scholar who counts", "Ruling verses minus nature verses. Left of 0 = rulings use fewer many-meaning roots.", 2.9)
    intervals(ax, rows, "Difference in share of words with a many-meaning root (95 % interval)"); save(f, "S2")

    d = load("S3"); f, ax = start("S3: flexible matching \"finds\" real and scrambled facts equally often", "Share of 10-word stretches that match at least one fact, when any dictionary meaning is allowed.", 3)
    for i, (t, lab) in enumerate([("poetry", "Pre-Islamic poetry"), ("quran", "Qur'an")]):
        u = d[f"{t}_flexible"]["units_with_any"]
        for off, key, c in ((.19, "true_facts", BLUE), (-.19, "scrambled_facts", ORANGE)):
            ax.barh(i + off, 100 * u[key], .34, color=c); ax.text(100 * u[key] + .8, i + off, f"{100 * u[key]:.0f} %", va="center")
    ax.set_yticks([0, 1], ["Pre-Islamic poetry", "Qur'an"]); ax.set_xlim(0, 62); ax.set_xlabel("Percent of stretches")
    h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, ORANGE)]
    ax.legend(h, ["Real facts (cloud-rain)", "Scrambled facts (cloud-blood)"], frameon=False, loc="lower right", bbox_to_anchor=(1.02, .98), ncol=2, fontsize=8)
    save(f, "S3")

    d = load("S4"); names = [("main", "Nature verses (main test)"), ("same_method_pairs", "…same method only"), ("within_300_years", "…within 300 years"),
                             ("without_imam_names", "…without imams' names"), ("rulings_instead_of_nature", "Ruling verses (control)")]
    o = d["overall_distance"]; gap = o["cross_school"] - o["same_school"]
    f, ax = start("S4: nature verses are not special common ground", f"Left of 0 = the schools move closer. For scale: the usual gap between the schools is {gap:.4f}.", 3.2)
    intervals(ax, [(l, d[n]["T"], *d[n]["ci95"], n == "main") for n, l in names], "Change in the gap between Sunni and Shii wording (95 % interval)"); ax.set_xlim(-.008, .008); save(f, "S4")

    d = load("S5"); names = [("main", "Urdu, Ibn al-Jawzi (main test)"), ("askari", "Urdu, al-Askari's counts"), ("ibn_faris", "Urdu, Ibn Faris' counts"),
                             ("mostly_nouns", "Urdu, nouns only"), ("persian", "Persian translations")]
    f, ax = start("S5: disputed words are not kept in Arabic more often", "Right of 0 = roots with more meanings are left untranslated more often.", 3.2)
    intervals(ax, [(l, d[n]["rho"], *d[n]["ci95"], n == "main") for n, l in names], "Rank correlation after controls (95 % interval)"); ax.set_xlim(-.45, .45); save(f, "S5")


if __name__ == "__main__":
    main()
