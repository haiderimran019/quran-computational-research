"""Shared helpers for the Qur'an Knowledge Graph (paths, Arabic normalising, saving).

Everything in src/kg runs in the separate environment .venv-embed (requirements-kg.txt).
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "kg"                  # downloads: never in git
PUBLIC = ROOT / "data" / "processed" / "kg"         # derived tables with no third-party text
PRIVATE = PUBLIC / "private"                        # tables that hold third-party text: never in git
RESULTS = ROOT / "results" / "kg"
DB = PRIVATE / "quran_kg.duckdb"                    # the graph itself, one SQL file

MODEL = RAW / "models/minilm"                       # language model, fetched by download.py
SEED = 20261220                                     # every random step uses this seed

# Marks to remove: vowels, Qur'anic signs, superscript alef, tatweel
_MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u08d3-\u08ff]")
_NOT_ARABIC = re.compile("[^\u0621-\u064a ]+")
_LETTERS = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ٲ": "ا", "ٳ": "ا",
    "ى": "ي", "ی": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه", "ک": "ك", "ہ": "ه", "ھ": "ه",
})


def norm(text: str) -> str:
    """Plain letters only: no vowels, one form of alef/ya/ta marbuta, single spaces."""
    text = unicodedata.normalize("NFC", text or "")
    text = _MARKS.sub("", text).translate(_LETTERS)
    return " ".join(_NOT_ARABIC.sub(" ", text).replace("ء", "").split())


# Buckwalter code used by the Quranic Arabic Corpus -> Arabic letters (consonants only)
BW = {"'": "ء", "|": "آ", ">": "أ", "&": "ؤ", "<": "إ", "}": "ئ", "A": "أ", "b": "ب", "p": "ة",
      "t": "ت", "v": "ث", "j": "ج", "H": "ح", "x": "خ", "d": "د", "*": "ذ", "r": "ر", "z": "ز",
      "s": "س", "$": "ش", "S": "ص", "D": "ض", "T": "ط", "Z": "ظ", "E": "ع", "g": "غ", "f": "ف",
      "q": "ق", "k": "ك", "l": "ل", "m": "م", "n": "ن", "h": "ه", "w": "و", "Y": "ى", "y": "ي",
      "{": "ٱ", "`": "ا"}


def root_ar(root_bw: str) -> str:
    """QAC root in Buckwalter ('smw') -> Arabic letters ('سمو')."""
    return "".join(BW.get(c, "") for c in root_bw)


def root_key(root_arabic: str) -> str:
    """One key per root, so dictionaries that spell hamza or weak letters differently still meet.

    hamza forms -> alef; final weak letter (و ي ى or a plain alef) -> waw; doubled last letter kept
    once (رجج -> رج). QAC writes hamza as 'A', so there a final 'A' is a hamza, not a weak letter.
    """
    r = re.sub("[^\u0621-\u064a]", "", _MARKS.sub("", root_arabic))
    if len(r) == 3 and r[2] in "اويى":
        r = r[:2] + "و"
    r = r.translate(str.maketrans({"ء": "ا", "أ": "ا", "إ": "ا", "آ": "ا", "ؤ": "ا", "ئ": "ا",
                                   "ٱ": "ا", "ى": "و", "ة": "ه"}))
    if len(r) == 3 and r[1] == r[2]:
        r = r[:2]
    return r


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def save_json(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# Tafsir editions print the surah name after every quotation ("... النمل"), so these words are often
# references, not content. Anything that counts nature words must skip them.
SURAH_NAME_WORDS = set(norm("""البقرة الأنعام الرعد النحل النمل الحديد القمر الشمس البروج النجم الزلزلة العنكبوت
الفيل الدخان الطور الليل الفجر الضحى النور التين الذاريات المرسلات الطارق الكهف الحجر الأحقاف العلق العصر الفلق
التكوير الانفطار الانشقاق القارعة العاديات المائدة الأعراف البلد الجن الإنسان الناس النساء""").split())
