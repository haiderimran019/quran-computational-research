from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

INPUT = DATA / "master_surah_dataset.csv"
OUTPUT = RESULTS / "continuity_detrending_robustness.csv"

N_PERMUTATIONS = 10000
SEED = 42

FEATURES = [
    "mean_letters",
    "mean_words",
    "median_letters",
    "median_words",
    "mean_letters_per_word",
    "std_letters",
    "std_words",
]

DEGREES = [1, 2, 3, 4]


def corr(a, b):
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return np.corrcoef(a, b)[0, 1]


def bh(p):
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    ranked = p[order]
    adj = ranked * len(p) / np.arange(1, len(p) + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    adj = np.clip(adj, 0, 1)
    result = np.empty(len(p))
    result[order] = adj
    return result


print("DETRENDING ROBUSTNESS ANALYSIS")
print("=" * 70)

df = pd.read_csv(INPUT).sort_values("surah").reset_index(drop=True)

if len(df) != 114:
    raise ValueError("Expected 114 surahs.")

x = df["surah"].to_numpy(dtype=float)
x = (x - x.mean()) / x.std()

rng = np.random.default_rng(SEED)
records = []

for feature in FEATURES:
    values = df[feature].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        continue

    for degree in DEGREES:
        coefficients = np.polyfit(x, values, degree)
        fitted = np.polyval(coefficients, x)
        residuals = values - fitted

        observed = corr(residuals[:-1], residuals[1:])

        null = np.empty(N_PERMUTATIONS)

        for i in range(N_PERMUTATIONS):
            shuffled = rng.permutation(residuals)

            null[i] = corr(shuffled[:-1], shuffled[1:])

        p = (np.sum(np.abs(null) >= abs(observed)) + 1) / (N_PERMUTATIONS + 1)

        records.append(
            {
                "feature": feature,
                "detrending_degree": degree,
                "residual_adjacent_correlation": observed,
                "permutation_p": p,
                "null_mean": null.mean(),
                "null_sd": null.std(),
            }
        )

        print(f"{feature:25s} degree={degree} rho={observed: .4f} p={p:.5f}")


results = pd.DataFrame(records)

results["fdr_adjusted_p"] = bh(results["permutation_p"].values)

results["significant_fdr_05"] = results["fdr_adjusted_p"] < 0.05

results.to_csv(OUTPUT, index=False)

print("\nSUMMARY")
print("-" * 70)

print(
    results.pivot(
        index="feature",
        columns="detrending_degree",
        values="residual_adjacent_correlation",
    ).to_string()
)

print("\nSignificant after FDR:", results["significant_fdr_05"].sum())
print("Tests:", len(results))
print("Saved:", OUTPUT)

print("\nANALYSIS COMPLETE")
print("=" * 70)
