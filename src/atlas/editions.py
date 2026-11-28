"""Read-only loaders for Quran text editions (several lineages; see EDITIONS).

Each loader returns a DataFrame with columns ``surah, ayah, text`` using the
edition's OWN verse numbering. No text is altered here; normalization is
applied downstream through the versioned functions in ``common``.

Lineage groups describe known upstream derivation, so concordance between
editions of the same lineage is not mistaken for independent verification.
"""
from __future__ import annotations

import csv
import json
import sqlite3
import xml.etree.ElementTree as ET

import pandas as pd

from .common import GITHUB, RAW


def _from_chapter_dict(path, text_key="text"):
    data = json.load(open(path, encoding="utf-8"))
    rows = []
    for verses in data.values():
        for v in verses:
            rows.append((int(v["chapter"]), int(v["verse"]), v[text_key]))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


def load_tanzil_uthmani():
    rows = []
    with open(RAW / "quran-uthmani.txt", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("|", 2)
            if len(parts) == 3:
                rows.append((int(parts[0]), int(parts[1]), parts[2]))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


def load_tanzil_simple():
    # quran-simple.xml carries explicit sura/aya indices and the bismillah
    # attribute separately; quran-simple-clean.txt has no coordinates.
    tree = ET.parse(RAW / "quran-simple.xml")
    rows = []
    for sura in tree.getroot().iter("sura"):
        s = int(sura.get("index"))
        for aya in sura.iter("aya"):
            a = int(aya.get("index"))
            text = aya.get("text")
            bism = aya.get("bismillah")
            if bism:  # keep the basmala as a prefix, mirroring the Uthmani file
                text = f"{bism} {text}"
            rows.append((s, a, text))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


def load_cairo1924():
    data = json.load(open(
        GITHUB / "corpus_coranicum_variants_dataset/data/cairo_quran.json",
        encoding="utf-8"))
    rows = []
    for v in data["verses"]:
        words = sorted(v["words"], key=lambda w: w["position"])
        rows.append((int(v["surah"]), int(v["verse"]),
                     " ".join(w["arabic"] for w in words)))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


def load_quranenc():
    return _from_chapter_dict(GITHUB / "ousmaan-quran-dataset/data/quran.json")


def load_kemenag():
    return _from_chapter_dict(GITHUB / "ousmaan-quran-dataset/data/kemenag/quran.json")


def load_digitalkhatt():
    return _from_chapter_dict(GITHUB / "quran-json/data/digitalkhatt/quran.json")


def load_qurancom_db():
    con = sqlite3.connect(
        f"file:{GITHUB / 'nafiskabbo-quran-dataset/data/quran.db'}?mode=ro", uri=True)
    df = pd.read_sql("select surah_id as surah, ayah_number as ayah, "
                     "text_uthmani as text from verses", con)
    con.close()
    return df


def load_quran_nlp():
    rows = []
    with open(GITHUB / "QURAN-NLP/data/quran/quran.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append((int(r["surah_no"]), int(r["ayah_no_surah"]), r["ayah"]))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


def load_quran_bil_quran():
    data = json.load(open(GITHUB / "quran-bil-quran/app/data/verses_text.json",
                          encoding="utf-8"))
    rows = []
    for key, text in data.items():
        s, a = key.split(":")
        rows.append((int(s), int(a), text))
    return pd.DataFrame(rows, columns=["surah", "ayah", "text"])


EDITIONS = {
    # name: (loader, lineage, orthography, raw relative path, note)
    "tanzil_uthmani": (load_tanzil_uthmani, "tanzil", "uthmani",
                       "data/raw/quran-uthmani.txt",
                       "Project master text; basmala prefixed to ayah 1."),
    "tanzil_simple": (load_tanzil_simple, "tanzil", "imlai",
                      "data/raw/quran-simple.xml",
                      "Tanzil Simple v1.1; bismillah attribute re-attached as prefix."),
    "cairo1924_cc": (load_cairo1924, "corpus_coranicum", "uthmani",
                     "data/raw/github/corpus_coranicum_variants_dataset/data/cairo_quran.json",
                     "Cairo 1924 via Corpus Coranicum TEI; word-segmented."),
    # The id keeps its historical "kfgqpc" suffix (it is a stable column key), but
    # the text is NOT an independent KFGQPC lineage: the source metadata
    # (ousmaan-quran-dataset data/meta/sources.json) states the edition is a
    # copy of ara-quranacademy, "derived from Tanzil's Uthmani text with
    # systematic re-encoding". Consistent with that, its ex-basmala letters_v1
    # total equals Tanzil's exactly (325,386).
    "quranenc_kfgqpc": (load_quranenc, "tanzil_derived", "uthmani",
                        "data/raw/github/ousmaan-quran-dataset/data/quran.json",
                        "QuranEnc / fawazahmed0 'ara-quranuthmanienc'; Tanzil-derived re-encoding per source metadata."),
    "kemenag": (load_kemenag, "kemenag", "uthmani_indonesian",
                "data/raw/github/ousmaan-quran-dataset/data/kemenag/quran.json",
                "Indonesian standard mushaf (Lajnah Pentashihan)."),
    "digitalkhatt_indopak": (load_digitalkhatt, "digitalkhatt", "indopak",
                             "data/raw/github/quran-json/data/digitalkhatt/quran.json",
                             "Indo-Pak 15-line text; check numbering."),
    # "likely_tanzil_derived": an inference from token identity with Tanzil Uthmani
    # (edition_concordance_summary.csv). The upstream provenance of these files is
    # not documented, so the label is a hypothesis, not a recorded lineage.
    "qurancom_db": (load_qurancom_db, "likely_tanzil_derived", "uthmani",
                    "data/raw/github/nafiskabbo-quran-dataset/data/quran.db",
                    "verses.text_uthmani; likely Tanzil-derived from token identity; upstream "
                    "provenance undocumented. Skeleton tokens differ from Tanzil only at baEda maA "
                    "(2:181, 8:6, 13:37, one word) and 12:39/41; letter encoding differs (+279 letters_v1)."),
    "quran_nlp": (load_quran_nlp, "likely_tanzil_derived", "uthmani",
                  "data/raw/github/QURAN-NLP/data/quran/quran.csv",
                  "Likely Tanzil-derived from token identity; upstream provenance undocumented. "
                  "Token-identical to qurancom_db."),
    "quran_bil_quran": (load_quran_bil_quran, "likely_tanzil_derived", "uthmani",
                        "data/raw/github/quran-bil-quran/app/data/verses_text.json",
                        "Likely Tanzil-derived from token identity; upstream provenance undocumented. "
                        "Identical skeleton tokens and letters_v1 total to Tanzil (likely a verbatim copy)."),
}


def load_all():
    out = {}
    for name, (loader, *_rest) in EDITIONS.items():
        df = loader().sort_values(["surah", "ayah"]).reset_index(drop=True)
        df.insert(0, "edition", name)
        out[name] = df
    return out
