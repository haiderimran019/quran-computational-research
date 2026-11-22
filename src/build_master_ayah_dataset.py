from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "results" / "ayah_length_statistics.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "master_ayah_dataset.csv"


def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    raise ValueError(
        f"Could not find any of these columns: {candidates}\n"
        f"Available columns: {list(df.columns)}"
    )


def main():
    print("BUILDING MASTER AYAH DATASET")
    print("=" * 40)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE)

    surah_col = find_column(df, ["surah", "surah_number", "surah_id"])
    ayah_col = find_column(df, ["ayah", "ayah_number", "ayah_id"])
    letters_col = find_column(df, ["letter_count", "letters", "total_letters"])
    words_col = find_column(df, ["word_count", "words", "total_words"])

    df = df.rename(
        columns={
            surah_col: "surah",
            ayah_col: "ayah",
            letters_col: "letter_count",
            words_col: "word_count",
        }
    )

    df = df[["surah", "ayah", "letter_count", "word_count"]].copy()

    df = df.sort_values(["surah", "ayah"]).reset_index(drop=True)

    if df.duplicated(["surah", "ayah"]).any():
        raise ValueError("Duplicate surah/ayah identifiers found.")

    grouped = df.groupby("surah", sort=False)

    # Position within each surah
    df["surah_ayah_count"] = grouped["ayah"].transform("count")
    df["ayah_position"] = grouped.cumcount() + 1

    df["relative_position"] = (df["ayah_position"] - 1) / (
        df["surah_ayah_count"] - 1
    ).replace(0, np.nan)

    df["relative_position"] = df["relative_position"].fillna(0)

    # Basic derived measurements
    df["average_letters_per_word"] = df["letter_count"] / df["word_count"].replace(
        0, np.nan
    )

    # Previous and next ayah measurements
    for column in ["letter_count", "word_count"]:
        df[f"previous_{column}"] = grouped[column].shift(1)
        df[f"next_{column}"] = grouped[column].shift(-1)

        df[f"{column}_difference_previous"] = df[column] - df[f"previous_{column}"]

        df[f"{column}_difference_next"] = df[f"next_{column}"] - df[column]

        df[f"{column}_ratio_previous"] = df[column] / df[f"previous_{column}"].replace(
            0, np.nan
        )

        df[f"{column}_ratio_next"] = df[f"next_{column}"] / df[column].replace(
            0, np.nan
        )

    # Moving averages within each surah
    for column in ["letter_count", "word_count"]:
        df[f"{column}_moving_average_3"] = grouped[column].transform(
            lambda x: x.rolling(3, min_periods=1).mean()
        )

        df[f"{column}_moving_average_5"] = grouped[column].transform(
            lambda x: x.rolling(5, min_periods=1).mean()
        )

    # Local peaks and valleys based on letter counts
    previous_letters = df["previous_letter_count"]
    next_letters = df["next_letter_count"]

    df["is_local_peak"] = (
        ((df["letter_count"] > previous_letters) & (df["letter_count"] > next_letters))
        .fillna(False)
        .astype(int)
    )

    df["is_local_valley"] = (
        ((df["letter_count"] < previous_letters) & (df["letter_count"] < next_letters))
        .fillna(False)
        .astype(int)
    )

    # Direction of change from previous ayah
    df["letter_direction"] = np.select(
        [
            df["letter_count_difference_previous"] > 0,
            df["letter_count_difference_previous"] < 0,
        ],
        [1, -1],
        default=0,
    )

    df["word_direction"] = np.select(
        [
            df["word_count_difference_previous"] > 0,
            df["word_count_difference_previous"] < 0,
        ],
        [1, -1],
        default=0,
    )

    # First and last ayah indicators
    df["is_first_ayah"] = (df["ayah_position"] == 1).astype(int)
    df["is_last_ayah"] = (df["ayah_position"] == df["surah_ayah_count"]).astype(int)

    # Save
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    # Validation
    print("\nDATASET VALIDATION")
    print("-" * 40)

    print("Total rows:", len(df))
    print("Unique surahs:", df["surah"].nunique())
    print("Unique ayah identifiers:", df[["surah", "ayah"]].drop_duplicates().shape[0])
    print("Duplicate identifiers:", df.duplicated(["surah", "ayah"]).sum())
    print("Missing values:", df.isna().sum().sum())

    print("\nFEATURES CREATED")
    print("-" * 40)

    for column in df.columns:
        print(column)

    print("\nOUTPUT")
    print("-" * 40)
    print(OUTPUT_FILE)

    if len(df) != 6236:
        print("WARNING: Expected 6,236 ayahs.")

    if df["surah"].nunique() != 114:
        print("WARNING: Expected 114 surahs.")

    if df.duplicated(["surah", "ayah"]).any():
        raise ValueError("Dataset validation failed.")

    print("\nMaster ayah dataset created successfully.")


if __name__ == "__main__":
    main()
