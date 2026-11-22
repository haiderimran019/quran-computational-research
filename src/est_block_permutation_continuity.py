from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

INPUT = DATA / "master_surah_dataset.csv"
OUTPUT = RESULTS / "block_permutation_continuity.csv"

SEED = 42
BLOCK_SIZES = [2, 3, 4, 5, 6]
N_PERMUTATIONS = 10000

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
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return np.nan

    return np.corrcoef(a, b)[0, 1]


def detrend(values, x, degree=3):
    coefficients = np.polyfit(x, values, degree)
    fitted = np.polyval(coefficients, x)
    return values - fitted


def block_shuffle(values, block_size, rng):
    values = np.asarray(values, dtype=float)

    blocks = [values[i : i + block_size] for i in range(0, len(values), block_size)]

    order = rng.permutation(len(blocks))

    shuffled = np.concatenate([blocks[i] for i in order])

    return shuffled[: len(values)]


def permutation_test(values, block_size, rng, n):
    observed = correlation(values[:-1], values[1:])

    null = np.empty(n)

    for i in range(n):
        shuffled = block_shuffle(values, block_size, rng)

        null[i] = correlation(shuffled[:-1], shuffled[1:])

    extreme = np.sum(np.abs(null) >= abs(observed))

    p = (extreme + 1) / (n + 1)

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


print("BLOCK PERMUTATION CONTINUITY TEST")
print("=" * 70)

df = pd.read_csv(INPUT).sort_values("surah").reset_index(drop=True)

if len(df) != 114 or df["surah"].nunique() != 114:
    raise ValueError("Expected 114 unique surahs.")

x = df["surah"].to_numpy(dtype=float)
x = (x - x.mean()) / x.std()

rng = np.random.default_rng(SEED)

records = []

print("\nCUBIC DETRENDING")
print("-" * 70)

for feature in FEATURES:
    if feature not in df.columns:
        continue

    values = df[feature].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        continue

    residuals = detrend(values, x, degree=3)

    observed = correlation(residuals[:-1], residuals[1:])

    print(f"\nFeature: {feature}")
    print(f"Observed residual continuity: {observed:.4f}")

    for block_size in BLOCK_SIZES:
        obs, p, null_mean, null_std = permutation_test(
            residuals, block_size, rng, N_PERMUTATIONS
        )

        records.append(
            {
                "feature": feature,
                "block_size": block_size,
                "observed_residual_correlation": obs,
                "permutation_p": p,
                "null_mean": null_mean,
                "null_sd": null_std,
            }
        )

        print(f"Block={block_size} correlation={obs:.4f} p={p:.5f}")


results = pd.DataFrame(records)

results["fdr_adjusted_p"] = bh_correction(results["permutation_p"].values)

results["significant_fdr_05"] = results["fdr_adjusted_p"] < 0.05

results.to_csv(OUTPUT, index=False)


print("\nSUMMARY")
print("-" * 70)

summary = results.pivot(index="feature", columns="block_size", values="permutation_p")

print(summary.to_string())

print("\nTests:", len(results))

print("FDR significant:", results["significant_fdr_05"].sum())

print("\nSaved:", OUTPUT)

print("\nANALYSIS COMPLETE")
print("=" * 70)
