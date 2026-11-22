import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

INPUT_FILE = "results/ayah_length_statistics.csv"

df = pd.read_csv(INPUT_FILE)

measurements = {"Letters": df["letter_count"], "Words": df["word_count"]}

print("AYAH LENGTH DISTRIBUTION ANALYSIS")
print("=================================")

for name, values in measurements.items():
    values = values.dropna()

    print(f"\n{name.upper()} DISTRIBUTION")
    print("-------------------------")

    print("Mean:", round(values.mean(), 3))
    print("Median:", round(values.median(), 3))
    print("Standard deviation:", round(values.std(), 3))
    print("Skewness:", round(stats.skew(values), 3))
    print("Kurtosis:", round(stats.kurtosis(values), 3))

    # Interquartile range and outlier thresholds
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    outliers = values[(values < lower) | (values > upper)]

    print("Q1:", q1)
    print("Q3:", q3)
    print("IQR:", iqr)
    print("Lower outlier threshold:", round(lower, 2))
    print("Upper outlier threshold:", round(upper, 2))
    print("Number of outliers:", len(outliers))

    # Shapiro-Wilk test on a reproducible sample
    sample = values.sample(n=min(5000, len(values)), random_state=42)

    statistic, p_value = stats.shapiro(sample)

    print("Shapiro-Wilk statistic:", round(statistic, 5))
    print("Shapiro-Wilk p-value:", p_value)

    # Save histogram
    plt.figure(figsize=(10, 6))
    plt.hist(values, bins=50)
    plt.title(f"Distribution of Ayah {name}")
    plt.xlabel(f"{name} per Ayah")
    plt.ylabel("Number of Ayahs")
    plt.tight_layout()

    filename = f"results/ayah_{name.lower()}_distribution.png"
    plt.savefig(filename, dpi=300)
    plt.close()

    print("Saved:", filename)


# Correlation between letters and words
correlation, p_value = stats.spearmanr(df["letter_count"], df["word_count"])

print("\nLETTER-WORD RELATIONSHIP")
print("------------------------")
print("Spearman correlation:", round(correlation, 5))
print("P-value:", p_value)

print("\nAnalysis completed.")
