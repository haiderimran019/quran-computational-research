"""Shared paths, versioned normalization functions and manifest helpers.

Normalization functions are named and versioned. Changing behaviour requires
a new version name so earlier derived data stays interpretable.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
GITHUB = RAW / "github"
PROCESSED = ROOT / "data" / "processed"
ATLAS = PROCESSED / "atlas"
RESULTS = ROOT / "results"
EXPLORATORY = RESULTS / "exploratory"

N_AYAHS = 6236
N_SURAHS = 114

# ---------------------------------------------------------------------------
# Normalization, version 1
# ---------------------------------------------------------------------------

# Regional / presentation letter variants -> standard Arabic letters.
# Applied by letters_v1. These are encoding differences between editions
# (e.g. Farsi yeh in Cairo/Corpus Coranicum, heh goal in Indo-Pak script),
# not orthographic differences of the rasm.
_LETTER_VARIANTS_V1 = {
    "ی": "ي",  # FARSI YEH -> YEH
    "ے": "ي",  # YEH BARREE -> YEH
    "ې": "ي",  # E -> YEH
    "ک": "ك",  # KEHEH -> KAF
    "ہ": "ه",  # HEH GOAL -> HEH
    "ھ": "ه",  # HEH DOACHASHMEE -> HEH
    # U+06D5 ARABIC LETTER AE is dropped: in the Kemenag edition all 97
    # occurrences carry a pause sign (96 standalone, 1 attached at 5:15)
    # and it is not used as a letter by any loaded edition.
    "ە": "",
    "ۃ": "ة",  # TEH MARBUTA GOAL -> TEH MARBUTA
    "ۀ": "ه",  # HEH WITH YEH ABOVE -> HEH
    "ں": "ن",  # NOON GHUNNA -> NOON
}

# Rasm skeleton mapping applied on top of letters_v1 by skeleton_v1.
# Collapses hamza carriers / alif forms and final-form variants so that
# Uthmani and imla'i (simple) orthographies of the same word converge more
# often. Hamza on the line is dropped. Dots are NOT removed (this is not a
# dotless-rasm transform).
_SKELETON_V1 = {
    "ٱ": "ا",  # ALEF WASLA
    "أ": "ا",  # ALEF HAMZA ABOVE
    "إ": "ا",  # ALEF HAMZA BELOW
    "آ": "ا",  # ALEF MADDA
    "ٲ": "ا",  # ALEF WAVY HAMZA ABOVE
    "ٳ": "ا",  # ALEF WAVY HAMZA BELOW
    "ى": "ي",  # ALEF MAKSURA -> YEH
    "ة": "ه",  # TEH MARBUTA -> HEH
    "ؤ": "و",  # WAW HAMZA -> WAW
    "ئ": "ي",  # YEH HAMZA -> YEH
    "ء": "",        # HAMZA (on the line) dropped
}


def letters_v1(text: str) -> str:
    """Keep Unicode category ``Lo`` characters only, mapping regional
    letter variants to standard Arabic. Marks (Mn), small high letters (Lm),
    tatweel (Lm), digits, pause marks and symbols are removed.

    This matches the master dataset's ``Lo``-only convention, plus the
    variant mapping needed to compare editions encoded differently.
    """
    out = []
    for ch in text:
        if unicodedata.category(ch) == "Lo":
            out.append(_LETTER_VARIANTS_V1.get(ch, ch))
    return "".join(out)


def _strip_alif(s: str) -> str:
    return s.replace("ا", "")


def skeleton_v1(text: str) -> str:
    """``letters_v1`` followed by the hamza/alif/final-form collapse."""
    return "".join(_SKELETON_V1.get(ch, ch) for ch in letters_v1(text))


def word_tokens_v1(text: str) -> list[str]:
    """Whitespace tokens that contain at least one ``Lo`` letter.

    Tokens consisting only of pause marks, ayah symbols or other non-letter
    characters are excluded, matching the master dataset convention.
    """
    return [tok for tok in text.split() if letters_v1(tok)]


BASMALA_SKELETON = ["بسم", "الله", "الرحمن", "الرحيم"]


def leading_basmala(tokens_skel: list[str]) -> bool:
    """True if a skeleton token sequence begins with the 4-token basmala."""
    return tokens_skel[:4] == BASMALA_SKELETON


# ---------------------------------------------------------------------------
# Provenance helpers
# ---------------------------------------------------------------------------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(repo: Path) -> str | None:
    try:
        return subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return None


def rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT))


def write_manifest(
    out_csv: Path,
    df: pd.DataFrame,
    builder: str,
    inputs: list[Path],
    key_columns: list[str],
    descriptions: dict[str, str],
    policy: str,
    extra: dict | None = None,
) -> Path:
    """Write ``<name>.manifest.json`` next to ``out_csv``.

    Every output column must have a description; a missing one is an error
    so data dictionaries cannot silently drift from the data.
    """
    missing = [c for c in df.columns if c not in descriptions]
    if missing:
        raise ValueError(f"Undocumented columns in {out_csv.name}: {missing}")
    manifest = {
        "dataset_name": out_csv.name,
        "dataset_layer": "processed/atlas",
        "builder": builder,
        "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": [{"path": rel(p), "sha256": sha256(p)} for p in inputs],
        "output_sha256": sha256(out_csv),
        "row_count": int(len(df)),
        "key_columns": key_columns,
        "provenance_policy": policy,
        "normalization": {
            "letters_v1": letters_v1.__doc__.strip(),
            "skeleton_v1": skeleton_v1.__doc__.strip(),
            "word_tokens_v1": word_tokens_v1.__doc__.strip(),
        },
        "columns": {
            c: {"dtype": str(df[c].dtype), "description": descriptions[c]}
            for c in df.columns
        },
    }
    if extra:
        manifest.update(extra)
    path = out_csv.with_suffix(".manifest.json")
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return path
