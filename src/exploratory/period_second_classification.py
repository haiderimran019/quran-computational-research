"""Exploratory robustness check: C1-C3 under Noldeke's Makki/Madani classification.

Post hoc and NOT pre-registered (spec: docs/paper/second_classification_check.md). Reuses the
frozen confirmatory code unchanged; only the surah labels differ (Noldeke ranks 91-114 = Madani).

Run: python -m src.exploratory.period_second_classification
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.atlas.common import RESULTS, write_manifest
from src.confirmatory import natural_world_period as nwp

OUT = RESULTS / "exploratory" / "period_second_classification"
BUILDER = "src/exploratory/period_second_classification.py"
SPEC = "docs/paper/second_classification_check.md"
NOLDEKE_MEDINAN_FROM = 91
N_NOLDEKE_MEDINAN = 24
POLICY = ("Exploratory, post hoc robustness check of the pre-registered C1-C3 under a second "
          "classification (Noldeke). Not part of the pre-registration; cannot change its verdicts. "
          "Reads the revelation tables, which the confirmatory run already unblinded.")


def noldeke_labels() -> np.ndarray:
    n = pd.read_csv(nwp.NOLDEKE, usecols=["surah", "noldeke_rank"]).set_index("surah").noldeke_rank
    L = (n.reindex(np.arange(1, 115)) >= NOLDEKE_MEDINAN_FROM).astype(int).to_numpy()
    if L.sum() != N_NOLDEKE_MEDINAN:
        raise SystemExit("Expected 24 Noldeke-Medinan surahs")
    return L


def run() -> pd.DataFrame:
    real = nwp.real_labels()  # checks the frozen hashes
    tanzil = real["period"].reindex(np.arange(1, 115)).to_numpy().astype(int)
    L = noldeke_labels()
    a = nwp.build_ayahs()
    rng = np.random.default_rng(nwp.SEED)
    p = nwp.primary(a, real, L, rng)
    rows = []
    for _, r in p.iterrows():
        tid = r.test
        which, y = next((w, yy) for t, w, yy, _ in nwp.PRIMARY if t == tid)
        f = nwp.surah_level(nwp._subset(a, which), y, L, rng)
        rows.append({"test": tid, "classification": "noldeke_robinson", "n_madani_surahs": int(L.sum()),
                     "n_units": r.n_units, "n_madani_units": r.n_madani_units,
                     "share_madani": r.share_madani, "share_makki": r.share_makki,
                     "estimate": r.estimate, "ci_low": r.ci_low, "ci_high": r.ci_high,
                     "p_two_sided": r.p_two_sided, "p_holm": r.p_holm, "direction_as_predicted": bool((r.estimate < 1) == (r.predicted == "OR < 1")),
                     "holm_below_005": bool(r.p_holm < nwp.ALPHA),
                     "surah_level_auc": f["estimate"], "surah_level_p": f["p_two_sided"]})
    out = pd.DataFrame(rows)
    assert int(tanzil.sum()) == 28 and set(np.flatnonzero(tanzil - L) + 1) == {13, 55, 76, 99}
    return out


DESC = {
    "test": "Pre-registered test id (C1-C3)",
    "classification": "Makki/Madani labels used: Noldeke via Robinson 2003, ranks 91-114 Madani",
    "n_madani_surahs": "Number of surahs labelled Madani",
    "n_units": "Ayahs in the test", "n_madani_units": "Of which in Madani surahs",
    "share_madani": "Raw outcome share in Madani ayahs", "share_makki": "Raw outcome share in Makki ayahs",
    "estimate": "CMH odds ratio, Madani vs Makki, within length deciles",
    "ci_low": "95% surah-bootstrap CI, lower", "ci_high": "95% surah-bootstrap CI, upper",
    "p_two_sided": "Surah-label permutation p (10,000)", "p_holm": "Holm-adjusted over C1-C3",
    "direction_as_predicted": "Odds ratio on the pre-registered side of 1",
    "holm_below_005": "Holm-adjusted p < 0.05 (descriptive here: exploratory)",
    "surah_level_auc": "Stratified AUC, surahs as units (length tertiles)",
    "surah_level_p": "Permutation p for the surah-level AUC",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    out = run()
    path = OUT / "noldeke_primary.csv"
    out.to_csv(path, index=False, encoding="utf-8", lineterminator="\n", float_format="%.6g")
    write_manifest(path, out, BUILDER, [nwp.MORPH, nwp.MASTER, nwp.MENTIONS, *nwp.REVELATION_FILES],
                   ["test"], DESC, POLICY,
                   extra={"dataset_layer": "results/exploratory", "status": "exploratory, post hoc",
                          "spec": SPEC, "parameters": {"seed": nwp.SEED, "n_perm": nwp.N_PERM,
                                                       "n_boot": nwp.N_BOOT}})
    print(out[["test", "estimate", "ci_low", "ci_high", "p_holm", "surah_level_auc", "surah_level_p"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
