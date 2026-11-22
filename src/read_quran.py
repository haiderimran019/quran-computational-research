from pathlib import Path

file_path = Path("data/raw/quran-uthmani.txt")

lines = file_path.read_text(encoding="utf-8").splitlines()

verses = []

for line in lines:
    if not line.strip():
        continue

    if line.startswith("#"):
        continue

    parts = line.split("|", 2)

    surah_number = int(parts[0])
    ayah_number = int(parts[1])
    arabic_text = parts[2]

    verse = {"surah": surah_number, "ayah": ayah_number, "text": arabic_text}

    verses.append(verse)

print("Total ayahs loaded:", len(verses))
print("First record:")
print(verses[0])

print("\nLast record:")
print(verses[-1])
