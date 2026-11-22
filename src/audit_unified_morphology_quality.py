from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA = ROOT_DIR / "data" / "processed"
RESULTS = ROOT_DIR / "results"

FILE = DATA / "unified_morphology_word_dataset.csv"

print("UNIFIED MORPHOLOGY QUALITY AUDIT")
print("=" * 65)

df = pd.read_csv(FILE)

KEYS = ["surah", "ayah", "word_position_in_ayah"]

ROOT = "root"
LEMMA = "lemma"
POS = "part_of_speech"
FEATURES = "grammatical_features"

# --------------------------------------------------
# CLEAN STRINGS FOR AUDIT
# --------------------------------------------------


def clean(value):
    if pd.isna(value):
        return ""
    value = str(value).strip()
    if value.lower() in {"nan", "none", "null"}:
        return ""
    return value


for col in [ROOT, LEMMA, POS, FEATURES]:
    df[col] = df[col].apply(clean)

# --------------------------------------------------
# COVERAGE
# --------------------------------------------------

total = len(df)

root_annotated = (df[ROOT] != "").sum()
lemma_annotated = (df[LEMMA] != "").sum()
pos_annotated = (df[POS] != "").sum()
features_annotated = (df[FEATURES] != "").sum()

coverage = pd.DataFrame(
    [
        {
            "field": "root",
            "annotated_words": root_annotated,
            "missing_words": total - root_annotated,
            "coverage_percent": root_annotated / total * 100,
        },
        {
            "field": "lemma",
            "annotated_words": lemma_annotated,
            "missing_words": total - lemma_annotated,
            "coverage_percent": lemma_annotated / total * 100,
        },
        {
            "field": "part_of_speech",
            "annotated_words": pos_annotated,
            "missing_words": total - pos_annotated,
            "coverage_percent": pos_annotated / total * 100,
        },
        {
            "field": "grammatical_features",
            "annotated_words": features_annotated,
            "missing_words": total - features_annotated,
            "coverage_percent": features_annotated / total * 100,
        },
    ]
)

print("\nANNOTATION COVERAGE")
print("-" * 65)
print(coverage.to_string(index=False))

coverage.to_csv(RESULTS / "morphology_quality_coverage.csv", index=False)

# --------------------------------------------------
# MISSING ANNOTATIONS
# --------------------------------------------------

missing_root = df[df[ROOT] == ""].copy()
missing_lemma = df[df[LEMMA] == ""].copy()
missing_pos = df[df[POS] == ""].copy()
missing_features = df[df[FEATURES] == ""].copy()

missing_root.to_csv(RESULTS / "morphology_missing_roots.csv", index=False)

missing_lemma.to_csv(RESULTS / "morphology_missing_lemmas.csv", index=False)

missing_pos.to_csv(RESULTS / "morphology_missing_pos.csv", index=False)

missing_features.to_csv(
    RESULTS / "morphology_missing_grammatical_features.csv", index=False
)

# --------------------------------------------------
# MULTIPLE ANNOTATIONS
# --------------------------------------------------

multiple_roots = (
    df[df.get("has_multiple_roots", False) == True].copy()
    if "has_multiple_roots" in df.columns
    else pd.DataFrame()
)

multiple_lemmas = (
    df[df.get("has_multiple_lemmas", False) == True].copy()
    if "has_multiple_lemmas" in df.columns
    else pd.DataFrame()
)

multiple_pos = (
    df[df.get("has_multiple_pos_tags", False) == True].copy()
    if "has_multiple_pos_tags" in df.columns
    else pd.DataFrame()
)

print("\nMULTIPLE ANNOTATION FLAGS")
print("-" * 65)

print("Multiple roots:", len(multiple_roots))
print("Multiple lemmas:", len(multiple_lemmas))
print("Multiple POS tags:", len(multiple_pos))

multiple_roots.to_csv(RESULTS / "morphology_multiple_roots.csv", index=False)

multiple_lemmas.to_csv(RESULTS / "morphology_multiple_lemmas.csv", index=False)

multiple_pos.to_csv(RESULTS / "morphology_multiple_pos.csv", index=False)

# --------------------------------------------------
# ROOT STATISTICS
# --------------------------------------------------

root_valid = df[df[ROOT] != ""].copy()

root_stats = (
    root_valid.groupby(ROOT)
    .agg(
        occurrence_count=(ROOT, "size"),
        distinct_words=("normalized_word", "nunique"),
        distinct_surahs=("surah", "nunique"),
    )
    .reset_index()
)

root_ayah_counts = (
    root_valid.groupby(ROOT)
    .apply(
        lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0], include_groups=False
    )
    .reset_index(name="distinct_ayahs")
)

root_stats = root_stats.merge(root_ayah_counts, on=ROOT, how="left")

root_stats = root_stats.sort_values("occurrence_count", ascending=False)

root_stats.to_csv(RESULTS / "morphology_root_quality_statistics.csv", index=False)

# --------------------------------------------------
# LEMMA STATISTICS
# --------------------------------------------------

lemma_valid = df[df[LEMMA] != ""].copy()

lemma_stats = (
    lemma_valid.groupby(LEMMA)
    .agg(
        occurrence_count=(LEMMA, "size"),
        distinct_words=("normalized_word", "nunique"),
        distinct_surahs=("surah", "nunique"),
    )
    .reset_index()
)

lemma_ayah_counts = (
    lemma_valid.groupby(LEMMA)
    .apply(
        lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0], include_groups=False
    )
    .reset_index(name="distinct_ayahs")
)

lemma_stats = lemma_stats.merge(lemma_ayah_counts, on=LEMMA, how="left")

lemma_stats = lemma_stats.sort_values("occurrence_count", ascending=False)

lemma_stats.to_csv(RESULTS / "morphology_lemma_quality_statistics.csv", index=False)

# --------------------------------------------------
# POS STATISTICS
# --------------------------------------------------

pos_valid = df[df[POS] != ""].copy()

pos_stats = (
    pos_valid.groupby(POS)
    .agg(
        occurrence_count=(POS, "size"),
        distinct_words=("normalized_word", "nunique"),
        distinct_surahs=("surah", "nunique"),
    )
    .reset_index()
)

pos_ayah_counts = (
    pos_valid.groupby(POS)
    .apply(
        lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0], include_groups=False
    )
    .reset_index(name="distinct_ayahs")
)

pos_stats = pos_stats.merge(pos_ayah_counts, on=POS, how="left")

pos_stats = pos_stats.sort_values("occurrence_count", ascending=False)

pos_stats.to_csv(RESULTS / "morphology_pos_quality_statistics.csv", index=False)

# --------------------------------------------------
# POS TAG FORMAT AUDIT
# --------------------------------------------------

composite_pos = pos_valid[pos_valid[POS].str.contains(r"\|", regex=True)].copy()

single_pos = pos_valid[~pos_valid[POS].str.contains(r"\|", regex=True)].copy()

print("\nPOS FORMAT AUDIT")
print("-" * 65)

print("Single-tag POS records:", len(single_pos))
print("Composite-tag POS records:", len(composite_pos))
print("Unique POS labels:", df[POS].nunique())

composite_pos.to_csv(RESULTS / "morphology_composite_pos_records.csv", index=False)

# --------------------------------------------------
# GRAMMATICAL FEATURES
# --------------------------------------------------

feature_records = []

for _, row in df.iterrows():
    text = row[FEATURES]

    if not text:
        continue

    parts = [part.strip() for part in text.split("|") if part.strip()]

    for feature in parts:
        feature_records.append(
            {
                "surah": row["surah"],
                "ayah": row["ayah"],
                "word_position_in_ayah": row["word_position_in_ayah"],
                "normalized_word": row["normalized_word"],
                "feature": feature,
            }
        )

feature_df = pd.DataFrame(feature_records)

if len(feature_df):
    feature_stats = (
        feature_df.groupby("feature")
        .agg(
            occurrence_count=("feature", "size"),
            distinct_words=("normalized_word", "nunique"),
            distinct_surahs=("surah", "nunique"),
        )
        .reset_index()
    )

    feature_ayah_counts = (
        feature_df.groupby("feature")
        .apply(
            lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0],
            include_groups=False,
        )
        .reset_index(name="distinct_ayahs")
    )

    feature_stats = feature_stats.merge(feature_ayah_counts, on="feature", how="left")

    feature_stats = feature_stats.sort_values("occurrence_count", ascending=False)

    feature_stats.to_csv(
        RESULTS / "morphology_grammatical_feature_quality.csv", index=False
    )

    feature_df.to_csv(RESULTS / "morphology_grammatical_feature_audit.csv", index=False)

# --------------------------------------------------
# ANNOTATION COVERAGE BY SURAH
# --------------------------------------------------

surah_coverage = (
    df.groupby("surah")
    .agg(
        total_words=("surah", "size"),
        root_annotated=(ROOT, lambda x: (x != "").sum()),
        lemma_annotated=(LEMMA, lambda x: (x != "").sum()),
        pos_annotated=(POS, lambda x: (x != "").sum()),
        feature_annotated=(FEATURES, lambda x: (x != "").sum()),
    )
    .reset_index()
)

surah_coverage["root_coverage_percent"] = (
    surah_coverage["root_annotated"] / surah_coverage["total_words"] * 100
)

surah_coverage["lemma_coverage_percent"] = (
    surah_coverage["lemma_annotated"] / surah_coverage["total_words"] * 100
)

surah_coverage["pos_coverage_percent"] = (
    surah_coverage["pos_annotated"] / surah_coverage["total_words"] * 100
)

surah_coverage["feature_coverage_percent"] = (
    surah_coverage["feature_annotated"] / surah_coverage["total_words"] * 100
)

surah_coverage.to_csv(RESULTS / "morphology_coverage_by_surah.csv", index=False)

# --------------------------------------------------
# QUALITY SUMMARY
# --------------------------------------------------

summary = {
    "total_words": total,
    "root_coverage_percent": root_annotated / total * 100,
    "lemma_coverage_percent": lemma_annotated / total * 100,
    "pos_coverage_percent": pos_annotated / total * 100,
    "feature_coverage_percent": features_annotated / total * 100,
    "unique_roots": root_stats.shape[0],
    "unique_lemmas": lemma_stats.shape[0],
    "unique_pos_labels": pos_stats.shape[0],
    "multiple_root_flags": len(multiple_roots),
    "multiple_lemma_flags": len(multiple_lemmas),
    "multiple_pos_flags": len(multiple_pos),
    "composite_pos_records": len(composite_pos),
}

summary_df = pd.DataFrame(list(summary.items()), columns=["metric", "value"])

summary_df.to_csv(RESULTS / "morphology_quality_summary.csv", index=False)

# --------------------------------------------------
# DISPLAY
# --------------------------------------------------

print("\nROOT STATISTICS")
print("-" * 65)
print(root_stats.head(15).to_string(index=False))

print("\nLEMMA STATISTICS")
print("-" * 65)
print(lemma_stats.head(15).to_string(index=False))

print("\nPOS STATISTICS")
print("-" * 65)
print(pos_stats.to_string(index=False))

print("\nTOP GRAMMATICAL FEATURES")
print("-" * 65)

if len(feature_df):
    print(feature_stats.head(30).to_string(index=False))

print("\nQUALITY SUMMARY")
print("-" * 65)
print(summary_df.to_string(index=False))

print("\nAUDIT FILES SAVED TO:")
print(RESULTS)

print("\nAUDIT COMPLETE")
print("=" * 65)
