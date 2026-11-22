from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "master_ayah_dataset.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "master_surah_dataset.csv"


def calculate_surah_features(group):
    group = group.sort_values("ayah")

    letters = group["letter_count"].to_numpy(dtype=float)
    words = group["word_count"].to_numpy(dtype=float)

    letter_differences = np.diff(letters)
    word_differences = np.diff(words)

    result = {
        "surah": int(group["surah"].iloc[0]),
        "ayah_count": len(group),
        # Totals
        "total_letters": letters.sum(),
        "total_words": words.sum(),
        # Letter statistics
        "mean_letters": np.mean(letters),
        "median_letters": np.median(letters),
        "std_letters": np.std(letters),
        "min_letters": np.min(letters),
        "max_letters": np.max(letters),
        "range_letters": np.ptp(letters),
        "letter_skewness": skew(letters) if len(letters) > 2 else np.nan,
        "letter_kurtosis": kurtosis(letters) if len(letters) > 3 else np.nan,
        # Word statistics
        "mean_words": np.mean(words),
        "median_words": np.median(words),
        "std_words": np.std(words),
        "min_words": np.min(words),
        "max_words": np.max(words),
        "range_words": np.ptp(words),
        "word_skewness": skew(words) if len(words) > 2 else np.nan,
        "word_kurtosis": kurtosis(words) if len(words) > 3 else np.nan,
        # Ratios
        "mean_letters_per_word": (
            letters.sum() / words.sum() if words.sum() else np.nan
        ),
        "letters_per_ayah_ratio": (letters.sum() / len(group)),
        # Sequential changes
        "letter_increases": int(np.sum(letter_differences > 0)),
        "letter_decreases": int(np.sum(letter_differences < 0)),
        "letter_unchanged": int(np.sum(letter_differences == 0)),
        "word_increases": int(np.sum(word_differences > 0)),
        "word_decreases": int(np.sum(word_differences < 0)),
        "word_unchanged": int(np.sum(word_differences == 0)),
        "mean_absolute_letter_change": (
            np.mean(np.abs(letter_differences)) if len(letter_differences) else np.nan
        ),
        "mean_absolute_word_change": (
            np.mean(np.abs(word_differences)) if len(word_differences) else np.nan
        ),
        # Local structures
        "local_peaks": int(group["is_local_peak"].sum()),
        "local_valleys": int(group["is_local_valley"].sum()),
        # Beginning and ending measurements
        "first_ayah_letters": letters[0],
        "last_ayah_letters": letters[-1],
        "first_ayah_words": words[0],
        "last_ayah_words": words[-1],
        # Position comparisons
        "first_half_mean_letters": np.mean(letters[: len(letters) // 2])
        if len(letters) >= 2
        else np.nan,
        "second_half_mean_letters": np.mean(letters[len(letters) // 2 :])
        if len(letters) >= 2
        else np.nan,
        "first_half_mean_words": np.mean(words[: len(words) // 2])
        if len(words) >= 2
        else np.nan,
        "second_half_mean_words": np.mean(words[len(words) // 2 :])
        if len(words) >= 2
        else np.nan,
        # Alternation
        "letter_direction_alternation_rate": (
            np.mean(letter_differences[1:] * letter_differences[:-1] < 0)
            if len(letter_differences) > 1
            else np.nan
        ),
        "word_direction_alternation_rate": (
            np.mean(word_differences[1:] * word_differences[:-1] < 0)
            if len(word_differences) > 1
            else np.nan
        ),
    }

    return result


def main():
    print("BUILDING MASTER SURAH DATASET")
    print("=" * 45)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    ayah_df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "surah",
        "ayah",
        "letter_count",
        "word_count",
        "is_local_peak",
        "is_local_valley",
    ]

    missing = [column for column in required_columns if column not in ayah_df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    results = []

    for surah_number, group in ayah_df.groupby("surah"):
        results.append(calculate_surah_features(group))

    surah_df = pd.DataFrame(results)
    surah_df = surah_df.sort_values("surah").reset_index(drop=True)

    # Additional proportions
    transition_total = (
        surah_df["letter_increases"]
        + surah_df["letter_decreases"]
        + surah_df["letter_unchanged"]
    )

    surah_df["letter_increase_proportion"] = surah_df[
        "letter_increases"
    ] / transition_total.replace(0, np.nan)

    surah_df["letter_decrease_proportion"] = surah_df[
        "letter_decreases"
    ] / transition_total.replace(0, np.nan)

    word_transition_total = (
        surah_df["word_increases"]
        + surah_df["word_decreases"]
        + surah_df["word_unchanged"]
    )

    surah_df["word_increase_proportion"] = surah_df[
        "word_increases"
    ] / word_transition_total.replace(0, np.nan)

    surah_df["word_decrease_proportion"] = surah_df[
        "word_decreases"
    ] / word_transition_total.replace(0, np.nan)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    surah_df.to_csv(OUTPUT_FILE, index=False)

    print("\nDATASET VALIDATION")
    print("-" * 45)
    print("Surahs:", len(surah_df))
    print("Unique surahs:", surah_df["surah"].nunique())
    print("Total ayahs represented:", surah_df["ayah_count"].sum())
    print("Total letters:", surah_df["total_letters"].sum())
    print("Total words:", surah_df["total_words"].sum())
    print("Duplicate surah identifiers:", surah_df["surah"].duplicated().sum())
    print("Missing values:", surah_df.isna().sum().sum())
    print("Features:", len(surah_df.columns))

    print("\nFEATURES CREATED")
    print("-" * 45)

    for column in surah_df.columns:
        print(column)

    print("\nOUTPUT")
    print("-" * 45)
    print(OUTPUT_FILE)

    if len(surah_df) != 114:
        raise ValueError("Expected exactly 114 surahs.")

    if surah_df["ayah_count"].sum() != 6236:
        raise ValueError("Expected exactly 6,236 ayahs.")

    if surah_df["surah"].duplicated().any():
        raise ValueError("Duplicate surah identifiers found.")

    print("\nMaster surah dataset created successfully.")


if __name__ == "__main__":
    main()
