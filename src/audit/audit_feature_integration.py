"""Audit canonical identifiers and cross-scale feature joins."""

import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
VALIDATED = ROOT / "data" / "validated"
RAW_UTHMANI = ROOT / "data" / "raw" / "quran-uthmani.txt"
AYAH_KEY = ["surah", "ayah"]
EXPECTED_RAW_TOKENS = 82459
EXPECTED_NON_LETTER_TOKENS = 4578
EXPECTED_LETTER_BEARING_TOKENS = 77881
WORD_KEY = [*AYAH_KEY, "word_position_in_ayah"]
LETTER_KEY = [*WORD_KEY, "word_letter_position"]


# Coverage ratios are stored in CSV and re-parsed. pandas' default CSV float
# parser changed in 3.1: up to 3.0.x some stored ratios parse one unit in the
# last place (~1.1e-16) away from numerator / denominator, so exact float
# equality is version-dependent. This check is strict but version-robust: the
# ratio must match within RATIO_ABS_TOLERANCE (far below the smallest real
# difference between ratios, ~1 / max denominator) AND ratio * denominator must
# round back to the exact integer numerator.
RATIO_ABS_TOLERANCE = 1e-12


def _ratio_matches(ratio, numerator, denominator):
    r = pd.Series(ratio).to_numpy(dtype=float, na_value=np.nan)
    n = pd.Series(numerator).to_numpy(dtype=float, na_value=np.nan)
    d = pd.Series(denominator).to_numpy(dtype=float, na_value=np.nan)
    if not (r.shape == n.shape == d.shape):
        return False
    if np.isnan(r).any() or np.isnan(n).any() or np.isnan(d).any() or (d <= 0).any():
        return False
    return bool(
        np.all(np.abs(r - n / d) <= RATIO_ABS_TOLERANCE)
        and np.array_equal(np.rint(r * d), n)
    )


def _letter_sequence(word):
    return [
        character
        for character in str(word)
        if unicodedata.category(character) == "Lo"
    ]


def _raw_token_counts():
    """Count tokens directly from the raw Tanzil Uthmani file, independently of
    the processed tables. A token is letter-bearing if it contains at least one
    Unicode ``Lo`` character; the rest are standalone pause, rub' al-hizb and
    sajdah symbols. Returns totals and per-ayah letter-bearing counts."""
    raw = non_letter = 0
    per_ayah = {}
    with open(RAW_UTHMANI, encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("|", 2)
            if len(parts) != 3 or line.startswith("#"):
                continue
            tokens = parts[2].split()
            letter_bearing = sum(bool(_letter_sequence(token)) for token in tokens)
            raw += len(tokens)
            non_letter += len(tokens) - letter_bearing
            per_ayah[(int(parts[0]), int(parts[1]))] = letter_bearing
    return raw, non_letter, per_ayah


def _has_text_value(value):
    if pd.isna(value):
        return False
    return str(value).strip().lower() not in {"", "nan", "none", "null"}


def _occurrence_output_reconciles(unified, occurrences, label_column):
    expected = unified.loc[
        unified[label_column].map(_has_text_value), WORD_KEY + [label_column]
    ]
    actual = occurrences[WORD_KEY + [label_column]]
    if expected.duplicated(WORD_KEY).any() or actual.duplicated(WORD_KEY).any():
        return False
    expected = expected.set_index(WORD_KEY).sort_index()
    actual = actual.set_index(WORD_KEY).sort_index()
    return len(expected) == len(actual) and expected[label_column].equals(
        actual[label_column]
    )


def run_checks():
    ayahs = pd.read_csv(PROCESSED / "master_ayah_dataset.csv")
    raw_tokens, raw_non_letter, raw_letter_bearing_by_ayah = _raw_token_counts()
    advanced_ayahs = pd.read_csv(PROCESSED / "advanced_ayah_features.csv")
    master_surahs = pd.read_csv(PROCESSED / "master_surah_dataset.csv")
    words = pd.read_csv(PROCESSED / "master_word_dataset.csv")
    letters = pd.read_csv(PROCESSED / "master_letter_dataset.csv")
    morphology = pd.read_csv(PROCESSED / "morphology_word_dataset.csv")
    unified_morphology = pd.read_csv(
        PROCESSED / "unified_morphology_word_dataset.csv"
    )
    unified_root_occurrences = pd.read_csv(
        PROCESSED / "unified_root_occurrences.csv"
    )
    unified_lemma_occurrences = pd.read_csv(
        PROCESSED / "unified_lemma_occurrences.csv"
    )
    ayah_morphology = pd.read_csv(VALIDATED / "ayah_morphology_features.csv")
    ayah_composition = pd.read_csv(
        VALIDATED / "ayah_morphology_composition_features.csv"
    )
    surah_morphology = pd.read_csv(PROCESSED / "surah_morphology_features.csv")

    ayah_word_counts = words.groupby(AYAH_KEY, sort=True).size().rename("word_count")
    ayah_letter_counts = letters.groupby(AYAH_KEY, sort=True).size().rename("letter_count")
    word_letter_lists = (
        letters.sort_values(LETTER_KEY)
        .groupby(WORD_KEY, sort=True)["letter"]
        .agg(list)
        .rename("letters")
    )
    word_letter_counts = letters.groupby(WORD_KEY, sort=True).size().rename("letter_count")
    word_counts_join = words.set_index(WORD_KEY).join(
        word_letter_counts, how="outer", validate="one_to_one"
    )
    word_sequences = words.set_index(WORD_KEY)[["original_word", "word_letter_count"]].join(
        word_letter_lists, how="outer", validate="one_to_one"
    )

    ayah_keys = set(map(tuple, ayahs[AYAH_KEY].itertuples(index=False, name=None)))
    word_ayah_keys = set(map(tuple, words[AYAH_KEY].drop_duplicates().itertuples(index=False, name=None)))
    letter_ayah_keys = set(map(tuple, letters[AYAH_KEY].drop_duplicates().itertuples(index=False, name=None)))
    morphology_keys = set(map(tuple, morphology[WORD_KEY].itertuples(index=False, name=None)))
    unified_morphology_keys = set(
        map(
            tuple,
            unified_morphology[WORD_KEY].itertuples(index=False, name=None),
        )
    )
    morphology_flags = morphology.set_index(WORD_KEY)[
        "has_morphology_annotation"
    ].sort_index()
    unified_morphology_flags = unified_morphology.set_index(WORD_KEY)[
        "has_morphology_annotation"
    ].sort_index()
    word_keys = set(map(tuple, words[WORD_KEY].itertuples(index=False, name=None)))
    letter_word_keys = set(map(tuple, letters[WORD_KEY].drop_duplicates().itertuples(index=False, name=None)))

    ayah_indexed = ayahs.set_index(AYAH_KEY)
    advanced_indexed = advanced_ayahs.set_index(AYAH_KEY)
    master_surah_indexed = master_surahs.set_index("surah")
    expected_surah_totals = ayahs.groupby("surah", sort=True).agg(
        ayah_count=("ayah", "size"),
        total_letters=("letter_count", "sum"),
        total_words=("raw_whitespace_token_count", "sum"),
    )
    ayah_word_counts_match = ayah_indexed["letter_bearing_word_count"].equals(
        ayah_word_counts
    )
    ayah_letter_counts_match = ayah_indexed["letter_count"].equals(ayah_letter_counts)
    sequence_matches = all(
        row.letters == _letter_sequence(row.original_word)
        and len(row.letters) == row.word_letter_count
        for row in word_sequences.itertuples(index=False)
    )
    complete_letter_positions = all(
        group["word_letter_position"].tolist()
        == list(range(1, len(group) + 1))
        for _, group in letters.sort_values(LETTER_KEY).groupby(WORD_KEY, sort=False)
    )

    morphology_ayah_keys = set(
        map(
            tuple,
            ayah_morphology[AYAH_KEY].itertuples(index=False, name=None),
        )
    )
    composition_ayah_keys = set(
        map(
            tuple,
            ayah_composition[AYAH_KEY].itertuples(index=False, name=None),
        )
    )
    expected_surah_boundary_missing = 114
    expected_ayah_boundary_missing = 6236
    ayah_boundary_columns = [
        "previous_letter_count",
        "next_letter_count",
        "previous_word_count",
        "next_word_count",
        "letter_count_difference_previous",
        "letter_count_difference_next",
        "word_count_difference_previous",
        "word_count_difference_next",
    ]
    word_boundary_columns = [
        "previous_word_letter_count",
        "next_word_letter_count",
        "word_length_difference_previous",
        "word_length_difference_next",
    ]

    checks = {
        "6,236 unique canonical ayah keys": len(ayahs) == 6236
        and not ayahs.duplicated(AYAH_KEY).any(),
        "Advanced ayah keys match master ayahs": (
            len(advanced_ayahs) == len(ayahs)
            and not advanced_ayahs.duplicated(AYAH_KEY).any()
            and set(
                map(
                    tuple,
                    advanced_ayahs[AYAH_KEY].itertuples(index=False, name=None),
                )
            )
            == ayah_keys
        ),
        "Advanced ayah counts reconcile to canonical denominators": (
            advanced_indexed["raw_whitespace_token_count"].equals(
                ayah_indexed["raw_whitespace_token_count"]
            )
            and advanced_indexed["letter_bearing_word_count"].equals(
                ayah_indexed["letter_bearing_word_count"]
            )
            and advanced_indexed["cleaned_word_count"].equals(
                ayah_indexed["letter_bearing_word_count"]
            )
            and advanced_indexed["word_count"].equals(
                ayah_indexed["letter_bearing_word_count"]
            )
        ),
        "Master surah totals reconcile to master ayahs": (
            len(master_surahs) == 114
            and not master_surahs["surah"].duplicated().any()
            and set(master_surahs["surah"]) == set(range(1, 115))
            and (
                master_surah_indexed["ayah_count"].to_numpy()
                == expected_surah_totals["ayah_count"].to_numpy()
            ).all()
            and (
                master_surah_indexed["total_letters"].to_numpy()
                == expected_surah_totals["total_letters"].to_numpy()
            ).all()
            and (
                master_surah_indexed["total_words"].to_numpy()
                == expected_surah_totals["total_words"].to_numpy()
            ).all()
        ),
        "Surah identifiers are within 1..114": ayahs["surah"].between(1, 114).all()
        and ayahs["surah"].nunique() == 114,
        "Ayah key sets agree across master, word, and letter tables": (
            ayah_keys == word_ayah_keys == letter_ayah_keys
        ),
        "77,881 unique canonical word-occurrence keys": len(words) == 77881
        and not words.duplicated(WORD_KEY).any(),
        "Morphology word keys exactly cover master word coordinates": (
            len(morphology) == len(words)
            and not morphology.duplicated(WORD_KEY).any()
            and morphology_keys == word_keys
        ),
        "Unified morphology keys and annotation flags match strict alignment": (
            len(unified_morphology) == len(words)
            and not unified_morphology.duplicated(WORD_KEY).any()
            and unified_morphology_keys == word_keys
            and morphology_flags.equals(unified_morphology_flags)
        ),
        "Unified root occurrences reconcile to annotated word labels": (
            _occurrence_output_reconciles(
                unified_morphology, unified_root_occurrences, "root"
            )
        ),
        "Unified lemma occurrences reconcile to annotated word labels": (
            _occurrence_output_reconciles(
                unified_morphology, unified_lemma_occurrences, "lemma"
            )
        ),
        "327,514 unique canonical letter-occurrence keys": len(letters) == 327514
        and not letters.duplicated(LETTER_KEY).any(),
        "Every canonical word key has letter occurrences": word_keys == letter_word_keys,
        "Per-ayah word counts reconcile to canonical word rows": ayah_word_counts_match,
        "Per-ayah letter counts reconcile to canonical letter rows": ayah_letter_counts_match,
        "Per-word letter counts reconcile": (
            word_counts_join["word_letter_count"]
            == word_counts_join["letter_count"]
        ).all(),
        "Letter sequence matches master word surface form": sequence_matches,
        "Word-letter positions are contiguous from one": complete_letter_positions,
        "Raw whitespace and letter-bearing token counts stay distinct": (
            ayahs["word_count"].equals(ayahs["raw_whitespace_token_count"])
            and int(ayahs["raw_whitespace_token_count"].sum()) == 82459
            and int(ayahs["letter_bearing_word_count"].sum()) == 77881
            and int(
                (
                    ayahs["raw_whitespace_token_count"]
                    != ayahs["letter_bearing_word_count"]
                ).sum()
            )
            == 2719
        ),
        "Raw Tanzil tokens reconcile: 82,459 - 4,578 non-letter = 77,881 master words": (
            raw_tokens == EXPECTED_RAW_TOKENS
            and raw_non_letter == EXPECTED_NON_LETTER_TOKENS
            and raw_tokens - raw_non_letter == EXPECTED_LETTER_BEARING_TOKENS
            and raw_letter_bearing_by_ayah
            == {
                (int(s), int(a)): int(n)
                for s, a, n in ayahs[AYAH_KEY + ["letter_bearing_word_count"]].itertuples(index=False)
            }
        ),
        "Legacy letter position is labeled and preserved": (
            letters["word_position"].equals(
                letters["raw_whitespace_word_position"]
            )
        ),
        "Validated ayah morphology keys match master ayahs": (
            len(ayah_morphology) == 6236
            and not ayah_morphology.duplicated(AYAH_KEY).any()
            and morphology_ayah_keys == ayah_keys
        ),
        "Validated ayah composition keys match master ayahs": (
            len(ayah_composition) == 6236
            and not ayah_composition.duplicated(AYAH_KEY).any()
            and composition_ayah_keys == ayah_keys
        ),
        "Surah morphology has one row for each surah": (
            len(surah_morphology) == 114
            and surah_morphology["surah"].nunique() == 114
            and set(surah_morphology["surah"]) == set(range(1, 115))
        ),
        "Morphology rates use explicit word denominators": _ratio_matches(
            ayah_morphology["morphology_annotation_coverage"],
            ayah_morphology["morphology_annotated_word_count"],
            ayah_morphology["master_word_count"],
        ),
        "Required join identifiers are non-null and integer typed": all(
            dataframe[key].notna().all()
            and pd.api.types.is_integer_dtype(dataframe[key])
            for dataframe, keys in [
                (ayahs, AYAH_KEY),
                (words, WORD_KEY),
                (letters, LETTER_KEY),
                (morphology, WORD_KEY),
            ]
            for key in keys
        ),
        "Core count and position columns have numeric types": all(
            pd.api.types.is_numeric_dtype(dataframe[column])
            for dataframe, column in [
                (ayahs, "letter_count"),
                (ayahs, "raw_whitespace_token_count"),
                (ayahs, "letter_bearing_word_count"),
                (words, "word_letter_count"),
                (letters, "word_letter_position"),
            ]
        ),
        "Ayah boundary nulls are structurally expected": all(
            int(ayahs[column].isna().sum()) == expected_surah_boundary_missing
            for column in ayah_boundary_columns
        ),
        "Word boundary nulls are structurally expected": all(
            int(words[column].isna().sum()) == expected_ayah_boundary_missing
            for column in word_boundary_columns
        ),
        "Letter occurrence rows have no missing values": not letters.isna().any().any(),
        "Morphology alignment and ayah feature rows have no missing keys": all(
            dataframe[AYAH_KEY].notna().all().all()
            for dataframe in [ayah_morphology, ayah_composition]
        ),
        "Morphology word annotation states are classified": (
            morphology["has_morphology_annotation"].notna().all()
            and morphology["morphology_alignment_status"].notna().all()
        ),
    }

    return checks


def main():
    checks = run_checks()
    print("FEATURE INTEGRATION AUDIT")
    print("=" * 72)
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
    if not all(checks.values()):
        raise SystemExit("Feature integration audit failed.")


if __name__ == "__main__":
    main()
