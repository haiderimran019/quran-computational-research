"""Independently verify the surah-level morphology aggregation."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
VALIDATED = ROOT / "data" / "validated"


def main():
    ayahs = pd.read_csv(VALIDATED / "ayah_morphology_features.csv")
    words = pd.read_csv(PROCESSED / "morphology_word_dataset.csv")
    features = pd.read_csv(PROCESSED / "surah_morphology_features.csv")
    manifest = json.loads(
        (PROCESSED / "surah_morphology_features.manifest.json").read_text(encoding="utf-8")
    )

    ayah_totals = ayahs.groupby("surah").sum(numeric_only=True).reset_index()
    required = [
        "ayah_count",
        "master_word_count",
        "morphology_annotated_word_count",
        "morphology_unannotated_master_word_count",
        "morphology_basmala_source_omission_count",
        "morphology_tokenization_difference_count",
        "morphology_empty_form_segment_count",
        "morphology_segment_count",
        "morphology_surface_segment_count",
    ]
    ayah_totals["ayah_count"] = ayahs.groupby("surah").size().to_numpy()
    compared = features.merge(ayah_totals[["surah", *required]], on="surah", suffixes=("", "_ayah"))

    source_totals = words.groupby("surah").agg(
        word_count=("word_position_in_ayah", "size"),
        annotated_word_count=("has_morphology_annotation", "sum"),
        empty_form_count=("morphology_empty_form_segment_count", "sum"),
    )

    checks = {
        "Exactly 114 surahs": len(features) == 114,
        "No duplicate surah identifiers": not features["surah"].duplicated().any(),
        "All 6,236 ayahs accounted for": int(features["ayah_count"].sum()) == 6236,
        "All 77,881 master words accounted for": int(features["master_word_count"].sum()) == 77881,
        "Per-surah values reconcile with validated ayahs": all(
            (compared[column] == compared[f"{column}_ayah"]).all()
            for column in required
        ),
        "Per-surah word totals reconcile with source": features.set_index("surah")["master_word_count"].equals(source_totals["word_count"]),
        "Per-surah annotation totals reconcile with source": features.set_index("surah")["morphology_annotated_word_count"].equals(source_totals["annotated_word_count"]),
        "Empty-form annotations total 208": int(features["morphology_empty_form_segment_count"].sum()) == 208,
        "Per-surah empty forms reconcile with source": (
            features.set_index("surah")["morphology_empty_form_segment_count"]
            == source_totals["empty_form_count"]
        ).all(),
        "Coverage calculations are correct": (
            features["morphology_annotation_coverage"]
            == features["morphology_annotated_word_count"] / features["master_word_count"]
        ).all(),
        "Missing words remain explicitly classified": (
            features["morphology_unannotated_master_word_count"]
            == features["morphology_basmala_source_omission_count"]
            + features["morphology_tokenization_difference_count"]
        ).all(),
        "No unexpected missing values": not features.isna().any().any(),
        "Manifest identifies provenance inputs": len(manifest["input_files"]) == 2,
    }
    print("SURAH MORPHOLOGY AUDIT")
    print("=" * 65)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Surah morphology audit failed.")


if __name__ == "__main__":
    main()
