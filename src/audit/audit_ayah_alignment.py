from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "data/raw/quran-uthmani.txt"
MASTER = ROOT / "data/processed/master_ayah_dataset.csv"


def load_source_coordinates():
    coordinates = []

    with SOURCE.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("|", 2)

            if len(parts) != 3:
                raise ValueError(f"Malformed source record at line {line_number}")

            surah, ayah = map(int, parts[:2])
            coordinates.append((surah, ayah))

    return coordinates


def main():
    print("AYAH ALIGNMENT AUDIT")
    print("=" * 65)

    source_coordinates = load_source_coordinates()
    master = pd.read_csv(MASTER)

    source_set = set(source_coordinates)
    master_coordinates = list(zip(master["surah"], master["ayah"]))
    master_set = set(master_coordinates)

    print(f"Source records: {len(source_coordinates):,}")
    print(f"Master records: {len(master):,}")

    print("\nDUPLICATE CHECK")
    print("-" * 65)

    print("Source duplicates:", len(source_coordinates) - len(source_set))

    print("Master duplicates:", len(master_coordinates) - len(master_set))

    print("\nALIGNMENT CHECK")
    print("-" * 65)

    source_only = sorted(source_set - master_set)
    master_only = sorted(master_set - source_set)

    print("Source-only coordinates:", len(source_only))
    print("Master-only coordinates:", len(master_only))

    print("\nSURAH COVERAGE")
    print("-" * 65)

    source_surahs = {s for s, a in source_set}
    master_surahs = set(master["surah"].unique())

    print("Source surahs:", len(source_surahs))
    print("Master surahs:", len(master_surahs))

    print("\nFINAL RESULT")
    print("=" * 65)

    passed = (
        len(source_coordinates) == 6236
        and len(master) == 6236
        and len(source_set) == 6236
        and len(master_set) == 6236
        and source_set == master_set
        and len(source_surahs) == 114
        and len(master_surahs) == 114
    )

    if passed:
        print("PASS: All ayah coordinates align.")
    else:
        print("FAIL: Alignment problems detected.")

    if source_only:
        print("Missing from master:", source_only[:20])

    if master_only:
        print("Missing from source:", master_only[:20])


if __name__ == "__main__":
    main()
