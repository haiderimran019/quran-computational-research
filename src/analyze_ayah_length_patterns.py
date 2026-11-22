import unicodedata

import pandas as pd

INPUT_FILE = "data/raw/quran-uthmani.txt"

results = []

# Read original Quran dataset
with open(INPUT_FILE, encoding="utf-8") as file:
    for line in file:
        line = line.strip()

        # Skip empty lines and metadata
        if not line or line.startswith("#"):
            continue

        parts = line.split("|", 2)

        if len(parts) != 3:
            continue

        surah = int(parts[0])
        ayah = int(parts[1])
        text = parts[2]

        # Count Arabic letters using Unicode category Lo
        letter_count = sum(1 for char in text if unicodedata.category(char) == "Lo")

        # Preliminary word-count policy:
        # whitespace-separated tokens
        words = text.split()
        word_count = len(words)

        average_word_length = letter_count / word_count if word_count > 0 else 0

        results.append(
            {
                "surah": surah,
                "ayah": ayah,
                "letter_count": letter_count,
                "word_count": word_count,
                "average_word_length": average_word_length,
            }
        )

# Create dataframe
df = pd.DataFrame(results)

# Save individual ayah measurements
df.to_csv("results/ayah_length_statistics.csv", index=False)

# Calculate statistics for each surah
surah_stats = (
    df.groupby("surah")
    .agg(
        ayah_count=("ayah", "count"),
        total_letters=("letter_count", "sum"),
        total_words=("word_count", "sum"),
        mean_letters=("letter_count", "mean"),
        median_letters=("letter_count", "median"),
        mean_words=("word_count", "mean"),
        median_words=("word_count", "median"),
    )
    .reset_index()
)

# Save surah statistics
surah_stats.to_csv("results/surah_length_statistics.csv", index=False)

# Overall statistics
print("TOTAL AYAH ANALYSIS")
print("-------------------")
print("Total ayahs:", len(df))
print("Total surahs:", df["surah"].nunique())

print("\nLETTER STATISTICS")
print("-----------------")
print("Total letters:", df["letter_count"].sum())
print("Mean letters per ayah:", round(df["letter_count"].mean(), 2))
print("Median letters per ayah:", df["letter_count"].median())
print("Shortest ayah (letters):", df["letter_count"].min())
print("Longest ayah (letters):", df["letter_count"].max())

print("\nWORD STATISTICS")
print("---------------")
print("Total words:", df["word_count"].sum())
print("Mean words per ayah:", round(df["word_count"].mean(), 2))
print("Median words per ayah:", df["word_count"].median())
print("Shortest ayah (words):", df["word_count"].min())
print("Longest ayah (words):", df["word_count"].max())

print("\nSAVED FILES")
print("-----------")
print("results/ayah_length_statistics.csv")
print("results/surah_length_statistics.csv")
