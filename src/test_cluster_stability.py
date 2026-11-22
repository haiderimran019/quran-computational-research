import csv

from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

X_scaled = StandardScaler().fit_transform(X)

all_labels = []

for seed in range(50):
    model = KMeans(n_clusters=5, random_state=seed, n_init=10)
    labels = model.fit_predict(X_scaled)
    all_labels.append(labels)

scores = []

for i in range(len(all_labels)):
    for j in range(i + 1, len(all_labels)):
        score = adjusted_rand_score(all_labels[i], all_labels[j])
        scores.append(score)

print("Repeated runs:", len(all_labels))
print("Comparisons:", len(scores))
print("Mean stability:", round(sum(scores) / len(scores), 4))
print("Minimum stability:", round(min(scores), 4))
print("Maximum stability:", round(max(scores), 4))
