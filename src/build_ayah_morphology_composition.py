"""Expand validated ayah morphology coverage into linguistic composition features."""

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
OUTPUT = VALIDATED / "ayah_morphology_composition_features.csv"
MANIFEST = VALIDATED / "ayah_morphology_composition_features.manifest.json"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def values(cell):
    return [] if pd.isna(cell) else [value for value in str(cell).split("|") if value]


def category_column(prefix, value, suffix):
    safe = re.sub(r"[^0-9A-Za-z]+", "_", str(value)).strip("_").lower()
    if not safe:
        raise ValueError(f"Category cannot form a stable column name: {value!r}")
    return f"{prefix}_{safe}_{suffix}"


def entropy(counter):
    counts = np.asarray(list(counter.values()), dtype=float)
    if not len(counts):
        return 0.0
    probabilities = counts / counts.sum()
    return float(-(probabilities * np.log2(probabilities)).sum())


def diversity(counter):
    counts = np.asarray(list(counter.values()), dtype=float)
    if not len(counts):
        return 0.0
    probabilities = counts / counts.sum()
    return float(1 - (probabilities**2).sum())


def distribution_summary(record, prefix, items):
    frequencies = Counter(items)
    record[f"{prefix}_occurrence_count"] = sum(frequencies.values())
    record[f"{prefix}_unique_count"] = len(frequencies)
    record[f"{prefix}_entropy"] = entropy(frequencies)
    record[f"{prefix}_gini_simpson"] = diversity(frequencies)


def build_features(ayahs, words):
    if ayahs.duplicated(["surah", "ayah"]).any():
        raise ValueError("Validated ayah keys must be unique.")
    if words.duplicated(["surah", "ayah", "word_position_in_ayah"]).any():
        raise ValueError("Morphology word locations must be unique.")
    annotated = words[words["has_morphology_annotation"]].copy()
    grouped_words = {
        key: group
        for key, group in annotated.groupby(["surah", "ayah"], sort=False)
    }
    pos_categories = sorted(
        {item for cell in annotated["part_of_speech"] for item in values(cell)}
    )
    grammar_categories = sorted(
        {item for cell in annotated["grammatical_features"] for item in values(cell)}
    )
    records = []
    for ayah in ayahs.itertuples(index=False):
        key = (ayah.surah, ayah.ayah)
        group = grouped_words.get(key)
        if group is None:
            group = annotated.iloc[0:0]
        roots = [item for cell in group["root"] for item in values(cell)]
        lemmas = [item for cell in group["lemma"] for item in values(cell)]
        pos = [item for cell in group["part_of_speech"] for item in values(cell)]
        grammar = [item for cell in group["grammatical_features"] for item in values(cell)]
        prefixes = [item for cell in group["prefix_forms"] for item in values(cell)]
        stems = [item for cell in group["stem_forms"] for item in values(cell)]
        suffixes = [item for cell in group["suffix_forms"] for item in values(cell)]
        record = {
            "surah": ayah.surah,
            "ayah": ayah.ayah,
            "master_word_count": ayah.master_word_count,
            "morphology_annotated_word_count": ayah.morphology_annotated_word_count,
            "morphology_unannotated_master_word_count": ayah.morphology_unannotated_master_word_count,
            "morphology_annotation_coverage": ayah.morphology_annotation_coverage,
            "morphology_segment_count": ayah.morphology_segment_count,
            "morphology_surface_segment_count": ayah.morphology_surface_segment_count,
            "morphology_empty_form_segment_count": ayah.morphology_empty_form_segment_count,
            "morphology_prefix_word_count": ayah.morphology_prefix_word_count,
            "morphology_stem_word_count": ayah.morphology_stem_word_count,
            "morphology_suffix_word_count": ayah.morphology_suffix_word_count,
        }
        distribution_summary(record, "root", roots)
        distribution_summary(record, "lemma", lemmas)
        distribution_summary(record, "pos", pos)
        distribution_summary(record, "grammatical_feature", grammar)
        distribution_summary(record, "prefix", prefixes)
        distribution_summary(record, "stem", stems)
        distribution_summary(record, "suffix", suffixes)
        pos_counts, grammar_counts = Counter(pos), Counter(grammar)
        for category in pos_categories:
            count = pos_counts[category]
            record[category_column("pos", category, "count")] = count
            record[category_column("pos", category, "proportion")] = (
                count / len(pos) if pos else 0.0
            )
        for category in grammar_categories:
            count = grammar_counts[category]
            record[category_column("grammatical_feature", category, "count")] = count
            record[category_column("grammatical_feature", category, "rate_per_annotated_word")] = (
                count / ayah.morphology_annotated_word_count
                if ayah.morphology_annotated_word_count
                else 0.0
            )
        records.append(record)
    return pd.DataFrame(records), pos_categories, grammar_categories


def validate(features):
    checks = {
        "Ayah rows": len(features) == 6236,
        "Unique ayah keys": not features.duplicated(["surah", "ayah"]).any(),
        "Master words preserved": int(features["master_word_count"].sum()) == 77881,
        "Strict annotations preserved": int(features["morphology_annotated_word_count"].sum()) == 77425,
        "Empty forms preserved": int(features["morphology_empty_form_segment_count"].sum()) == 208,
        "Coverage is valid": features["morphology_annotation_coverage"].between(0, 1).all(),
        "No missing output values": not features.isna().any().any(),
    }
    return checks


def write_manifest(features, pos_categories, grammar_categories):
    descriptions = {}
    for column in features.columns:
        descriptions[column] = "See dataset family documentation."
    descriptions.update(
        {
            "surah": "Canonical surah number.",
            "ayah": "Canonical ayah number within the surah.",
            "master_word_count": "Orthographic master-word tokens from the validated ayah layer.",
            "morphology_annotated_word_count": "Strict one-to-one source morphology annotations.",
            "morphology_unannotated_master_word_count": "Tokens with non-one-to-one source alignment; not linguistic zeroes.",
            "morphology_annotation_coverage": "Strict annotations divided by master-word tokens.",
        "morphology_segment_count": "Morphological source segments on strict one-to-one annotations.",
        "morphology_surface_segment_count": "Source segments with non-empty surface forms on strict annotations.",
            "morphology_empty_form_segment_count": "Preserved zero-surface-form source annotations.",
        "morphology_prefix_word_count": "Strictly annotated words containing a source prefix.",
        "morphology_stem_word_count": "Strictly annotated words containing a source stem.",
        "morphology_suffix_word_count": "Strictly annotated words containing a source suffix.",
        }
    )
    for prefix, label in [
    ("root", "root"),
    ("lemma", "lemma"),
    ("pos", "POS"),
    ("grammatical_feature", "grammatical feature"),
    ("prefix", "prefix"),
    ("stem", "stem"),
    ("suffix", "suffix"),
    ]:
        descriptions.update({
            f"{prefix}_occurrence_count": f"Source {label} occurrences after splitting distinct word-level values.",
            f"{prefix}_unique_count": f"Distinct source {label} values.",
            f"{prefix}_entropy": f"Base-2 Shannon entropy of source {label} occurrences.",
            f"{prefix}_gini_simpson": f"Gini-Simpson diversity of source {label} occurrences.",
        })
    for category in pos_categories:
        descriptions[category_column("pos", category, "count")] = f"Count of POS {category!r}."
        descriptions[category_column("pos", category, "proportion")] = f"POS {category!r} count divided by all POS occurrences in the ayah."
    for category in grammar_categories:
        descriptions[category_column("grammatical_feature", category, "count")] = f"Count of grammatical feature {category!r}."
        descriptions[category_column("grammatical_feature", category, "rate_per_annotated_word")] = f"Feature {category!r} count divided by strict annotated words."
    payload = {
        "dataset_name": OUTPUT.name,
        "dataset_layer": "validated",
        "row_unit": "One canonical ayah.",
        "key_columns": ["surah", "ayah"],
        "builder": Path(__file__).name,
        "input_files": [
            {"path": str(AYAH_SOURCE.relative_to(ROOT)), "sha256": sha256(AYAH_SOURCE)},
            {"path": str(WORD_SOURCE.relative_to(ROOT)), "sha256": sha256(WORD_SOURCE)},
        ],
        "provenance_policy": "Linguistic values use only strict one-to-one source annotations. Alignment exceptions remain coverage fields and are never imputed.",
        "columns": {column: {"dtype": str(features[column].dtype), "description": descriptions[column]} for column in features.columns},
    }
    MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    features, pos_categories, grammar_categories = build_features(
        pd.read_csv(AYAH_SOURCE), pd.read_csv(WORD_SOURCE)
    )
    checks = validate(features)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Ayah morphology composition validation failed.")
    features.to_csv(OUTPUT, index=False, encoding="utf-8")
    write_manifest(features, pos_categories, grammar_categories)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(features)} rows × {len(features.columns)} columns).")


if __name__ == "__main__":
    main()
