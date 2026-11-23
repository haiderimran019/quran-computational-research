"""Build sparse within-ayah lexical trigram features."""

import math
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
WORD_FILE = PROCESSED / "master_word_dataset.csv"

OCCURRENCE_FILE = PROCESSED / "word_trigram_occurrences.csv"
FREQUENCY_FILE = PROCESSED / "word_trigram_frequencies.csv"
AYAH_FEATURE_FILE = PROCESSED / "ayah_word_trigram_features.csv"

AYAH_KEY = ["surah", "ayah"]
WORD_KEY = [*AYAH_KEY, "word_position_in_ayah"]
TRIGRAM_WORDS = ["word_1", "word_2", "word_3"]
OCCURRENCE_COLUMNS = [
    "surah",
    "ayah",
    "trigram_start_word_position_in_ayah",
    *TRIGRAM_WORDS,
]
FREQUENCY_COLUMNS = [
    *TRIGRAM_WORDS,
    "occurrence_count",
    "unique_ayah_count",
    "unique_surah_count",
]
AYAH_FEATURE_COLUMNS = [
    "surah",
    "ayah",
    "trigram_window_count",
    "unique_trigram_count",
    "trigram_entropy_bits",
    "trigram_entropy_normalized",
    "has_trigram_windows",
]


def build_features(words):
    required = [*WORD_KEY, "normalized_word"]
    missing_columns = [column for column in required if column not in words.columns]
    if missing_columns:
        raise ValueError(f"Missing master word columns: {missing_columns}")
    if words.empty:
        raise ValueError("The canonical master word table is empty.")
    if words[required].isna().any().any():
        raise ValueError("Canonical word keys and normalized words must be non-null.")
    if not all(
        pd.api.types.is_integer_dtype(words[column])
        for column in WORD_KEY
    ):
        raise ValueError("Canonical word keys must use integer data types.")
    if words.duplicated(WORD_KEY).any():
        raise ValueError("Duplicate canonical word-occurrence keys.")
    if words["normalized_word"].astype(str).str.strip().eq("").any():
        raise ValueError("Normalized words must be non-empty.")

    ordered = words.sort_values(WORD_KEY, kind="stable")
    occurrence_rows = []
    ayah_feature_rows = []

    for (surah, ayah), group in ordered.groupby(AYAH_KEY, sort=True):
        positions = group["word_position_in_ayah"].to_list()
        if positions != list(range(1, len(positions) + 1)):
            raise ValueError(
                f"Non-contiguous canonical word positions in {surah}:{ayah}."
            )

        tokens = group["normalized_word"].tolist()
        trigrams = list(zip(tokens, tokens[1:], tokens[2:]))
        for start_position, trigram in enumerate(trigrams, start=1):
            occurrence_rows.append(
                {
                    "surah": surah,
                    "ayah": ayah,
                    "trigram_start_word_position_in_ayah": start_position,
                    "word_1": trigram[0],
                    "word_2": trigram[1],
                    "word_3": trigram[2],
                }
            )

        counts = Counter(trigrams)
        window_count = len(trigrams)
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

        ayah_feature_rows.append(
            {
                "surah": surah,
                "ayah": ayah,
                "trigram_window_count": window_count,
                "unique_trigram_count": unique_count,
                "trigram_entropy_bits": entropy,
                "trigram_entropy_normalized": normalized_entropy,
                "has_trigram_windows": window_count > 0,
            }
        )

    occurrences = pd.DataFrame(occurrence_rows, columns=OCCURRENCE_COLUMNS)
    if occurrences.empty:
        frequencies = pd.DataFrame(columns=FREQUENCY_COLUMNS)
    else:
        frequencies = (
            occurrences.groupby(TRIGRAM_WORDS, sort=True)
            .agg(
                occurrence_count=("surah", "size"),
                unique_surah_count=("surah", "nunique"),
            )
            .reset_index()
        )
        unique_ayah_counts = (
            occurrences[
                [*TRIGRAM_WORDS, "surah", "ayah"]
            ]
            .drop_duplicates()
            .groupby(TRIGRAM_WORDS, sort=True)
            .size()
            .rename("unique_ayah_count")
            .reset_index()
        )
        frequencies = frequencies.merge(
            unique_ayah_counts,
            on=TRIGRAM_WORDS,
            how="left",
            validate="one_to_one",
        )[FREQUENCY_COLUMNS]
        frequencies = frequencies.sort_values(
            ["occurrence_count", *TRIGRAM_WORDS],
            ascending=[False, True, True, True],
            kind="stable",
        ).reset_index(drop=True)

    ayah_features = pd.DataFrame(
        ayah_feature_rows, columns=AYAH_FEATURE_COLUMNS
    )
    return occurrences, frequencies, ayah_features


def main():
    words = pd.read_csv(WORD_FILE)
    occurrences, frequencies, ayah_features = build_features(words)

    if int(ayah_features["trigram_window_count"].sum()) != len(occurrences):
        raise ValueError("Ayah trigram windows do not reconcile to occurrences.")
    if int(frequencies["occurrence_count"].sum()) != len(occurrences):
        raise ValueError("Trigram frequency counts do not reconcile to occurrences.")

    occurrences.to_csv(OCCURRENCE_FILE, index=False, encoding="utf-8")
    frequencies.to_csv(FREQUENCY_FILE, index=False, encoding="utf-8")
    ayah_features.to_csv(AYAH_FEATURE_FILE, index=False, encoding="utf-8")

    print("WORD TRIGRAM FEATURES")
    print("=" * 60)
    print("Canonical word occurrences:", len(words))
    print("Within-ayah trigram occurrences:", len(occurrences))
    print("Unique normalized trigrams:", len(frequencies))
    print("Ayah feature rows:", len(ayah_features))
    print("Ayahs without trigram windows:", int((~ayah_features["has_trigram_windows"]).sum()))


if __name__ == "__main__":
    main()
