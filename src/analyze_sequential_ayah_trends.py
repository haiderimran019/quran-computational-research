import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

df = pd.read_csv("results/ayah_length_statistics.csv")

results = []

# Analyze each surah independently
for surah, group in df.groupby("surah"):
    group = group.sort_values("ayah")

    # Skip surahs with fewer than 5 ayahs
    if len(group) < 5:
        continue

    position = group["ayah"].values

    letter_result = stats.spearmanr(position, group["letter_count"])

    word_result = stats.spearmanr(position, group["word_count"])

    results.append(
        {
            "surah": surah,
            "ayah_count": len(group),
            "letter_correlation": letter_result.statistic,
            "letter_p_value": letter_result.pvalue,
            "word_correlation": word_result.statistic,
            "word_p_value": word_result.pvalue,
        }
    )

results_df = pd.DataFrame(results)

# Correct for testing multiple surahs
results_df["letter_adjusted_p"] = multipletests(
    results_df["letter_p_value"], method="fdr_bh"
)[1]

results_df["word_adjusted_p"] = multipletests(
    results_df["word_p_value"], method="fdr_bh"
)[1]

# Save complete results
results_df.to_csv("results/sequential_ayah_trends.csv", index=False)

print("SEQUENTIAL AYAH TREND ANALYSIS")
print("================================")

print("\nSURAHS ANALYZED:", len(results_df))

# Count positive and negative correlations
print("\nLETTER COUNT TRENDS")
print("-------------------")

print("Positive correlations:", (results_df["letter_correlation"] > 0).sum())

print("Negative correlations:", (results_df["letter_correlation"] < 0).sum())

print(
    "Significant after FDR correction:", (results_df["letter_adjusted_p"] < 0.05).sum()
)

print("\nWORD COUNT TRENDS")
print("-----------------")

print("Positive correlations:", (results_df["word_correlation"] > 0).sum())

print("Negative correlations:", (results_df["word_correlation"] < 0).sum())

print("Significant after FDR correction:", (results_df["word_adjusted_p"] < 0.05).sum())

# Overall median correlations
print("\nOVERALL CORRELATION DISTRIBUTION")
print("--------------------------------")

print("Median letter correlation:", round(results_df["letter_correlation"].median(), 5))

print("Median word correlation:", round(results_df["word_correlation"].median(), 5))

# Strongest positive trends
print("\nSTRONGEST POSITIVE LETTER TRENDS")
print("--------------------------------")

print(
    results_df.nlargest(10, "letter_correlation")[
        ["surah", "ayah_count", "letter_correlation", "letter_adjusted_p"]
    ]
    .round(5)
    .to_string(index=False)
)

# Strongest negative trends
print("\nSTRONGEST NEGATIVE LETTER TRENDS")
print("--------------------------------")

print(
    results_df.nsmallest(10, "letter_correlation")[
        ["surah", "ayah_count", "letter_correlation", "letter_adjusted_p"]
    ]
    .round(5)
    .to_string(index=False)
)

print("\nSAVED:")
print("results/sequential_ayah_trends.csv")

print("\nAnalysis completed.")

