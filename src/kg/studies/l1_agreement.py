"""L1 step 4: do the two readers agree?  Plan: prereg/L1_labels.md

Run:  .venv-embed/bin/python -m src.kg.studies.l1_agreement
"""
import numpy as np
import pandas as pd

from ..common import ROOT, SEED

IN = ROOT / "docs/review/kg/L1"
QUESTIONS = ["ruling_0_1_2_unsure", "nature_0_1_2_unsure"]


def kappa(a: np.ndarray, b: np.ndarray) -> float:
    """Agreement beyond chance. Linear weights: 0 against 2 is twice as bad as 0 against 1."""
    real = np.abs(a - b).mean()
    chance = np.abs(a[:, None] - b[None, :]).mean()          # every answer of A against every answer of B
    return 1 - real / chance if chance else float("nan")


def judge(a: pd.Series, b: pd.Series, n_boot: int = 2000) -> dict:
    a, b = (x.astype(str).str.strip().str.lower() for x in (a, b))
    bad = sorted((set(a) | set(b)) - {"0", "1", "2", "unsure"})
    if bad:
        raise ValueError(f"Only 0, 1, 2 or unsure are allowed. Found: {bad}")
    keep = (a != "unsure") & (b != "unsure"); x, y = a[keep].astype(int).to_numpy(), b[keep].astype(int).to_numpy()
    unsure = float(1 - keep.mean())
    if not len(x):
        return {"kappa": None, "low": None, "high": None, "unsure_share": unsure, "verdict": "miss: everything is unsure"}
    rng = np.random.default_rng(SEED); k = kappa(x, y)
    boot = [kappa(x[i], y[i]) for i in rng.integers(len(x), size=(n_boot, len(x)))]
    low, high = np.nanpercentile(boot, [2.5, 97.5])
    if k < 0.5:
        verdict = "stop"
    elif k < 0.7 or unsure > 0.10:
        verdict = "miss: improve the rules once"
    elif k >= 0.7:
        verdict = "go on"
    else:
        verdict = "cannot be judged: no variation in the answers"
    return {"kappa": k, "low": float(low), "high": float(high), "unsure_share": unsure, "verdict": verdict}


def main() -> None:
    a, b = (pd.read_csv(IN / f"reader_{r}.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig").set_index("id").sort_index() for r in "AB")
    assert (a.index == b.index).all(), "The two sheets do not hold the same verses"
    for q in QUESTIONS:
        print(q, judge(a[q], b[q]))


if __name__ == "__main__":
    main()
