import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"
WORD_FILE = ROOT / "data" / "processed" / "master_word_dataset.csv"

OUTPUT_DIR = ROOT / "data" / "processed"

EXPECTED_WORDS = 77881

SOURCE_NAME = "Quranic Arabic Corpus"
SOURCE_VERSION = "0.4"
SOURCE_URL = "http://corpus.quran.com"

LOCATION_PATTERN = re.compile(r"^\((\d+):(\d+):(\d+):(\d+)\)$")


# ============================================================
# PARSE FEATURE STRINGS
# ============================================================


def parse_features(raw_features):

    parts = [part.strip() for part in raw_features.split("|") if part.strip()]

    parsed = {
        "lemma": "",
        "root": "",
        "pos": "",
        "morphological_features": [],
        "segment_type": "",
    }

    for part in parts:
        if part == "PREFIX":
            parsed["segment_type"] = "PREFIX"

        elif part == "STEM":
            parsed["segment_type"] = "STEM"

        elif part == "SUFFIX":
            parsed["segment_type"] = "SUFFIX"

        elif part.startswith("LEM:"):
            parsed["lemma"] = part[4:]

        elif part.startswith("ROOT:"):
            parsed["root"] = part[5:]

        elif part.startswith("POS:"):
            parsed["pos"] = part[4:]

        elif ":" not in part:
            parsed["morphological_features"].append(part)

        else:
            parsed["morphological_features"].append(part)

    return parsed


# ============================================================
# LOAD MORPHOLOGICAL SOURCE
# ============================================================


def load_morphology():

    print("\nLOADING MORPHOLOGICAL SOURCE")
    print("-" * 60)

    if not RAW_FILE.exists():
        raise FileNotFoundError(RAW_FILE)

    records = []
    malformed_lines = []

    with RAW_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.rstrip("\n\r")

            if not line.strip():
                continue

            if line.lstrip().startswith("#"):
                continue

            if line.startswith("LOCATION"):
                continue

            fields = line.split(None, 3)

            if len(fields) != 4:
                malformed_lines.append({"line_number": line_number, "raw_line": line})
                continue

            location, form, tag, raw_features = fields

            match = LOCATION_PATTERN.match(location)

            if not match:
                malformed_lines.append({"line_number": line_number, "raw_line": line})
                continue

            surah, ayah, word_position, segment_position = map(int, match.groups())

            parsed = parse_features(raw_features)

            # Corpus tag is the segment-level category.
            # POS from STEM features is the word-level POS.
            pos = parsed["pos"]

            if not pos and parsed["segment_type"] == "STEM":
                pos = tag

            records.append(
                {
                    "surah": surah,
                    "ayah": ayah,
                    "word_position_in_ayah": word_position,
                    "segment_position": segment_position,
                    "location": location,
                    "segment_form": form,
                    "segment_tag": tag,
                    "segment_type": parsed["segment_type"],
                    "pos": pos,
                    "lemma": parsed["lemma"],
                    "root": parsed["root"],
                    "morphological_features": parsed["morphological_features"],
                    "morphological_features_text": "|".join(
                        parsed["morphological_features"]
                    ),
                    "raw_features": raw_features,
                }
            )

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("No morphological records were successfully parsed.")

    print("Parsed segments:", len(df))
    print("Malformed lines:", len(malformed_lines))
    print("Surahs:", df["surah"].nunique())
    print("Unique ayah locations:", df[["surah", "ayah"]].drop_duplicates().shape[0])
    print(
        "Unique word locations:",
        df[["surah", "ayah", "word_position_in_ayah"]].drop_duplicates().shape[0],
    )

    if malformed_lines:
        pd.DataFrame(malformed_lines).to_csv(
            OUTPUT_DIR / "morphology_malformed_lines.csv", index=False, encoding="utf-8"
        )

    df = df.sort_values(
        ["surah", "ayah", "word_position_in_ayah", "segment_position"]
    ).reset_index(drop=True)

    return df


# ============================================================
# BUILD SEGMENT DATASET
# ============================================================


def build_segment_dataset(morphology_df):

    print("\nBUILDING SEGMENT DATASET")
    print("-" * 60)

    result = morphology_df.copy()

    result["morphological_features"] = result["morphological_features"].apply(
        lambda values: "|".join(values)
    )

    result.to_csv(OUTPUT_DIR / "morphology_segments.csv", index=False, encoding="utf-8")

    print("Segment records:", len(result))

    return result


# ============================================================
# AGGREGATE SEGMENTS INTO WORD-LEVEL ANNOTATIONS
# ============================================================


def build_word_morphology(morphology_df):

    print("\nBUILDING WORD-LEVEL MORPHOLOGY")
    print("-" * 60)

    records = []

    grouping = ["surah", "ayah", "word_position_in_ayah"]

    for key, group in morphology_df.groupby(grouping, sort=False):
        surah, ayah, word_position = key

        group = group.sort_values("segment_position")

        prefix_forms = group.loc[
            group["segment_type"] == "PREFIX", "segment_form"
        ].tolist()

        stem_forms = group.loc[group["segment_type"] == "STEM", "segment_form"].tolist()

        suffix_forms = group.loc[
            group["segment_type"] == "SUFFIX", "segment_form"
        ].tolist()

        lemmas = sorted(set(value for value in group["lemma"] if value))

        roots = sorted(set(value for value in group["root"] if value))

        pos_values = sorted(set(value for value in group["pos"] if value))

        grammatical_features = sorted(
            set(
                feature
                for features in group["morphological_features"]
                for feature in features
            )
        )

        records.append(
            {
                "surah": surah,
                "ayah": ayah,
                "word_position_in_ayah": word_position,
                "morphology_segment_count": len(group),
                "morphology_segment_forms": "|".join(group["segment_form"].tolist()),
                "prefix_forms": "|".join(prefix_forms),
                "stem_forms": "|".join(stem_forms),
                "suffix_forms": "|".join(suffix_forms),
                "lemma": "|".join(lemmas),
                "root": "|".join(roots),
                "part_of_speech": "|".join(pos_values),
                "grammatical_features": "|".join(grammatical_features),
                "segment_tags": "|".join(group["segment_tag"].tolist()),
                "raw_morphology_analysis": " || ".join(group["raw_features"].tolist()),
                "has_prefix": bool(prefix_forms),
                "has_stem": bool(stem_forms),
                "has_suffix": bool(suffix_forms),
                "has_root_annotation": bool(roots),
                "has_lemma_annotation": bool(lemmas),
                "has_pos_annotation": bool(pos_values),
                "has_multiple_roots": len(roots) > 1,
                "has_multiple_lemmas": len(lemmas) > 1,
                "has_multiple_pos_tags": len(pos_values) > 1,
            }
        )

    result = pd.DataFrame(records)

    result.to_csv(OUTPUT_DIR / "morphology_by_word.csv", index=False, encoding="utf-8")

    print("Morphological word records:", len(result))

    return result


# ============================================================
# ALIGN WITH MASTER WORD DATASET
# ============================================================


def align_with_master_words(master_words, word_morphology):

    print("\nALIGNING WITH MASTER WORD DATASET")
    print("-" * 60)

    keys = ["surah", "ayah", "word_position_in_ayah"]

    merged = master_words.merge(
        word_morphology, on=keys, how="left", validate="one_to_one", indicator=True
    )

    merged["has_morphology_annotation"] = merged["_merge"] == "both"

    unmatched_master = merged[merged["_merge"] == "left_only"].copy()

    matched_master = merged[merged["_merge"] == "both"].copy()

    morphology_keys = word_morphology[keys].drop_duplicates()

    reverse_check = morphology_keys.merge(
        master_words[keys].drop_duplicates(), on=keys, how="left", indicator=True
    )

    unmatched_morphology = reverse_check[reverse_check["_merge"] == "left_only"].copy()

    merged = merged.drop(columns=["_merge"])

    merged.to_csv(
        OUTPUT_DIR / "morphology_word_dataset.csv", index=False, encoding="utf-8"
    )

    unmatched_master.to_csv(
        OUTPUT_DIR / "morphology_unmatched_master_words.csv",
        index=False,
        encoding="utf-8",
    )

    unmatched_morphology.to_csv(
        OUTPUT_DIR / "morphology_unmatched_source_words.csv",
        index=False,
        encoding="utf-8",
    )

    total = len(master_words)
    matched = len(matched_master)

    coverage = matched / total * 100 if total else 0

    print("Master word occurrences:", total)
    print("Matched occurrences:", matched)
    print("Unmatched master words:", len(unmatched_master))
    print("Unmatched source words:", len(unmatched_morphology))
    print(f"Morphology coverage: {coverage:.4f}%")

    return merged, matched, coverage


# ============================================================
# ROOT FREQUENCIES
# ============================================================


def build_root_frequencies(word_morphology):

    print("\nBUILDING ROOT FREQUENCIES")
    print("-" * 60)

    rows = []

    for _, row in word_morphology.iterrows():
        roots = [value for value in str(row["root"]).split("|") if value]

        for root in roots:
            rows.append(
                {
                    "root": root,
                    "surah": row["surah"],
                    "ayah": row["ayah"],
                    "word_position_in_ayah": row["word_position_in_ayah"],
                    "lemma": row["lemma"],
                }
            )

    root_occurrences = pd.DataFrame(rows)

    if root_occurrences.empty:
        print("No root annotations found.")
        return root_occurrences

    frequencies = (
        root_occurrences.groupby("root")
        .agg(
            occurrence_count=("root", "size"),
            unique_ayah_count=("ayah", "nunique"),
            unique_surah_count=("surah", "nunique"),
            unique_lemmas=("lemma", "nunique"),
        )
        .reset_index()
    )

    frequencies = frequencies.sort_values("occurrence_count", ascending=False)

    frequencies.to_csv(OUTPUT_DIR / "word_roots.csv", index=False, encoding="utf-8")

    root_occurrences.to_csv(
        OUTPUT_DIR / "root_occurrences.csv", index=False, encoding="utf-8"
    )

    print("Unique annotated roots:", len(frequencies))
    print("Root occurrence records:", len(root_occurrences))

    return frequencies


# ============================================================
# LEMMA FREQUENCIES
# ============================================================


def build_lemma_frequencies(word_morphology):

    print("\nBUILDING LEMMA FREQUENCIES")
    print("-" * 60)

    rows = []

    for _, row in word_morphology.iterrows():
        lemmas = [value for value in str(row["lemma"]).split("|") if value]

        roots = [value for value in str(row["root"]).split("|") if value]

        for lemma in lemmas:
            rows.append(
                {
                    "lemma": lemma,
                    "root": "|".join(roots),
                    "surah": row["surah"],
                    "ayah": row["ayah"],
                    "word_position_in_ayah": row["word_position_in_ayah"],
                }
            )

    occurrences = pd.DataFrame(rows)

    if occurrences.empty:
        print("No lemma annotations found.")
        return occurrences

    frequencies = (
        occurrences.groupby("lemma")
        .agg(
            occurrence_count=("lemma", "size"),
            unique_ayah_count=("ayah", "nunique"),
            unique_surah_count=("surah", "nunique"),
            roots=(
                "root",
                lambda x: "|".join(
                    sorted(
                        set(root for value in x for root in value.split("|") if root)
                    )
                ),
            ),
        )
        .reset_index()
    )

    frequencies = frequencies.sort_values("occurrence_count", ascending=False)

    frequencies.to_csv(OUTPUT_DIR / "word_lemmas.csv", index=False, encoding="utf-8")

    occurrences.to_csv(
        OUTPUT_DIR / "lemma_occurrences.csv", index=False, encoding="utf-8"
    )

    print("Unique annotated lemmas:", len(frequencies))
    print("Lemma occurrence records:", len(occurrences))

    return frequencies


# ============================================================
# PART OF SPEECH FREQUENCIES
# ============================================================


def build_pos_frequencies(word_morphology):

    print("\nBUILDING PART-OF-SPEECH FREQUENCIES")
    print("-" * 60)

    rows = []

    for _, row in word_morphology.iterrows():
        tags = [value for value in str(row["part_of_speech"]).split("|") if value]

        for tag in tags:
            rows.append(
                {
                    "part_of_speech": tag,
                    "surah": row["surah"],
                    "ayah": row["ayah"],
                    "word_position_in_ayah": row["word_position_in_ayah"],
                }
            )

    occurrences = pd.DataFrame(rows)

    if occurrences.empty:
        print("No POS annotations found.")
        return occurrences

    frequencies = (
        occurrences.groupby("part_of_speech")
        .agg(
            occurrence_count=("part_of_speech", "size"),
            unique_ayah_count=("ayah", "nunique"),
            unique_surah_count=("surah", "nunique"),
        )
        .reset_index()
    )

    frequencies = frequencies.sort_values("occurrence_count", ascending=False)

    frequencies.to_csv(
        OUTPUT_DIR / "part_of_speech_frequencies.csv", index=False, encoding="utf-8"
    )

    print("POS categories:", len(frequencies))

    return frequencies


# ============================================================
# GRAMMATICAL FEATURE FREQUENCIES
# ============================================================


def build_grammatical_feature_frequencies(word_morphology):

    print("\nBUILDING GRAMMATICAL FEATURE FREQUENCIES")
    print("-" * 60)

    counter = Counter()

    for features in word_morphology["grammatical_features"].fillna(""):
        for feature in features.split("|"):
            if feature:
                counter[feature] += 1

    result = pd.DataFrame(
        [
            {"grammatical_feature": feature, "occurrence_count": count}
            for feature, count in counter.items()
        ]
    )

    if not result.empty:
        result = result.sort_values("occurrence_count", ascending=False)

    result.to_csv(
        OUTPUT_DIR / "grammatical_feature_frequencies.csv",
        index=False,
        encoding="utf-8",
    )

    print("Unique grammatical features:", len(result))

    return result


# ============================================================
# SOURCE METADATA
# ============================================================


def save_source_metadata(morphology_df, master_words, matched, coverage):

    metadata = {
        "source_name": SOURCE_NAME,
        "source_version": SOURCE_VERSION,
        "source_url": SOURCE_URL,
        "source_file": RAW_FILE.name,
        "source_copyright": "Copyright (C) 2011 Kais Dukes",
        "source_license": "GNU General Public License",
        "source_file_modified": False,
        "download_or_import_date": date.today().isoformat(),
        "annotation_unit": "Morphological segment",
        "location_format": "(surah:ayah:word:segment)",
        "parsed_segment_count": len(morphology_df),
        "master_word_occurrences": len(master_words),
        "matched_word_occurrences": matched,
        "morphology_coverage_percent": round(coverage, 6),
        "alignment_method": (
            "Exact alignment using surah, ayah and word position within ayah"
        ),
        "notes": (
            "Derived datasets preserve source attribution. "
            "The original downloaded source must remain unchanged. "
            "Check the source license before redistributing "
            "derived or combined datasets."
        ),
    }

    output = OUTPUT_DIR / "morphology_source_metadata.json"

    with output.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=4)

    print("\nSOURCE METADATA SAVED:")
    print(output)


# ============================================================
# FINAL VALIDATION
# ============================================================


def validate(morphology_df, master_words, word_morphology, merged, matched, coverage):

    print("\nFINAL VALIDATION")
    print("=" * 60)

    checks = {
        "Source segments parsed": len(morphology_df) > 0,
        "Master word count correct": (len(master_words) == EXPECTED_WORDS),
        "Word morphology has unique locations": (
            not word_morphology.duplicated(
                ["surah", "ayah", "word_position_in_ayah"]
            ).any()
        ),
        "Merged rows preserved": (len(merged) == EXPECTED_WORDS),
        "No duplicate master word positions": (
            not merged.duplicated(["surah", "ayah", "word_position_in_ayah"]).any()
        ),
        "Matched count is valid": (0 <= matched <= EXPECTED_WORDS),
        "Coverage is valid": (0 <= coverage <= 100),
        "Source locations valid": (
            morphology_df["surah"].between(1, 114).all()
            and morphology_df["ayah"].ge(1).all()
            and morphology_df["word_position_in_ayah"].ge(1).all()
            and morphology_df["segment_position"].ge(1).all()
        ),
    }

    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not all(checks.values()):
        raise ValueError("Morphology dataset validation failed.")

    print("\nALL VALIDATION CHECKS PASSED.")


# ============================================================
# MAIN
# ============================================================


def main():

    print("QURAN MORPHOLOGY DATASET BUILDER")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load master word data.
    master_words = pd.read_csv(WORD_FILE)

    # Load original morphological annotations.
    morphology_df = load_morphology()

    # Preserve segment-level data.
    build_segment_dataset(morphology_df)

    # Aggregate segments into word-level records.
    word_morphology = build_word_morphology(morphology_df)

    # Align with the master word dataset.
    merged, matched, coverage = align_with_master_words(master_words, word_morphology)

    # Build linguistic reference datasets.
    build_root_frequencies(word_morphology)

    build_lemma_frequencies(word_morphology)

    build_pos_frequencies(word_morphology)

    build_grammatical_feature_frequencies(word_morphology)

    # Save provenance information.
    save_source_metadata(morphology_df, master_words, matched, coverage)

    # Validate.
    validate(morphology_df, master_words, word_morphology, merged, matched, coverage)

    print("\nMORPHOLOGY DATASET BUILD COMPLETE.")
    print("=" * 60)

    print("Master word occurrences:", len(master_words))
    print("Morphological segments:", len(morphology_df))
    print("Annotated word locations:", len(word_morphology))
    print("Matched word occurrences:", matched)
    print(f"Morphology coverage: {coverage:.4f}%")


if __name__ == "__main__":
    main()
