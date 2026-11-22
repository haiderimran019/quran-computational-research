import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

df = pd.read_csv("results/ayah_length_statistics.csv")

results = []

print("ALL-SURAH SEQUENTIAL TREND ROBUSTNESS")
print("=====================================")

for surah, group in df.groupby("surah"):
    group = group.sort_values("ayah")

    if len(group) < 5:
        continue

    x = group["ayah"].to_numpy()
    letters = group["letter_count"].to_numpy()
    words = group["word_count"].to_numpy()

    # Spearman correlations
    letter_spearman = stats.spearmanr(x, letters)
    word_spearman = stats.spearmanr(x, words)

    # Kendall correlations
    letter_kendall = stats.kendalltau(x, letters)
    word_kendall = stats.kendalltau(x, words)

    # OLS slopes
    letter_ols = stats.linregress(x, letters)
    word_ols = stats.linregress(x, words)

    # Theil-Sen robust slopes
    letter_theil = stats.theilslopes(letters, x)
    word_theil = stats.theilslopes(words, x)

    results.append(
        {
            "surah": surah,
            "ayah_count": len(group),
            "letter_spearman": letter_spearman.statistic,
            "letter_spearman_p": letter_spearman.pvalue,
            "letter_kendall": letter_kendall.statistic,
            "letter_kendall_p": letter_kendall.pvalue,
            "letter_ols_slope": letter_ols.slope,
            "letter_theil_slope": letter_theil.slope,
            "word_spearman": word_spearman.statistic,
            "word_spearman_p": word_spearman.pvalue,
            "word_kendall": word_kendall.statistic,
            "word_kendall_p": word_kendall.pvalue,
            "word_ols_slope": word_ols.slope,
            "word_theil_slope": word_theil.slope,
        }
    )

results_df = pd.DataFrame(results)

# FDR correction across all surahs, separately by measure and method
for column in [
    "letter_spearman_p",
    "letter_kendall_p",
    "word_spearman_p",
    "word_kendall_p",
]:
    results_df[column.replace("_p", "_adjusted_p")] = multipletests(
        results_df[column], method="fdr_bh"
    )[1]

# Directional agreement between methods
results_df["letter_direction_agreement"] = np.sign(
    results_df["letter_ols_slope"]
) == np.sign(results_df["letter_theil_slope"])

results_df["word_direction_agreement"] = np.sign(
    results_df["word_ols_slope"]
) == np.sign(results_df["word_theil_slope"])

results_df.to_csv("results/all_surah_trend_robustness.csv", index=False)


def summarize(data, label):

    print(f"\n{label}")
    print("-" * 45)

    print("Surahs analyzed:", len(data))

    for measure in ["letter", "word"]:
        rho = data[f"{measure}_spearman"]
        tau = data[f"{measure}_kendall"]

        print(f"\n{measure.upper()} TRENDS")

        print("Positive:", (rho > 0).sum())
        print("Negative:", (rho < 0).sum())
        print("Zero:", (rho == 0).sum())

        print("Median Spearman correlation:", round(rho.median(), 5))

        print("Median Kendall correlation:", round(tau.median(), 5))

        print(
            "Spearman significant after FDR:",
            (data[f"{measure}_spearman_adjusted_p"] < 0.05).sum(),
        )

        print(
            "Kendall significant after FDR:",
            (data[f"{measure}_kendall_adjusted_p"] < 0.05).sum(),
        )

        significant_both = data[
            (data[f"{measure}_spearman_adjusted_p"] < 0.05)
            & (data[f"{measure}_kendall_adjusted_p"] < 0.05)
        ]

        print("Significant in both methods:", significant_both["surah"].tolist())

    print("\nDIRECTION AGREEMENT")

    print(
        "Letter OLS/Theil-Sen:",
        data["letter_direction_agreement"].sum(),
        "of",
        len(data),
    )

    print(
        "Word OLS/Theil-Sen:", data["word_direction_agreement"].sum(), "of", len(data)
    )


# All eligible surahs
summarize(results_df, "ALL ELIGIBLE SURAHS")

# Sensitivity analysis: at least 20 ayahs
long_surahs = results_df[results_df["ayah_count"] >= 20].copy()

summarize(long_surahs, "SURAHS WITH AT LEAST 20 AYAHS")

long_surahs.to_csv("results/all_surah_trend_robustness_20plus.csv", index=False)

print("\nSTRONGEST POSITIVE LETTER TRENDS")
print("--------------------------------")

print(
    results_df.nlargest(10, "letter_spearman")[
        ["surah", "ayah_count", "letter_spearman", "letter_spearman_adjusted_p"]
    ]
    .round(5)
    .to_string(index=False)
)

print("\nSTRONGEST NEGATIVE LETTER TRENDS")
print("--------------------------------")

print(
    results_df.nsmallest(10, "letter_spearman")[
        ["surah", "ayah_count", "letter_spearman", "letter_spearman_adjusted_p"]
    ]
    .round(5)
    .to_string(index=False)
)

print("\nSAVED RESULTS")
print("-------------")
print("results/all_surah_trend_robustness.csv")
print("results/all_surah_trend_robustness_20plus.csv")

print("\nAnalysis completed.")
