"""Ayah-level structural divisions with cross-source agreement.

Primary source: Tanzil quran-data.xml (CC-BY), downloaded 2026-11-26 from
https://tanzil.net/res/text/metadata/quran-data.xml.

Cross-checks (independent compilations, compared, never merged silently):
  * nafiskabbo quran.db  verses.juz / page / rub_el_hizb / sajdah, surahs.order
  * QURAN-NLP quran_meta.csv  juz_no / ruko_no / sajdah_no / place_of_revelation

Output: data/processed/atlas/ayah_structure.csv  (6236 rows)
"""
from __future__ import annotations

import csv
import sqlite3
import xml.etree.ElementTree as ET  # local CC-BY file; py3.12 expat blocks XXE/entity bombs

import numpy as np
import pandas as pd

from .common import ATLAS, GITHUB, RAW, write_manifest

TANZIL_META = RAW / "tanzil_metadata" / "quran-data.xml"
QDB = GITHUB / "nafiskabbo-quran-dataset/data/quran.db"
QNLP = GITHUB / "QURAN-NLP/data/canonical/quran_meta.csv"
BUILDER = "src/atlas/build_structure.py"


def _starts(root, tag):
    out = []
    for el in root.iter(tag):
        out.append((int(el.get("index")), int(el.get("sura")), int(el.get("aya")), el))
    return out


def main():
    root = ET.parse(TANZIL_META).getroot()
    suras = {int(s.get("index")): s for s in root.iter("sura")}
    rows = []
    for s in range(1, 115):
        for a in range(1, int(suras[s].get("ayas")) + 1):
            rows.append((s, a))
    df = pd.DataFrame(rows, columns=["surah", "ayah"])
    assert len(df) == 6236
    df["global_ayah_index"] = np.arange(1, len(df) + 1)
    key = {(s, a): i for i, (s, a) in enumerate(rows)}

    def assign(tag, col):
        marks = sorted(_starts(root, tag), key=lambda t: key[(t[1], t[2])])
        vals = np.zeros(len(df), dtype=int)
        for idx, s, a, _ in marks:
            vals[key[(s, a)]:] = idx
        df[col] = vals
        df[f"{col}_start"] = False
        df.loc[[key[(s, a)] for _, s, a, _ in marks], f"{col}_start"] = True

    assign("juz", "juz")
    assign("quarter", "hizb_quarter")
    df["hizb"] = (df.hizb_quarter + 3) // 4
    assign("manzil", "manzil")
    assign("ruku", "ruku_global")
    assign("page", "page")
    df["ruku_in_surah"] = df.groupby("surah").ruku_global.transform(lambda x: x - x.min() + 1)
    df["sajda_type"] = ""
    for sj in root.iter("sajda"):
        df.loc[key[(int(sj.get("sura")), int(sj.get("aya")))], "sajda_type"] = sj.get("type")
    df["revelation_type"] = df.surah.map(lambda s: suras[s].get("type"))
    df["revelation_order"] = df.surah.map(lambda s: int(suras[s].get("order")))
    df["surah_ruku_count_tanzil"] = df.surah.map(lambda s: int(suras[s].get("rukus")))

    # --- cross-check: nafiskabbo quran.db --------------------------------
    con = sqlite3.connect(f"file:{QDB}?mode=ro", uri=True)
    q = pd.read_sql("select surah_id surah, ayah_number ayah, juz, page, rub_el_hizb, sajdah from verses", con)
    so = pd.read_sql("select id surah, revelation_place, \"order\" from surahs", con)
    con.close()
    q = q.merge(so, on="surah")
    m = df.merge(q, on=["surah", "ayah"], how="left", validate="1:1")
    df["xc_qdb_juz_agrees"] = (m.juz_x == m.juz_y).to_numpy()
    df["xc_qdb_page_agrees"] = (m.page_x == m.page_y).to_numpy()
    df["xc_qdb_quarter_agrees"] = (m.hizb_quarter == m.rub_el_hizb).to_numpy()
    df["xc_qdb_sajda_agrees"] = ((m.sajda_type != "") == m.sajdah.fillna(0).astype(bool)).to_numpy()
    df["xc_qdb_revelation_type_agrees"] = (m.revelation_type.str.lower() ==
                                           m.revelation_place.str.lower().replace({"makkah": "meccan", "madinah": "medinan"})).to_numpy()

    # --- cross-check: QURAN-NLP quran_meta.csv ---------------------------
    r = pd.read_csv(QNLP)
    r = r.rename(columns={"surah_no": "surah", "ayah_no_surah": "ayah"})
    m2 = df.merge(r[["surah", "ayah", "juz_no", "ruko_no", "sajdah_no", "place_of_revelation"]],
                  on=["surah", "ayah"], how="left", validate="1:1")
    df["xc_qnlp_juz_agrees"] = (m2.juz == m2.juz_no).to_numpy()
    df["xc_qnlp_ruku_agrees"] = (m2.ruku_global == m2.ruko_no).to_numpy()
    df["xc_qnlp_sajda_agrees"] = ((m2.sajda_type != "") == m2.sajdah_no.notna()).to_numpy()
    df["xc_qnlp_revelation_type_agrees"] = (m2.revelation_type.str.lower() ==
                                            m2.place_of_revelation.str.lower()).to_numpy()

    out = ATLAS / "ayah_structure.csv"
    df.to_csv(out, index=False)
    agree = {c: float(df[c].mean()) for c in df.columns if c.startswith("xc_")}
    for c, v in agree.items():
        print(f"{c:36s} {v:.4%}  ({(~df[c]).sum()} disagreements)")
    desc = {
        "surah": "Surah number.", "ayah": "Ayah number (Kufan/Hafs numbering).",
        "global_ayah_index": "1..6236 position in mushaf order.",
        "juz": "Juz (1-30), Tanzil.", "juz_start": "Ayah begins a juz.",
        "hizb_quarter": "Rub' al-hizb (1-240), Tanzil.", "hizb_quarter_start": "Ayah begins a hizb quarter.",
        "hizb": "Hizb (1-60) derived as ceil(quarter/4).",
        "manzil": "Manzil (1-7), Tanzil.", "manzil_start": "Ayah begins a manzil.",
        "ruku_global": "Ruku index (1-556), Tanzil.", "ruku_global_start": "Ayah begins a ruku.",
        "page": "Madina mushaf page (1-604), Tanzil.", "page_start": "Ayah begins a page.",
        "ruku_in_surah": "Ruku index within the surah.",
        "sajda_type": "Tanzil sajda type (recommended/obligatory) or empty.",
        "revelation_type": "Surah-level Meccan/Medinan label (Tanzil). A traditional surah label, not an ayah-level dating.",
        "revelation_order": "Surah-level traditional chronological order (Tanzil; one tradition among several). No independent cross-check available: quran.db surahs.order is mushaf order.",
        "surah_ruku_count_tanzil": "Rukus per surah declared in Tanzil sura attributes.",
    }
    for c in agree:
        desc[c] = f"Cross-source agreement flag: {c[3:]}. Disagreement is reported, not resolved."
    write_manifest(out, df, BUILDER, [TANZIL_META, QDB, QNLP], ["surah", "ayah"], desc,
                   "Tanzil metadata is the primary source; other sources are compared only.",
                   extra={"cross_source_agreement_rates": agree,
                          "tanzil_metadata_url": "https://tanzil.net/res/text/metadata/quran-data.xml",
                          "tanzil_metadata_license": "CC-BY 3.0 (copyright attribute in file: (C) 2008-2009 Tanzil.info)",
                          "tanzil_metadata_downloaded": "2026-11-26"})


if __name__ == "__main__":
    main()
