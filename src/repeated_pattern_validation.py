import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from statsmodels.stats.multitest import multipletests

# 1. Load data
letters = pd.read_csv("results/surah_letter_relative_frequencies.csv")

counts = pd.read_csv("results/ayah_counts_by_surah.csv")

# 2. Keep surahs with at least 20 ayahs
long_surahs = counts[counts["ayah_count"] >= 20]["surah"]

data = letters[letters["surah"].isin(long_surahs)].copy()

letter_columns = [col for col in data.columns if col != "surah"]

# 3. Store results
all_results = []

# 4. Run 100 experiments
for seed in range(100):
    rng = np.random.default_rng(seed)

    # Randomly divide letters
    shuffled = rng.permutation(letter_columns)

    discovery_letters = shuffled[:18].tolist()
    validation_letters = shuffled[18:].tolist()

    # Randomly divide surahs
    train_data, test_data = train_test_split(data, test_size=0.30, random_state=seed)

    # Discover clusters using discovery letters
    model = KMeans(n_clusters=2, random_state=seed, n_init=20)

    model.fit(train_data[discovery_letters])

    # Assign validation surahs to clusters
    test_data = test_data.copy()

    test_data["cluster"] = model.predict(test_data[discovery_letters])

    group0 = test_data[test_data["cluster"] == 0]

    group1 = test_data[test_data["cluster"] == 1]

    # Skip experiments with very small clusters
    if len(group0) < 2 or len(group1) < 2:
        continue

    # Test unseen letters
    results = []

    for letter in validation_letters:
        x = group0[letter]
        y = group1[letter]

        statistic, p_value = mannwhitneyu(x, y, alternative="two-sided")

        results.append(
            {
                "seed": seed,
                "letter": letter,
                "cluster0_mean": x.mean(),
                "cluster1_mean": y.mean(),
                "difference": x.mean() - y.mean(),
                "p_value": p_value,
            }
        )

    # Correct for multiple testing
    results_df = pd.DataFrame(results)

    results_df["adjusted_p_value"] = multipletests(
        results_df["p_value"], method="fdr_bh"
    )[1]

    results_df["significant"] = results_df["adjusted_p_value"] < 0.05

    all_results.extend(results_df.to_dict("records"))

# 5. Combine all experiments
final_results = pd.DataFrame(all_results)

# Save detailed results
final_results.to_csv("results/repeated_validation_details.csv", index=False)

# 6. Summarize each letter
summary = (
    final_results.groupby("letter")
    .agg(
        experiments_tested=("significant", "count"),
        significant_count=("significant", "sum"),
        mean_adjusted_p=("adjusted_p_value", "mean"),
    )
    .reset_index()
)

summary["significance_rate"] = (
    summary["significant_count"] / summary["experiments_tested"]
)

summary = summary.sort_values("significance_rate", ascending=False)

# Save summary
summary.to_csv("results/repeated_validation_summary.csv", index=False)

# 7. Display results
print("Experiments completed:", final_results["seed"].nunique())

print("\nLetters ranked by validation frequency:\n")

print(summary.to_string(index=False))

print("\nSaved:")
print("results/repeated_validation_details.csv")
print("results/repeated_validation_summary.csv")
