import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

df = pd.read_csv("results/ayah_length_statistics.csv")

# Summarize each surah
summary = (
    df.groupby("surah")
    .agg(
        ayah_count=("ayah", "count"),
        total_letters=("letter_count", "sum"),
        total_words=("word_count", "sum"),
        mean_letters=("letter_count", "mean"),
        median_letters=("letter_count", "median"),
        std_letters=("letter_count", "std"),
        mean_words=("word_count", "mean"),
        median_words=("word_count", "median"),
    )
    .reset_index()
)

summary["letter_cv"] = summary["std_letters"] / summary["mean_letters"]

# Variables to compare
comparisons = [
    ("Ayah count", "mean_letters"),
    ("Ayah count", "mean_words"),
    ("Ayah count", "letter_cv"),
    ("Ayah count", "total_letters"),
    ("Total letters", "mean_letters"),
]

print("SURAH LENGTH RELATIONSHIP ANALYSIS")
print("==================================")

for x_name, y_name in comparisons:
    x = summary[x_name.lower().replace(" ", "_")]
    y = summary[y_name]

    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_r, spearman_p = stats.spearmanr(x, y)

    print(f"\n{x_name} vs {y_name}")
    print("-" * 40)

    print("Pearson correlation:", round(pearson_r, 5))
    print("Pearson p-value:", pearson_p)

    print("Spearman correlation:", round(spearman_r, 5))
    print("Spearman p-value:", spearman_p)


# Repeat key analysis excluding surahs with fewer than 20 ayahs
filtered = summary[summary["ayah_count"] >= 20]

print("\nANALYSIS EXCLUDING SURahs WITH FEWER THAN 20 AYAHS")
print("=================================================")

for y_name in ["mean_letters", "mean_words", "letter_cv"]:
    r, p = stats.spearmanr(filtered["ayah_count"], filtered[y_name])

    print(f"\nAyah count vs {y_name}")
    print("Spearman correlation:", round(r, 5))
    print("P-value:", p)

# Save summarized dataset
summary.to_csv("results/surah_length_relationships.csv", index=False)

# Scatterplot 1: Ayah count vs mean letters
plt.figure(figsize=(9, 6))

plt.scatter(summary["ayah_count"], summary["mean_letters"])

plt.xlabel("Number of Ayahs in Surah")
plt.ylabel("Mean Letters per Ayah")
plt.title("Surah Size vs Average Ayah Length")

plt.tight_layout()
plt.savefig("results/surah_size_vs_mean_ayah_length.png", dpi=300)
plt.close()

# Scatterplot 2: Ayah count vs mean words
plt.figure(figsize=(9, 6))

plt.scatter(summary["ayah_count"], summary["mean_words"])

plt.xlabel("Number of Ayahs in Surah")
plt.ylabel("Mean Words per Ayah")
plt.title("Surah Size vs Average Words per Ayah")

plt.tight_layout()
plt.savefig("results/surah_size_vs_mean_words.png", dpi=300)
plt.close()

# Scatterplot 3: Ayah count vs variability
plt.figure(figsize=(9, 6))

plt.scatter(summary["ayah_count"], summary["letter_cv"])

plt.xlabel("Number of Ayahs in Surah")
plt.ylabel("Letter Length Coefficient of Variation")
plt.title("Surah Size vs Ayah Length Variability")

plt.tight_layout()
plt.savefig("results/surah_size_vs_ayah_variability.png", dpi=300)
plt.close()

print("\nSAVED RESULTS")
print("-------------")
print("results/surah_length_relationships.csv")
print("results/surah_size_vs_mean_ayah_length.png")
print("results/surah_size_vs_mean_words.png")
print("results/surah_size_vs_ayah_variability.png")

print("\nAnalysis completed.")
