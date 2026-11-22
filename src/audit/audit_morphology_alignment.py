from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"

EXPECTED = {
    "exact_1_to_1": (77425, 77425),
    "basmala_not_annotated_by_source": (448, 0),
    "source_token_combines_master_tokens": (8, 0),
}


def main():
    report = pd.read_csv(PROCESSED / "morphology_alignment_audit.csv")
    source_only = pd.read_csv(PROCESSED / "morphology_unmatched_source_words.csv")
    segments = pd.read_csv(PROCESSED / "morphology_segments.csv")
    word_morphology = pd.read_csv(PROCESSED / "morphology_by_word.csv")

    observed = {
        row.morphology_alignment_status: (
            int(row.master_word_count),
            int(row.matched_master_word_count),
        )
        for row in report.itertuples(index=False)
    }
    empty = segments[segments["is_empty_form"]]

    checks = {
        "Alignment classifications": observed == EXPECTED,
        "Unmatched source tokenization cases": len(source_only) == 4,
        "Empty-form annotation count": len(empty) == 208,
        "Empty forms are PRON suffixes": (
            empty["segment_type"].eq("SUFFIX").all()
            and empty["segment_tag"].eq("PRON").all()
        ),
        "Word-level empty forms preserved": (
            word_morphology["morphology_empty_form_segment_count"].sum() == 208
        ),
    }

    print("MORPHOLOGY ALIGNMENT AUDIT")
    print("=" * 65)
    print(report.to_string(index=False))
    print("\nUnmatched source words:", len(source_only))
    print("Empty-form annotations:", len(empty))
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not all(checks.values()):
        raise SystemExit("Morphology alignment audit failed.")


if __name__ == "__main__":
    main()
