"""Build coverage-aware, source-provenanced surah morphology features."""

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
VALIDATED = ROOT / "data" / "validated"

AYAH_SOURCE = VALIDATED / "ayah_morphology_features.csv"
WORD_SOURCE = PROCESSED / "morphology_word_dataset.csv"
OUTPUT_FILE = PROCESSED / "surah_morphology_features.csv"
MANIFEST_FILE = PROCESSED / "surah_morphology_features.manifest.json"

EXPECTED_SURAHS = 114
EXPECTED_AYAHS = 6236
EXPECTED_WORDS = 77881
EXPECTED_ANNOTATED_WORDS = 77425
EXPECTED_BASMALA_OMISSIONS = 448
EXPECTED_TOKENIZATION_DIFFERENCES = 8
EXPECTED_EMPTY_FORMS = 208


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pipe_values(value):
    if pd.isna(value):
        return []
    return [item for item in str(value).split("|") if item]


def entropy(counter):
    counts = np.asarray(list(counter.values()), dtype=float)
    if not len(counts):
        return 0.0
    probabilities = counts / counts.sum()
    return float(-(probabilities * np.log2(probabilities)).sum())


def gini_simpson(counter):
    counts = np.asarray(list(counter.values()), dtype=float)
    if not len(counts):
        return 0.0
    probabilities = counts / counts.sum()
    return float(1 - (probabilities**2).sum())


def category_column(prefix, value, suffix):
    normalized = re.sub(r"[^0-9A-Za-z]+", "_", str(value)).strip("_").lower()
    if not normalized:
        raise ValueError(f"Cannot create a stable column name for {value!r}")
    return f"{prefix}_{normalized}_{suffix}"


def summarize_distribution(record, prefix, values):
    frequencies = Counter(values)
    total = sum(frequencies.values())
    record[f"{prefix}_occurrence_count"] = total
    record[f"{prefix}_unique_count"] = len(frequencies)
    record[f"{prefix}_hapax_count"] = sum(count == 1 for count in frequencies.values())
    record[f"{prefix}_max_frequency"] = max(frequencies.values(), default=0)
    record[f"{prefix}_entropy"] = entropy(frequencies)
    record[f"{prefix}_gini_simpson"] = gini_simpson(frequencies)


def build_features(ayah_features, words):
    if ayah_features.duplicated(["surah", "ayah"]).any():
        raise ValueError("Validated ayah morphology keys must be unique.")
    if words.duplicated(["surah", "ayah", "word_position_in_ayah"]).any():
        raise ValueError("Morphology word locations must be unique.")

    annotated = words[words["has_morphology_annotation"]].copy()
    pos_categories = sorted(
        {value for cell in annotated["part_of_speech"] for value in pipe_values(cell)}
    )
    grammar_categories = sorted(
        {value for cell in annotated["grammatical_features"] for value in pipe_values(cell)}
    )

    records = []
    for surah, ayah_group in ayah_features.groupby("surah", sort=True):
        word_group = annotated[annotated["surah"].eq(surah)]
        record = {
            "surah": int(surah),
            "ayah_count": len(ayah_group),
            "master_word_count": int(ayah_group["master_word_count"].sum()),
            "morphology_annotated_word_count": int(
                ayah_group["morphology_annotated_word_count"].sum()
            ),
            "morphology_unannotated_master_word_count": int(
                ayah_group["morphology_unannotated_master_word_count"].sum()
            ),
            "morphology_basmala_source_omission_count": int(
                ayah_group["morphology_basmala_source_omission_count"].sum()
            ),
            "morphology_tokenization_difference_count": int(
                ayah_group["morphology_tokenization_difference_count"].sum()
            ),
            "morphology_empty_form_segment_count": int(
                ayah_group["morphology_empty_form_segment_count"].sum()
            ),
            "morphology_segment_count": int(ayah_group["morphology_segment_count"].sum()),
            "morphology_surface_segment_count": int(
                ayah_group["morphology_surface_segment_count"].sum()
            ),
            "morphology_prefix_word_count": int(
                ayah_group["morphology_prefix_word_count"].sum()
            ),
            "morphology_stem_word_count": int(
                ayah_group["morphology_stem_word_count"].sum()
            ),
            "morphology_suffix_word_count": int(
                ayah_group["morphology_suffix_word_count"].sum()
            ),
        }
        record["morphology_annotation_coverage"] = (
            record["morphology_annotated_word_count"] / record["master_word_count"]
        )
        record["average_words_per_ayah"] = record["master_word_count"] / record["ayah_count"]
        record["average_annotated_words_per_ayah"] = (
            record["morphology_annotated_word_count"] / record["ayah_count"]
        )
        record["morphology_segments_per_annotated_word"] = (
            record["morphology_segment_count"]
            / record["morphology_annotated_word_count"]
        )
        record["morphology_surface_segments_per_annotated_word"] = (
            record["morphology_surface_segment_count"]
            / record["morphology_annotated_word_count"]
        )
        record["morphology_empty_form_segments_per_annotated_word"] = (
            record["morphology_empty_form_segment_count"]
            / record["morphology_annotated_word_count"]
        )
        record["morphology_prefix_word_rate"] = (
            record["morphology_prefix_word_count"]
            / record["morphology_annotated_word_count"]
        )
        record["morphology_stem_word_rate"] = (
            record["morphology_stem_word_count"]
            / record["morphology_annotated_word_count"]
        )
        record["morphology_suffix_word_rate"] = (
            record["morphology_suffix_word_count"]
            / record["morphology_annotated_word_count"]
        )

        summarize_distribution(
            record, "root", [root for cell in word_group["root"] for root in pipe_values(cell)]
        )
        summarize_distribution(
            record, "lemma", [lemma for cell in word_group["lemma"] for lemma in pipe_values(cell)]
        )
        pos_values = [
            pos for cell in word_group["part_of_speech"] for pos in pipe_values(cell)
        ]
        grammar_values = [
            feature
            for cell in word_group["grammatical_features"]
            for feature in pipe_values(cell)
        ]
        summarize_distribution(record, "pos", pos_values)
        summarize_distribution(record, "grammatical_feature", grammar_values)

        pos_counts = Counter(pos_values)
        grammar_counts = Counter(grammar_values)
        for category in pos_categories:
            count = pos_counts[category]
            record[category_column("pos", category, "count")] = count
            record[category_column("pos", category, "proportion")] = (
                count / len(pos_values) if pos_values else 0.0
            )
        for category in grammar_categories:
            count = grammar_counts[category]
            record[category_column("grammatical_feature", category, "count")] = count
            record[category_column("grammatical_feature", category, "rate_per_annotated_word")] = (
                count / record["morphology_annotated_word_count"]
            )
        records.append(record)

    return pd.DataFrame(records).sort_values("surah").reset_index(drop=True), pos_categories, grammar_categories


def validate(features):
    checks = {
        "114 surahs": len(features) == EXPECTED_SURAHS,
        "Surah keys unique": not features["surah"].duplicated().any(),
        "All ayahs represented": int(features["ayah_count"].sum()) == EXPECTED_AYAHS,
        "All master words represented": int(features["master_word_count"].sum())
        == EXPECTED_WORDS,
        "Strict annotations preserved": int(
            features["morphology_annotated_word_count"].sum()
        )
        == EXPECTED_ANNOTATED_WORDS,
        "Basmala omissions preserved": int(
            features["morphology_basmala_source_omission_count"].sum()
        )
        == EXPECTED_BASMALA_OMISSIONS,
        "Tokenization differences preserved": int(
            features["morphology_tokenization_difference_count"].sum()
        )
        == EXPECTED_TOKENIZATION_DIFFERENCES,
        "Empty forms preserved": int(
            features["morphology_empty_form_segment_count"].sum()
        )
        == EXPECTED_EMPTY_FORMS,
        "Coverage valid": features["morphology_annotation_coverage"].between(0, 1).all(),
        "Missing words remain classified": (
            features["morphology_unannotated_master_word_count"]
            == features["morphology_basmala_source_omission_count"]
            + features["morphology_tokenization_difference_count"]
        ).all(),
        "No missing output values": not features.isna().any().any(),
    }
    return checks


def column_descriptions(columns, pos_categories, grammar_categories):
    descriptions = {
        "surah": "Canonical surah number.",
        "ayah_count": "Number of canonical ayahs, summed from the validated ayah layer.",
        "master_word_count": "Orthographic master-word tokens, summed from the validated ayah layer.",
        "morphology_annotated_word_count": "Strict one-to-one morphology annotations, summed from the validated ayah layer.",
        "morphology_unannotated_master_word_count": "Master tokens deliberately excluded from morphology aggregation because source alignment is not one-to-one.",
        "morphology_basmala_source_omission_count": "Master basmalah tokens omitted under the source convention.",
        "morphology_tokenization_difference_count": "Master tokens in known many-to-one source tokenization cases.",
        "morphology_empty_form_segment_count": "Zero-surface-form source segments, including preserved PRON suffix annotations.",
        "morphology_segment_count": "Morphological source segments on strictly aligned words.",
        "morphology_surface_segment_count": "Morphological source segments with non-empty surface forms.",
        "morphology_prefix_word_count": "Strictly aligned words with a source prefix segment.",
        "morphology_stem_word_count": "Strictly aligned words with a source stem segment.",
        "morphology_suffix_word_count": "Strictly aligned words with a source suffix segment.",
        "morphology_annotation_coverage": "Strict morphology annotations divided by master-word tokens.",
        "average_words_per_ayah": "Master-word tokens divided by ayah count.",
        "average_annotated_words_per_ayah": "Strict annotations divided by ayah count.",
        "morphology_segments_per_annotated_word": "Morphology segments divided by strict annotations.",
        "morphology_surface_segments_per_annotated_word": "Surface-form morphology segments divided by strict annotations.",
        "morphology_empty_form_segments_per_annotated_word": "Empty-form morphology segments divided by strict annotations.",
        "morphology_prefix_word_rate": "Prefix-bearing aligned words divided by strict annotations.",
        "morphology_stem_word_rate": "Stem-bearing aligned words divided by strict annotations.",
        "morphology_suffix_word_rate": "Suffix-bearing aligned words divided by strict annotations.",
    }
    for prefix, label in [("root", "root"), ("lemma", "lemma"), ("pos", "part-of-speech tag"), ("grammatical_feature", "grammatical feature")]:
        descriptions.update(
            {
                f"{prefix}_occurrence_count": f"Occurrences of source {label} values; multiple values on one word are counted once per distinct value.",
                f"{prefix}_unique_count": f"Number of distinct source {label} values.",
                f"{prefix}_hapax_count": f"Number of source {label} values occurring exactly once.",
                f"{prefix}_max_frequency": f"Largest within-surah frequency of one source {label} value.",
                f"{prefix}_entropy": f"Shannon entropy (base 2) of the source {label} frequency distribution.",
                f"{prefix}_gini_simpson": f"Gini-Simpson diversity of the source {label} frequency distribution.",
            }
        )
    for category in pos_categories:
        descriptions[category_column("pos", category, "count")] = f"Occurrences of POS {category!r} among strict source annotations."
        descriptions[category_column("pos", category, "proportion")] = f"POS {category!r} occurrences divided by all POS occurrences in the surah."
    for category in grammar_categories:
        descriptions[category_column("grammatical_feature", category, "count")] = f"Occurrences of grammatical feature {category!r} among strict source annotations."
        descriptions[category_column("grammatical_feature", category, "rate_per_annotated_word")] = f"Grammatical feature {category!r} occurrences divided by strict annotated words."
    return {column: descriptions[column] for column in columns}


def write_manifest(features, pos_categories, grammar_categories):
    descriptions = column_descriptions(features.columns, pos_categories, grammar_categories)
    manifest = {
        "dataset_name": OUTPUT_FILE.name,
        "dataset_layer": "processed_with_validated_inputs",
        "builder": Path(__file__).name,
        "row_unit": "One canonical surah.",
        "key_columns": ["surah"],
        "input_files": [
            {"path": str(AYAH_SOURCE.relative_to(ROOT)), "sha256": sha256(AYAH_SOURCE)},
            {"path": str(WORD_SOURCE.relative_to(ROOT)), "sha256": sha256(WORD_SOURCE)},
        ],
        "provenance_policy": "Only strict one-to-one morphology annotations contribute linguistic and morphology totals. Non-one-to-one cases are retained as explicit coverage counts and are not imputed.",
        "columns": {
            column: {"dtype": str(features[column].dtype), "description": descriptions[column]}
            for column in features.columns
        },
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ayah_features = pd.read_csv(AYAH_SOURCE)
    words = pd.read_csv(WORD_SOURCE)
    features, pos_categories, grammar_categories = build_features(ayah_features, words)
    checks = validate(features)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Surah morphology feature validation failed.")
    features.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    write_manifest(features, pos_categories, grammar_categories)
    print(f"Wrote {OUTPUT_FILE.relative_to(ROOT)} ({len(features)} rows × {len(features.columns)} columns).")
    print(f"Wrote {MANIFEST_FILE.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
