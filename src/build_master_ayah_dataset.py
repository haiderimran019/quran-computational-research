from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "raw" / "quran-uthmani.txt"
WORD_FILE = ROOT / "data" / "processed" / "master_word_dataset.csv"
LETTER_FILE = ROOT / "data" / "processed" / "master_letter_dataset.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "master_ayah_dataset.csv"


def main():
    print("BUILDING MASTER AYAH DATASET")
    print("=" * 40)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")
    if not WORD_FILE.exists():
        raise FileNotFoundError(f"Missing canonical word dataset: {WORD_FILE}")
    if not LETTER_FILE.exists():
        raise FileNotFoundError(f"Missing canonical letter dataset: {LETTER_FILE}")

    raw_counts = []
    with INPUT_FILE.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|", 2)
            if len(parts) != 3:
                raise ValueError(f"Malformed raw text record at line {line_number}.")
            surah, ayah = map(int, parts[:2])
            raw_counts.append(
                {
                    "surah": surah,
                    "ayah": ayah,
                    "raw_whitespace_token_count": len(parts[2].split()),
                }
            )
    df = pd.DataFrame(raw_counts)
    if df.empty or df.duplicated(["surah", "ayah"]).any():
        raise ValueError("Raw text must have non-empty, unique ayah coordinates.")

    letter_bearing_counts = (
        pd.read_csv(WORD_FILE)
        .groupby(["surah", "ayah"], sort=False)
        .size()
        .rename("letter_bearing_word_count")
        .reset_index()
    )
    letter_counts = (
        pd.read_csv(LETTER_FILE)
        .groupby(["surah", "ayah"], sort=False)
        .size()
        .rename("letter_count")
        .reset_index()
    )
    df = df.merge(
        letter_bearing_counts,
        on=["surah", "ayah"],
        how="outer",
        validate="one_to_one",
        indicator=True,
    )
    if not df["_merge"].eq("both").all():
        raise ValueError("Raw text and master word ayah coordinates do not match.")
    df = df.drop(columns="_merge")
    df = df.merge(
        letter_counts,
        on=["surah", "ayah"],
        how="outer",
        validate="one_to_one",
        indicator=True,
    )
    if not df["_merge"].eq("both").all():
        raise ValueError("Raw text and master letter ayah coordinates do not match.")
    df = df.drop(columns="_merge")
    df["word_count"] = df["raw_whitespace_token_count"]
    df["letter_bearing_word_count"] = df["letter_bearing_word_count"].astype(int)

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
    df["average_letters_per_letter_bearing_word"] = df["letter_count"] / df[
        "letter_bearing_word_count"
    ].replace(0, np.nan)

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
    if not df["word_count"].equals(df["raw_whitespace_token_count"]):
        raise ValueError("Legacy word_count must remain an alias of raw whitespace tokens.")
    if int(df["raw_whitespace_token_count"].sum()) != 82459:
        raise ValueError("Unexpected raw whitespace token total.")
    if int(df["letter_bearing_word_count"].sum()) != 77881:
        raise ValueError("Unexpected letter-bearing word occurrence total.")

    print("\nMaster ayah dataset created successfully.")


if __name__ == "__main__":
    main()
