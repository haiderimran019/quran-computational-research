"""Independently reconcile ayah linguistic-composition features to source words."""

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
VALIDATED = ROOT / "data" / "validated"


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


def main():
    source = pd.read_csv(PROCESSED / "morphology_word_dataset.csv")
    features = pd.read_csv(VALIDATED / "ayah_morphology_composition_features.csv")
    ayahs = pd.read_csv(VALIDATED / "ayah_morphology_features.csv")
    annotated = source[source["has_morphology_annotation"]]
    source_totals = annotated.groupby(["surah", "ayah"]).agg(
        annotated_words=("word_position_in_ayah", "size"),
        empty_forms=("morphology_empty_form_segment_count", "sum"),
        segment_count=("morphology_segment_count", "sum"),
        surface_forms=("morphology_surface_segment_count", "sum"),
        prefix_words=("has_prefix", "sum"),
        stem_words=("has_stem", "sum"),
        suffix_words=("has_suffix", "sum"),
    ).reset_index()
    compared = features.merge(source_totals, on=["surah", "ayah"], how="left")
    compared[["annotated_words", "empty_forms", "segment_count", "surface_forms", "prefix_words", "stem_words", "suffix_words"]] = compared[
        ["annotated_words", "empty_forms", "segment_count", "surface_forms", "prefix_words", "stem_words", "suffix_words"]
    ].fillna(0)
    ayah_keys = ayahs[["surah", "ayah"]].sort_values(["surah", "ayah"]).reset_index(drop=True)
    feature_keys = features[["surah", "ayah"]].reset_index(drop=True)

    def pipe_values(column):
        return [
            value
            for cell in annotated[column].dropna()
            for value in str(cell).split("|")
            if value
        ]

    source_composition = []
    for (surah, ayah), group in annotated.groupby(["surah", "ayah"], sort=True):
        def occurrence_count(column):
            return sum(
                len([value for value in str(cell).split("|") if value])
                for cell in group[column].dropna()
            )

        source_composition.append(
            {
                "surah": surah,
                "ayah": ayah,
                "pos_source_total": occurrence_count("part_of_speech"),
                "grammar_source_total": occurrence_count("grammatical_features"),
                "root_source_total": occurrence_count("root"),
                "lemma_source_total": occurrence_count("lemma"),
            }
        )
    composition_totals = pd.DataFrame(source_composition)
    composition_compared = features.merge(composition_totals, on=["surah", "ayah"], how="left")
    composition_compared[
        ["pos_source_total", "grammar_source_total", "root_source_total", "lemma_source_total"]
    ] = composition_compared[
        ["pos_source_total", "grammar_source_total", "root_source_total", "lemma_source_total"]
    ].fillna(0)
    pos_count_columns = [
        column
        for column in features
        if column.startswith("pos_")
        and column.endswith("_count")
        and column not in {"pos_occurrence_count", "pos_unique_count"}
    ]
    grammar_count_columns = [
        column
        for column in features
        if column.startswith("grammatical_feature_")
        and column.endswith("_count")
        and column
        not in {"grammatical_feature_occurrence_count", "grammatical_feature_unique_count"}
    ]
    checks = {
        "Exactly 6,236 ayahs": len(features) == 6236,
        "No duplicate ayah identifiers": not features.duplicated(["surah", "ayah"]).any(),
        "All 114 surahs represented": features["surah"].nunique() == 114,
        "Canonical ayah keys preserved": feature_keys.equals(ayah_keys),
        "No missing canonical ayah coordinates": len(features.merge(ayah_keys, on=["surah", "ayah"], how="inner")) == 6236,
        "All master words represented": int(features["master_word_count"].sum()) == 77881,
        "Strict annotations reconcile": (compared["morphology_annotated_word_count"] == compared["annotated_words"]).all(),
        "Empty forms reconcile": (compared["morphology_empty_form_segment_count"] == compared["empty_forms"]).all(),
        "Segment totals reconcile": (compared["morphology_segment_count"] == compared["segment_count"]).all(),
        "Surface segment totals reconcile": (compared["morphology_surface_segment_count"] == compared["surface_forms"]).all(),
        "Prefix word totals reconcile": (compared["morphology_prefix_word_count"] == compared["prefix_words"]).all(),
        "Stem word totals reconcile": (compared["morphology_stem_word_count"] == compared["stem_words"]).all(),
        "Suffix word totals reconcile": (compared["morphology_suffix_word_count"] == compared["suffix_words"]).all(),
        "Segment counts reconcile surface plus empty": (
            features["morphology_segment_count"]
            == features["morphology_surface_segment_count"]
            + features["morphology_empty_form_segment_count"]
        ).all(),
        "Empty forms total 208": int(features["morphology_empty_form_segment_count"].sum()) == 208,
        "POS counts reconcile to POS occurrence total": (features[pos_count_columns].sum(axis=1) == features["pos_occurrence_count"]).all(),
        "Grammar counts reconcile to grammar occurrence total": (features[grammar_count_columns].sum(axis=1) == features["grammatical_feature_occurrence_count"]).all(),
        "POS occurrence totals reconcile source": (composition_compared["pos_occurrence_count"] == composition_compared["pos_source_total"]).all(),
        "Grammar occurrence totals reconcile source": (composition_compared["grammatical_feature_occurrence_count"] == composition_compared["grammar_source_total"]).all(),
        "Root occurrence totals reconcile source": (composition_compared["root_occurrence_count"] == composition_compared["root_source_total"]).all(),
        "Lemma occurrence totals reconcile source": (composition_compared["lemma_occurrence_count"] == composition_compared["lemma_source_total"]).all(),
        "Coverage denominator is master words": _ratio_matches(
            features["morphology_annotation_coverage"],
            features["morphology_annotated_word_count"],
            features["master_word_count"],
        ),
        "No unexpected missing values": not features.isna().any().any(),
    }
    print("AYAH MORPHOLOGY COMPOSITION AUDIT")
    print("=" * 65)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if not all(checks.values()):
        raise SystemExit("Ayah morphology composition audit failed.")


if __name__ == "__main__":
    main()
