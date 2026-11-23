"""Independently audit within-ayah word trigram datasets."""

import math
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
AYAH_KEY = ["surah", "ayah"]
WORD_KEY = [*AYAH_KEY, "word_position_in_ayah"]
TRIGRAM_KEY = ["word_1", "word_2", "word_3"]
OCCURRENCE_KEY = [
    "surah",
    "ayah",
    "trigram_start_word_position_in_ayah",
]


def _expected_occurrences(words):
    rows = []
    for (surah, ayah), group in words.sort_values(WORD_KEY).groupby(
        AYAH_KEY, sort=True
    ):
        tokens = group["normalized_word"].tolist()
        for offset in range(max(0, len(tokens) - 2)):
            rows.append(
                (
                    surah,
                    ayah,
                    offset + 1,
                    tokens[offset],
                    tokens[offset + 1],
                    tokens[offset + 2],
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "surah",
            "ayah",
            "trigram_start_word_position_in_ayah",
            *TRIGRAM_KEY,
        ],
    )


def _positions_contiguous(words):
    return all(
        group["word_position_in_ayah"].tolist()
        == list(range(1, len(group) + 1))
        for _, group in words.sort_values(WORD_KEY).groupby(AYAH_KEY, sort=True)
    )


def _expected_ayah_features(words, occurrences):
    trigram_counts = {}
    for (surah, ayah), group in occurrences.groupby(AYAH_KEY, sort=True):
        counts = Counter(
            group[TRIGRAM_KEY].itertuples(index=False, name=None)
        )
        trigram_counts[(surah, ayah)] = counts

    rows = []
    for surah, ayah in words[AYAH_KEY].drop_duplicates().itertuples(
        index=False, name=None
    ):
        counts = trigram_counts.get((surah, ayah), Counter())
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
        rows.append((surah, ayah, windows, unique, entropy, normalized, bool(windows)))
    return pd.DataFrame(
        rows,
        columns=[
            "surah",
            "ayah",
            "trigram_window_count",
            "unique_trigram_count",
            "trigram_entropy_bits",
            "trigram_entropy_normalized",
            "has_trigram_windows",
        ],
    )


def run_checks():
    words = pd.read_csv(
        PROCESSED / "master_word_dataset.csv",
        usecols=[*WORD_KEY, "normalized_word"],
    )
    occurrences = pd.read_csv(PROCESSED / "word_trigram_occurrences.csv")
    frequencies = pd.read_csv(PROCESSED / "word_trigram_frequencies.csv")
    ayah_features = pd.read_csv(PROCESSED / "ayah_word_trigram_features.csv")

    expected_occurrences = _expected_occurrences(words)
    expected_frequencies = (
        expected_occurrences.groupby(TRIGRAM_KEY, sort=True)
        .agg(
            occurrence_count=("surah", "size"),
            unique_surah_count=("surah", "nunique"),
        )
        .reset_index()
    )
    expected_ayah_counts = (
        expected_occurrences[[*TRIGRAM_KEY, *AYAH_KEY]]
        .drop_duplicates()
        .groupby(TRIGRAM_KEY, sort=True)
        .size()
        .rename("unique_ayah_count")
        .reset_index()
    )
    expected_frequencies = expected_frequencies.merge(
        expected_ayah_counts,
        on=TRIGRAM_KEY,
        how="left",
        validate="one_to_one",
    )
    expected_features = _expected_ayah_features(words, expected_occurrences)

    expected_occurrence_values = set(
        expected_occurrences.itertuples(index=False, name=None)
    )
    actual_occurrence_values = set(
        occurrences[expected_occurrences.columns].itertuples(
            index=False, name=None
        )
    )
    expected_frequency_values = set(
        expected_frequencies.itertuples(index=False, name=None)
    )
    actual_frequency_values = set(
        frequencies[expected_frequencies.columns].itertuples(
            index=False, name=None
        )
    )

    expected_feature_values = expected_features.sort_values(AYAH_KEY).reset_index(
        drop=True
    )
    actual_feature_values = ayah_features[
        expected_features.columns
    ].sort_values(AYAH_KEY).reset_index(drop=True)
    numeric_columns = [
        "trigram_entropy_bits",
        "trigram_entropy_normalized",
    ]

    checks = {
        "Trigram occurrence rows exactly match canonical within-ayah windows": (
            len(occurrences) == len(expected_occurrences)
            and not occurrences.duplicated(OCCURRENCE_KEY).any()
            and actual_occurrence_values == expected_occurrence_values
        ),
        "Canonical word positions are contiguous within each ayah": (
            _positions_contiguous(words)
        ),
        "Trigram frequency counts reconcile to canonical windows": (
            len(frequencies) == len(expected_frequencies)
            and not frequencies.duplicated(TRIGRAM_KEY).any()
            and int(frequencies["occurrence_count"].sum()) == len(occurrences)
            and actual_frequency_values == expected_frequency_values
        ),
        "Ayah features cover each canonical ayah exactly once": (
            len(ayah_features) == len(words[AYAH_KEY].drop_duplicates())
            and not ayah_features.duplicated(AYAH_KEY).any()
            and set(
                map(tuple, ayah_features[AYAH_KEY].itertuples(index=False, name=None))
            )
            == set(
                map(
                    tuple,
                    words[AYAH_KEY]
                    .drop_duplicates()
                    .itertuples(index=False, name=None),
                )
            )
        ),
        "Ayah windows and type counts reconcile to occurrence rows": (
            int(ayah_features["trigram_window_count"].sum()) == len(occurrences)
            and actual_feature_values["trigram_window_count"].equals(
                expected_feature_values["trigram_window_count"]
            )
            and actual_feature_values["unique_trigram_count"].equals(
                expected_features["unique_trigram_count"]
            )
            and actual_feature_values["has_trigram_windows"].equals(
                expected_feature_values["has_trigram_windows"]
            )
        ),
        "Entropy values match independent calculation": all(
            math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)
            for column in numeric_columns
            for actual, expected in zip(
                actual_feature_values[column],
                expected_feature_values[column],
            )
            if pd.notna(actual) and pd.notna(expected)
        )
        and actual_feature_values[numeric_columns].isna().equals(
            expected_feature_values[numeric_columns].isna()
        ),
        "Entropy is bounded by the observed trigram support": all(
            0 <= row.trigram_entropy_bits
            <= math.log2(row.unique_trigram_count) + 1e-12
            and 0 <= row.trigram_entropy_normalized <= 1 + 1e-12
            for row in ayah_features[ayah_features["has_trigram_windows"]].itertuples()
        ),
        "No-window ayahs retain undefined entropy": (
            ayah_features.loc[
                ~ayah_features["has_trigram_windows"], numeric_columns
            ]
            .isna()
            .all()
            .all()
        ),
        "Expected source coverage is stable": (
            len(occurrences) == 65411
            and len(frequencies) == 53173
            and int((~ayah_features["has_trigram_windows"]).sum()) == 163
        ),
    }
    return checks


def main():
    checks = run_checks()
    print("WORD TRIGRAM INTEGRATION AUDIT")
    print("=" * 72)
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
    if not all(checks.values()):
        raise SystemExit("Word trigram audit failed.")


if __name__ == "__main__":
    main()
