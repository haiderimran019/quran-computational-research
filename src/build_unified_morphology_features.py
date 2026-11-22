from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA = ROOT_DIR / "data" / "processed"
RESULTS = ROOT_DIR / "results"

MASTER_FILE = DATA / "master_word_dataset.csv"
MORPH_FILE = DATA / "morphology_word_dataset.csv"
OUT_FILE = DATA / "unified_morphology_word_dataset.csv"

KEYS = ["surah", "ayah", "word_position_in_ayah"]

print("UNIFIED MORPHOLOGY FEATURE BUILDER")
print("=" * 65)

# --------------------------------------------------
# LOAD
# --------------------------------------------------

master = pd.read_csv(MASTER_FILE)
morph = pd.read_csv(MORPH_FILE)

print("\nINPUT")
print("-" * 65)
print("Master rows:", len(master))
print("Morphology rows:", len(morph))

# --------------------------------------------------
# VALIDATE
# --------------------------------------------------

for col in KEYS:
    if col not in master.columns or col not in morph.columns:
        raise ValueError(f"Missing alignment key: {col}")

master[KEYS] = master[KEYS].astype(int)
morph[KEYS] = morph[KEYS].astype(int)

if master.duplicated(KEYS).any():
    raise ValueError("Duplicate master word positions.")

if morph.duplicated(KEYS).any():
    raise ValueError("Duplicate morphology word positions.")

# --------------------------------------------------
# SELECT MORPHOLOGY FIELDS
# --------------------------------------------------

preferred_fields = [
    "lemma",
    "root",
    "segment_tags",
    "morphology_segment_count",
    "morphology_segment_forms",
    "prefix_forms",
    "stem_forms",
    "suffix_forms",
    "part_of_speech",
    "grammatical_features",
    "raw_morphology_analysis",
    "has_prefix",
    "has_stem",
    "has_suffix",
    "has_root_annotation",
    "has_lemma_annotation",
    "has_pos_annotation",
    "has_multiple_roots",
    "has_multiple_lemmas",
    "has_multiple_pos_tags",
    "has_morphology_annotation",
]

morph_fields = [col for col in preferred_fields if col in morph.columns]

morph_selected = morph[KEYS + morph_fields].copy()

print("\nMORPHOLOGY FIELDS")
print("-" * 65)
print(morph_fields)

# --------------------------------------------------
# MERGE
# --------------------------------------------------

unified = master.merge(
    morph_selected, on=KEYS, how="left", validate="one_to_one", indicator=True
)

unmatched = unified[unified["_merge"] != "both"].copy()

if len(unmatched) > 0:
    RESULTS.mkdir(exist_ok=True)
    unmatched.to_csv(RESULTS / "unified_morphology_unmatched.csv", index=False)
    raise ValueError(f"Alignment failure: {len(unmatched)} unmatched records.")

unified = unified.drop(columns=["_merge"])

# --------------------------------------------------
# CLEAN VALUES
# --------------------------------------------------


def clean_value(value):
    if pd.isna(value):
        return ""
    value = str(value).strip()
    if value.lower() in {"nan", "none", "null"}:
        return ""
    return value


TEXT_FIELDS = {
    "lemma",
    "root",
    "segment_tags",
    "morphology_segment_forms",
    "prefix_forms",
    "stem_forms",
    "suffix_forms",
    "part_of_speech",
    "grammatical_features",
    "raw_morphology_analysis",
}

for col in morph_fields:
    if col in TEXT_FIELDS:
        unified[col] = unified[col].apply(clean_value)


def has_text_value(values):
    return values.apply(clean_value).ne("")

# --------------------------------------------------
# DETECT FIELDS
# --------------------------------------------------

ROOT_COL = "root"
LEMMA_COL = "lemma"
POS_COL = "part_of_speech"
FEATURE_COL = "grammatical_features"

for col in [ROOT_COL, LEMMA_COL, POS_COL]:
    if col not in unified.columns:
        raise ValueError(f"Required morphology field missing: {col}")

# --------------------------------------------------
# DISTINCT AYAH COUNTS
# --------------------------------------------------


def unique_ayah_counts(df, group_col):

    valid = df[has_text_value(df[group_col])]

    result = (
        valid.groupby(group_col)
        .apply(
            lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0],
            include_groups=False,
        )
        .reset_index(name="unique_ayah_count")
    )

    return result


# --------------------------------------------------
# ROOT FREQUENCIES
# --------------------------------------------------

root_valid = unified[has_text_value(unified[ROOT_COL])].copy()

root_frequency = (
    root_valid.groupby(ROOT_COL)
    .agg(
        occurrence_count=(ROOT_COL, "size"),
        unique_words=("normalized_word", "nunique"),
        unique_surahs=("surah", "nunique"),
    )
    .reset_index()
)

root_frequency = root_frequency.merge(
    unique_ayah_counts(root_valid, ROOT_COL), on=ROOT_COL, how="left"
)

root_frequency = root_frequency.sort_values("occurrence_count", ascending=False)

root_frequency.to_csv(DATA / "unified_root_frequencies.csv", index=False)

root_occurrences = root_valid[
    KEYS + ["original_word", "normalized_word", ROOT_COL, LEMMA_COL, POS_COL]
].copy()

root_occurrences.to_csv(DATA / "unified_root_occurrences.csv", index=False)

# --------------------------------------------------
# LEMMA FREQUENCIES
# --------------------------------------------------

lemma_valid = unified[has_text_value(unified[LEMMA_COL])].copy()

lemma_frequency = (
    lemma_valid.groupby(LEMMA_COL)
    .agg(
        occurrence_count=(LEMMA_COL, "size"),
        unique_surahs=("surah", "nunique"),
        unique_roots=(ROOT_COL, "nunique"),
    )
    .reset_index()
)

lemma_frequency = lemma_frequency.merge(
    unique_ayah_counts(lemma_valid, LEMMA_COL), on=LEMMA_COL, how="left"
)

lemma_frequency = lemma_frequency.sort_values("occurrence_count", ascending=False)

lemma_frequency.to_csv(DATA / "unified_lemma_frequencies.csv", index=False)

lemma_occurrences = lemma_valid[
    KEYS + ["original_word", "normalized_word", LEMMA_COL, ROOT_COL, POS_COL]
].copy()

lemma_occurrences.to_csv(DATA / "unified_lemma_occurrences.csv", index=False)

# --------------------------------------------------
# POS FREQUENCIES
# --------------------------------------------------

pos_valid = unified[has_text_value(unified[POS_COL])].copy()

pos_frequency = (
    pos_valid.groupby(POS_COL)
    .agg(
        occurrence_count=(POS_COL, "size"),
        unique_words=("normalized_word", "nunique"),
        unique_surahs=("surah", "nunique"),
    )
    .reset_index()
)

pos_frequency = pos_frequency.merge(
    unique_ayah_counts(pos_valid, POS_COL), on=POS_COL, how="left"
)

pos_frequency = pos_frequency.sort_values("occurrence_count", ascending=False)

pos_frequency.to_csv(DATA / "unified_pos_frequencies.csv", index=False)

# --------------------------------------------------
# ROOT BY SURAH
# --------------------------------------------------

root_by_surah = (
    root_valid.groupby([ROOT_COL, "surah"]).size().reset_index(name="occurrence_count")
)

root_by_surah.to_csv(DATA / "unified_root_by_surah.csv", index=False)

# --------------------------------------------------
# LEMMA BY SURAH
# --------------------------------------------------

lemma_by_surah = (
    lemma_valid.groupby([LEMMA_COL, "surah"])
    .size()
    .reset_index(name="occurrence_count")
)

lemma_by_surah.to_csv(DATA / "unified_lemma_by_surah.csv", index=False)

# --------------------------------------------------
# POS BY SURAH
# --------------------------------------------------

pos_by_surah = (
    pos_valid.groupby([POS_COL, "surah"]).size().reset_index(name="occurrence_count")
)

pos_by_surah.to_csv(DATA / "unified_pos_by_surah.csv", index=False)

# --------------------------------------------------
# GRAMMATICAL FEATURES
# --------------------------------------------------

if FEATURE_COL in unified.columns:
    feature_records = []

    for _, row in unified.iterrows():
        text = clean_value(row[FEATURE_COL])

        if not text:
            continue

        features = [f.strip() for f in text.split("|") if f.strip()]

        for feature in features:
            feature_records.append(
                {
                    "surah": row["surah"],
                    "ayah": row["ayah"],
                    "word_position_in_ayah": row["word_position_in_ayah"],
                    "normalized_word": row["normalized_word"],
                    "feature": feature,
                }
            )

    feature_dataset = pd.DataFrame(feature_records)

    if not feature_dataset.empty:
        feature_frequency = (
            feature_dataset.groupby("feature")
            .agg(
                occurrence_count=("feature", "size"),
                unique_surahs=("surah", "nunique"),
                unique_words=("normalized_word", "nunique"),
            )
            .reset_index()
        )

        feature_ayah_counts = (
            feature_dataset.groupby("feature")
            .apply(
                lambda x: x[["surah", "ayah"]].drop_duplicates().shape[0],
                include_groups=False,
            )
            .reset_index(name="unique_ayah_count")
        )

        feature_frequency = feature_frequency.merge(
            feature_ayah_counts, on="feature", how="left"
        )

        feature_frequency = feature_frequency.sort_values(
            "occurrence_count", ascending=False
        )

        feature_frequency.to_csv(
            DATA / "unified_grammatical_feature_frequencies.csv", index=False
        )

        feature_dataset.to_csv(
            DATA / "unified_grammatical_feature_occurrences.csv", index=False
        )

# --------------------------------------------------
# SAVE MASTER
# --------------------------------------------------

unified.to_csv(OUT_FILE, index=False)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("\nVALIDATION")
print("-" * 65)

checks = {
    "Master word count preserved": len(unified) == len(master),
    "Unique word positions": not unified.duplicated(KEYS).any(),
    "All positions aligned": len(unmatched) == 0,
    "114 surahs preserved": unified["surah"].nunique() == 114,
    "6236 ayahs preserved": len(unified[["surah", "ayah"]].drop_duplicates()) == 6236,
    "Root field available": ROOT_COL in unified.columns,
    "Lemma field available": LEMMA_COL in unified.columns,
    "POS field available": POS_COL in unified.columns,
    "Root occurrence count reconciles": len(root_occurrences)
    == int(has_text_value(unified[ROOT_COL]).sum()),
    "Lemma occurrence count reconciles": len(lemma_occurrences)
    == int(has_text_value(unified[LEMMA_COL]).sum()),
}

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {name}")

if not all(checks.values()):
    raise ValueError("Validation failure.")

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\nSUMMARY")
print("-" * 65)

print("Unified word records:", len(unified))
print("Surahs:", unified["surah"].nunique())
print("Ayahs:", len(unified[["surah", "ayah"]].drop_duplicates()))
print("Unique roots:", len(root_frequency))
print("Unique lemmas:", len(lemma_frequency))
print("POS categories:", len(pos_frequency))

print("\nTOP 20 ROOTS")
print(root_frequency.head(20).to_string(index=False))

print("\nTOP 20 LEMMAS")
print(lemma_frequency.head(20).to_string(index=False))

print("\nPOS FREQUENCIES")
print(pos_frequency.to_string(index=False))

print("\nOUTPUT:")
print(OUT_FILE)

print("\nBUILD COMPLETE")
print("=" * 65)
