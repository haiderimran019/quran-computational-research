"""Independently audit within-word letter bigram datasets."""

import math
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
AYAH_KEY = ["surah", "ayah"]
WORD_KEY = [*AYAH_KEY, "word_position_in_ayah"]
LETTER_KEY = [*WORD_KEY, "word_letter_position"]
BIGRAM_KEY = ["letter_1", "letter_2"]
OCCURRENCE_KEY = [*WORD_KEY, "bigram_start_letter_position"]


def _expected_occurrences(letters):
    rows = []
    ordered = letters.sort_values(LETTER_KEY)
    for key, group in ordered.groupby(WORD_KEY, sort=True):
        sequence = group["letter"].tolist()
        for offset in range(max(0, len(sequence) - 1)):
            rows.append(
                (
                    *key,
                    offset + 1,
                    sequence[offset],
                    sequence[offset + 1],
                )
            )
    return pd.DataFrame(
        rows,
        columns=[*WORD_KEY, "bigram_start_letter_position", *BIGRAM_KEY],
    )


def _expected_word_features(words, occurrences):
    bigram_counts = {}
    for key, group in occurrences.groupby(WORD_KEY, sort=True):
        bigram_counts[key] = Counter(
            group[BIGRAM_KEY].itertuples(index=False, name=None)
        )

    rows = []
    for key in words[WORD_KEY].itertuples(index=False, name=None):
        counts = bigram_counts.get(key, Counter())
        windows = sum(counts.values())
        unique = len(counts)
        if windows:
            entropy = sum(
                -(count / windows) * math.log2(count / windows)
                for count in counts.values()
            )
            normalized = entropy / math.log2(unique) if unique > 1 else 0.0
        else:
            entropy = math.nan
            normalized = math.nan
        rows.append((*key, windows, unique, entropy, normalized, bool(windows)))
    return pd.DataFrame(
        rows,
        columns=[
            *WORD_KEY,
            "letter_bigram_window_count",
            "unique_letter_bigram_count",
            "letter_bigram_entropy_bits",
            "letter_bigram_entropy_normalized",
            "has_letter_bigram_windows",
        ],
    )


def _positions_contiguous(letters):
    return all(
        group["word_letter_position"].tolist()
        == list(range(1, len(group) + 1))
        for _, group in letters.sort_values(LETTER_KEY).groupby(WORD_KEY, sort=True)
    )


def run_checks():
    words = pd.read_csv(
        PROCESSED / "master_word_dataset.csv",
        usecols=[*WORD_KEY, "word_letter_count"],
    )
    letters = pd.read_csv(
        PROCESSED / "master_letter_dataset.csv",
        usecols=[*LETTER_KEY, "letter"],
    )
    occurrences = pd.read_csv(PROCESSED / "letter_bigram_occurrences.csv")
    frequencies = pd.read_csv(PROCESSED / "letter_bigram_frequencies.csv")
    word_features = pd.read_csv(PROCESSED / "word_letter_bigram_features.csv")

    expected_occurrences = _expected_occurrences(letters)
    expected_frequencies = (
        expected_occurrences.groupby(BIGRAM_KEY, sort=True)
        .agg(
            occurrence_count=("surah", "size"),
            unique_surah_count=("surah", "nunique"),
        )
        .reset_index()
    )
    unique_word_counts = (
        expected_occurrences[[*BIGRAM_KEY, *WORD_KEY]]
        .drop_duplicates()
        .groupby(BIGRAM_KEY, sort=True)
        .size()
        .rename("unique_word_occurrence_count")
        .reset_index()
    )
    unique_ayah_counts = (
        expected_occurrences[[*BIGRAM_KEY, *AYAH_KEY]]
        .drop_duplicates()
        .groupby(BIGRAM_KEY, sort=True)
        .size()
        .rename("unique_ayah_count")
        .reset_index()
    )
    expected_frequencies = (
        expected_frequencies.merge(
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
        )[frequencies.columns]
    )
    expected_word_features = _expected_word_features(words, expected_occurrences)
    actual_word_features = word_features[
        expected_word_features.columns
    ].sort_values(WORD_KEY).reset_index(drop=True)
    expected_word_features = expected_word_features.sort_values(
        WORD_KEY
    ).reset_index(drop=True)
    numeric_columns = [
        "letter_bigram_entropy_bits",
        "letter_bigram_entropy_normalized",
    ]

    actual_occurrence_values = set(
        occurrences[expected_occurrences.columns].itertuples(
            index=False, name=None
        )
    )
    expected_occurrence_values = set(
        expected_occurrences.itertuples(index=False, name=None)
    )
    actual_frequency_values = set(
        frequencies[expected_frequencies.columns].itertuples(
            index=False, name=None
        )
    )
    expected_frequency_values = set(
        expected_frequencies.itertuples(index=False, name=None)
    )

    word_counts_by_key = words.set_index(WORD_KEY)["word_letter_count"].sort_index()
    observed_letter_counts = (
        letters.groupby(WORD_KEY, sort=True).size().sort_index()
    )

    checks = {
        "Letter rows reconcile to canonical word lengths": (
            set(word_counts_by_key.index) == set(observed_letter_counts.index)
            and word_counts_by_key.equals(observed_letter_counts)
        ),
        "Letter positions are contiguous within each word": _positions_contiguous(
            letters
        ),
        "Letter bigram occurrences exactly match within-word windows": (
            len(occurrences) == len(expected_occurrences)
            and not occurrences.duplicated(OCCURRENCE_KEY).any()
            and actual_occurrence_values == expected_occurrence_values
        ),
        "Letter-pair frequencies reconcile to canonical windows": (
            len(frequencies) == len(expected_frequencies)
            and not frequencies.duplicated(BIGRAM_KEY).any()
            and int(frequencies["occurrence_count"].sum()) == len(occurrences)
            and actual_frequency_values == expected_frequency_values
        ),
        "Word feature rows cover every canonical word exactly once": (
            len(word_features) == len(words)
            and not word_features.duplicated(WORD_KEY).any()
            and set(
                map(tuple, word_features[WORD_KEY].itertuples(index=False, name=None))
            )
            == set(map(tuple, words[WORD_KEY].itertuples(index=False, name=None)))
        ),
        "Word window counts and support sizes reconcile": (
            int(word_features["letter_bigram_window_count"].sum())
            == len(occurrences)
            and actual_word_features["letter_bigram_window_count"].equals(
                expected_word_features["letter_bigram_window_count"]
            )
            and actual_word_features["unique_letter_bigram_count"].equals(
                expected_word_features["unique_letter_bigram_count"]
            )
            and actual_word_features["has_letter_bigram_windows"].equals(
                expected_word_features["has_letter_bigram_windows"]
            )
        ),
        "Entropy values match independent calculation": all(
            math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)
            for column in numeric_columns
            for actual, expected in zip(
                actual_word_features[column],
                expected_word_features[column],
            )
            if pd.notna(actual) and pd.notna(expected)
        )
        and actual_word_features[numeric_columns].isna().equals(
            expected_word_features[numeric_columns].isna()
        ),
        "Entropy is bounded by the observed pair support": all(
            0 <= row.letter_bigram_entropy_bits
            <= math.log2(row.unique_letter_bigram_count) + 1e-12
            and 0 <= row.letter_bigram_entropy_normalized <= 1 + 1e-12
            for row in word_features[word_features["has_letter_bigram_windows"]].itertuples()
        ),
        "Words without windows retain undefined entropy": (
            word_features.loc[
                ~word_features["has_letter_bigram_windows"], numeric_columns
            ]
            .isna()
            .all()
            .all()
        ),
        "Expected source coverage is stable": (
            len(occurrences) == 249633
            and len(frequencies) == 910
            and int((~word_features["has_letter_bigram_windows"]).sum()) == 3
        ),
    }
    return checks


def main():
    checks = run_checks()
    print("LETTER BIGRAM INTEGRATION AUDIT")
    print("=" * 72)
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
    if not all(checks.values()):
        raise SystemExit("Letter bigram audit failed.")


if __name__ == "__main__":
    main()
