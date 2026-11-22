import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

df = pd.read_csv("results/ayah_length_statistics.csv")


def analyze_trends(data, minimum_ayahs=5):

    results = []

    for surah, group in data.groupby("surah"):
        group = group.sort_values("ayah")

        if len(group) < minimum_ayahs:
            continue

        position = group["ayah"]

        letter_spearman = stats.spearmanr(position, group["letter_count"])

        letter_kendall = stats.kendalltau(position, group["letter_count"])

        word_spearman = stats.spearmanr(position, group["word_count"])

        word_kendall = stats.kendalltau(position, group["word_count"])

        results.append(
            {
                "surah": surah,
                "ayah_count": len(group),
                "letter_spearman": letter_spearman.statistic,
                "letter_spearman_p": letter_spearman.pvalue,
                "letter_kendall": letter_kendall.statistic,
                "letter_kendall_p": letter_kendall.pvalue,
                "word_spearman": word_spearman.statistic,
                "word_spearman_p": word_spearman.pvalue,
                "word_kendall": word_kendall.statistic,
                "word_kendall_p": word_kendall.pvalue,
            }
        )

    result_df = pd.DataFrame(results)

    for measurement in ["letter", "word"]:
        for method in ["spearman", "kendall"]:
            p_column = f"{measurement}_{method}_p"

            result_df[f"{measurement}_{method}_adjusted"] = multipletests(
                result_df[p_column], method="fdr_bh"
            )[1]

    return result_df


# Analysis including surahs with at least 5 ayahs
all_results = analyze_trends(df, minimum_ayahs=5)

# Robustness analysis restricted to surahs with at least 20 ayahs
long_results = analyze_trends(df, minimum_ayahs=20)

all_results.to_csv("results/sequential_trend_validation_all.csv", index=False)

long_results.to_csv("results/sequential_trend_validation_long.csv", index=False)

print("SEQUENTIAL TREND ROBUSTNESS")
print("===========================")

for name, results in [
    ("ALL ELIGIBLE SURAHS", all_results),
    ("SURAHS WITH AT LEAST 20 AYAHS", long_results),
]:
    print(f"\n{name}")
    print("-" * 40)

    for measurement in ["letter", "word"]:
        spearman_count = (results[f"{measurement}_spearman_adjusted"] < 0.05).sum()

        kendall_count = (results[f"{measurement}_kendall_adjusted"] < 0.05).sum()

        print(f"\n{measurement.upper()}")

        print("Significant Spearman trends:", spearman_count)
        print("Significant Kendall trends:", kendall_count)

        spearman_surahs = set(
            results.loc[results[f"{measurement}_spearman_adjusted"] < 0.05, "surah"]
        )

        kendall_surahs = set(
            results.loc[results[f"{measurement}_kendall_adjusted"] < 0.05, "surah"]
        )

        print("Significant in both methods:", sorted(spearman_surahs & kendall_surahs))

print("\nSAVED RESULTS")
print("-------------")
print("results/sequential_trend_validation_all.csv")
print("results/sequential_trend_validation_long.csv")

print("\nValidation completed.")
