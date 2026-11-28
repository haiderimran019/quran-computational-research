"""Tafsir layer: attributed, alignment-audited commentary per ayah and per
nature passage.

Purpose and limits
------------------
Tafsir records the HISTORY OF INTERPRETATION of a passage. It is context, not
scientific validation, and agreement between a commentary and a modern
scientific idea is not evidence for either.

Source: QURAN-NLP ``data/canonical/tafaseer.csv`` (English translations of
four works). The source states that jalalayn / ibn_abbas are aligned by
position and kashani / qushairi are thematic and NOT per-ayah. The three
copies in that repository (per-file CSVs, canonical, main_df) are one
derivation and cannot verify each other.

Alignment audit (independent of the source's alignment)
-------------------------------------------------------
Each entry is compared (TF-IDF cosine, English, stop words removed) with the
ayah's own English translations (5 ayah-aligned translations in the same
repository) at global offsets -3..+3. Status:
  * ``empty``            no text
  * ``repeat``           identical to the previous ayah's entry (grouped commentary)
  * ``review_offset``    a neighbouring ayah fits clearly better
                         (best >= 0.20 and best - own > 0.10): needs human review
  * ``aligned_verified`` own-ayah cosine >= 0.10
  * ``unverified``       too little shared vocabulary to verify lexically
Spot checks (v1 thresholds) showed lexical scores give false offset flags when
a tafsir paraphrases with different vocabulary ("sorcery" vs "magic"), hence
the conservative thresholds and the 'unverified' label rather than 'error'.
Cross-work contamination: a substantive entry (>= 12 words) near-identical
(cosine >= 0.9) to another work's entry within +-1 ayah. Short entries that
merely restate the ayah (e.g. the refrain of surah 55) are not contamination.

Outputs (data/processed/world/)
  * tafsir_works.csv            provenance / attribution registry
  * tafsir_entries.csv          one row per (work, ayah)
  * tafsir_alignment_summary.csv
  * tafsir_nature_passages.csv  one row per (nature passage, work)
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.atlas.common import GITHUB, ROOT, write_manifest

WORLD = ROOT / "data/processed/world"
TAF = GITHUB / "QURAN-NLP/data/canonical/tafaseer.csv"
TRN = GITHUB / "QURAN-NLP/data/canonical/translations.csv"
PAS = WORLD / "nature_passages.csv"
BUILDER = "src/world/build_tafsir_layer.py"
OFFSETS = range(-3, 4)

WORKS = [
    # Attribution fields are from general scholarly knowledge and the altafsir.com
    # (Royal Aal al-Bayt Institute) English series that these texts match in
    # wording. They are NOT stated in the source repository: confidence marks that.
    dict(work="jalalayn", title="Tafsir al-Jalalayn",
         authors="Jalal al-Din al-Mahalli (d. 864/1459); Jalal al-Din al-Suyuti (d. 911/1505)",
         tradition="Sunni, concise philological/exoteric", genre="per-ayah gloss",
         english_translator="Feras Hamza (attributed)", publisher="Royal Aal al-Bayt Institute / altafsir.com (attributed)",
         attribution_note="Authorship uncontested.",
         attribution_confidence="author: high; translator/publisher: medium (not stated in source)",
         source_alignment_claim="positional per-ayah"),
    dict(work="ibn_abbas", title="Tanwir al-Miqbas min Tafsir Ibn Abbas",
         authors="Attributed to Ibn Abbas (d. 68/687); compilation attributed to al-Firuzabadi (d. 817/1414)",
         tradition="Sunni, report-based (attributed)", genre="per-ayah gloss",
         english_translator="Mokrane Guezzou (attributed)", publisher="Royal Aal al-Bayt Institute / altafsir.com (attributed)",
         attribution_note="Attribution to Ibn Abbas is transmitted via al-Kalbi < Abu Salih, a chain widely judged weak; treat as a later compilation, not Ibn Abbas's own words.",
         attribution_confidence="attribution to Ibn Abbas: low; translator/publisher: medium",
         source_alignment_claim="positional per-ayah"),
    dict(work="kashani", title="Tafsir al-Kashani (Ta'wilat al-Qur'an)",
         authors="Abd al-Razzaq al-Kashani (d. 736/1335); historically misattributed to Ibn Arabi",
         tradition="Sufi, esoteric (Akbarian)", genre="thematic / grouped",
         english_translator="Feras Hamza (attributed)", publisher="Royal Aal al-Bayt Institute / altafsir.com (attributed)",
         attribution_note="Printed under Ibn Arabi's name in some editions; modern scholarship attributes it to al-Kashani.",
         attribution_confidence="author: high (al-Kashani); translator/publisher: medium",
         source_alignment_claim="thematic, not per-ayah (source README)"),
    dict(work="qushairi", title="Lata'if al-Isharat",
         authors="Abu al-Qasim al-Qushayri (d. 465/1072)",
         tradition="Sufi, allusive", genre="thematic / grouped",
         english_translator="Kristin Zahra Sands (attributed, partial)", publisher="Royal Aal al-Bayt Institute / altafsir.com (attributed)",
         attribution_note="English translation covers only part of the work; many ayahs have no entry.",
         attribution_confidence="author: high; translator/publisher: medium",
         source_alignment_claim="thematic, not per-ayah (source README)"),
]


def main():
    taf = pd.read_csv(TAF)
    taf["text"] = taf.text.fillna("").astype(str).str.strip()
    trn = pd.read_csv(TRN)
    trn = trn[trn.translator.isin(["pickthall", "yusuf_ali", "arberry", "tahir_ul_qadri", "quran_dataset"])]
    ref = trn.groupby("ayah_no_quran").text.apply(lambda s: " ".join(s.astype(str))).reindex(range(1, 6237)).fillna("")
    vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, min_df=2, token_pattern=r"[A-Za-z]{3,}")
    vec.fit(pd.concat([ref, taf.text]))
    R = vec.transform(ref.values)

    entries = []
    for w in [x["work"] for x in WORKS]:
        t = taf[taf.tafsir == w].sort_values("ayah_no_quran").reset_index(drop=True)
        assert len(t) == 6236
        T = vec.transform(t.text.values)
        scores = np.full((6236, len(OFFSETS)), np.nan)
        for k, off in enumerate(OFFSETS):
            idx = np.arange(6236) + off
            ok = (idx >= 0) & (idx < 6236)
            scores[ok, k] = np.asarray(T[ok].multiply(R[idx[ok]]).sum(axis=1)).ravel()
        own = scores[:, OFFSETS.index(0)]
        best_k = np.nanargmax(np.nan_to_num(scores, nan=-1), axis=1)
        best = scores[np.arange(6236), best_k]
        best_off = np.array(OFFSETS)[best_k]
        prev_same = t.text.eq(t.text.shift()) & t.text.ne("")
        status = np.where(t.text.eq(""), "empty",
                 np.where(prev_same, "repeat",
                 np.where((best_off != 0) & (best >= 0.20) & (best - own > 0.10), "review_offset",
                 np.where(own >= 0.10, "aligned_verified", "unverified"))))
        entries.append(pd.DataFrame({
            "work": w, "ayah_no_quran": t.ayah_no_quran, "surah": t.surah_no, "ayah": t.ayah_no_surah,
            "text": t.text, "word_count": t.text.str.split().str.len().fillna(0).astype(int),
            "align_score_own": own, "align_score_best": best, "align_best_offset": best_off,
            "align_status": status}))
    e = pd.concat(entries, ignore_index=True)

    # cross-work contamination (+-1 ayah)
    e["contamination_with"] = ""
    V = {w: vec.transform(g.sort_values("ayah_no_quran").text.values) for w, g in e.groupby("work")}
    works = list(V)
    for a in works:
        flags = [""] * 6236
        for b in works:
            if a == b:
                continue
            for off in (-1, 0, 1):
                idx = np.arange(6236) + off
                ok = (idx >= 0) & (idx < 6236)
                sim = np.zeros(6236)
                sim[ok] = np.asarray(V[a][ok].multiply(V[b][idx[ok]]).sum(axis=1)).ravel()
                ea = e[e.work == a].sort_values("ayah_no_quran")
                # substantive (>=12 words) and not itself a restatement of the ayah
                cand = ((ea.word_count >= 12) & (ea.align_score_own < 0.5)).to_numpy()
                for i in np.flatnonzero((sim >= 0.9) & cand):
                    flags[i] = (flags[i] + f" {b}@{off:+d}").strip()
        e.loc[e.work == a, "contamination_with"] = flags
    # positional works keep 'unverified' entries usable (lexical evidence is weak for
    # short ayahs, spot checks found them correct); thematic works need verification.
    positional = e.work.isin(["jalalayn", "ibn_abbas"])
    # Spot checks found review_offset flags on positional works were mostly
    # commentaries quoting the neighbouring ayah, so they stay usable (flag kept).
    ok_status = e.align_status.isin(["aligned_verified", "repeat"]) | (
        positional & e.align_status.isin(["unverified", "review_offset"]))
    e["usable_for_ayah"] = ok_status & e.contamination_with.eq("")

    summ = (e.groupby(["work", "align_status"]).size().unstack(fill_value=0)
            .assign(contaminated=e.groupby("work").contamination_with.apply(lambda s: int((s != "").sum())),
                    usable_for_ayah=e.groupby("work").usable_for_ayah.sum()).reset_index())

    # passage dossiers for nature passages
    pas = pd.read_csv(PAS)
    rows = []
    for p in pas.itertuples():
        for w in works:
            sub = e[(e.work == w) & (e.surah == p.surah) & e.ayah.between(p.ayah_start, p.ayah_end)]
            sub = sub[sub.text != ""]
            uniq = sub.drop_duplicates("text")
            rows.append({"domain": p.domain, "surah": p.surah, "ayah_start": p.ayah_start, "ayah_end": p.ayah_end,
                         "concepts": p.concepts, "work": w,
                         "entries": len(sub), "entries_usable": int(sub.usable_for_ayah.sum()),
                         "statuses": " ".join(f"{k}:{v}" for k, v in sub.align_status.value_counts().items()),
                         "text": " || ".join(f"[{r.surah}:{r.ayah}|{r.align_status}] {r.text}" for r in uniq.itertuples())})
    dos = pd.DataFrame(rows)

    wk = pd.DataFrame(WORKS)
    outs = [("tafsir_works.csv", wk, ["work"]), ("tafsir_entries.csv", e, ["work", "surah", "ayah"]),
            ("tafsir_alignment_summary.csv", summ, ["work"]),
            ("tafsir_nature_passages.csv", dos, ["domain", "surah", "ayah_start", "work"])]
    pol = ("Tafsir = interpretive history, not validation. Use only usable_for_ayah entries when attaching "
           "commentary to a specific ayah; thematic works are passage-level context.")
    desc_e = {"work": "Work slug (see tafsir_works.csv).", "ayah_no_quran": "Global ayah index.",
              "surah": "Surah.", "ayah": "Ayah.", "text": "English tafsir text as in source.",
              "word_count": "Whitespace words.", "align_score_own": "TF-IDF cosine with this ayah's translations.",
              "align_score_best": "Best cosine over offsets -3..+3.", "align_best_offset": "Offset achieving the best score.",
              "align_status": "empty | repeat | review_offset | aligned_verified | unverified.",
              "contamination_with": "Other work@offset whose entry is near-identical (cosine>=0.9).",
              "usable_for_ayah": "No contamination; status aligned_verified/repeat, or any non-empty status for positional works (jalalayn, ibn_abbas)."}
    descs = {
        "tafsir_works.csv": {c: f"Attribution field: {c}." for c in wk.columns},
        "tafsir_entries.csv": desc_e,
        "tafsir_alignment_summary.csv": {c: f"Count per work: {c}." for c in summ.columns},
        "tafsir_nature_passages.csv": {"domain": "Nature domain of the passage.", "surah": "Surah.",
                                       "ayah_start": "Passage start.", "ayah_end": "Passage end.",
                                       "concepts": "Lexicon concepts in the passage.", "work": "Tafsir work.",
                                       "entries": "Non-empty entries in span.", "entries_usable": "Usable entries.",
                                       "statuses": "Alignment statuses in span.",
                                       "text": "Unique entries, each prefixed [surah:ayah|status]."},
    }
    for name, df, keys in outs:
        df.to_csv(WORLD / name, index=False)
        write_manifest(WORLD / name, df, BUILDER, [TAF, TRN, PAS], keys, descs[name], pol)
    pd.set_option("display.width", 250)
    print(summ.to_string(index=False))
    print(e[e.contamination_with != ""].groupby(["work", "contamination_with"]).size().sort_values(ascending=False).head(10).to_string())


if __name__ == "__main__":
    main()
