from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

INPUT = DATA / "master_surah_dataset.csv"
OUTPUT = RESULTS / "surah_sequence_continuity.csv"

N_PERMUTATIONS = 10000
SEED = 42


def correlation(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan

    return np.corrcoef(a, b)[0, 1]


def permutation_test(values, rng, n):
    values = np.asarray(values, dtype=float)

    observed = correlation(values[:-1], values[1:])

    null = np.empty(n)

    for i in range(n):
        shuffled = rng.permutation(values)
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


print("SURAH SEQUENCE CONTINUITY ANALYSIS")
print("=" * 70)

df = pd.read_csv(INPUT).sort_values("surah").reset_index(drop=True)

if len(df) != 114:
    raise ValueError("Expected 114 surahs.")

print("Validation passed:", len(df), "surahs")


# ------------------------------------------------------------
# FEATURES
# Focus on averages and distributions rather than total size.
# ------------------------------------------------------------

features = [
    "mean_letters",
    "mean_words",
    "median_letters",
    "median_words",
    "mean_letters_per_word",
    "std_letters",
    "std_words",
]

features = [f for f in features if f in df.columns and df[f].notna().all()]

rng = np.random.default_rng(SEED)

records = []

print("\nTESTING ADJACENT SURAH CONTINUITY")
print("-" * 70)

for feature in features:
    values = df[feature].to_numpy(dtype=float)

    observed, p, null_mean, null_std = permutation_test(values, rng, N_PERMUTATIONS)

    records.append(
        {
            "feature": feature,
            "lag1_correlation": observed,
            "permutation_p": p,
            "null_mean": null_mean,
            "null_sd": null_std,
        }
    )

    print(f"{feature:30s} lag1={observed: .4f} p={p:.5f}")


# ------------------------------------------------------------
# MULTIPLE TESTING CORRECTION
# ------------------------------------------------------------

results = pd.DataFrame(records)

results["fdr_adjusted_p"] = bh_correction(results["permutation_p"].values)

results["significant_fdr_05"] = results["fdr_adjusted_p"] < 0.05


# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

results.to_csv(OUTPUT, index=False)

print("\nRESULTS")
print("-" * 70)

print(results.to_string(index=False))

print("\nFeatures tested:", len(results))

print("FDR significant:", results["significant_fdr_05"].sum())

print("\nSaved:", OUTPUT)

print("\nANALYSIS COMPLETE")
print("=" * 70)
