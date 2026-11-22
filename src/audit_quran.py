import csv

input_path = "results/surah_letter_matrix.csv"
output_path = "results/surah_letter_relative_frequencies.csv"

with open(input_path, encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

letters = [column for column in reader.fieldnames if column != "surah"]

with open(output_path, "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["surah"] + letters)

    for row in rows:
        surah = row["surah"]
        counts = [int(row[letter]) for letter in letters]
        total = sum(counts)

        normalized = [
            count / total if total else 0
            for count in counts
        ]

        writer.writerow([surah] + normalized)

print("Saved:", output_path)
print("Surahs normalized:", len(rows))
print("Letter features:", len(letters))