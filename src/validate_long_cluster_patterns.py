import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.model_selection import train_test_split
from statsmodels.stats.multitest import multipletests

# 1. Load datasets
letters = pd.read_csv("results/surah_letter_relative_frequencies.csv")

counts = pd.read_csv("results/ayah_counts_by_surah.csv")

# 2. Keep surahs with at least 20 ayahs
long_surahs = counts[counts["ayah_count"] >= 20]["surah"]

data = letters[letters["surah"].isin(long_surahs)].copy()

letter_columns = [col for col in data.columns if col != "surah"]

# 3. Randomly divide letters into two groups
rng = np.random.default_rng(42)

shuffled_letters = rng.permutation(letter_columns)

discovery_letters = shuffled_letters[:18].tolist()
validation_letters = shuffled_letters[18:].tolist()

print("Discovery letters:", len(discovery_letters))
print("Validation letters:", len(validation_letters))

# 4. Divide surahs into discovery and validation groups
train_data, test_data = train_test_split(data, test_size=0.30, random_state=42)

# 5. Discover clusters using ONLY discovery letters
model = KMeans(n_clusters=2, random_state=0, n_init=20)

model.fit(train_data[discovery_letters])

# 6. Assign unseen surahs to discovered clusters
test_labels = model.predict(test_data[discovery_letters])

test_data = test_data.copy()
test_data["cluster"] = test_labels

print("\nDiscovery surahs:", len(train_data))
print("Validation surahs:", len(test_data))

print("\nValidation cluster sizes:")
print(test_data["cluster"].value_counts().sort_index())

# 7. Check separation using discovery letters
if test_data["cluster"].nunique() == 2:
    score = silhouette_score(test_data[discovery_letters], test_data["cluster"])
    print("\nValidation silhouette:", round(score, 4))

# 8. Test ONLY the unseen validation letters
group0 = test_data[test_data["cluster"] == 0]
group1 = test_data[test_data["cluster"] == 1]

results = []

if len(group0) < 2 or len(group1) < 2:
    raise ValueError("A validation cluster has fewer than 2 surahs.")

for letter in validation_letters:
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

# 9. Correct for multiple testing
results_df = pd.DataFrame(results)

results_df["adjusted_p_value"] = multipletests(results_df["p_value"], method="fdr_bh")[
    1
]

results_df = results_df.sort_values("adjusted_p_value")

# 10. Save results
results_df.to_csv("results/independent_validation.csv", index=False)

print("\nIndependent validation results:\n")
print(results_df.to_string(index=False))

print(
    "\nSignificant validation letters (FDR < 0.05):",
    (results_df["adjusted_p_value"] < 0.05).sum(),
)

print("\nSaved: results/independent_validation.csv")
