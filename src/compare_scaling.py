import csv

from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

from sklearn.preprocessing import StandardScaler

X_scaled = StandardScaler().fit_transform(X)

for name, data in [("StandardScaler", X_scaled), ("Raw proportions", X)]:
    all_labels = []

    for seed in range(20):
        model = KMeans(n_clusters=2, random_state=seed, n_init=10)

        labels = model.fit_predict(data)
        all_labels.append(labels)

    scores = []

    for i in range(len(all_labels)):
        for j in range(i + 1, len(all_labels)):
            scores.append(adjusted_rand_score(all_labels[i], all_labels[j]))

    silhouette = silhouette_score(data, all_labels[0])

    print(f"\n{name}")
    print("Mean stability:", round(sum(scores) / len(scores), 4))
    print("Silhouette:", round(silhouette, 4))
