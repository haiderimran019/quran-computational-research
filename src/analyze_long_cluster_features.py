import pandas as pd
from sklearn.cluster import KMeans

# Load data
letters = pd.read_csv("results/surah_letter_relative_frequencies.csv")
ayahs = pd.read_csv("results/ayah_counts_by_surah.csv")

# Restrict to surahs with at least 20 ayahs
data = letters.merge(ayahs, on="surah")
data = data[data["ayah_count"] >= 20].copy()

# Select letter proportion features
features = [col for col in letters.columns if col != "surah"]

X = data[features]

# Reproduce the two-cluster partition
model = KMeans(n_clusters=2, random_state=0, n_init=50)
data["cluster"] = model.fit_predict(X)

# Compare mean letter proportions between clusters
means = data.groupby("cluster")[features].mean()

differences = means.loc[0] - means.loc[1]

comparison = pd.DataFrame(
    {
        "cluster_0_mean": means.loc[0],
        "cluster_1_mean": means.loc[1],
        "difference": differences,
    }
)

comparison["absolute_difference"] = comparison["difference"].abs()

comparison = comparison.sort_values("absolute_difference", ascending=False)

print("\nCluster sizes:")
print(data["cluster"].value_counts().sort_index())

print("\nLetters with the largest differences:")
print(comparison.head(15).to_string())

comparison.to_csv("results/long_cluster_letter_differences.csv")

print("\nSaved results/long_cluster_letter_differences.csv")
