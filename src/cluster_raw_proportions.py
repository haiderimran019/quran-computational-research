import csv

from sklearn.cluster import KMeans

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

surah_numbers = [int(row["surah"]) for row in rows]
letters = [c for c in rows[0] if c != "surah"]

X = [[float(row[c]) for c in letters] for row in rows]

model = KMeans(n_clusters=2, random_state=42, n_init=50)

labels = model.fit_predict(X)

output_path = "results/surah_clusters_raw_k2.csv"

with open(output_path, "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["surah", "cluster"])

    for surah, cluster in zip(surah_numbers, labels):
        writer.writerow([surah, int(cluster)])

for cluster in sorted(set(labels)):
    members = [surah for surah, label in zip(surah_numbers, labels) if label == cluster]

    print(f"\nCluster {cluster}: {len(members)} surahs")
    print(members)

print("\nSaved:", output_path)
