import unicodedata


def analyze_text(text):
    letters = 0
    diacritics = 0
    spaces = 0

    for character in text:
        category = unicodedata.category(character)

        if category.startswith("L"):
            letters += 1
        elif category.startswith("M"):
            diacritics += 1
        elif category == "Zs":
            spaces += 1

    return {"letters": letters, "diacritics": diacritics, "spaces": spaces}


texts = ["بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", "الْحَمْدُ لِلَّهِ"]

results = []

for text in texts:
    result = analyze_text(text)
    results.append(result)

print(results)
