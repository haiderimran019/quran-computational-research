import csv
import statistics


def read_csv(path):
    with open(path, encoding="utf-8") as file:
        return list(csv.DictReader(file))


clusters = read_csv("results/surah_clusters_k2.csv")
ayah_counts = read_csv("results/ayah_counts_by_surah.csv")
letter_matrix = read_csv("results/surah_letter_matrix.csv")

ayah_lookup = {int(row["surah"]): int(row["ayah_count"]) for row in ayah_counts}

letter_lookup = {}

for row in letter_matrix:
    surah = int(row["surah"])
    total = sum(int(value) for key, value in row.items() if key != "surah")
    letter_lookup[surah] = total

for cluster_id in [0, 1]:
    members = [
        int(row["surah"]) for row in clusters if int(row["cluster"]) == cluster_id
    ]

    ayahs = [ayah_lookup[s] for s in members]
    letters = [letter_lookup[s] for s in members]

    print(f"\nCluster {cluster_id}")
    print("Surahs:", len(members))
    print("Mean ayahs:", round(statistics.mean(ayahs), 2))
    print("Median ayahs:", statistics.median(ayahs))
    print("Mean letters:", round(statistics.mean(letters), 2))
    print("Median letters:", statistics.median(letters))
