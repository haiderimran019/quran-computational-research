from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

INPUT = DATA / "master_surah_dataset.csv"
OUTPUT = RESULTS / "surah_order_permutation_tests.csv"

N_PERMUTATIONS = 10000
SEED = 42


# ------------------------------------------------------------
# LOAD AND VALIDATE
# ------------------------------------------------------------

print("SURAH ORDER PERMUTATION TEST")
print("=" * 70)

df = pd.read_csv(INPUT).sort_values("surah").reset_index(drop=True)

if len(df) != 114 or df["surah"].nunique() != 114:
    raise ValueError("Expected 114 unique surahs.")

print("Surahs:", len(df))
print("Validation passed.")


# ------------------------------------------------------------
# PREDEFINED CORE FEATURES
# Avoid redundant derived features in this test.
# ------------------------------------------------------------

features = [
    "ayah_count",
    "total_letters",
    "total_words",
    "mean_letters",
    "mean_words",
    "median_letters",
    "median_words",
    "std_letters",
    "std_words",
    "min_letters",
    "max_letters",
    "min_words",
    "max_words",
]

features = [f for f in features if f in df.columns]

x = rankdata(df["surah"].to_numpy()).astype(float)
x = (x - x.mean()) / x.std()

rng = np.random.default_rng(SEED)

# Generate shared random permutation indices.
permutation_indices = np.array(
    [rng.permutation(len(df)) for _ in range(N_PERMUTATIONS)]
)

records = []

print("\nTESTING FEATURES")
print("-" * 70)


# ------------------------------------------------------------
# VECTORIZED PERMUTATION TESTS
# ------------------------------------------------------------

for feature in features:
    values = df[feature].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        valid = np.isfinite(values)

        xv = rankdata(df["surah"].to_numpy()[valid]).astype(float)
        xv = (xv - xv.mean()) / xv.std()

        values = values[valid]

        indices = np.array(
            [rng.permutation(len(values)) for _ in range(N_PERMUTATIONS)]
        )
    else:
        xv = x
        indices = permutation_indices

    y = rankdata(values).astype(float)
    y = (y - y.mean()) / y.std()

    observed = np.mean(xv * y)

    # Shuffle ranked feature values.
    shuffled_y = y[indices]

    null_correlations = np.mean(shuffled_y * xv, axis=1)

    p = (np.sum(np.abs(null_correlations) >= abs(observed)) + 1) / (N_PERMUTATIONS + 1)

    records.append(
        {
            "feature": feature,
            "observed_spearman": observed,
            "permutation_p": p,
            "null_mean": null_correlations.mean(),
            "null_sd": null_correlations.std(),
        }
    )

    print(f"{feature:25s} rho={observed: .4f} p={p:.5f}")


# ------------------------------------------------------------
# FDR CORRECTION
# ------------------------------------------------------------

results = pd.DataFrame(records)

p = results["permutation_p"].to_numpy()

order = np.argsort(p)
sorted_p = p[order]

adjusted = sorted_p * len(p) / np.arange(1, len(p) + 1)
adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
adjusted = np.clip(adjusted, 0, 1)

fdr = np.empty(len(p))
fdr[order] = adjusted

results["fdr_adjusted_p"] = fdr
results["significant_fdr_05"] = fdr < 0.05

results["direction"] = np.where(
    results["observed_spearman"] > 0, "positive", "negative"
)

results = results.sort_values("fdr_adjusted_p").reset_index(drop=True)


# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

results.to_csv(OUTPUT, index=False)


# ------------------------------------------------------------
# SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

print(results.to_string(index=False))

print("\nFeatures tested:", len(results))
print("FDR significant:", results["significant_fdr_05"].sum())

print("\nSaved:", OUTPUT)
print("\nANALYSIS COMPLETE")
print("=" * 70)
