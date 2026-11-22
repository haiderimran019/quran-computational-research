import csv

file_path = "results/surah_clusters.csv"

with open(file_path, encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

clusters = {}

for row in rows:
    surah = int(row["surah"])
    cluster = int(row["cluster"])

    clusters.setdefault(cluster, []).append(surah)

for cluster, surahs in sorted(clusters.items()):
    print(f"\nCluster {cluster} | {len(surahs)} surahs")
    print(surahs)