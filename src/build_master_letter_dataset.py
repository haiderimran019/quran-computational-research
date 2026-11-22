import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "raw" / "quran-uthmani.txt"
OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "master_letter_dataset.csv"
FREQUENCY_FILE = OUTPUT_DIR / "master_letter_frequencies.csv"


def is_arabic_letter(character):
    """Use the same Unicode letter policy as previous analyses."""
    return unicodedata.category(character) == "Lo"


def main():
    print("BUILDING MASTER LETTER DATASET")
    print("=" * 45)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    records = []
    surah_letter_counts = Counter()
    global_letter_counts = Counter()

    surah_letter_positions = Counter()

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

            ayah_letters = []
            ayah_letter_position = 0
            word_position_in_ayah = 0

            for word_position, word in enumerate(arabic_text.split(), start=1):
                word_letters = [
                    character for character in word if is_arabic_letter(character)
                ]
                if not word_letters:
                    continue
                word_position_in_ayah += 1

                for word_letter_position, letter in enumerate(word_letters, start=1):
                    ayah_letter_position += 1

                    global_letter_counts[letter] += 1
                    surah_letter_counts[(surah, letter)] += 1
                    surah_letter_positions[surah] += 1

                    ayah_letters.append(letter)

                    records.append(
                        {
                            "surah": surah,
                            "ayah": ayah,
                            "word_position_in_ayah": word_position_in_ayah,
                            "raw_whitespace_word_position": word_position,
                            # Retained as a compatibility alias for existing analyses.
                            "word_position": word_position,
                            "letter": letter,
                            "unicode_codepoint": f"U+{ord(letter):04X}",
                            "word_letter_position": word_letter_position,
                            "ayah_letter_position": ayah_letter_position,
                        }
                    )

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("No letters were extracted.")

    # Total letters in each surah
    df["surah_total_letters"] = df["surah"].map(surah_letter_positions)

    # Absolute letter position within each surah
    df["surah_letter_position"] = df.groupby("surah").cumcount() + 1

    # Relative positions
    df["relative_surah_letter_position"] = (
        df["surah_letter_position"] / df["surah_total_letters"]
    )

    # Frequency measurements
    df["global_letter_frequency"] = df["letter"].map(global_letter_counts)

    df["global_letter_relative_frequency"] = df["global_letter_frequency"] / len(df)

    df["surah_letter_frequency"] = [
        surah_letter_counts[(surah, letter)]
        for surah, letter in zip(df["surah"], df["letter"])
    ]

    df["surah_letter_relative_frequency"] = (
        df["surah_letter_frequency"] / df["surah_total_letters"]
    )

    # Create letter frequency summary
    frequency_records = []

    for letter, count in global_letter_counts.items():
        frequency_records.append(
            {
                "letter": letter,
                "unicode_codepoint": f"U+{ord(letter):04X}",
                "frequency": count,
                "relative_frequency": count / len(df),
            }
        )

    frequency_df = pd.DataFrame(frequency_records)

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

    print("Total letter occurrences:", len(df))
    print("Unique surahs:", df["surah"].nunique())
    print("Unique ayahs:", df[["surah", "ayah"]].drop_duplicates().shape[0])
    print("Unique letter forms:", df["letter"].nunique())
    print("Unique Unicode codepoints:", df["unicode_codepoint"].nunique())
    print(
        "Duplicate occurrence identifiers:",
        df.duplicated(["surah", "ayah", "ayah_letter_position"]).sum(),
    )

    print("\nLETTER FREQUENCY SUMMARY")
    print("-" * 45)
    print(frequency_df.to_string(index=False))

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

    if len(df) != 327514:
        print(
            "WARNING: Letter total differs from the previous "
            "327,514-letter measurement. Investigate normalization."
        )

    if df.duplicated(["surah", "ayah", "ayah_letter_position"]).any():
        raise ValueError("Duplicate letter occurrence positions found.")

    if df.duplicated(
        ["surah", "ayah", "word_position_in_ayah", "word_letter_position"]
    ).any():
        raise ValueError("Duplicate canonical letter occurrence positions found.")

    print("\nMaster letter dataset created successfully.")


if __name__ == "__main__":
    main()
