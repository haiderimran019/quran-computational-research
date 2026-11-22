"""Independently audit the validated ayah-level morphology feature dataset."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "processed" / "morphology_word_dataset.csv"
FEATURES = ROOT / "data" / "validated" / "ayah_morphology_features.csv"
MANIFEST = ROOT / "data" / "validated" / "ayah_morphology_features.manifest.json"
KEYS = ["surah", "ayah"]


def main():
    source = pd.read_csv(SOURCE)
    features = pd.read_csv(FEATURES)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    source_counts = source.groupby(KEYS).agg(
        master_word_count=("word_position_in_ayah", "size"),
        morphology_annotated_word_count=("has_morphology_annotation", "sum"),
        morphology_basmala_source_omission_count=(
            "morphology_alignment_status",
            lambda statuses: statuses.eq("basmala_not_annotated_by_source").sum(),
        ),
        morphology_tokenization_difference_count=(
            "morphology_alignment_status",
            lambda statuses: statuses.eq("source_token_combines_master_tokens").sum(),
        ),
        morphology_empty_form_segment_count=(
            "morphology_empty_form_segment_count",
            "sum",
        ),
    ).reset_index()
    source_counts["morphology_unannotated_master_word_count"] = (
        source_counts["master_word_count"]
        - source_counts["morphology_annotated_word_count"]
    )

    compared = features.merge(source_counts, on=KEYS, suffixes=("", "_source"))
    compared_columns = [
        "master_word_count",
        "morphology_annotated_word_count",
        "morphology_unannotated_master_word_count",
        "morphology_basmala_source_omission_count",
        "morphology_tokenization_difference_count",
        "morphology_empty_form_segment_count",
    ]
    checks = {
        "Feature row count": len(features) == 6236,
        "Feature ayah keys unique": not features.duplicated(KEYS).any(),
        "Feature keys match source": len(compared) == len(features) == len(source_counts),
        "Aggregated counts reproduce source": all(
            (compared[column] == compared[f"{column}_source"]).all()
            for column in compared_columns
        ),
        "Coverage is correctly calculated": (
            features["morphology_annotation_coverage"]
            == features["morphology_annotated_word_count"]
            / features["master_word_count"]
        ).all(),
        "Manifest layer is validated": manifest["dataset_layer"] == "validated",
        "Manifest records source": manifest["source_file"]
        == "data/processed/morphology_word_dataset.csv",
    }
    print("AYAH MORPHOLOGY FEATURE AUDIT")
    print("=" * 65)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Ayah morphology feature audit failed.")


if __name__ == "__main__":
    main()
