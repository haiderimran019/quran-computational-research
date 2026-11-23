"""Build sparse within-word letter-transition features."""

import math
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
WORD_FILE = PROCESSED / "master_word_dataset.csv"
LETTER_FILE = PROCESSED / "master_letter_dataset.csv"

OCCURRENCE_FILE = PROCESSED / "letter_bigram_occurrences.csv"
FREQUENCY_FILE = PROCESSED / "letter_bigram_frequencies.csv"
WORD_FEATURE_FILE = PROCESSED / "word_letter_bigram_features.csv"

AYAH_KEY = ["surah", "ayah"]
WORD_KEY = [*AYAH_KEY, "word_position_in_ayah"]
LETTER_KEY = [*WORD_KEY, "word_letter_position"]
BIGRAM_KEY = ["letter_1", "letter_2"]
OCCURRENCE_COLUMNS = [
    *WORD_KEY,
    "bigram_start_letter_position",
    *BIGRAM_KEY,
]
FREQUENCY_COLUMNS = [
    *BIGRAM_KEY,
    "occurrence_count",
    "unique_word_occurrence_count",
    "unique_ayah_count",
    "unique_surah_count",
]
WORD_FEATURE_COLUMNS = [
    *WORD_KEY,
    "letter_bigram_window_count",
    "unique_letter_bigram_count",
    "letter_bigram_entropy_bits",
    "letter_bigram_entropy_normalized",
    "has_letter_bigram_windows",
]


def build_features(words, letters):
    word_columns = [*WORD_KEY, "word_letter_count"]
    letter_columns = [*LETTER_KEY, "letter"]
    missing_word_columns = [
        column for column in word_columns if column not in words.columns
    ]
    missing_letter_columns = [
        column for column in letter_columns if column not in letters.columns
    ]
    if missing_word_columns or missing_letter_columns:
        raise ValueError(
            "Missing required columns: "
            f"word={missing_word_columns}, letter={missing_letter_columns}"
        )
    if words.empty or letters.empty:
        raise ValueError("Canonical word and letter tables must be non-empty.")
    if words[word_columns].isna().any().any() or letters[letter_columns].isna().any().any():
        raise ValueError("Canonical word and letter values must be non-null.")
    if not all(
        pd.api.types.is_integer_dtype(data[column])
        for data, columns in ((words, WORD_KEY), (letters, LETTER_KEY))
        for column in columns
    ):
        raise ValueError("Canonical word and letter keys must use integer data types.")
    if words.duplicated(WORD_KEY).any():
        raise ValueError("Duplicate canonical word-occurrence keys.")
    if letters.duplicated(LETTER_KEY).any():
        raise ValueError("Duplicate canonical letter-occurrence keys.")
    if not set(map(tuple, words[WORD_KEY].itertuples(index=False, name=None))) == set(
        map(tuple, letters[WORD_KEY].drop_duplicates().itertuples(index=False, name=None))
    ):
        raise ValueError("Canonical word and letter occurrence keys do not reconcile.")

    ordered_letters = letters.sort_values(LETTER_KEY, kind="stable")
    letter_counts = ordered_letters.groupby(WORD_KEY, sort=True).size()
    word_letter_counts = words.set_index(WORD_KEY)["word_letter_count"].sort_index()
    if not letter_counts.sort_index().equals(word_letter_counts):
        raise ValueError("Word letter counts do not reconcile to letter rows.")

    occurrence_rows = []
    feature_rows = []
    for key, group in ordered_letters.groupby(WORD_KEY, sort=True):
        surah, ayah, word_position = key
        positions = group["word_letter_position"].to_list()
        if positions != list(range(1, len(positions) + 1)):
            raise ValueError(
                f"Non-contiguous canonical letter positions in "
                f"{surah}:{ayah}:{word_position}."
            )

        sequence = group["letter"].tolist()
        bigrams = list(zip(sequence, sequence[1:]))
        for start_position, pair in enumerate(bigrams, start=1):
            occurrence_rows.append(
                {
                    "surah": surah,
                    "ayah": ayah,
                    "word_position_in_ayah": word_position,
                    "bigram_start_letter_position": start_position,
                    "letter_1": pair[0],
                    "letter_2": pair[1],
                }
            )

        counts = Counter(bigrams)
        window_count = len(bigrams)
        unique_count = len(counts)
        if window_count:
            entropy = -sum(
                (count / window_count) * math.log2(count / window_count)
                for count in counts.values()
            )
            normalized_entropy = (
                entropy / math.log2(unique_count) if unique_count > 1 else 0.0
            )
        else:
            entropy = math.nan
            normalized_entropy = math.nan

        feature_rows.append(
            {
                "surah": surah,
                "ayah": ayah,
                "word_position_in_ayah": word_position,
                "letter_bigram_window_count": window_count,
                "unique_letter_bigram_count": unique_count,
                "letter_bigram_entropy_bits": entropy,
                "letter_bigram_entropy_normalized": normalized_entropy,
                "has_letter_bigram_windows": window_count > 0,
            }
        )

    occurrences = pd.DataFrame(occurrence_rows, columns=OCCURRENCE_COLUMNS)
    if occurrences.empty:
        frequencies = pd.DataFrame(columns=FREQUENCY_COLUMNS)
    else:
        frequencies = (
            occurrences.groupby(BIGRAM_KEY, sort=True)
            .agg(
                occurrence_count=("surah", "size"),
                unique_surah_count=("surah", "nunique"),
            )
            .reset_index()
        )
        unique_word_counts = (
            occurrences[
                [*BIGRAM_KEY, *WORD_KEY]
            ]
            .drop_duplicates()
            .groupby(BIGRAM_KEY, sort=True)
            .size()
            .rename("unique_word_occurrence_count")
            .reset_index()
        )
        unique_ayah_counts = (
            occurrences[[*BIGRAM_KEY, *AYAH_KEY]]
            .drop_duplicates()
            .groupby(BIGRAM_KEY, sort=True)
            .size()
            .rename("unique_ayah_count")
            .reset_index()
        )
        frequencies = (
            frequencies.merge(
                unique_word_counts,
                on=BIGRAM_KEY,
                how="left",
                validate="one_to_one",
            )
            .merge(
                unique_ayah_counts,
                on=BIGRAM_KEY,
                how="left",
                validate="one_to_one",
            )[FREQUENCY_COLUMNS]
            .sort_values(
                ["occurrence_count", *BIGRAM_KEY],
                ascending=[False, True, True],
                kind="stable",
            )
            .reset_index(drop=True)
        )

    word_features = pd.DataFrame(feature_rows, columns=WORD_FEATURE_COLUMNS)
    if len(word_features) != len(words):
        raise ValueError("Word feature rows do not cover the canonical word table.")
    return occurrences, frequencies, word_features


def main():
    words = pd.read_csv(WORD_FILE)
    letters = pd.read_csv(LETTER_FILE)
    occurrences, frequencies, word_features = build_features(words, letters)

    if int(word_features["letter_bigram_window_count"].sum()) != len(occurrences):
        raise ValueError("Word letter-bigram windows do not reconcile to occurrences.")
    if int(frequencies["occurrence_count"].sum()) != len(occurrences):
        raise ValueError("Letter-bigram frequencies do not reconcile to occurrences.")

    occurrences.to_csv(OCCURRENCE_FILE, index=False, encoding="utf-8")
    frequencies.to_csv(FREQUENCY_FILE, index=False, encoding="utf-8")
    word_features.to_csv(WORD_FEATURE_FILE, index=False, encoding="utf-8")

    print("WITHIN-WORD LETTER BIGRAM FEATURES")
    print("=" * 60)
    print("Canonical word occurrences:", len(words))
    print("Letter-bigram occurrences:", len(occurrences))
    print("Unique ordered letter pairs:", len(frequencies))
    print("Word feature rows:", len(word_features))
    print(
        "Words without letter-bigram windows:",
        int((~word_features["has_letter_bigram_windows"]).sum()),
    )


if __name__ == "__main__":
    main()
