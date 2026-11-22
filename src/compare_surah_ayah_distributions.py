import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("results/ayah_length_statistics.csv")

# Calculate statistics for every surah
summary = (
    df.groupby("surah")
    .agg(
        ayah_count=("ayah", "count"),
        mean_letters=("letter_count", "mean"),
        median_letters=("letter_count", "median"),
        std_letters=("letter_count", "std"),
        min_letters=("letter_count", "min"),
        max_letters=("letter_count", "max"),
        mean_words=("word_count", "mean"),
        median_words=("word_count", "median"),
        std_words=("word_count", "std"),
        min_words=("word_count", "min"),
        max_words=("word_count", "max"),
    )
    .reset_index()
)

# Coefficient of variation
summary["letter_cv"] = summary["std_letters"] / summary["mean_letters"]

summary["word_cv"] = summary["std_words"] / summary["mean_words"]

# Rank surahs
summary["letter_rank"] = (
    summary["mean_letters"].rank(ascending=False, method="min").astype(int)
)

summary["word_rank"] = (
    summary["mean_words"].rank(ascending=False, method="min").astype(int)
)

# Save complete results
summary.to_csv("results/surah_ayah_distribution_comparison.csv", index=False)

print("SURAH AYAH DISTRIBUTION COMPARISON")
print("==================================")

print("\n10 SURahs WITH LONGEST AVERAGE AYAHS")
print("------------------------------------")

print(
    summary.nlargest(10, "mean_letters")[
        ["surah", "ayah_count", "mean_letters", "mean_words"]
    ].to_string(index=False)
)

print("\n10 SURahs WITH SHORTEST AVERAGE AYAHS")
print("-------------------------------------")

print(
    summary.nsmallest(10, "mean_letters")[
        ["surah", "ayah_count", "mean_letters", "mean_words"]
    ].to_string(index=False)
)

print("\n10 SURahs WITH HIGHEST LETTER VARIABILITY")
print("-----------------------------------------")

print(
    summary.nlargest(10, "letter_cv")[["surah", "ayah_count", "letter_cv"]].to_string(
        index=False
    )
)

print("\nOVERALL BETWEEN-SURAH STATISTICS")
print("--------------------------------")

print("Mean of surah mean-letter counts:", round(summary["mean_letters"].mean(), 3))

print(
    "Standard deviation between surah means:", round(summary["mean_letters"].std(), 3)
)

print("Shortest surah average:", round(summary["mean_letters"].min(), 3))

print("Longest surah average:", round(summary["mean_letters"].max(), 3))

# Plot average letters per ayah by surah
plt.figure(figsize=(16, 6))

plt.bar(summary["surah"], summary["mean_letters"])

plt.xlabel("Surah Number")
plt.ylabel("Mean Letters per Ayah")
plt.title("Average Ayah Length Across 114 Surahs")

plt.tight_layout()

plt.savefig("results/mean_ayah_length_by_surah.png", dpi=300)

plt.close()

print("\nSaved:")
print("results/surah_ayah_distribution_comparison.csv")
print("results/mean_ayah_length_by_surah.png")
