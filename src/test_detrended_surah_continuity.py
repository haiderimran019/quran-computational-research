from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

INPUT = DATA / "master_surah_dataset.csv"
OUTPUT = RESULTS / "detrended_surah_continuity.csv"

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


def correlation(a, b):
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return np.corrcoef(a, b)[0, 1]


def detrend(values, x):
    coefficients = np.polyfit(x, values, deg=3)
    fitted = np.polyval(coefficients, x)
    return values - fitted


def permutation_test(residuals, rng, n):
    observed = correlation(residuals[:-1], residuals[1:])

    null = np.empty(n)

    for i in range(n):
        shuffled = rng.permutation(residuals)
        null[i] = correlation(shuffled[:-1], shuffled[1:])

    p = (np.sum(np.abs(null) >= abs(observed)) + 1) / (n + 1)

    return observed, p, null.mean(), null.std()


def bh_correction(p_values):
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    ranked = p[order]

    adjusted = ranked * len(p) / np.arange(1, len(p) + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    adjusted = np.clip(adjusted, 0, 1)

    result = np.empty(len(p))
    result[order] = adjusted
    return result


print("DETRENDED SURAH CONTINUITY TEST")
print("=" * 70)

df = pd.read_csv(INPUT).sort_values("surah").reset_index(drop=True)

if len(df) != 114 or df["surah"].nunique() != 114:
    raise ValueError("Expected 114 unique surahs.")

x = df["surah"].to_numpy(dtype=float)
x = (x - x.mean()) / x.std()

rng = np.random.default_rng(SEED)

records = []

print("\nCUBIC TREND REMOVAL + PERMUTATION")
print("-" * 70)

for feature in FEATURES:
    if feature not in df.columns:
        continue

    values = df[feature].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        continue

    raw_corr = correlation(values[:-1], values[1:])

    residuals = detrend(values, x)

    residual_corr, p, null_mean, null_std = permutation_test(
        residuals, rng, N_PERMUTATIONS
    )

    records.append(
        {
            "feature": feature,
            "raw_adjacent_correlation": raw_corr,
            "detrended_adjacent_correlation": residual_corr,
            "permutation_p": p,
            "null_mean": null_mean,
            "null_sd": null_std,
        }
    )

    print(f"{feature:30s} raw={raw_corr: .4f} detrended={residual_corr: .4f} p={p:.5f}")


results = pd.DataFrame(records)

results["fdr_adjusted_p"] = bh_correction(results["permutation_p"].values)

results["significant_fdr_05"] = results["fdr_adjusted_p"] < 0.05

results.to_csv(OUTPUT, index=False)

print("\nRESULTS")
print("-" * 70)

print(results.to_string(index=False))

print("\nFeatures tested:", len(results))

print("FDR significant:", results["significant_fdr_05"].sum())

print("\nSaved:", OUTPUT)

print("\nANALYSIS COMPLETE")
print("=" * 70)
