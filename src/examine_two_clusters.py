import csv

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

surah_numbers = [int(row["surah"]) for row in rows]
letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

X_scaled = StandardScaler().fit_transform(X)

model = KMeans(n_clusters=2, random_state=42, n_init=50)

labels = model.fit_predict(X_scaled)

for cluster in sorted(set(labels)):
    members = [surah for surah, label in zip(surah_numbers, labels) if label == cluster]

    print(f"\nCluster {cluster}: {len(members)} surahs")
    print(members)

with open("results/surah_clusters_k2.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["surah", "cluster"])

    for surah, cluster in zip(surah_numbers, labels):
        writer.writerow([surah, int(cluster)])

print("\nSaved: results/surah_clusters_k2.csv")
