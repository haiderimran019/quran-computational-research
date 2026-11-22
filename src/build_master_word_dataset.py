import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "raw" / "quran-uthmani.txt"
OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "master_word_dataset.csv"
FREQUENCY_FILE = OUTPUT_DIR / "master_word_frequencies.csv"


def is_letter(character):
    return unicodedata.category(character) == "Lo"


def extract_letters(word):
    return [character for character in word if is_letter(character)]


def main():
    print("BUILDING MASTER WORD DATASET")
    print("=" * 45)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    records = []
    global_word_counts = Counter()
    surah_word_counts = Counter()

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("|", 2)

            if len(parts) != 3:
                continue

            surah = int(parts[0])
            ayah = int(parts[1])
            arabic_text = parts[2]

            words = [
    word for word in arabic_text.split()
    if extract_letters(word)
]
            ayah_word_count = len(words)

            for word_position, word in enumerate(words, start=1):
                letters = extract_letters(word)
                cleaned_word = "".join(letters)

                global_word_counts[cleaned_word] += 1
                surah_word_counts[(surah, cleaned_word)] += 1

                records.append(
                    {
                        "surah": surah,
                        "ayah": ayah,
                        "word_position_in_ayah": word_position,
                        "original_word": word,
                        "normalized_word": cleaned_word,
                        "word_letter_count": len(letters),
                        "distinct_letter_count": len(set(letters)),
                        "first_letter": letters[0] if letters else None,
                        "last_letter": letters[-1] if letters else None,
                        "ayah_word_count": ayah_word_count,
                    }
                )

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("No words were extracted.")

    # Sort by canonical location
    df = df.sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(
        drop=True
    )

    # Surah-level word positions and totals
    df["surah_word_position"] = df.groupby("surah").cumcount() + 1

    df["surah_total_words"] = df.groupby("surah")["normalized_word"].transform("size")

    df["relative_surah_word_position"] = (
        df["surah_word_position"] / df["surah_total_words"]
    )

    # Word length relative to ayah
    df["relative_ayah_word_position"] = (
        df["word_position_in_ayah"] / df["ayah_word_count"]
    )

    # Global word frequency
    df["global_word_frequency"] = df["normalized_word"].map(global_word_counts)

    df["global_word_relative_frequency"] = df["global_word_frequency"] / len(df)

    # Surah-level word frequency
    df["surah_word_frequency"] = [
        surah_word_counts[(surah, word)]
        for surah, word in zip(df["surah"], df["normalized_word"])
    ]

    df["surah_word_relative_frequency"] = (
        df["surah_word_frequency"] / df["surah_total_words"]
    )

    # Previous and next word lengths within the same ayah
    grouped_ayah = df.groupby(["surah", "ayah"])

    df["previous_word_letter_count"] = grouped_ayah["word_letter_count"].shift(1)

    df["next_word_letter_count"] = grouped_ayah["word_letter_count"].shift(-1)

    df["word_length_difference_previous"] = (
        df["word_letter_count"] - df["previous_word_letter_count"]
    )

    df["word_length_difference_next"] = (
        df["next_word_letter_count"] - df["word_letter_count"]
    )

    # Frequency summary
    frequency_df = pd.DataFrame(
        [
            {
                "normalized_word": word,
                "frequency": count,
                "relative_frequency": count / len(df),
            }
            for word, count in global_word_counts.items()
        ]
    )

    frequency_df = frequency_df.sort_values("frequency", ascending=False).reset_index(
        drop=True
    )

    # Save datasets
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    frequency_df.to_csv(FREQUENCY_FILE, index=False, encoding="utf-8-sig")

    # Validation
    print("\nDATASET VALIDATION")
    print("-" * 45)

    print("Total word occurrences:", len(df))
    print("Unique surahs:", df["surah"].nunique())
    print("Unique ayahs:", df[["surah", "ayah"]].drop_duplicates().shape[0])
    print("Unique normalized words:", df["normalized_word"].nunique())
    print(
        "Duplicate word positions:",
        df.duplicated(["surah", "ayah", "word_position_in_ayah"]).sum(),
    )
    print("Total letters represented:", df["word_letter_count"].sum())

    print("\nMOST FREQUENT WORDS")
    print("-" * 45)
    print(frequency_df.head(20).to_string(index=False))

    print("\nFEATURES CREATED")
    print("-" * 45)

    for column in df.columns:
        print(column)

    print("\nOUTPUT FILES")
    print("-" * 45)
    print(OUTPUT_FILE)
    print(FREQUENCY_FILE)

    if df["surah"].nunique() != 114:
        raise ValueError("Expected 114 surahs.")

    if df[["surah", "ayah"]].drop_duplicates().shape[0] != 6236:
        raise ValueError("Expected 6,236 ayahs.")

    if len(df) != 77881:
        print(
            "WARNING: Word total differs from the earlier "
            "82,459-token measurement. Investigate tokenization."
        )

    if df["word_letter_count"].sum() != 327514:
        print(
            "WARNING: Letter total differs from 327,514. "
            "Investigate tokenization and normalization."
        )

    if df.duplicated(["surah", "ayah", "word_position_in_ayah"]).any():
        raise ValueError("Duplicate word positions found.")

    print("\nMaster word dataset created successfully.")


if __name__ == "__main__":
    main()
