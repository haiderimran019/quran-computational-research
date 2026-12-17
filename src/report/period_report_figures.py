"""Figures for docs/report/nature_makki_madani.md, drawn only from the committed outputs of the
pre-registered real run (results/confirmatory/natural_world_period/, commit d06c996).

Run: python -m src.report.period_report_figures
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.atlas.common import RESULTS, ROOT  # noqa: E402

RUN = RESULTS / "confirmatory" / "natural_world_period"
OUT = ROOT / "docs" / "report" / "figures"
MAKKI, MADANI = "#257de0", "#f47230"     # validated categorical slots 1 and 2 (light)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
LABELS = {"C3": "C3  Appeal to observation\n(\"have you not seen\", \"look\")",
          "C2": "C2  Framed as a ruling\n(\"O you who believe\", commands)",
          "C1": "C1  Verse mentions nature"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK,
                     "svg.fonttype": "none", "savefig.dpi": 200})


def _log_ticks(ax, ticks):
    ax.set_xscale("log")
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{x:g}" for x in ticks])


def _clean(ax):
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)


def fig_primary(t):
    p = t.set_index("test").loc[["C3", "C2", "C1"]]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    y = np.arange(len(p))[::-1]
    ax.axvline(1, color=INK2, lw=1, ls="--")
    for yi, (tid, r) in zip(y, p.iterrows()):
        ax.plot([r.ci_low, r.ci_high], [yi, yi], color=INK, lw=2, solid_capstyle="round")
        ax.plot(r.estimate, yi, "o", ms=9, color=MADANI if r.estimate > 1 else MAKKI,
                mec="white", mew=2, zorder=3)
        ax.text(1.02, yi, f"OR {r.estimate:.2f}\nHolm p = {r.p_holm:.3f}",
                transform=ax.get_yaxis_transform(), va="center", color=INK, fontsize=10)
    ax.set_xlim(0.3, 3.5)
    _log_ticks(ax, [0.33, 0.5, 1, 2, 3])
    ax.set_yticks(y)
    ax.set_yticklabels([LABELS[k] for k in p.index])
    ax.text(0.98, -0.55, "more common in Madani →", transform=ax.get_yaxis_transform(),
            ha="right", color=MADANI, fontsize=10)
    ax.text(0.31, -0.55, "← more common in Makki", color=MAKKI, fontsize=10)
    ax.set_ylim(-0.8, len(p) - 0.4)
    ax.set_xlabel("Odds ratio, Madani vs Makki, verses of the same length (95 % CI)")
    ax.grid(axis="x", color=GRID)
    _clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_confirmed_results.png")
    plt.close(fig)


def fig_robust(t, s):
    order = [("primary", "Pre-registered test"), ("a_exceptions_applied", "(a) exception verses moved"),
             ("b_exact_length", "(b) exact verse length"), ("c_non_narrative", "(c) no story verses"),
             ("e_without_sky_earth_only", "(e) without sky/earth-only")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for ax, tid in zip(axes, ["C3", "C2", "C1"]):
        ests = [float(t.set_index("test").loc[tid, "estimate"])]
        ests += [float(s[(s.test == tid) & (s.variant == v)].estimate.iloc[0]) for v, _ in order[1:]]
        y = np.arange(len(order))[::-1]
        ax.axvline(1, color=INK2, lw=1, ls="--")
        col = MADANI if ests[0] > 1 else MAKKI
        ax.plot(ests, y, "o", ms=8, color=col, mec="white", mew=2)
        loso = s[(s.test == tid) & (s.variant == "d_leave_one_surah_out")].detail.iloc[0]
        lo, hi = [float(x.split()[1]) for x in loso.split(";")]
        ax.plot([lo, hi], [-1, -1], color=col, lw=3, solid_capstyle="round")
        ax.set_xlim(0.3, 3.5)
        _log_ticks(ax, [0.5, 1, 2])
        ax.set_title(tid, loc="left", color=INK, fontsize=11, fontweight="bold")
        ax.grid(axis="x", color=GRID)
        _clean(ax)
    axes[0].set_yticks(list(np.arange(len(order))[::-1]) + [-1])
    axes[0].set_yticklabels([n for _, n in order] + ["(d) leave one surah out, range"])
    axes[1].set_xlabel("Odds ratio, Madani vs Makki")
    fig.tight_layout()
    fig.savefig(OUT / "fig2_robustness.png")
    plt.close(fig)


def fig_shares(t):
    r = t.set_index("test")
    rows = [("Verses that mention nature\n(all verses; raw, not length-matched)", "C1"),
            ("Nature verses framed as a ruling", "C2"),
            ("Nature verses that appeal to observation", "C3"),
            ("Nature pairs in their usual order\n(e.g. sky before earth)", "S4")]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    y = np.arange(len(rows))[::-1] * 1.0
    h = 0.34
    for yi, (lab, tid) in zip(y, rows):
        mk, md = float(r.loc[tid, "share_makki"]) * 100, float(r.loc[tid, "share_madani"]) * 100
        ax.barh(yi + h / 2 + 0.01, mk, h, color=MAKKI)
        ax.barh(yi - h / 2 - 0.01, md, h, color=MADANI)
        ax.text(mk + 1, yi + h / 2, f"{mk:.0f} %", va="center", fontsize=10, color=INK)
        ax.text(md + 1, yi - h / 2, f"{md:.0f} %", va="center", fontsize=10, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([lab for lab, _ in rows])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share (%), pooled over verses")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=MAKKI), plt.Rectangle((0, 0), 1, 1, color=MADANI)],
              labels=["Makki", "Madani"], frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    ax.grid(axis="x", color=GRID)
    _clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_raw_shares.png")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    t = pd.read_csv(RUN / "period_tests.csv")
    s = pd.read_csv(RUN / "period_sensitivity.csv")
    fig_primary(t)
    fig_robust(t, s)
    fig_shares(t)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
