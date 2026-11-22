import numpy as np
import pandas as pd
from scipy import stats

INPUT_FILE = "results/ayah_length_statistics.csv"

df = pd.read_csv(INPUT_FILE)

rng = np.random.default_rng(42)

print("STATISTICAL TESTING OF SURAH LENGTH DIFFERENCES")
print("================================================")

# Group ayah measurements by surah
letter_groups = [group["letter_count"].values for _, group in df.groupby("surah")]

word_groups = [group["word_count"].values for _, group in df.groupby("surah")]

# Kruskal-Wallis tests
letter_result = stats.kruskal(*letter_groups)
word_result = stats.kruskal(*word_groups)

# Calculate epsilon-squared effect size
number_of_groups = df["surah"].nunique()
total_observations = len(df)

letter_effect = (letter_result.statistic - number_of_groups + 1) / (
    total_observations - number_of_groups
)

word_effect = (word_result.statistic - number_of_groups + 1) / (
    total_observations - number_of_groups
)

print("\nLETTER COUNT TEST")
print("-----------------")
print("H statistic:", round(letter_result.statistic, 4))
print("P-value:", letter_result.pvalue)
print("Epsilon-squared:", round(letter_effect, 5))

print("\nWORD COUNT TEST")
print("---------------")
print("H statistic:", round(word_result.statistic, 4))
print("P-value:", word_result.pvalue)
print("Epsilon-squared:", round(word_effect, 5))


# Bootstrap confidence intervals for each surah
bootstrap_results = []

for surah, group in df.groupby("surah"):
    letters = group["letter_count"].values
    words = group["word_count"].values

    bootstrap_letter_means = []
    bootstrap_word_means = []

    for _ in range(2000):
        letter_sample = rng.choice(letters, size=len(letters), replace=True)

        word_sample = rng.choice(words, size=len(words), replace=True)

        bootstrap_letter_means.append(letter_sample.mean())
        bootstrap_word_means.append(word_sample.mean())

    bootstrap_results.append(
        {
            "surah": surah,
            "ayah_count": len(group),
            "mean_letters": letters.mean(),
            "letter_ci_lower": np.percentile(bootstrap_letter_means, 2.5),
            "letter_ci_upper": np.percentile(bootstrap_letter_means, 97.5),
            "mean_words": words.mean(),
            "word_ci_lower": np.percentile(bootstrap_word_means, 2.5),
            "word_ci_upper": np.percentile(bootstrap_word_means, 97.5),
        }
    )

bootstrap_df = pd.DataFrame(bootstrap_results)

bootstrap_df.to_csv(
    "results/surah_length_bootstrap_confidence_intervals.csv", index=False
)


print("\n10 SURahs WITH HIGHEST MEAN LETTER COUNT")
print("----------------------------------------")

print(
    bootstrap_df.nlargest(10, "mean_letters")[
        ["surah", "ayah_count", "mean_letters", "letter_ci_lower", "letter_ci_upper"]
    ]
    .round(2)
    .to_string(index=False)
)


print("\n10 SURahs WITH LOWEST MEAN LETTER COUNT")
print("---------------------------------------")

print(
    bootstrap_df.nsmallest(10, "mean_letters")[
        ["surah", "ayah_count", "mean_letters", "letter_ci_lower", "letter_ci_upper"]
    ]
    .round(2)
    .to_string(index=False)
)


print("\nSAVED RESULTS")
print("-------------")
print("results/surah_length_bootstrap_confidence_intervals.csv")

print("\nAnalysis completed.")
