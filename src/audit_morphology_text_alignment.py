from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

MASTER_FILE = DATA / "master_word_dataset.csv"
MORPH_FILE = DATA / "morphology_word_dataset.csv"

print("MORPHOLOGY TEXT ALIGNMENT AUDIT")
print("=" * 60)

master = pd.read_csv(MASTER_FILE)
morph = pd.read_csv(MORPH_FILE)

# --------------------------------------------------
# VALIDATE INPUTS
# --------------------------------------------------

required_master = {
    "surah",
    "ayah",
    "word_position_in_ayah",
    "original_word",
    "normalized_word",
}

required_morph = {"surah", "ayah", "word_position_in_ayah"}

if not required_master.issubset(master.columns):
    raise ValueError("Required master word columns are missing.")

if not required_morph.issubset(morph.columns):
    raise ValueError("Required morphology word columns are missing.")

master["surah"] = master["surah"].astype(int)
master["ayah"] = master["ayah"].astype(int)
master["word_position_in_ayah"] = master["word_position_in_ayah"].astype(int)

morph["surah"] = morph["surah"].astype(int)
morph["ayah"] = morph["ayah"].astype(int)
morph["word_position_in_ayah"] = morph["word_position_in_ayah"].astype(int)

# --------------------------------------------------
# POSITIONAL ALIGNMENT AUDIT
# --------------------------------------------------

merged = master.merge(
    morph,
    on=["surah", "ayah", "word_position_in_ayah"],
    how="outer",
    indicator=True,
    suffixes=("_master", "_morph"),
)

matched = merged[merged["_merge"] == "both"].copy()
master_only = merged[merged["_merge"] == "left_only"].copy()
morph_only = merged[merged["_merge"] == "right_only"].copy()

print("\nPOSITIONAL ALIGNMENT")
print("-" * 60)

print("Master word records:", len(master))
print("Morphology word records:", len(morph))
print("Same-position matches:", len(matched))
print("Master-only positions:", len(master_only))
print("Morphology-only positions:", len(morph_only))

# --------------------------------------------------
# AYAH-LEVEL COMPARISON
# --------------------------------------------------

master_ayah = (
    master.groupby(["surah", "ayah"])
    .agg(master_words=("word_position_in_ayah", "max"))
    .reset_index()
)

morph_ayah = (
    morph.groupby(["surah", "ayah"])
    .agg(morph_words=("word_position_in_ayah", "max"))
    .reset_index()
)

ayah_comparison = master_ayah.merge(morph_ayah, on=["surah", "ayah"], how="outer")

ayah_comparison["master_words"] = ayah_comparison["master_words"].fillna(0).astype(int)

ayah_comparison["morph_words"] = ayah_comparison["morph_words"].fillna(0).astype(int)

ayah_comparison["word_count_difference"] = (
    ayah_comparison["master_words"] - ayah_comparison["morph_words"]
)

ayah_comparison["same_word_count"] = ayah_comparison["word_count_difference"] == 0

# --------------------------------------------------
# FIND AYAH COUNT DISCREPANCIES
# --------------------------------------------------

discrepancies = ayah_comparison[~ayah_comparison["same_word_count"]].copy()

print("\nAYAH WORD COUNT DISCREPANCIES")
print("-" * 60)

print("Ayahs with differing word counts:", len(discrepancies))

print(discrepancies.sort_values(["surah", "ayah"]).to_string(index=False))

# --------------------------------------------------
# FIRST AYAH / BASMALA INVESTIGATION
# --------------------------------------------------

first_ayah_comparison = ayah_comparison[ayah_comparison["ayah"] == 1].copy()

first_ayah_comparison["difference"] = (
    first_ayah_comparison["master_words"] - first_ayah_comparison["morph_words"]
)

print("\nFIRST AYAH WORD COUNT COMPARISON")
print("-" * 60)

print(
    first_ayah_comparison[
        ["surah", "master_words", "morph_words", "difference"]
    ].to_string(index=False)
)

# --------------------------------------------------
# SAVE REPORTS
# --------------------------------------------------

RESULTS.mkdir(exist_ok=True)

matched.to_csv(RESULTS / "morphology_positional_matches.csv", index=False)

master_only.to_csv(RESULTS / "morphology_master_only_positions.csv", index=False)

morph_only.to_csv(RESULTS / "morphology_source_only_positions.csv", index=False)

ayah_comparison.to_csv(
    RESULTS / "morphology_ayah_word_count_comparison.csv", index=False
)

discrepancies.to_csv(RESULTS / "morphology_ayah_count_discrepancies.csv", index=False)

first_ayah_comparison.to_csv(
    RESULTS / "morphology_first_ayah_comparison.csv", index=False
)

# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\nREPORTS SAVED")
print("-" * 60)

print("morphology_positional_matches.csv")
print("morphology_master_only_positions.csv")
print("morphology_source_only_positions.csv")
print("morphology_ayah_word_count_comparison.csv")
print("morphology_ayah_count_discrepancies.csv")
print("morphology_first_ayah_comparison.csv")

print("\nAUDIT COMPLETE")
print("=" * 60)
