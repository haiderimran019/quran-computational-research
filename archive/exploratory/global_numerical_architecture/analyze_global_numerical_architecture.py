from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA = ROOT_DIR / "data" / "processed"
RESULTS = ROOT_DIR / "results"

SURAH_FILE = DATA / "master_surah_dataset.csv"
AYAH_FILE = DATA / "master_ayah_dataset.csv"

print("GLOBAL QURAN NUMERICAL ARCHITECTURE")
print("=" * 75)

surah = pd.read_csv(SURAH_FILE)
ayah = pd.read_csv(AYAH_FILE)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

assert len(surah) == 114, "Expected 114 surahs"
assert len(ayah) == 6236, "Expected 6236 ayahs"
assert surah["surah"].nunique() == 114
assert ayah[["surah", "ayah"]].drop_duplicates().shape[0] == 6236

print("\nDATA VALIDATION")
print("-" * 75)
print("Surahs:", len(surah))
print("Ayahs:", len(ayah))
print("Validation passed.")

# --------------------------------------------------
# IDENTIFY NUMERIC FEATURES
# --------------------------------------------------

numeric_surah_columns = [
    col for col in surah.columns if pd.api.types.is_numeric_dtype(surah[col])
]

numeric_ayah_columns = [
    col for col in ayah.columns if pd.api.types.is_numeric_dtype(ayah[col])
]

# Core features explicitly prioritized
core_candidates = [
    "surah",
    "ayah_count",
    "total_letters",
    "total_words",
    "mean_letters",
    "mean_words",
    "median_letters",
    "median_words",
    "std_letters",
    "std_words",
    "min_letters",
    "max_letters",
    "min_words",
    "max_words",
]

available_core = [col for col in core_candidates if col in surah.columns]

print("\nAVAILABLE CORE FEATURES")
print("-" * 75)
print(available_core)

# --------------------------------------------------
# 1. GLOBAL TOTALS
# --------------------------------------------------

total_ayahs = len(ayah)

letter_col = next(
    (c for c in ["total_letters", "letter_count"] if c in surah.columns), None
)

word_col = next((c for c in ["total_words", "word_count"] if c in surah.columns), None)

if letter_col is None or word_col is None:
    raise ValueError(
        "Could not identify surah letter/word total columns. "
        "Inspect master_surah_dataset.csv."
    )

total_letters = surah[letter_col].sum()
total_words = surah[word_col].sum()

print("\nGLOBAL TOTALS")
print("-" * 75)
print("Total surahs:", len(surah))
print("Total ayahs:", total_ayahs)
print("Total letters:", total_letters)
print("Total words:", total_words)

global_totals = pd.DataFrame(
    [
        {"metric": "surahs", "value": len(surah)},
        {"metric": "ayahs", "value": total_ayahs},
        {"metric": "letters", "value": total_letters},
        {"metric": "words", "value": total_words},
    ]
)

global_totals.to_csv(RESULTS / "global_numerical_totals.csv", index=False)

# --------------------------------------------------
# 2. SURAH NUMBER ARITHMETIC
# --------------------------------------------------

surah_numbers = np.arange(1, 115)

number_properties = []


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True


for n in surah_numbers:
    number_properties.append(
        {
            "surah_number": n,
            "is_prime": is_prime(n),
            "is_even": n % 2 == 0,
            "is_odd": n % 2 != 0,
            "digit_sum": sum(int(d) for d in str(n)),
            "digit_count": len(str(n)),
            "remainder_7": n % 7,
            "remainder_19": n % 19,
            "remainder_23": n % 23,
            "remainder_97": n % 97,
        }
    )

number_properties = pd.DataFrame(number_properties)

number_properties.to_csv(RESULTS / "surah_number_properties.csv", index=False)

print("\nSURAH NUMBER PROPERTIES")
print("-" * 75)
print("Prime surah numbers:", number_properties["is_prime"].sum())
print("Even surah numbers:", number_properties["is_even"].sum())
print("Odd surah numbers:", number_properties["is_odd"].sum())

# --------------------------------------------------
# 3. SURAH TOTAL ARITHMETIC
# --------------------------------------------------

arithmetic_records = []

for _, row in surah.iterrows():
    n = int(row["surah"])

    for col in numeric_surah_columns:
        if col == "surah":
            continue

        value = row[col]

        if pd.isna(value):
            continue

        if not float(value).is_integer():
            continue

        value = int(value)

        arithmetic_records.append(
            {
                "surah": n,
                "feature": col,
                "value": value,
                "is_prime": is_prime(value),
                "is_even": value % 2 == 0,
                "is_odd": value % 2 != 0,
                "digit_sum": sum(int(d) for d in str(abs(value))),
                "digit_count": len(str(abs(value))),
                "remainder_7": value % 7,
                "remainder_19": value % 19,
                "remainder_23": value % 23,
                "remainder_97": value % 97,
            }
        )

arithmetic = pd.DataFrame(arithmetic_records)

arithmetic.to_csv(RESULTS / "surah_feature_arithmetic.csv", index=False)

# --------------------------------------------------
# 4. PRIME AND COMPOSITE TOTALS
# --------------------------------------------------

prime_summary = (
    arithmetic.groupby("feature")
    .agg(
        total_values=("value", "size"),
        prime_values=("is_prime", "sum"),
        even_values=("is_even", "sum"),
        odd_values=("is_odd", "sum"),
    )
    .reset_index()
)

prime_summary["prime_percent"] = (
    prime_summary["prime_values"] / prime_summary["total_values"] * 100
)

prime_summary.to_csv(RESULTS / "surah_feature_prime_summary.csv", index=False)

# --------------------------------------------------
# 5. DIVISIBILITY AND REMAINDER DISTRIBUTIONS
# --------------------------------------------------

remainder_records = []

for feature in arithmetic["feature"].unique():
    feature_data = arithmetic[arithmetic["feature"] == feature]

    for divisor in [2, 3, 5, 7, 9, 11, 13, 17, 19, 23, 29, 31]:
        counts = (feature_data["value"] % divisor).value_counts().sort_index()

        for remainder, count in counts.items():
            remainder_records.append(
                {
                    "feature": feature,
                    "divisor": divisor,
                    "remainder": int(remainder),
                    "count": int(count),
                }
            )

remainder_distribution = pd.DataFrame(remainder_records)

remainder_distribution.to_csv(
    RESULTS / "surah_remainder_distributions.csv", index=False
)

# --------------------------------------------------
# 6. FEATURE CORRELATIONS
# --------------------------------------------------

correlation_columns = [col for col in numeric_surah_columns if col != "surah"]

correlation_data = surah[correlation_columns].copy()

correlation_data = correlation_data.select_dtypes(include=[np.number])

correlations = correlation_data.corr(method="spearman")

correlations.to_csv(RESULTS / "surah_numeric_spearman_matrix.csv")

correlation_pairs = []

for i, col1 in enumerate(correlation_data.columns):
    for col2 in correlation_data.columns[i + 1 :]:
        x = correlation_data[col1]
        y = correlation_data[col2]

        valid = x.notna() & y.notna()

        if valid.sum() < 3:
            continue

        rho, p = spearmanr(x[valid], y[valid])

        correlation_pairs.append(
            {
                "feature_1": col1,
                "feature_2": col2,
                "sample_size": int(valid.sum()),
                "spearman_rho": rho,
                "p_value": p,
            }
        )

correlation_pairs = pd.DataFrame(correlation_pairs)

if len(correlation_pairs):
    correlation_pairs = correlation_pairs.sort_values(
        "spearman_rho", key=lambda x: x.abs(), ascending=False
    )

correlation_pairs.to_csv(RESULTS / "surah_numeric_correlation_pairs.csv", index=False)

# --------------------------------------------------
# 7. SURAH NUMBER VS STRUCTURAL FEATURES
# --------------------------------------------------

number_relationships = []

for col in correlation_data.columns:
    valid = surah["surah"].notna() & surah[col].notna()

    if valid.sum() < 3:
        continue

    rho, p = spearmanr(surah.loc[valid, "surah"], surah.loc[valid, col])

    number_relationships.append(
        {
            "feature": col,
            "spearman_rho_with_surah_number": rho,
            "p_value": p,
            "sample_size": int(valid.sum()),
        }
    )

number_relationships = pd.DataFrame(number_relationships)

number_relationships.to_csv(RESULTS / "surah_number_relationships.csv", index=False)

# --------------------------------------------------
# 8. AYAH NUMBER ARITHMETIC
# --------------------------------------------------

ayah_numeric = ayah.select_dtypes(include=[np.number]).copy()

ayah_arithmetic_records = []

for col in ayah_numeric.columns:
    if col in ["surah", "ayah"]:
        continue

    values = ayah[col].dropna()

    integer_values = values[values.apply(lambda x: float(x).is_integer())]

    for value in integer_values:
        value = int(value)

        ayah_arithmetic_records.append(
            {
                "feature": col,
                "value": value,
                "is_prime": is_prime(value),
                "remainder_7": value % 7,
                "remainder_19": value % 19,
                "remainder_23": value % 23,
                "remainder_97": value % 97,
                "digit_sum": sum(int(d) for d in str(abs(value))),
            }
        )

ayah_arithmetic = pd.DataFrame(ayah_arithmetic_records)

ayah_arithmetic.to_csv(RESULTS / "ayah_feature_arithmetic.csv", index=False)

# --------------------------------------------------
# 9. SURAH COUNT FEATURE DISTRIBUTIONS
# --------------------------------------------------

distribution_records = []

for col in numeric_surah_columns:
    if col == "surah":
        continue

    values = surah[col].dropna()

    if len(values) == 0:
        continue

    distribution_records.append(
        {
            "feature": col,
            "count": len(values),
            "sum": values.sum(),
            "mean": values.mean(),
            "median": values.median(),
            "std": values.std(),
            "min": values.min(),
            "max": values.max(),
            "range": values.max() - values.min(),
        }
    )

distribution_summary = pd.DataFrame(distribution_records)

distribution_summary.to_csv(
    RESULTS / "surah_numeric_feature_distributions.csv", index=False
)

# --------------------------------------------------
# 10. EXPERIMENTAL DIGIT SUMS
# --------------------------------------------------

digit_records = []

for col in numeric_surah_columns:
    if col == "surah":
        continue

    for _, row in surah.iterrows():
        value = row[col]

        if pd.isna(value):
            continue

        if not float(value).is_integer():
            continue

        value = int(value)

        digits = str(abs(value))

        digit_records.append(
            {
                "surah": int(row["surah"]),
                "feature": col,
                "value": value,
                "digit_sum": sum(int(d) for d in digits),
                "digit_product": np.prod([int(d) for d in digits]),
                "digits_reversed": int(digits[::-1]),
                "digit_count": len(digits),
            }
        )

digit_analysis = pd.DataFrame(digit_records)

digit_analysis.to_csv(RESULTS / "surah_digit_analysis.csv", index=False)

# --------------------------------------------------
# 11. REPORT
# --------------------------------------------------

print("\nFEATURE DISTRIBUTIONS")
print("-" * 75)
print(distribution_summary.to_string(index=False))

print("\nPRIME SUMMARY")
print("-" * 75)
print(prime_summary.to_string(index=False))

print("\nSTRONGEST NUMERIC CORRELATIONS")
print("-" * 75)

if len(correlation_pairs):
    print(correlation_pairs.head(25).to_string(index=False))

print("\nSURAH NUMBER RELATIONSHIPS")
print("-" * 75)

if len(number_relationships):
    print(number_relationships.sort_values("p_value").head(20).to_string(index=False))

print("\nOUTPUTS")
print("-" * 75)

print("global_numerical_totals.csv")
print("surah_number_properties.csv")
print("surah_feature_arithmetic.csv")
print("surah_feature_prime_summary.csv")
print("surah_remainder_distributions.csv")
print("surah_numeric_spearman_matrix.csv")
print("surah_numeric_correlation_pairs.csv")
print("surah_number_relationships.csv")
print("ayah_feature_arithmetic.csv")
print("surah_numeric_feature_distributions.csv")
print("surah_digit_analysis.csv")

print("\nGLOBAL NUMERICAL ARCHITECTURE ANALYSIS COMPLETE")
print("=" * 75)
