import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

df = pd.read_csv("results/ayah_length_statistics.csv")

# Calculate relative position within each surah
df["ayah_count_in_surah"] = df.groupby("surah")["ayah"].transform("count")

df["relative_position"] = (df["ayah"] - 1) / df["ayah_count_in_surah"]

# Divide each surah into five relative-position sections
df["position_group"] = np.minimum((df["relative_position"] * 5).astype(int), 4)

# Calculate mean lengths for each surah and position group
grouped = (
    df.groupby(["surah", "position_group"])
    .agg(
        mean_letters=("letter_count", "mean"),
        mean_words=("word_count", "mean"),
        ayah_count=("ayah", "count"),
    )
    .reset_index()
)

# Keep surahs represented in all five sections
complete_surahs = grouped.groupby("surah")["position_group"].nunique()

valid_surahs = complete_surahs[complete_surahs == 5].index

grouped = grouped[grouped["surah"].isin(valid_surahs)].copy()

# Equal weight for every surah
position_summary = (
    grouped.groupby("position_group")
    .agg(
        mean_letters=("mean_letters", "mean"),
        mean_words=("mean_words", "mean"),
        surah_count=("surah", "nunique"),
    )
    .reset_index()
)

print("AYAH POSITION PATTERN ANALYSIS")
print("================================")

print("\nSURAHS INCLUDED:", len(valid_surahs))

print("\nAVERAGE LENGTH BY RELATIVE POSITION")
print("-----------------------------------")

print(position_summary.round(3).to_string(index=False))

# Friedman test: compare five repeated measurements
letter_groups = [
    grouped[grouped["position_group"] == i]
    .set_index("surah")["mean_letters"]
    .reindex(valid_surahs)
    .values
    for i in range(5)
]

word_groups = [
    grouped[grouped["position_group"] == i]
    .set_index("surah")["mean_words"]
    .reindex(valid_surahs)
    .values
    for i in range(5)
]

letter_test = stats.friedmanchisquare(*letter_groups)
word_test = stats.friedmanchisquare(*word_groups)

print("\nFRIEDMAN TEST")
print("-------------")

print("Letters statistic:", letter_test.statistic)
print("Letters p-value:", letter_test.pvalue)

print("Words statistic:", word_test.statistic)
print("Words p-value:", word_test.pvalue)

# Pairwise Wilcoxon comparisons
pairwise_results = []

for measurement, groups in [("letters", letter_groups), ("words", word_groups)]:
    for i in range(5):
        for j in range(i + 1, 5):
            result = stats.wilcoxon(groups[i], groups[j])

            pairwise_results.append(
                {
                    "measurement": measurement,
                    "group_1": i + 1,
                    "group_2": j + 1,
                    "p_value": result.pvalue,
                }
            )

pairwise_df = pd.DataFrame(pairwise_results)

pairwise_df["adjusted_p_value"] = multipletests(
    pairwise_df["p_value"], method="fdr_bh"
)[1]

pairwise_df.to_csv("results/ayah_position_pairwise_tests.csv", index=False)

print("\nPAIRWISE COMPARISONS")
print("--------------------")
print(pairwise_df.round(6).to_string(index=False))

# Save position summary
position_summary.to_csv("results/ayah_position_summary.csv", index=False)

# Plot mean letters by relative position
plt.figure(figsize=(9, 6))

plt.plot(
    position_summary["position_group"] + 1, position_summary["mean_letters"], marker="o"
)

plt.xlabel("Relative Position in Surah (1–5)")
plt.ylabel("Mean Letters per Ayah")
plt.title("Ayah Length Across Relative Surah Position")
plt.xticks([1, 2, 3, 4, 5])
plt.tight_layout()

plt.savefig("results/ayah_position_patterns.png", dpi=300)

plt.close()

print("\nSAVED RESULTS")
print("-------------")
print("results/ayah_position_summary.csv")
print("results/ayah_position_pairwise_tests.csv")
print("results/ayah_position_patterns.png")

print("\nAnalysis completed.")
