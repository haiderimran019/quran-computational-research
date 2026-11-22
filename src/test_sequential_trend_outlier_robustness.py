import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("results/ayah_length_statistics.csv")

surahs = [2, 6, 14, 15, 20, 26, 31, 37, 38, 51, 52, 56, 68, 70, 73, 77]

results = []

print("SEQUENTIAL TREND OUTLIER ROBUSTNESS")
print("===================================")

for surah in surahs:
    group = df[df["surah"] == surah].sort_values("ayah").copy()

    if len(group) < 5:
        continue

    x = group["ayah"].to_numpy()
    letters = group["letter_count"].to_numpy()
    words = group["word_count"].to_numpy()

    # Ordinary linear regression
    letter_ols = stats.linregress(x, letters)
    word_ols = stats.linregress(x, words)

    # Robust Theil-Sen regression
    letter_theil = stats.theilslopes(letters, x)
    word_theil = stats.theilslopes(words, x)

    # Leave-one-out slope analysis
    letter_loo = []
    word_loo = []

    for i in range(len(group)):
        mask = np.arange(len(group)) != i

        letter_slope = stats.linregress(x[mask], letters[mask]).slope

        word_slope = stats.linregress(x[mask], words[mask]).slope

        letter_loo.append(letter_slope)
        word_loo.append(word_slope)

    letter_loo = np.array(letter_loo)
    word_loo = np.array(word_loo)

    results.append(
        {
            "surah": surah,
            "ayah_count": len(group),
            "letter_ols_slope": letter_ols.slope,
            "letter_theil_slope": letter_theil.slope,
            "letter_ols_positive": letter_ols.slope > 0,
            "letter_theil_positive": letter_theil.slope > 0,
            "letter_loo_same_direction_pct": (
                np.mean(np.sign(letter_loo) == np.sign(letter_ols.slope)) * 100
            ),
            "letter_loo_min_slope": letter_loo.min(),
            "letter_loo_max_slope": letter_loo.max(),
            "word_ols_slope": word_ols.slope,
            "word_theil_slope": word_theil.slope,
            "word_ols_positive": word_ols.slope > 0,
            "word_theil_positive": word_theil.slope > 0,
            "word_loo_same_direction_pct": (
                np.mean(np.sign(word_loo) == np.sign(word_ols.slope)) * 100
            ),
            "word_loo_min_slope": word_loo.min(),
            "word_loo_max_slope": word_loo.max(),
        }
    )

results_df = pd.DataFrame(results)

results_df.to_csv("results/sequential_trend_outlier_robustness.csv", index=False)

print("\nROBUSTNESS RESULTS")
print("------------------")

columns = [
    "surah",
    "ayah_count",
    "letter_ols_slope",
    "letter_theil_slope",
    "letter_loo_same_direction_pct",
    "word_ols_slope",
    "word_theil_slope",
    "word_loo_same_direction_pct",
]

print(results_df[columns].round(3).to_string(index=False))

print("\nSUMMARY")
print("-------")

print(
    "Letter trends with matching OLS and Theil-Sen directions:",
    (results_df["letter_ols_positive"] == results_df["letter_theil_positive"]).sum(),
    "of",
    len(results_df),
)

print(
    "Word trends with matching OLS and Theil-Sen directions:",
    (results_df["word_ols_positive"] == results_df["word_theil_positive"]).sum(),
    "of",
    len(results_df),
)

print(
    "Letter trends with 100% leave-one-out direction consistency:",
    (results_df["letter_loo_same_direction_pct"] == 100).sum(),
)

print(
    "Word trends with 100% leave-one-out direction consistency:",
    (results_df["word_loo_same_direction_pct"] == 100).sum(),
)

print("\nSAVED:")
print("results/sequential_trend_outlier_robustness.csv")

print("\nAnalysis completed.")
