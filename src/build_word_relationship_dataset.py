import math
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "master_word_dataset.csv"
OUTPUT_DIR = ROOT / "data" / "processed"

EXPECTED_WORDS = 77881
EXPECTED_AYAHS = 6236
EXPECTED_SURAHS = 114

# Minimum pair frequency for the co-occurrence dataset.
# Keep at 1 to preserve every observed pair.
MIN_PAIR_FREQUENCY = 1


# ============================================================
# LOAD AND VALIDATE
# ============================================================


def load_data():

    print("\nLOADING WORD DATASET")
    print("-" * 55)

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "surah",
        "ayah",
        "word_position_in_ayah",
        "original_word",
        "normalized_word",
        "word_letter_count",
        "ayah_word_count",
        "relative_ayah_word_position",
        "relative_surah_word_position",
        "global_word_frequency",
    ]

    missing = [column for column in required_columns if column not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["normalized_word"] = df["normalized_word"].fillna("").astype(str)

    df = df[df["normalized_word"] != ""].copy()

    df["surah"] = df["surah"].astype(int)
    df["ayah"] = df["ayah"].astype(int)
    df["word_position_in_ayah"] = df["word_position_in_ayah"].astype(int)

    df = df.sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(
        drop=True
    )

    total_words = len(df)

    total_ayahs = df[["surah", "ayah"]].drop_duplicates().shape[0]

    total_surahs = df["surah"].nunique()

    print("Word occurrences:", total_words)
    print("Ayahs represented:", total_ayahs)
    print("Surahs represented:", total_surahs)
    print("Unique normalized words:", df["normalized_word"].nunique())

    assert total_words == EXPECTED_WORDS
    assert total_ayahs == EXPECTED_AYAHS
    assert total_surahs == EXPECTED_SURAHS

    assert not df.duplicated(["surah", "ayah", "word_position_in_ayah"]).any()

    print("SOURCE VALIDATION PASSED.")

    return df


# ============================================================
# BUILD AYAH DOCUMENTS
# ============================================================


def build_ayah_documents(df):

    documents = []

    for (surah, ayah), group in df.groupby(["surah", "ayah"], sort=False):
        tokens = group["normalized_word"].tolist()

        documents.append(
            {
                "surah": int(surah),
                "ayah": int(ayah),
                "tokens": tokens,
                "unique_tokens": set(tokens),
            }
        )

    return documents


# ============================================================
# 1. WORD CO-OCCURRENCE
# ============================================================


def build_cooccurrence(documents):

    print("\nBUILDING WORD CO-OCCURRENCE")
    print("-" * 55)

    pair_counts = Counter()
    pair_surah_counts = Counter()
    document_frequency = Counter()

    for document in documents:
        words = document["unique_tokens"]
        surah = document["surah"]

        for word in words:
            document_frequency[word] += 1

        ordered_unique_words = sorted(words)

        for word_a, word_b in combinations(ordered_unique_words, 2):
            pair = (word_a, word_b)

            pair_counts[pair] += 1
            pair_surah_counts[(word_a, word_b, surah)] += 1

    total_ayahs = len(documents)

    records = []

    for (word_a, word_b), count in pair_counts.items():
        if count < MIN_PAIR_FREQUENCY:
            continue

        df_a = document_frequency[word_a]
        df_b = document_frequency[word_b]

        union_count = df_a + df_b - count

        jaccard = count / union_count if union_count else 0

        lift = (count * total_ayahs) / (df_a * df_b) if df_a and df_b else 0

        pmi = math.log2(lift) if lift > 0 else 0

        records.append(
            {
                "word_a": word_a,
                "word_b": word_b,
                "cooccurrence_ayah_count": count,
                "word_a_ayah_frequency": df_a,
                "word_b_ayah_frequency": df_b,
                "jaccard_similarity": jaccard,
                "lift": lift,
                "pointwise_mutual_information": pmi,
                "cooccurrence_rate": count / total_ayahs,
            }
        )

    result = pd.DataFrame(records)

    if not result.empty:
        result = result.sort_values("cooccurrence_ayah_count", ascending=False)

    result.to_csv(
        OUTPUT_DIR / "word_cooccurrence_pairs.csv", index=False, encoding="utf-8"
    )

    print("Unique word pairs:", len(result))

    # Pair distribution across surahs.
    surah_records = []

    for (word_a, word_b, surah), count in pair_surah_counts.items():
        surah_records.append(
            {
                "word_a": word_a,
                "word_b": word_b,
                "surah": surah,
                "cooccurrence_ayah_count": count,
            }
        )

    surah_result = pd.DataFrame(surah_records)

    surah_result.to_csv(
        OUTPUT_DIR / "word_pair_surah_distribution.csv", index=False, encoding="utf-8"
    )

    print("Pair-surah observations:", len(surah_result))

    return result


# ============================================================
# 2. DIRECTED WORD ADJACENCY
# ============================================================


def build_adjacency(documents):

    print("\nBUILDING WORD ADJACENCY")
    print("-" * 55)

    transition_counts = Counter()

    transition_ayahs = defaultdict(set)
    transition_surahs = defaultdict(set)

    for document in documents:
        tokens = document["tokens"]

        surah = document["surah"]
        ayah = document["ayah"]

        for i in range(len(tokens) - 1):
            word_a = tokens[i]
            word_b = tokens[i + 1]

            pair = (word_a, word_b)

            transition_counts[pair] += 1

            transition_ayahs[pair].add((surah, ayah))

            transition_surahs[pair].add(surah)

    records = []

    for pair, count in transition_counts.items():
        word_a, word_b = pair

        records.append(
            {
                "preceding_word": word_a,
                "following_word": word_b,
                "transition_count": count,
                "unique_ayah_count": len(transition_ayahs[pair]),
                "unique_surah_count": len(transition_surahs[pair]),
            }
        )

    result = pd.DataFrame(records)

    if not result.empty:
        result = result.sort_values("transition_count", ascending=False)

    result.to_csv(
        OUTPUT_DIR / "word_adjacency_pairs.csv", index=False, encoding="utf-8"
    )

    print("Unique directed transitions:", len(result))

    return result


# ============================================================
# 3. WORD DISTRIBUTION ACROSS SURAHS
# ============================================================


def build_surah_distribution(df):

    print("\nBUILDING WORD-SURAH DISTRIBUTION")
    print("-" * 55)

    grouped = (
        df.groupby(["normalized_word", "surah"])
        .agg(
            occurrence_count=("normalized_word", "size"),
            ayah_count=("ayah", "nunique"),
            average_word_length=("word_letter_count", "mean"),
        )
        .reset_index()
    )

    surah_totals = df.groupby("surah").size().to_dict()

    word_totals = df.groupby("normalized_word").size().to_dict()

    grouped["surah_total_words"] = grouped["surah"].map(surah_totals)

    grouped["word_total_occurrences"] = grouped["normalized_word"].map(word_totals)

    grouped["relative_surah_frequency"] = (
        grouped["occurrence_count"] / grouped["surah_total_words"]
    )

    grouped["share_of_word_occurrences"] = (
        grouped["occurrence_count"] / grouped["word_total_occurrences"]
    )

    grouped.to_csv(
        OUTPUT_DIR / "word_surah_distribution.csv", index=False, encoding="utf-8"
    )

    print("Word-surah records:", len(grouped))

    return grouped


# ============================================================
# 4. WORD POSITION PROFILES
# ============================================================


def build_position_profiles(df):

    print("\nBUILDING WORD POSITION PROFILES")
    print("-" * 55)

    grouped = df.groupby("normalized_word")

    result = grouped.agg(
        occurrence_count=("normalized_word", "size"),
        unique_ayah_count=(
            "ayah",
            lambda x: len(set(zip(df.loc[x.index, "surah"], x))),
        ),
        unique_surah_count=("surah", "nunique"),
        average_ayah_position=("relative_ayah_word_position", "mean"),
        median_ayah_position=("relative_ayah_word_position", "median"),
        average_surah_position=("relative_surah_word_position", "mean"),
        median_surah_position=("relative_surah_word_position", "median"),
        average_word_length=("word_letter_count", "mean"),
        minimum_word_length=("word_letter_count", "min"),
        maximum_word_length=("word_letter_count", "max"),
    ).reset_index()

    first_occurrences = (
        df[df["word_position_in_ayah"] == 1].groupby("normalized_word").size()
    )

    last_occurrences = (
        df[df["word_position_in_ayah"] == df["ayah_word_count"]]
        .groupby("normalized_word")
        .size()
    )

    result["ayah_initial_occurrences"] = (
        result["normalized_word"].map(first_occurrences).fillna(0).astype(int)
    )

    result["ayah_final_occurrences"] = (
        result["normalized_word"].map(last_occurrences).fillna(0).astype(int)
    )

    result["ayah_initial_ratio"] = (
        result["ayah_initial_occurrences"] / result["occurrence_count"]
    )

    result["ayah_final_ratio"] = (
        result["ayah_final_occurrences"] / result["occurrence_count"]
    )

    result = result.sort_values("occurrence_count", ascending=False)

    result.to_csv(
        OUTPUT_DIR / "word_position_profiles.csv", index=False, encoding="utf-8"
    )

    print("Unique word profiles:", len(result))

    return result


# ============================================================
# 5. REPEATED WORDS AND POSITIONAL DISTANCES
# ============================================================


def build_repetition_patterns(documents):

    print("\nBUILDING WORD REPETITION PATTERNS")
    print("-" * 55)

    repetition_records = []
    distance_records = []

    for document in documents:
        surah = document["surah"]
        ayah = document["ayah"]

        tokens = document["tokens"]

        positions = defaultdict(list)

        for position, word in enumerate(tokens, start=1):
            positions[word].append(position)

        for word, word_positions in positions.items():
            if len(word_positions) < 2:
                continue

            gaps = [
                word_positions[i + 1] - word_positions[i]
                for i in range(len(word_positions) - 1)
            ]

            repetition_records.append(
                {
                    "surah": surah,
                    "ayah": ayah,
                    "word": word,
                    "occurrence_count": len(word_positions),
                    "positions": ";".join(map(str, word_positions)),
                    "position_gaps": ";".join(map(str, gaps)),
                    "minimum_gap": min(gaps),
                    "maximum_gap": max(gaps),
                    "average_gap": float(np.mean(gaps)),
                }
            )

            for i in range(len(word_positions)):
                for j in range(i + 1, len(word_positions)):
                    distance_records.append(
                        {
                            "surah": surah,
                            "ayah": ayah,
                            "word": word,
                            "first_position": word_positions[i],
                            "second_position": word_positions[j],
                            "position_distance": (
                                word_positions[j] - word_positions[i]
                            ),
                        }
                    )

    repetitions = pd.DataFrame(repetition_records)
    distances = pd.DataFrame(distance_records)

    repetitions.to_csv(
        OUTPUT_DIR / "repeated_words_within_ayah.csv", index=False, encoding="utf-8"
    )

    distances.to_csv(
        OUTPUT_DIR / "repeated_word_position_distances.csv",
        index=False,
        encoding="utf-8",
    )

    print("Repeated word-ayah records:", len(repetitions))
    print("Repeated occurrence pairs:", len(distances))

    return repetitions, distances


# ============================================================
# FINAL VALIDATION
# ============================================================


def validate_outputs(
    df,
    documents,
    cooccurrence,
    adjacency,
    distribution,
    profiles,
    repetitions,
    distances,
):

    print("\nFINAL VALIDATION")
    print("=" * 55)

    checks = {
        "Word occurrences": len(df) == EXPECTED_WORDS,
        "Ayah documents": len(documents) == EXPECTED_AYAHS,
        "Surahs": df["surah"].nunique() == EXPECTED_SURAHS,
        "No empty normalized words": ((df["normalized_word"] != "").all()),
        "No duplicate word positions": (
            not df.duplicated(["surah", "ayah", "word_position_in_ayah"]).any()
        ),
        "Co-occurrence counts valid": (
            cooccurrence["cooccurrence_ayah_count"].ge(1).all()
            if len(cooccurrence)
            else True
        ),
        "Adjacency counts valid": (
            adjacency["transition_count"].ge(1).all() if len(adjacency) else True
        ),
        "Surah distribution counts valid": (
            distribution["occurrence_count"].ge(1).all() if len(distribution) else True
        ),
        "Position profiles valid": (
            profiles["occurrence_count"].sum() == EXPECTED_WORDS
        ),
        "Repetition counts valid": (
            repetitions["occurrence_count"].ge(2).all() if len(repetitions) else True
        ),
        "Distance values positive": (
            distances["position_distance"].gt(0).all() if len(distances) else True
        ),
    }

    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not all(checks.values()):
        raise ValueError("One or more dataset validation checks failed.")

    print("\nALL VALIDATION CHECKS PASSED.")


# ============================================================
# MAIN
# ============================================================


def main():

    print("QURAN WORD RELATIONSHIP DATASET BUILDER")
    print("=" * 55)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    documents = build_ayah_documents(df)

    cooccurrence = build_cooccurrence(documents)

    adjacency = build_adjacency(documents)

    distribution = build_surah_distribution(df)

    profiles = build_position_profiles(df)

    repetitions, distances = build_repetition_patterns(documents)

    validate_outputs(
        df,
        documents,
        cooccurrence,
        adjacency,
        distribution,
        profiles,
        repetitions,
        distances,
    )

    print("\nOUTPUT FILES")
    print("-" * 55)

    output_files = [
        "word_cooccurrence_pairs.csv",
        "word_pair_surah_distribution.csv",
        "word_adjacency_pairs.csv",
        "word_surah_distribution.csv",
        "word_position_profiles.csv",
        "repeated_words_within_ayah.csv",
        "repeated_word_position_distances.csv",
    ]

    for filename in output_files:
        path = OUTPUT_DIR / filename
        print(f"{filename}: {path.stat().st_size:,} bytes")

    print("\nWORD RELATIONSHIP DATASET BUILD COMPLETE.")


if __name__ == "__main__":
    main()
