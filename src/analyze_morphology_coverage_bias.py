from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, mannwhitneyu

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA = ROOT_DIR / "data" / "processed"
RESULTS = ROOT_DIR / "results"

FILE = DATA / "unified_morphology_word_dataset.csv"

print("MORPHOLOGY ROOT-COVERAGE BIAS ANALYSIS")
print("=" * 70)

df = pd.read_csv(FILE)

# --------------------------------------------------
# PREPARATION
# --------------------------------------------------


def clean(value):
    if pd.isna(value):
        return ""
    value = str(value).strip()
    if value.lower() in {"nan", "none", "null"}:
        return ""
    return value


for col in ["root", "lemma", "part_of_speech"]:
    df[col] = df[col].apply(clean)

df["root_annotated"] = df["root"] != ""
df["root_missing"] = ~df["root_annotated"]

df["word_length"] = pd.to_numeric(df["word_letter_count"], errors="coerce")

df["normalized_word"] = df["normalized_word"].apply(clean)

# --------------------------------------------------
# 1. GLOBAL COVERAGE
# --------------------------------------------------

total = len(df)
annotated = df["root_annotated"].sum()
missing = df["root_missing"].sum()

print("\nGLOBAL ROOT COVERAGE")
print("-" * 70)

print("Total word records:", total)
print("Root annotated:", annotated)
print("Root missing:", missing)
print("Coverage:", round(annotated / total * 100, 4), "%")

# --------------------------------------------------
# 2. COVERAGE BY SURAH
# --------------------------------------------------

surah_stats = (
    df.groupby("surah")
    .agg(
        total_words=("surah", "size"),
        annotated_roots=("root_annotated", "sum"),
        missing_roots=("root_missing", "sum"),
    )
    .reset_index()
)

surah_stats["coverage_percent"] = (
    surah_stats["annotated_roots"] / surah_stats["total_words"] * 100
)

surah_stats = surah_stats.sort_values("coverage_percent")

surah_stats.to_csv(RESULTS / "root_coverage_by_surah.csv", index=False)

print("\nLOWEST ROOT COVERAGE SURAHS")
print("-" * 70)

print(surah_stats.head(20).to_string(index=False))

print("\nHIGHEST ROOT COVERAGE SURAHS")
print("-" * 70)

print(
    surah_stats.tail(20)
    .sort_values("coverage_percent", ascending=False)
    .to_string(index=False)
)

# --------------------------------------------------
# 3. COVERAGE BY POS LABEL
# --------------------------------------------------

pos_records = df[df["part_of_speech"] != ""].copy()

pos_records["POS_labels"] = pos_records["part_of_speech"].str.split("|")

pos_exploded = pos_records.explode("POS_labels")

pos_exploded["POS_labels"] = pos_exploded["POS_labels"].str.strip()

pos_coverage = (
    pos_exploded.groupby("POS_labels")
    .agg(
        total_records=("root_annotated", "size"),
        root_annotated=("root_annotated", "sum"),
        root_missing=("root_missing", "sum"),
    )
    .reset_index()
)

pos_coverage["coverage_percent"] = (
    pos_coverage["root_annotated"] / pos_coverage["total_records"] * 100
)

pos_coverage = pos_coverage.sort_values("coverage_percent")

pos_coverage.to_csv(RESULTS / "root_coverage_by_pos.csv", index=False)

print("\nROOT COVERAGE BY POS")
print("-" * 70)

print(pos_coverage.to_string(index=False))

# --------------------------------------------------
# 4. COVERAGE BY WORD LENGTH
# --------------------------------------------------

length_coverage = (
    df.groupby("word_length", dropna=False)
    .agg(
        total_records=("root_annotated", "size"),
        root_annotated=("root_annotated", "sum"),
        root_missing=("root_missing", "sum"),
    )
    .reset_index()
)

length_coverage["coverage_percent"] = (
    length_coverage["root_annotated"] / length_coverage["total_records"] * 100
)

length_coverage = length_coverage.sort_values("word_length")

length_coverage.to_csv(RESULTS / "root_coverage_by_word_length.csv", index=False)

print("\nROOT COVERAGE BY WORD LENGTH")
print("-" * 70)

print(length_coverage.to_string(index=False))

# --------------------------------------------------
# 5. COVERAGE BY WORD FREQUENCY
# --------------------------------------------------

word_frequency = (
    df.groupby("normalized_word")
    .agg(
        word_occurrences=("normalized_word", "size"),
        annotated_occurrences=("root_annotated", "sum"),
        missing_occurrences=("root_missing", "sum"),
        word_length=("word_letter_count", "first"),
    )
    .reset_index()
)

word_frequency["coverage_percent"] = np.where(
    word_frequency["word_occurrences"] > 0,
    word_frequency["annotated_occurrences"] / word_frequency["word_occurrences"] * 100,
    np.nan,
)

word_frequency.to_csv(RESULTS / "root_coverage_by_word_type.csv", index=False)

frequency_bins = [0, 1, 5, 10, 25, 50, 100, 500, 1000, np.inf]

frequency_labels = [
    "1",
    "2-5",
    "6-10",
    "11-25",
    "26-50",
    "51-100",
    "101-500",
    "501-1000",
    "1001+",
]

word_frequency["frequency_group"] = pd.cut(
    word_frequency["word_occurrences"],
    bins=frequency_bins,
    labels=frequency_labels,
    include_lowest=True,
)

frequency_coverage = (
    word_frequency.groupby("frequency_group", observed=False)
    .agg(
        unique_word_types=("normalized_word", "size"),
        total_occurrences=("word_occurrences", "sum"),
        annotated_occurrences=("annotated_occurrences", "sum"),
        missing_occurrences=("missing_occurrences", "sum"),
    )
    .reset_index()
)

frequency_coverage["coverage_percent"] = (
    frequency_coverage["annotated_occurrences"]
    / frequency_coverage["total_occurrences"]
    * 100
)

frequency_coverage.to_csv(RESULTS / "root_coverage_by_frequency_group.csv", index=False)

print("\nROOT COVERAGE BY WORD FREQUENCY")
print("-" * 70)

print(frequency_coverage.to_string(index=False))

# --------------------------------------------------
# 6. WORD TYPES: FULLY / PARTIALLY / NEVER ANNOTATED
# --------------------------------------------------

word_frequency["coverage_category"] = np.select(
    [
        word_frequency["annotated_occurrences"] == word_frequency["word_occurrences"],
        word_frequency["annotated_occurrences"] > 0,
    ],
    ["fully_annotated", "partially_annotated"],
    default="never_annotated",
)

type_summary = (
    word_frequency.groupby("coverage_category")
    .agg(
        unique_word_types=("normalized_word", "size"),
        total_occurrences=("word_occurrences", "sum"),
        annotated_occurrences=("annotated_occurrences", "sum"),
        missing_occurrences=("missing_occurrences", "sum"),
    )
    .reset_index()
)

type_summary.to_csv(RESULTS / "root_coverage_word_type_categories.csv", index=False)

print("\nWORD TYPE COVERAGE CATEGORIES")
print("-" * 70)

print(type_summary.to_string(index=False))

# --------------------------------------------------
# 7. MOST FREQUENT WORD TYPES WITH MISSING ROOTS
# --------------------------------------------------

never_annotated = word_frequency[word_frequency["annotated_occurrences"] == 0].copy()

never_annotated = never_annotated.sort_values("word_occurrences", ascending=False)

never_annotated.to_csv(RESULTS / "root_never_annotated_word_types.csv", index=False)

print("\nTOP 50 NEVER-ANNOTATED WORD TYPES")
print("-" * 70)

print(never_annotated.head(50).to_string(index=False))

# --------------------------------------------------
# 8. MISSING ROOT WORD RECORDS BY SURAH
# --------------------------------------------------

missing_records = df[df["root_missing"]].copy()

missing_records.to_csv(RESULTS / "root_missing_word_records.csv", index=False)

# --------------------------------------------------
# 9. ROOT COVERAGE AND WORD LENGTH TEST
# --------------------------------------------------

annotated_lengths = df.loc[df["root_annotated"], "word_length"].dropna()

missing_lengths = df.loc[df["root_missing"], "word_length"].dropna()

if len(annotated_lengths) and len(missing_lengths):
    length_test = mannwhitneyu(
        annotated_lengths, missing_lengths, alternative="two-sided"
    )

    print("\nWORD LENGTH DIFFERENCE TEST")
    print("-" * 70)

    print("Annotated-root mean length:", round(annotated_lengths.mean(), 4))

    print("Missing-root mean length:", round(missing_lengths.mean(), 4))

    print("Annotated-root median:", annotated_lengths.median())

    print("Missing-root median:", missing_lengths.median())

    print("Mann-Whitney U:", length_test.statistic)
    print("P-value:", length_test.pvalue)

# --------------------------------------------------
# 10. SURAH COVERAGE HETEROGENEITY
# --------------------------------------------------

surah_contingency = surah_stats[["annotated_roots", "missing_roots"]].values

surah_chi = chi2_contingency(surah_contingency)

print("\nSURAH ROOT-COVERAGE HETEROGENEITY")
print("-" * 70)

print("Chi-square:", surah_chi.statistic)
print("Degrees of freedom:", surah_chi.dof)
print("P-value:", surah_chi.pvalue)

# --------------------------------------------------
# 11. POS COVERAGE HETEROGENEITY
# --------------------------------------------------

pos_contingency = pos_coverage[["root_annotated", "root_missing"]].values

pos_chi = chi2_contingency(pos_contingency)

print("\nPOS ROOT-COVERAGE HETEROGENEITY")
print("-" * 70)

print("Chi-square:", pos_chi.statistic)
print("Degrees of freedom:", pos_chi.dof)
print("P-value:", pos_chi.pvalue)

# --------------------------------------------------
# 12. SAVE TEST RESULTS
# --------------------------------------------------

tests = pd.DataFrame(
    [
        {
            "test": "word_length_mann_whitney",
            "statistic": length_test.statistic,
            "p_value": length_test.pvalue,
        },
        {
            "test": "surah_coverage_chi_square",
            "statistic": surah_chi.statistic,
            "p_value": surah_chi.pvalue,
        },
        {
            "test": "pos_coverage_chi_square",
            "statistic": pos_chi.statistic,
            "p_value": pos_chi.pvalue,
        },
    ]
)

tests.to_csv(RESULTS / "root_coverage_bias_tests.csv", index=False)

# --------------------------------------------------
# 13. FINAL
# --------------------------------------------------

print("\nOUTPUT FILES SAVED")
print("-" * 70)

print("root_coverage_by_surah.csv")
print("root_coverage_by_pos.csv")
print("root_coverage_by_word_length.csv")
print("root_coverage_by_word_type.csv")
print("root_coverage_by_frequency_group.csv")
print("root_coverage_word_type_categories.csv")
print("root_never_annotated_word_types.csv")
print("root_missing_word_records.csv")
print("root_coverage_bias_tests.csv")

print("\nCOVERAGE BIAS ANALYSIS COMPLETE")
print("=" * 70)
