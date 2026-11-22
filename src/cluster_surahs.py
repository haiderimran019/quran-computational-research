import csv

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

file_path = "results/surah_letter_relative_frequencies.csv"

with open(file_path, encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

surah_numbers = [int(row["surah"]) for row in rows]

letters = [column for column in rows[0] if column != "surah"]

X = [[float(row[letter]) for letter in letters] for row in rows]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = KMeans(n_clusters=5, random_state=42, n_init=10)

labels = model.fit_predict(X_scaled)

output_path = "results/surah_clusters.csv"

with open(output_path, "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["surah", "cluster"])

    for surah, cluster in zip(surah_numbers, labels):
        writer.writerow([surah, int(cluster)])

print("Saved:", output_path)
print("Surahs clustered:", len(labels))
print("Number of clusters:", len(set(labels)))
