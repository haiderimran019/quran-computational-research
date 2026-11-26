import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SOURCES = [
    ROOT / "data/raw/quran-uthmani.txt",
    ROOT / "data/raw/quranic-corpus-morphology-0.4.txt",
]


def inspect_source(path):
    print("\n" + "=" * 75)
    print(f"SOURCE: {path.name}")
    print("=" * 75)

    raw = path.read_bytes()

    print(f"File size: {len(raw):,} bytes")

    text = raw.decode("utf-8-sig")

    print(f"Total lines: {len(text.splitlines()):,}")
    print(f"Total characters: {len(text):,}")

    categories = Counter()
    characters = Counter()
    names = {}

    for char in text:
        category = unicodedata.category(char)
        categories[category] += 1
        characters[char] += 1

        if char not in names:
            names[char] = unicodedata.name(char, "UNNAMED")

    print("\nUNICODE CATEGORY COUNTS")
    print("-" * 75)

    for category, count in categories.most_common():
        print(f"{category:8} {count:12,}")

    print("\nCHARACTER FREQUENCIES")
    print("-" * 75)

    for char, count in characters.most_common():
        codepoint = f"U+{ord(char):04X}"
        print(f"{codepoint:12} {char!r:12} {count:12,} {names[char]}")


def main():
    for path in SOURCES:
        if not path.exists():
            print(f"ERROR: Missing source: {path}")
            continue

        inspect_source(path)

    print("\nCENSUS COMPLETE")


if __name__ == "__main__":
    main()
