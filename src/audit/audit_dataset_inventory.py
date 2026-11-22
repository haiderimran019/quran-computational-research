import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def expected_checksums():
    checksums = {}
    for line in (RAW / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, relative_path = line.split(maxsplit=1)
        checksums[relative_path.strip()] = digest
    return checksums


def main():
    inventory = []
    checks = {}

    for path in sorted(PROCESSED.glob("*.csv")):
        dataframe = pd.read_csv(path)
        inventory.append((path.name, len(dataframe), len(dataframe.columns)))

    for relative_path, digest in expected_checksums().items():
        checks[f"Raw checksum: {relative_path}"] = sha256(ROOT / relative_path) == digest

    master_ayah = pd.read_csv(PROCESSED / "master_ayah_dataset.csv")
    master_word = pd.read_csv(PROCESSED / "master_word_dataset.csv")
    morphology_segments = pd.read_csv(PROCESSED / "morphology_segments.csv")
    morphology_words = pd.read_csv(PROCESSED / "morphology_word_dataset.csv")

    word_keys = ["surah", "ayah", "word_position_in_ayah"]
    checks.update(
        {
            "Master ayah count": len(master_ayah) == 6236,
            "Master word count": len(master_word) == 77881,
            "Master word locations unique": not master_word.duplicated(word_keys).any(),
            "Morphology segment count": len(morphology_segments) == 128219,
            "Merged morphology word count": len(morphology_words) == 77881,
            "Merged morphology locations unique": not morphology_words.duplicated(
                word_keys
            ).any(),
        }
    )

    print("DATASET INVENTORY AUDIT")
    print("=" * 65)
    print(f"Processed CSV files read: {len(inventory)}")
    for name, rows, columns in inventory:
        print(f"{name}: {rows:,} rows, {columns} columns")
    print()
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    if not all(checks.values()):
        raise SystemExit("Dataset inventory audit failed.")


if __name__ == "__main__":
    main()
