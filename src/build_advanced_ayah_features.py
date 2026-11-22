from pathlib import Path

import numpy as np
import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

AYAH_FILE = PROCESSED_DIR / "master_ayah_dataset.csv"
WORD_FILE = PROCESSED_DIR / "master_word_dataset.csv"
LETTER_FILE = PROCESSED_DIR / "master_letter_dataset.csv"

OUTPUT_FILE = PROCESSED_DIR / "advanced_ayah_features.csv"

EXPECTED_AYAHS = 6236
EXPECTED_SURAHS = 114
EXPECTED_WORDS = 77881
EXPECTED_LETTERS = 327514


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def safe_entropy(values):
    values = np.asarray(values, dtype=float)
    values = values[values > 0]

    if len(values) == 0:
        return 0.0

    probabilities = values / values.sum()

    return float(-np.sum(probabilities * np.log2(probabilities)))


def safe_gini_simpson(values):
    values = np.asarray(values, dtype=float)
    total = values.sum()

    if total == 0:
        return 0.0

    probabilities = values / total

    return float(1 - np.sum(probabilities**2))


def safe_mean(values):
    return float(np.mean(values)) if len(values) else 0.0


def safe_std(values):
    return float(np.std(values)) if len(values) else 0.0


def safe_median(values):
    return float(np.median(values)) if len(values) else 0.0


# ============================================================
# LOAD AND VALIDATE SOURCE DATA
# ============================================================


def load_data():

    print("\nSOURCE DATA VALIDATION")
    print("-" * 50)

    ayah_df = pd.read_csv(AYAH_FILE)
    word_df = pd.read_csv(WORD_FILE)
    letter_df = pd.read_csv(LETTER_FILE)

    # Preserve the original whitespace-token count separately.
    if (
        "raw_whitespace_token_count" not in ayah_df.columns
        and "word_count" in ayah_df.columns
    ):
        ayah_df = ayah_df.rename(columns={"word_count": "raw_whitespace_token_count"})

    print("Ayah rows:", len(ayah_df))
    print("Word rows:", len(word_df))
    print("Letter rows:", len(letter_df))

    assert len(ayah_df) == EXPECTED_AYAHS
    assert len(word_df) == EXPECTED_WORDS
    assert len(letter_df) == EXPECTED_LETTERS

    assert not ayah_df.duplicated(subset=["surah", "ayah"]).any()

    assert not word_df.duplicated(
        subset=["surah", "ayah", "word_position_in_ayah"]
    ).any()

    assert not letter_df.duplicated(
        subset=[
            "surah",
            "ayah",
            "word_position_in_ayah",
            "word_letter_position",
        ]
    ).any()

    return ayah_df, word_df, letter_df


# ============================================================
# LETTER FEATURES
# ============================================================


def calculate_letter_features(letter_df):

    print("\nCALCULATING LETTER FEATURES")
    print("-" * 50)

    letters = sorted(letter_df["letter"].dropna().unique())

    grouped = (
        letter_df.groupby(["surah", "ayah", "letter"]).size().unstack(fill_value=0)
    )

    # Ensure every letter form has a column.
    grouped = grouped.reindex(columns=letters, fill_value=0)

    grouped.columns = [f"letter_count_{letter}" for letter in grouped.columns]

    relative = grouped.div(grouped.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)

    relative.columns = [
        column.replace("letter_count_", "letter_relative_frequency_")
        for column in relative.columns
    ]

    features = grouped.copy()

    features["letter_entropy"] = grouped.apply(
        lambda row: safe_entropy(row.values), axis=1
    )

    features["letter_gini_simpson"] = grouped.apply(
        lambda row: safe_gini_simpson(row.values), axis=1
    )

    features["distinct_letter_forms"] = (grouped > 0).sum(axis=1)

    features["most_frequent_letter_count"] = grouped.max(axis=1)

    features["least_frequent_present_letter_count"] = grouped.replace(0, np.nan).min(
        axis=1
    )

    features["letter_frequency_std"] = grouped.std(axis=1)

    features["letter_frequency_mean"] = grouped.mean(axis=1)

    features["letter_frequency_range"] = grouped.max(axis=1) - grouped.min(axis=1)

    features = pd.concat([features, relative], axis=1)

    features.index.names = ["surah", "ayah"]

    return features.reset_index()


# ============================================================
# WORD FEATURES
# ============================================================


def calculate_word_features(word_df):

    print("\nCALCULATING WORD FEATURES")
    print("-" * 50)

    records = []

    for (surah, ayah), group in word_df.groupby(["surah", "ayah"], sort=False):
        words = group["normalized_word"].fillna("").astype(str).tolist()

        lengths = group["word_letter_count"].fillna(0).to_numpy(dtype=float)

        total_words = len(words)

        if total_words == 0:
            continue

        unique_words = len(set(words))

        word_counts = pd.Series(words).value_counts()

        repeated_words = int((word_counts > 1).sum())

        hapax_words = int((word_counts == 1).sum())

        records.append(
            {
                "surah": surah,
                "ayah": ayah,
                # Corrected linguistic whitespace-token count.
                "cleaned_word_count": total_words,
                "unique_word_count": unique_words,
                "lexical_diversity": (unique_words / total_words),
                "repeated_word_types": repeated_words,
                "hapax_word_types": hapax_words,
                "hapax_ratio": (hapax_words / unique_words if unique_words else 0),
                "word_length_mean": safe_mean(lengths),
                "word_length_median": safe_median(lengths),
                "word_length_std": safe_std(lengths),
                "word_length_min": float(np.min(lengths)),
                "word_length_max": float(np.max(lengths)),
                "word_length_range": float(np.max(lengths) - np.min(lengths)),
                "word_length_entropy": safe_entropy(
                    pd.Series(lengths).value_counts().values
                ),
                "one_letter_word_count": int(np.sum(lengths == 1)),
                "two_letter_word_count": int(np.sum(lengths == 2)),
                "three_letter_word_count": int(np.sum(lengths == 3)),
                "long_word_count": int(np.sum(lengths >= 7)),
                "short_word_ratio": float(np.sum(lengths <= 3) / total_words),
                "long_word_ratio": float(np.sum(lengths >= 7) / total_words),
                "average_word_frequency": float(group["global_word_frequency"].mean()),
                "minimum_word_frequency": float(group["global_word_frequency"].min()),
                "maximum_word_frequency": float(group["global_word_frequency"].max()),
                "average_word_relative_frequency": float(
                    group["global_word_relative_frequency"].mean()
                ),
                "rare_word_count": int(np.sum(group["global_word_frequency"] <= 5)),
                "common_word_count": int(np.sum(group["global_word_frequency"] >= 100)),
            }
        )

    return pd.DataFrame(records)


# ============================================================
# ADJACENT AYAH WORD RELATIONSHIPS
# ============================================================


def calculate_ayah_relationships(word_df):

    print("\nCALCULATING AYAH RELATIONSHIPS")
    print("-" * 50)

    ayah_word_sets = {}

    for (surah, ayah), group in word_df.groupby(["surah", "ayah"], sort=False):
        ayah_word_sets[(int(surah), int(ayah))] = set(
            group["normalized_word"].dropna().astype(str)
        )

    records = []

    for (surah, ayah), current_words in ayah_word_sets.items():
        previous_words = ayah_word_sets.get((surah, ayah - 1), set())

        next_words = ayah_word_sets.get((surah, ayah + 1), set())

        previous_intersection = current_words & previous_words

        next_intersection = current_words & next_words

        previous_union = current_words | previous_words

        next_union = current_words | next_words

        records.append(
            {
                "surah": surah,
                "ayah": ayah,
                "previous_ayah_shared_word_count": len(previous_intersection),
                "next_ayah_shared_word_count": len(next_intersection),
                "previous_ayah_word_jaccard": (
                    len(previous_intersection) / len(previous_union)
                    if previous_union
                    else 0
                ),
                "next_ayah_word_jaccard": (
                    len(next_intersection) / len(next_union) if next_union else 0
                ),
                "previous_ayah_overlap_ratio": (
                    len(previous_intersection) / len(current_words)
                    if current_words
                    else 0
                ),
                "next_ayah_overlap_ratio": (
                    len(next_intersection) / len(current_words) if current_words else 0
                ),
            }
        )

    return pd.DataFrame(records)


# ============================================================
# BUILD ADVANCED DATASET
# ============================================================


def build_dataset():

    ayah_df, word_df, letter_df = load_data()

    letter_features = calculate_letter_features(letter_df)

    word_features = calculate_word_features(word_df)

    relationship_features = calculate_ayah_relationships(word_df)

    print("\nMERGING FEATURE DATASETS")
    print("-" * 50)

    result = ayah_df.merge(
        letter_features, on=["surah", "ayah"], how="left", validate="one_to_one"
    )

    result = result.merge(
        word_features, on=["surah", "ayah"], how="left", validate="one_to_one"
    )

    result = result.merge(
        relationship_features, on=["surah", "ayah"], how="left", validate="one_to_one"
    )

    # Defragment the DataFrame after multiple merges.
    result = result.copy()

    # Replace the original raw whitespace count with the
    # corrected word occurrence count.
    result["word_count"] = result["cleaned_word_count"]

    # Additional derived features.
    result["letters_per_word"] = result["letter_count"] / result["word_count"].replace(
        0, np.nan
    )

    result["unique_word_ratio"] = result["unique_word_count"] / result[
        "word_count"
    ].replace(0, np.nan)

    result["letter_diversity_ratio"] = result["distinct_letter_forms"] / result[
        "letter_count"
    ].replace(0, np.nan)

    result["word_count_per_letter"] = result["word_count"] / result[
        "letter_count"
    ].replace(0, np.nan)

    result["letter_count_per_word"] = result["letter_count"] / result[
        "word_count"
    ].replace(0, np.nan)

    # Keep boundary missing values for previous/next ayah
    # relationships; they are structurally expected.

    return result


# ============================================================
# FINAL VALIDATION
# ============================================================


def validate_dataset(df):

    print("\nFINAL DATASET VALIDATION")
    print("-" * 50)

    print("Total rows:", len(df))
    print("Unique surahs:", df["surah"].nunique())
    print("Unique ayahs:", df[["surah", "ayah"]].drop_duplicates().shape[0])
    print("Total features:", len(df.columns))

    duplicate_count = df.duplicated(subset=["surah", "ayah"]).sum()

    print("Duplicate ayah identifiers:", duplicate_count)

    print("Letter count represented:", int(df["letter_count"].sum()))

    print("Corrected word count represented:", int(df["word_count"].sum()))

    print("Raw whitespace token count:", int(df["raw_whitespace_token_count"].sum()))

    print("Missing values:", int(df.isna().sum().sum()))

    assert len(df) == EXPECTED_AYAHS
    assert df["surah"].nunique() == EXPECTED_SURAHS
    assert duplicate_count == 0

    assert int(df["letter_count"].sum()) == EXPECTED_LETTERS

    assert int(df["word_count"].sum()) == EXPECTED_WORDS

    assert int(df["raw_whitespace_token_count"].sum()) == 82459

    assert df["cleaned_word_count"].equals(df["word_count"])

    print("\nALL VALIDATION CHECKS PASSED.")


# ============================================================
# MAIN
# ============================================================


def main():

    print("BUILDING ADVANCED AYAH FEATURES")
    print("=" * 50)

    df = build_dataset()

    validate_dataset(df)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("\nSAVED:")
    print(OUTPUT_FILE)

    print("\nDATASET DIMENSIONS:")
    print(f"{df.shape[0]} rows × {df.shape[1]} columns")

    print("\nADVANCED AYAH FEATURE BUILD COMPLETE.")


if __name__ == "__main__":
    main()
