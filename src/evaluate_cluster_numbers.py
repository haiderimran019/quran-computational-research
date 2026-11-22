import csv

from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

X_scaled = StandardScaler().fit_transform(X)

for k in range(2, 11):
    all_labels = []
    silhouettes = []

    for seed in range(20):
        model = KMeans(n_clusters=k, random_state=seed, n_init=10)

        labels = model.fit_predict(X_scaled)
        all_labels.append(labels)

        silhouettes.append(silhouette_score(X_scaled, labels))

    stability_scores = []

    for i in range(len(all_labels)):
        for j in range(i + 1, len(all_labels)):
            stability_scores.append(adjusted_rand_score(all_labels[i], all_labels[j]))

    mean_stability = sum(stability_scores) / len(stability_scores)
    mean_silhouette = sum(silhouettes) / len(silhouettes)

    print(f"K={k} | Stability={mean_stability:.4f} | Silhouette={mean_silhouette:.4f}")
