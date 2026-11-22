import pandas as pd
from scipy import stats

df = pd.read_csv("results/ayah_length_statistics.csv")

# Surahs repeatedly identified by both Spearman and Kendall
letter_surahs = [2, 15, 20, 38, 51, 52, 68, 70, 77]

word_surahs = [2, 6, 14, 15, 20, 26, 31, 37, 38, 51, 52, 56, 68, 70, 73, 77]

all_surahs = sorted(set(letter_surahs + word_surahs))

results = []

print("RECURRING SEQUENTIAL PATTERN INVESTIGATION")
print("==========================================")

for surah in all_surahs:
    group = df[df["surah"] == surah].sort_values("ayah").copy()

    if len(group) < 5:
        continue

    position = group["ayah"].to_numpy()
    letters = group["letter_count"].to_numpy()
    words = group["word_count"].to_numpy()

    # Linear regression
    letter_reg = stats.linregress(position, letters)
    word_reg = stats.linregress(position, words)

    # First half versus second half
    midpoint = len(group) // 2

    first_half = group.iloc[:midpoint]
    second_half = group.iloc[midpoint:]

    letter_difference = (
        second_half["letter_count"].mean() - first_half["letter_count"].mean()
    )

    word_difference = second_half["word_count"].mean() - first_half["word_count"].mean()

    # Moving averages
    window = max(3, len(group) // 5)

    group["letter_moving_average"] = (
        group["letter_count"].rolling(window=window, min_periods=1).mean()
    )

    group["word_moving_average"] = (
        group["word_count"].rolling(window=window, min_periods=1).mean()
    )

    results.append(
        {
            "surah": surah,
            "ayah_count": len(group),
            "letter_slope": letter_reg.slope,
            "letter_r_squared": letter_reg.rvalue**2,
            "letter_regression_p": letter_reg.pvalue,
            "letter_half_difference": letter_difference,
            "word_slope": word_reg.slope,
            "word_r_squared": word_reg.rvalue**2,
            "word_regression_p": word_reg.pvalue,
            "word_half_difference": word_difference,
            "letter_first_half_mean": first_half["letter_count"].mean(),
            "letter_second_half_mean": second_half["letter_count"].mean(),
            "word_first_half_mean": first_half["word_count"].mean(),
            "word_second_half_mean": second_half["word_count"].mean(),
        }
    )

    # Save individual moving averages
    group.to_csv(f"results/surah_{surah}_sequential_detail.csv", index=False)

results_df = pd.DataFrame(results)

results_df.to_csv("results/recurring_sequential_patterns.csv", index=False)

print("\nSURAH-LEVEL RESULTS")
print("-------------------")

print(
    results_df[
        [
            "surah",
            "ayah_count",
            "letter_slope",
            "letter_r_squared",
            "word_slope",
            "word_r_squared",
        ]
    ]
    .round(4)
    .to_string(index=False)
)

print("\nFIRST HALF VS SECOND HALF")
print("-------------------------")

print(
    results_df[["surah", "letter_half_difference", "word_half_difference"]]
    .round(3)
    .to_string(index=False)
)

print("\nTREND DIRECTION SUMMARY")
print("-----------------------")

print("Surahs with increasing letter counts:", (results_df["letter_slope"] > 0).sum())

print("Surahs with decreasing letter counts:", (results_df["letter_slope"] < 0).sum())

print("Surahs with increasing word counts:", (results_df["word_slope"] > 0).sum())

print("Surahs with decreasing word counts:", (results_df["word_slope"] < 0).sum())

print("\nSAVED:")
print("results/recurring_sequential_patterns.csv")
print("Individual surah sequential detail files")

print("\nInvestigation completed.")
