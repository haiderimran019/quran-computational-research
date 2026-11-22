import csv

from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

with open("results/surah_letter_relative_frequencies.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

with open("results/ayah_counts_by_surah.csv", encoding="utf-8") as f:
    ayah_rows = list(csv.DictReader(f))

ayah_lookup = {int(row["surah"]): int(row["ayah_count"]) for row in ayah_rows}

rows = [row for row in rows if ayah_lookup[int(row["surah"])] >= 20]

letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

all_labels = []
silhouettes = []

for seed in range(50):
    model = KMeans(n_clusters=2, random_state=seed, n_init=20)

    labels = model.fit_predict(X)
    all_labels.append(labels)

    silhouettes.append(silhouette_score(X, labels))

scores = []

for i in range(len(all_labels)):
    for j in range(i + 1, len(all_labels)):
        scores.append(adjusted_rand_score(all_labels[i], all_labels[j]))

print("Surahs:", len(rows))
print("Runs:", len(all_labels))
print("ARI mean:", round(sum(scores) / len(scores), 4))
print("ARI minimum:", round(min(scores), 4))
print("ARI maximum:", round(max(scores), 4))
print("Mean silhouette:", round(sum(silhouettes) / len(silhouettes), 4))
