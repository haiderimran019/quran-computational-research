import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.cluster import KMeans
from statsmodels.stats.multitest import multipletests

# Load data
letters = pd.read_csv("results/surah_letter_relative_frequencies.csv")
counts = pd.read_csv("results/ayah_counts_by_surah.csv")

# Filter surahs with 20 or more ayahs
long_surahs = counts[counts["ayah_count"] >= 20]["surah"]

letters = letters[letters["surah"].isin(long_surahs)].copy()

# Feature columns
letter_columns = [col for col in letters.columns if col != "surah"]

X = letters[letter_columns]

# Recreate the exact long-surah clustering
model = KMeans(n_clusters=2, random_state=0, n_init=20)

letters["cluster"] = model.fit_predict(X)

# Separate clusters
group0 = letters[letters["cluster"] == 0]
group1 = letters[letters["cluster"] == 1]

results = []

# Test every letter
for letter in letter_columns:
    x = group0[letter]
    y = group1[letter]

    statistic, p_value = mannwhitneyu(x, y, alternative="two-sided")

    results.append(
        {
            "letter": letter,
            "cluster0_mean": x.mean(),
            "cluster1_mean": y.mean(),
            "difference": x.mean() - y.mean(),
            "p_value": p_value,
        }
    )

# Create results dataframe
df = pd.DataFrame(results)

# Correct for multiple testing
df["adjusted_p_value"] = multipletests(df["p_value"], method="fdr_bh")[1]

# Sort by adjusted significance
df = df.sort_values("adjusted_p_value")

# Save
df.to_csv("results/long_cluster_significance.csv", index=False)

print("Surahs:", len(letters))
print("Cluster sizes:")
print(letters["cluster"].value_counts().sort_index())

print("\nLetters ranked by adjusted significance:\n")
print(df.to_string(index=False))

print("\nSaved: results/long_cluster_significance.csv")
