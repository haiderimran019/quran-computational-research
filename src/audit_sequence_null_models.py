from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

FILES = {
    "order": "surah_order_permutation_tests.csv",
    "raw_continuity": "surah_sequence_continuity.csv",
    "detrended": "detrended_surah_continuity.csv",
    "detrending_robustness": "continuity_detrending_robustness.csv",
    "block_permutation": "block_permutation_continuity.csv",
}

STAT_COLUMNS = {
    "order": "observed_spearman",
    "raw_continuity": "lag1_correlation",
    "detrended": "detrended_adjacent_correlation",
    "detrending_robustness": "residual_adjacent_correlation",
    "block_permutation": "observed_residual_correlation",
}

METHODS = {
    "order": "Order permutation",
    "raw_continuity": "Raw lag-1 continuity",
    "detrended": "Cubic detrended continuity",
    "detrending_robustness": "Polynomial detrending",
    "block_permutation": "Block permutation",
}

print("SEQUENCE NULL-MODEL AUDIT")
print("=" * 75)

records = []

for test_name, filename in FILES.items():
    path = RESULTS / filename

    if not path.exists():
        print("\nMISSING:", filename)
        continue

    df = pd.read_csv(path)
    stat_col = STAT_COLUMNS[test_name]

    print(f"\n{test_name.upper()}")
    print("-" * 75)
    print("Rows:", len(df))

    if stat_col not in df.columns:
        raise ValueError(f"Missing expected statistic column {stat_col} in {filename}")

    for _, row in df.iterrows():
        method = METHODS[test_name]

        if test_name == "detrending_robustness":
            method = f"Degree {row['detrending_degree']}"

        elif test_name == "block_permutation":
            method = f"Block size {row['block_size']}"

        records.append(
            {
                "test": test_name,
                "feature": row.get("feature", ""),
                "method": method,
                "statistic": row[stat_col],
                "p_value": row.get("permutation_p", None),
                "adjusted_p": row.get("fdr_adjusted_p", None),
            }
        )


audit = pd.DataFrame(records)

if audit.empty:
    raise ValueError("No audit records were constructed.")

for col in ["statistic", "p_value", "adjusted_p"]:
    audit[col] = pd.to_numeric(audit[col], errors="coerce")

audit["positive"] = audit["statistic"] > 0
audit["negative"] = audit["statistic"] < 0
audit["significant_raw"] = audit["p_value"] < 0.05
audit["significant_adjusted"] = audit["adjusted_p"] < 0.05

OUTPUT = RESULTS / "sequence_null_model_audit.csv"
audit.to_csv(OUTPUT, index=False)


print("\nCONSOLIDATED TEST SUMMARY")
print("=" * 75)

summary = audit.groupby("test").agg(
    tests=("feature", "count"),
    positive=("positive", "sum"),
    negative=("negative", "sum"),
    significant_raw=("significant_raw", "sum"),
    significant_adjusted=("significant_adjusted", "sum"),
)

print(summary.to_string())


print("\nFEATURE SUMMARY")
print("=" * 75)

feature_summary = (
    audit.groupby(["test", "feature"])
    .agg(
        tests=("method", "count"),
        mean_statistic=("statistic", "mean"),
        positive=("positive", "sum"),
        negative=("negative", "sum"),
        adjusted_significant=("significant_adjusted", "sum"),
    )
    .reset_index()
)

print(feature_summary.to_string(index=False))


print("\nBLOCK PERMUTATION SENSITIVITY")
print("=" * 75)

block = audit[audit["test"] == "block_permutation"]

if not block.empty:
    block_summary = block.pivot(
        index="feature", columns="method", values="significant_adjusted"
    )

    print(block_summary.to_string())


print("\nOUTPUT")
print("-" * 75)
print("Saved:", OUTPUT)

print("\nAUDIT COMPLETE")
print("=" * 75)
