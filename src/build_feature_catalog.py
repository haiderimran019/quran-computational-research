"""Generate machine-readable and human-readable dataset catalogs."""

import csv
import hashlib
import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CATALOG_JSON = ROOT / "docs" / "feature_catalog.json"
CATALOG_MARKDOWN = ROOT / "docs" / "feature_catalog.md"
DATASET_ROOTS = [
    ROOT / "data" / "raw",
    ROOT / "data" / "processed",
    ROOT / "data" / "validated",
    ROOT / "results",
]
SOURCE_ROOTS = [ROOT / "src", ROOT / "tests"]

CURATED_COLUMNS = {
    "surah": "Canonical surah number (1 through 114).",
    "ayah": "Canonical ayah number within the surah.",
    "word_position_in_ayah": (
        "One-based position among whitespace tokens containing at least one "
        "Unicode letter (category Lo), within the ayah."
    ),
    "raw_whitespace_word_position": (
        "One-based position among all raw whitespace-delimited tokens, including "
        "tokens without a Unicode letter."
    ),
    "word_position": (
        "Legacy alias for raw_whitespace_word_position; use "
        "word_position_in_ayah for canonical joins."
    ),
    "word_letter_position": "One-based Unicode-letter position within the word token.",
    "ayah_letter_position": "One-based Unicode-letter position within the ayah.",
    "surah_letter_position": "One-based Unicode-letter position within the surah.",
    "letter_count": "Number of Unicode letter-category Lo occurrences in the ayah.",
    "word_count": (
        "Legacy raw whitespace-token count in master_ayah_dataset.csv; this is "
        "not the count of master_word_dataset.csv occurrences."
    ),
    "raw_whitespace_token_count": (
        "Number of raw whitespace-delimited tokens before filtering tokens with "
        "no Unicode letter."
    ),
    "letter_bearing_word_count": (
        "Number of master word occurrences containing at least one Unicode "
        "letter-category Lo character."
    ),
    "cleaned_word_count": (
        "Number of letter-bearing master word occurrences represented in the ayah."
    ),
    "morphology_annotation_coverage": (
        "Strict one-to-one morphology annotated word occurrences divided by "
        "master letter-bearing word occurrences."
    ),
}

DATASET_COLUMN_OVERRIDES = {
    "master_ayah_dataset.csv": {
        "average_letters_per_word": (
            "Legacy ratio using the raw whitespace-token count denominator; "
            "not a letter-bearing-word average."
        ),
        "average_letters_per_letter_bearing_word": (
            "Letter count divided by letter_bearing_word_count."
        ),
    },
    "master_letter_dataset.csv": {
        "word_position_in_ayah": (
            "Canonical one-based letter-bearing token position; joins to "
            "master_word_dataset.word_position_in_ayah."
        ),
        "raw_whitespace_word_position": (
            "Original one-based whitespace-token position before letter filtering."
        ),
        "word_position": (
            "Compatibility alias of raw_whitespace_word_position; do not use "
            "as the canonical word occurrence join key."
        ),
    },
    "advanced_ayah_features.csv": {
        "word_count": (
            "Letter-bearing word occurrence count; equals cleaned_word_count. "
            "The separate raw_whitespace_token_count retains unfiltered source "
            "whitespace tokens."
        ),
        "letters_per_word": "Ayah letter_count divided by letter-bearing word_count.",
        "letter_count_per_word": "Ayah letter_count divided by letter-bearing word_count.",
        "word_count_per_letter": "Letter-bearing word_count divided by ayah letter_count.",
        "average_letters_per_word": (
            "Legacy raw whitespace-token denominator from the source ayah table; "
            "use letters_per_word for a letter-bearing-word denominator."
        ),
    },
    "master_surah_dataset.csv": {
        "total_words": "Sum of legacy raw whitespace-token counts over ayahs.",
        "mean_words": "Mean raw whitespace-token count per ayah.",
        "median_words": "Median raw whitespace-token count per ayah.",
        "std_words": "Standard deviation of raw whitespace-token counts per ayah.",
        "min_words": "Minimum raw whitespace-token count among ayahs.",
        "max_words": "Maximum raw whitespace-token count among ayahs.",
        "mean_letters_per_word": (
            "Total letters divided by total raw whitespace-token count; legacy "
            "denominator, not letter-bearing word occurrences."
        ),
    },
    "ayah_length_statistics.csv": {
        "word_count": "Raw whitespace-delimited token count per ayah.",
    },
    "long_cluster_letter_differences.csv": {
        "Unnamed: 0": "Letter glyph used as the row identifier; exported without a header.",
    },
    "surah_numeric_spearman_matrix.csv": {
        "Unnamed: 0": (
            "Feature name identifying the correlation-matrix row; exported "
            "without a header."
        ),
    },
}

DATASET_KEY_OVERRIDES = {
    "grammatical_feature_frequencies.csv": ["grammatical_feature"],
    "part_of_speech_frequencies.csv": ["part_of_speech"],
    "lemma_occurrences.csv": [
        "surah",
        "ayah",
        "word_position_in_ayah",
        "lemma",
    ],
    "root_occurrences.csv": ["surah", "ayah", "word_position_in_ayah", "root"],
    "unified_lemma_by_surah.csv": ["lemma", "surah"],
    "unified_pos_by_surah.csv": ["part_of_speech", "surah"],
    "unified_pos_frequencies.csv": ["part_of_speech"],
    "word_adjacency_pairs.csv": ["preceding_word", "following_word"],
    "word_cooccurrence_pairs.csv": ["word_a", "word_b"],
    "word_pair_surah_distribution.csv": ["word_a", "word_b", "surah"],
    "word_surah_distribution.csv": ["normalized_word", "surah"],
    "ayah_feature_arithmetic.csv": ["surah", "ayah", "feature"],
    "ayah_position_pairwise_tests.csv": ["measurement", "group_1", "group_2"],
    "ayah_position_summary.csv": ["position_group"],
    "cross_scale_feature_inventory.csv": ["dataset_name"],
    "global_numerical_totals.csv": ["metric"],
    "global_sequential_trend_tests.csv": ["sample", "measure"],
    "morphology_pos_quality_statistics.csv": ["part_of_speech"],
    "morphology_alignment_audit.csv": ["morphology_alignment_status"],
    "morphology_quality_coverage.csv": ["field"],
    "morphology_quality_summary.csv": ["metric"],
    "root_coverage_bias_tests.csv": ["test"],
    "root_coverage_by_frequency_group.csv": ["frequency_group"],
    "root_coverage_by_pos.csv": ["POS_labels"],
    "root_coverage_by_word_length.csv": ["word_length"],
    "root_coverage_word_type_categories.csv": ["coverage_category"],
    "surah_number_properties.csv": ["surah_number"],
    "surah_numeric_spearman_matrix.csv": ["Unnamed: 0"],
    "long_cluster_letter_differences.csv": ["Unnamed: 0"],
    "unified_root_by_surah.csv": ["root", "surah"],
    "surah_remainder_distributions.csv": ["feature", "divisor", "remainder"],
    "ayah_three_length_sequences.csv": ["surah", "starting_ayah"],
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def csv_shape(path):
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        try:
            columns = next(reader)
        except StopIteration:
            return [], 0, []
        rows = sum(1 for _ in reader)
    empty_headers = [
        f"Unnamed: {index}" for index, name in enumerate(columns) if not name
    ]
    normalized_columns = [
        name if name else f"Unnamed: {index}"
        for index, name in enumerate(columns)
    ]
    return normalized_columns, rows, empty_headers


def _scripts():
    return {
        path: path.read_text(encoding="utf-8", errors="replace")
        for root in SOURCE_ROOTS
        for path in root.rglob("*.py")
        if "__pycache__" not in path.parts
    }


def _manifest_for(dataset_path):
    candidates = [
        dataset_path.with_name(f"{dataset_path.stem}.manifest.json"),
        dataset_path.with_name(f"{dataset_path.stem}_manifest.json"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _builder_candidates(dataset_path, scripts, manifest):
    if manifest:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        declared = payload.get("builder")
        if declared:
            matches = [
                path for path in scripts if path.name == Path(declared).name
            ]
            return matches, payload
        else:
            return [], payload

    matches = []
    for path, text in scripts.items():
        if dataset_path.name not in text:
            continue
        is_output = any(
            dataset_path.name in line
            and (
                re.search(r"\b\w*OUTPUT\w*\s*=", line, flags=re.IGNORECASE)
                or re.search(r"\b\w*FREQUENCY\w*\s*=", line, flags=re.IGNORECASE)
                or ".to_csv(" in line
            )
            for line in text.splitlines()
        )
        if is_output:
            matches.append(path)
    return matches, {}


def _source_datasets(
    builder_paths, scripts, dataset_path, manifest_payload, known_sources
):
    declared = manifest_payload.get("input_files", [])
    if manifest_payload.get("source_file"):
        declared = [
            *declared,
            {
                "path": manifest_payload["source_file"],
                "sha256": manifest_payload.get("source_sha256"),
            },
        ]
    sources = []
    for item in declared:
        relative = item.get("path") if isinstance(item, dict) else item
        if relative:
            sources.append(str(relative))

    if not sources:
        known_by_name = {}
        for path in known_sources:
            known_by_name.setdefault(path.name, []).append(path)
        for builder in builder_paths:
            text = scripts[builder]
            basenames = set(
                re.findall(r"""["']([^"']+\.(?:csv|txt|json))["']""", text)
            )
            for basename in sorted(basenames):
                name = Path(basename).name
                containing_lines = [
                    line
                    for line in text.splitlines()
                    if basename in line
                ]
                if containing_lines and all(
                    re.search(
                        r"\b\w*(?:OUTPUT|FREQUENCY)\w*\s*=",
                        line,
                        flags=re.IGNORECASE,
                    )
                    for line in containing_lines
                ):
                    continue
                for source in known_by_name.get(name, []):
                    if source != dataset_path:
                        sources.append(str(source.relative_to(ROOT)))
    return sorted(set(sources))


def _related_scripts(dataset_path, scripts, kind):
    if kind == "audit":
        paths = [
            path
            for path in scripts
            if (path.parent.name == "audit" or path.name.startswith("audit_"))
            and dataset_path.name in scripts[path]
        ]
    else:
        paths = [
            path
            for path in scripts
            if path.parent.name == "tests"
            and (
                dataset_path.name in scripts[path]
                or dataset_path.stem.replace("_features", "") in path.stem
            )
        ]
    return sorted(str(path.relative_to(ROOT)) for path in paths)


def _infer_definition(column, dataset_name):
    override = DATASET_COLUMN_OVERRIDES.get(dataset_name, {}).get(column)
    if override:
        return override, "curated"
    if column in CURATED_COLUMNS:
        return CURATED_COLUMNS[column], "curated"
    if column.startswith("is_") or column.startswith("has_"):
        return f"Boolean indicator for {column.removeprefix('is_').removeprefix('has_').replace('_', ' ')}.", "name-inferred"
    if column.endswith("_count") or column.endswith("_frequency"):
        return f"Count or frequency of {column.removesuffix('_count').removesuffix('_frequency').replace('_', ' ')}; confirm unit and denominator in its builder.", "name-inferred"
    if column.endswith("_rate") or column.endswith("_ratio") or column.endswith("_proportion"):
        return f"Normalized measure for {column.removesuffix('_rate').removesuffix('_ratio').removesuffix('_proportion').replace('_', ' ')}; denominator must be checked in the builder.", "name-inferred"
    if column.endswith("_p") or "p_value" in column or "permutation_p" in column:
        return "Statistical p-value; inferential assumptions and test family are documented by the analysis script.", "name-inferred"
    if column.endswith("_position") or "position_" in column:
        return f"Position coordinate: {column.replace('_', ' ')}; coordinate convention is dataset-specific.", "name-inferred"
    if column.startswith("Unnamed:"):
        return "Unlabeled serialized index column; likely an accidental index export.", "name-inferred"
    return (
        f"No curated definition is available for `{column}`. The column name and "
        "builder script are recorded, but this field needs a family-level definition "
        "before validated research use."
    ), "undocumented"


def _primary_key(path, columns, declared):
    if declared and all(column in columns for column in declared):
        key = declared
        data = pd.read_csv(path, usecols=key)
        verified = not data.isna().any().any() and not data.duplicated(key).any()
        return key, "manifest", bool(verified)
    if not declared:
        curated = DATASET_KEY_OVERRIDES.get(path.name, [])
        if curated and all(column in columns for column in curated):
            data = pd.read_csv(path, usecols=curated)
            verified = not data.isna().any().any() and not data.duplicated(curated).any()
            return curated, "catalog-curated-candidate", bool(verified)

    candidates = [
        ["surah", "ayah", "word_position_in_ayah", "word_letter_position"],
        ["surah", "ayah", "word_position_in_ayah", "segment_position"],
        ["surah", "ayah", "word_position_in_ayah", "feature"],
        ["surah", "ayah", "word_position_in_ayah", "grammatical_feature"],
        ["surah", "ayah", "ayah_letter_position"],
        ["feature", "detrending_degree"],
        ["feature", "block_size"],
        ["feature", "divisor"],
        ["feature", "surah"],
        ["feature", "sample"],
        ["feature", "method"],
        ["feature_1", "feature_2"],
        ["surah", "ayah", "letter"],
        ["surah", "ayah", "word_position_in_ayah", "letter"],
        ["surah", "ayah", "word", "first_position", "second_position"],
        ["surah", "ayah", "word", "first_position"],
        ["surah", "ayah", "word_position_in_ayah"],
        ["surah", "ayah", "word_position_in_ayah", "grammatical_feature"],
        ["surah", "ayah", "feature"],
        ["surah", "ayah", "letter"],
        ["surah", "ayah", "word"],
        ["surah", "ayah", "measurement"],
        ["surah", "ayah", "position_group"],
        ["surah", "ayah"],
        ["surah", "word_position_in_ayah"],
        ["surah", "letter"],
        ["surah", "measurement"],
        ["surah", "position_group"],
        ["surah", "word"],
        ["surah", "feature"],
        ["surah", "seed", "letter"],
        ["surah", "feature", "seed"],
        ["surah"],
        ["feature"],
        ["letter"],
        ["seed", "letter"],
        ["normalized_word"],
        ["root"],
        ["lemma"],
    ]
    viable = [
        candidate
        for candidate in candidates
        if all(column in columns for column in candidate)
    ]
    for candidate in viable:
        data = pd.read_csv(path, usecols=candidate)
        if not data.isna().any().any() and not data.duplicated(candidate).any():
            return candidate, "inferred-unique-candidate", True
    return (viable[0], "inferred-nonunique-candidate", False) if viable else (
        [],
        "not-declared",
        False,
    )


def _classify(
    relative_path, manifest_payload, audit_scripts, test_scripts, columns
):
    layer = relative_path.split("/", 1)[0]
    if layer == "data":
        layer = relative_path.split("/", 2)[1]
    if layer == "validated":
        status = (
            "validated-artifact"
            if manifest_payload and audit_scripts and test_scripts
            else "validation-incomplete"
        )
        research_class = "validated"
    elif layer == "results":
        status = "analysis-output; not a validated feature dataset"
        research_class = (
            "inferential"
            if any(
                "p_value" in column
                or "permutation_p" in column
                or column.endswith("_p")
                for column in columns
            )
            else "exploratory"
        )
    elif layer == "raw":
        status = "source input; immutable"
        research_class = "source"
    else:
        if manifest_payload and audit_scripts and test_scripts:
            status = "validated artifact stored in the processed layer"
            research_class = "validated"
        else:
            status = (
                "processed and audited"
                if audit_scripts
                else "processed legacy output; no matched dataset-specific audit"
            )
            research_class = "processed"
    return layer, status, research_class


def build_catalog():
    scripts = _scripts()
    all_csvs = sorted(
        path
        for root in DATASET_ROOTS
        for path in root.rglob("*.csv")
        if path.is_file()
    )
    known_sources = sorted(
        [
            path
            for root in [ROOT / "data", ROOT / "results"]
            for path in root.rglob("*")
            if path.is_file()
            and path.suffix.lower() in {".csv", ".txt", ".json"}
            and not path.name.endswith(".manifest.json")
        ]
    )
    records = []
    for path in all_csvs:
        relative = str(path.relative_to(ROOT))
        columns, row_count, empty_header_columns = csv_shape(path)
        manifest_path = _manifest_for(path)
        builder_paths, manifest_payload = _builder_candidates(
            path, scripts, manifest_path
        )
        declared_key = (
            manifest_payload.get("key_columns")
            or manifest_payload.get("keys")
            or []
        )
        primary_key, primary_key_source, primary_key_unique = _primary_key(
            path, columns, declared_key
        )
        audit_scripts = _related_scripts(path, scripts, "audit")
        test_scripts = _related_scripts(path, scripts, "test")
        layer, status, research_class = _classify(
            relative, manifest_payload, audit_scripts, test_scripts, columns
        )
        manifest_columns = manifest_payload.get("columns", {})
        sample = pd.read_csv(path, nrows=1000)
        column_definitions = {}
        for column in columns:
            declared = manifest_columns.get(column, {})
            if isinstance(declared, str):
                description = declared
                definition_source = "manifest"
            elif declared.get("description"):
                description = declared["description"]
                definition_source = "manifest"
            else:
                description, definition_source = _infer_definition(
                    column, path.name
                )
            dtype = str(sample[column].dtype) if column in sample else "unknown"
            column_definitions[column] = {
                "dtype": dtype,
                "definition": description,
                "definition_source": definition_source,
            }

        builders = [str(candidate.relative_to(ROOT)) for candidate in builder_paths]
        source_datasets = _source_datasets(
            builder_paths, scripts, path, manifest_payload, known_sources
        )
        limitations = manifest_payload.get(
            "limitations",
            manifest_payload.get(
                "provenance_policy",
                "No dataset-specific limitations statement was found in a manifest; "
                "inspect the builder and related documentation before use.",
            ),
        )
        records.append(
            {
                "file_type": "csv",
                "dataset_name": path.name,
                "file_path": relative,
                "dataset_layer": layer,
                "primary_key": primary_key,
                "primary_key_source": primary_key_source,
                "primary_key_unique": primary_key_unique,
                "row_count": row_count,
                "column_count": len(columns),
                "empty_header_columns": empty_header_columns,
                "sha256": sha256(path),
                "column_definitions": column_definitions,
                "source_datasets": source_datasets,
                "builder_scripts": builders,
                "audit_scripts": audit_scripts,
                "test_coverage": test_scripts,
                "validation_status": status,
                "provenance": {
                    "manifest": (
                        str(manifest_path.relative_to(ROOT)) if manifest_path else None
                    ),
                    "manifest_provenance": limitations,
                },
                "limitations": limitations,
                "research_class": research_class,
                "undocumented_columns": [
                    column
                    for column, definition in column_definitions.items()
                    if definition["definition_source"] == "undocumented"
                ],
            }
        )
    for path in sorted((ROOT / "data" / "raw").rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS.txt":
            continue
        records.append(
            {
                "file_type": path.suffix.lstrip(".") or "source",
                "dataset_name": path.name,
                "file_path": str(path.relative_to(ROOT)),
                "dataset_layer": "raw",
                "primary_key": [],
                "primary_key_source": "not-applicable",
                "primary_key_unique": False,
                "row_count": None,
                "column_count": None,
                "empty_header_columns": [],
                "sha256": sha256(path),
                "column_definitions": {},
                "source_datasets": [],
                "builder_scripts": [],
                "audit_scripts": [],
                "test_coverage": [],
                "validation_status": "source input; immutable",
                "provenance": {
                    "manifest": None,
                    "manifest_provenance": (
                        "Original source input; see data/raw/SHA256SUMS.txt."
                    ),
                },
                "limitations": (
                    "Raw source preserved as provided; interpretation and "
                    "licensing details require source documentation."
                ),
                "research_class": "source",
                "undocumented_columns": [],
            }
        )
    records.sort(key=lambda record: record["file_path"])
    return records


def render_markdown(records):
    lines = [
        "# Project Feature and Dataset Catalog",
        "",
        "Generated by `src/build_feature_catalog.py`. CSV row and column counts,",
        "dtypes, checksums, and available column descriptions are collected from",
        "the current repository. A field marked `undocumented` is an explicit",
        "documentation gap, not an asserted semantic definition.",
        "Checksums describe the current working tree, including any local changes;",
        "this catalog is not a clean-release lockfile.",
        "",
        "## Summary",
        "",
        "| Layer | Datasets |",
        "| --- | ---: |",
    ]
    layers = sorted({record["dataset_layer"] for record in records})
    for layer in layers:
        lines.append(
            f"| `{layer}` | {sum(record['dataset_layer'] == layer for record in records)} |"
        )
    lines.extend(["", "## Datasets", ""])
    for record in records:
        lines.extend(
            [
                f"### `{record['dataset_name']}`",
                "",
                f"- **Path:** `{record['file_path']}`",
                f"- **Layer / class:** `{record['dataset_layer']}` / `{record['research_class']}`",
                "- **Rows × columns:** "
                + (
                    f"{record['row_count']:,} × {record['column_count']:,}"
                    if record["row_count"] is not None
                    else "Not tabular source"
                ),
                f"- **Primary key:** {', '.join(f'`{key}`' for key in record['primary_key']) or 'Not declared'}",
                f"- **Key declaration / uniqueness:** {record['primary_key_source']} / {record['primary_key_unique']}",
                f"- **Blank CSV headers:** {', '.join(f'`{name}`' for name in record['empty_header_columns']) or 'None'}",
                f"- **Validation:** {record['validation_status']}",
                f"- **Builder(s):** {', '.join(f'`{item}`' for item in record['builder_scripts']) or 'Not mapped'}",
                f"- **Audit(s):** {', '.join(f'`{item}`' for item in record['audit_scripts']) or 'Not mapped'}",
                f"- **Test coverage:** {', '.join(f'`{item}`' for item in record['test_coverage']) or 'Not mapped'}",
                f"- **Source datasets:** {', '.join(f'`{item}`' for item in record['source_datasets']) or 'Not discovered'}",
                f"- **Provenance / limitations:** {record['limitations']}",
                f"- **SHA-256:** `{record['sha256']}`",
                "",
                "| Column | Dtype | Definition | Status |",
                "| --- | --- | --- | --- |",
            ]
        )
        for column, definition in record["column_definitions"].items():
            text = definition["definition"].replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| `{column}` | `{definition['dtype']}` | {text} | "
                f"{definition['definition_source']} |"
            )
        if record["undocumented_columns"]:
            lines.extend(
                [
                    "",
                    "**Definition gaps:** "
                    + ", ".join(f"`{column}`" for column in record["undocumented_columns"]),
                ]
            )
        lines.append("")
    return "\n".join(lines).rstrip()


def main():
    records = build_catalog()
    CATALOG_JSON.write_text(
        json.dumps(
            {
                "catalog_version": 1,
                "generated_by": "src/build_feature_catalog.py",
                "snapshot_scope": (
                    "Checksums and metadata describe the current working tree, "
                    "including pre-existing local changes; this is not a clean "
                    "release lockfile."
                ),
                "dataset_count": len(records),
                "datasets": records,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    CATALOG_MARKDOWN.write_text(render_markdown(records) + "\n", encoding="utf-8")
    print(f"Cataloged {len(records)} CSV datasets.")
    print(f"Wrote {CATALOG_JSON.relative_to(ROOT)}")
    print(f"Wrote {CATALOG_MARKDOWN.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
