"""Build provenance-preserving ayah-level morphology features.

This builder aggregates only the source-backed word annotations in
``morphology_word_dataset.csv``.  It deliberately keeps words without a
one-to-one source alignment in separate coverage fields rather than treating
them as linguistically unannotated tokens.
"""

import hashlib
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
VALIDATED = ROOT / "data" / "validated"

SOURCE_FILE = PROCESSED / "morphology_word_dataset.csv"
OUTPUT_FILE = VALIDATED / "ayah_morphology_features.csv"
MANIFEST_FILE = VALIDATED / "ayah_morphology_features.manifest.json"

KEYS = ["surah", "ayah"]
EXPECTED_AYAHS = 6236
EXPECTED_WORDS = 77881
EXPECTED_ANNOTATED_WORDS = 77425
EXPECTED_BASMALA_OMISSIONS = 448
EXPECTED_TOKENIZATION_DIFFERENCES = 8
EXPECTED_EMPTY_FORM_SEGMENTS = 208


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pipe_values(value):
    if pd.isna(value):
        return []
    return [part for part in str(value).split("|") if part]


def count_distinct_pipe_values(values):
    return len({part for value in values for part in pipe_values(value)})


def _sum_boolean(group, column):
    return int(group[column].fillna(False).astype(bool).sum())


def build_features(words):
    """Return one source-provenanced feature row for every ayah."""
    required = {
        "surah",
        "ayah",
        "word_position_in_ayah",
        "morphology_alignment_status",
        "has_morphology_annotation",
        "morphology_segment_count",
        "morphology_surface_segment_count",
        "morphology_empty_form_segment_count",
        "has_root_annotation",
        "has_lemma_annotation",
        "has_pos_annotation",
        "has_prefix",
        "has_stem",
        "has_suffix",
        "has_multiple_roots",
        "has_multiple_lemmas",
        "has_multiple_pos_tags",
        "root",
        "lemma",
        "part_of_speech",
    }
    missing = sorted(required - set(words.columns))
    if missing:
        raise ValueError(f"Missing required morphology columns: {missing}")

    if words.duplicated(["surah", "ayah", "word_position_in_ayah"]).any():
        raise ValueError("Word locations must be unique before aggregation.")

    records = []
    for (surah, ayah), group in words.groupby(KEYS, sort=True):
        annotated = group[group["has_morphology_annotation"]].copy()
        basmala_omissions = group[
            group["morphology_alignment_status"].eq(
                "basmala_not_annotated_by_source"
            )
        ]
        tokenization_differences = group[
            group["morphology_alignment_status"].eq(
                "source_token_combines_master_tokens"
            )
        ]

        annotated_count = len(annotated)
        master_count = len(group)
        records.append(
            {
                "surah": int(surah),
                "ayah": int(ayah),
                "master_word_count": master_count,
                "morphology_annotated_word_count": annotated_count,
                "morphology_unannotated_master_word_count": master_count - annotated_count,
                "morphology_basmala_source_omission_count": len(basmala_omissions),
                "morphology_tokenization_difference_count": len(tokenization_differences),
                "morphology_annotation_coverage": annotated_count / master_count,
                "morphology_segment_count": int(
                    annotated["morphology_segment_count"].fillna(0).sum()
                ),
                "morphology_surface_segment_count": int(
                    annotated["morphology_surface_segment_count"].fillna(0).sum()
                ),
                "morphology_empty_form_segment_count": int(
                    annotated["morphology_empty_form_segment_count"].fillna(0).sum()
                ),
                "morphology_root_annotated_word_count": _sum_boolean(
                    annotated, "has_root_annotation"
                ),
                "morphology_lemma_annotated_word_count": _sum_boolean(
                    annotated, "has_lemma_annotation"
                ),
                "morphology_pos_annotated_word_count": _sum_boolean(
                    annotated, "has_pos_annotation"
                ),
                "morphology_prefix_word_count": _sum_boolean(annotated, "has_prefix"),
                "morphology_stem_word_count": _sum_boolean(annotated, "has_stem"),
                "morphology_suffix_word_count": _sum_boolean(annotated, "has_suffix"),
                "morphology_multiple_root_word_count": _sum_boolean(
                    annotated, "has_multiple_roots"
                ),
                "morphology_multiple_lemma_word_count": _sum_boolean(
                    annotated, "has_multiple_lemmas"
                ),
                "morphology_multiple_pos_word_count": _sum_boolean(
                    annotated, "has_multiple_pos_tags"
                ),
                "morphology_distinct_root_count": count_distinct_pipe_values(
                    annotated["root"]
                ),
                "morphology_distinct_lemma_count": count_distinct_pipe_values(
                    annotated["lemma"]
                ),
                "morphology_distinct_pos_count": count_distinct_pipe_values(
                    annotated["part_of_speech"]
                ),
            }
        )

    features = pd.DataFrame(records).sort_values(KEYS).reset_index(drop=True)
    return features


def validate(features, words):
    checks = {
        "Ayah rows": len(features) == EXPECTED_AYAHS,
        "Unique ayah keys": not features.duplicated(KEYS).any(),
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
        "Empty-form annotations preserved": int(
            features["morphology_empty_form_segment_count"].sum()
        )
        == EXPECTED_EMPTY_FORM_SEGMENTS,
        "Coverage denominators valid": features["morphology_annotation_coverage"].between(
            0, 1
        ).all(),
        "No unclassified missing annotations": (
            features["morphology_unannotated_master_word_count"]
            == features["morphology_basmala_source_omission_count"]
            + features["morphology_tokenization_difference_count"]
        ).all(),
        "Source word count unchanged": len(words) == EXPECTED_WORDS,
    }
    return checks


def write_manifest(features):
    manifest = {
        "dataset_name": OUTPUT_FILE.name,
        "dataset_layer": "validated",
        "builder": Path(__file__).name,
        "source_file": str(SOURCE_FILE.relative_to(ROOT)),
        "source_sha256": sha256(SOURCE_FILE),
        "row_count": len(features),
        "key_columns": KEYS,
        "provenance_policy": (
            "Only strict one-to-one morphology annotations are aggregated. "
            "Source-omitted basmalah words and many-to-one tokenization cases are "
            "reported separately and never imputed."
        ),
        "columns": {
            column: {
                "dtype": str(features[column].dtype),
                "description": COLUMN_DESCRIPTIONS[column],
            }
            for column in features.columns
        },
    }
    MANIFEST_FILE.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


COLUMN_DESCRIPTIONS = {
    "surah": "Canonical surah number.",
    "ayah": "Canonical ayah number within the surah.",
    "master_word_count": "Orthographic master-word tokens in the ayah.",
    "morphology_annotated_word_count": "Master tokens with strict one-to-one source morphology.",
    "morphology_unannotated_master_word_count": "Tokens deliberately excluded from morphology aggregation.",
    "morphology_basmala_source_omission_count": "Tokens omitted by the source's surah-initial basmalah convention.",
    "morphology_tokenization_difference_count": "Master tokens in known many-to-one source tokenization cases.",
    "morphology_annotation_coverage": "Strict annotated tokens divided by master-word tokens.",
    "morphology_segment_count": "Source morphological segments on strictly aligned tokens.",
    "morphology_surface_segment_count": "Source segments with non-empty surface forms.",
    "morphology_empty_form_segment_count": "Preserved zero-surface-form source annotations.",
    "morphology_root_annotated_word_count": "Strictly aligned tokens with a root annotation.",
    "morphology_lemma_annotated_word_count": "Strictly aligned tokens with a lemma annotation.",
    "morphology_pos_annotated_word_count": "Strictly aligned tokens with a part-of-speech annotation.",
    "morphology_prefix_word_count": "Strictly aligned tokens with source prefix segments.",
    "morphology_stem_word_count": "Strictly aligned tokens with source stem segments.",
    "morphology_suffix_word_count": "Strictly aligned tokens with source suffix segments.",
    "morphology_multiple_root_word_count": "Aligned tokens carrying multiple distinct roots.",
    "morphology_multiple_lemma_word_count": "Aligned tokens carrying multiple distinct lemmas.",
    "morphology_multiple_pos_word_count": "Aligned tokens carrying multiple distinct POS tags.",
    "morphology_distinct_root_count": "Distinct source roots among strictly aligned tokens.",
    "morphology_distinct_lemma_count": "Distinct source lemmas among strictly aligned tokens.",
    "morphology_distinct_pos_count": "Distinct source POS tags among strictly aligned tokens.",
}


def main():
    words = pd.read_csv(SOURCE_FILE)
    features = build_features(words)
    checks = validate(features, words)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Ayah morphology feature validation failed.")

    VALIDATED.mkdir(parents=True, exist_ok=True)
    features.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    write_manifest(features)
    print(f"Wrote {OUTPUT_FILE.relative_to(ROOT)} ({len(features)} rows).")
    print(f"Wrote {MANIFEST_FILE.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
