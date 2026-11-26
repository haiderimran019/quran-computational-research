"""Passage dossiers: the bridge  words -> natural concepts -> interpretation
history -> (later) scientific literature.

One row per nature passage (data/processed/world/nature_passages.csv) with:
  * the lexicon concepts it contains (lexical fact)
  * usable tafsir entries per work (interpretive history; never validation)
  * hadith reports that explicitly and unambiguously quote an ayah in it,
    as traceable pointers (collection#row), with tradition and collection
    status; report grades are not available in any source
  * empty slots for the scientific-literature stage (to be filled by
    reviewed research, not automatically)

Output: data/processed/world/nature_passage_dossiers.csv
"""
from __future__ import annotations

import pandas as pd

from src.atlas.common import ROOT, write_manifest

WORLD = ROOT / "data/processed/world"
BUILDER = "src/world/build_passage_dossiers.py"


def main():
    pas = pd.read_csv(WORLD / "nature_passages.csv")
    taf = pd.read_csv(WORLD / "tafsir_entries.csv", usecols=["work", "surah", "ayah", "usable_for_ayah"])
    hq = pd.read_csv(WORLD / "hadith_quran_quotations.csv")
    hq = hq[hq.unambiguous_explicit]
    reg = pd.read_csv(WORLD / "hadith_collections.csv").set_index("collection")
    rows = []
    for p in pas.itertuples():
        span = lambda df, a="ayah": df[(df.surah == p.surah) & df[a].between(p.ayah_start, p.ayah_end)]
        t = span(taf)
        h = span(hq, "ayah_start")
        reps = h[["collection", "source_row", "hadith_no", "tradition"]].drop_duplicates(["collection", "source_row"])
        rec = {"domain": p.domain, "surah": p.surah, "ayah_start": p.ayah_start, "ayah_end": p.ayah_end,
               "passage_ref": f"{p.surah}:{p.ayah_start}-{p.ayah_end}", "concepts": p.concepts}
        for w in ["jalalayn", "ibn_abbas", "kashani", "qushairi"]:
            rec[f"tafsir_{w}_usable"] = int(t[(t.work == w) & t.usable_for_ayah].shape[0])
        rec.update({
            "hadith_reports_explicit": len(reps),
            "hadith_reports_sunni": int((reps.tradition == "Sunni").sum()),
            "hadith_reports_shia": int((reps.tradition != "Sunni").sum()),
            "hadith_pointers": " ".join(f"{c}#{r}" for c, r in zip(reps.collection, reps.source_row)),
            "hadith_collection_status": " | ".join(sorted({reg.collection_status[c] for c in reps.collection})),
            "hadith_grade": "not_available",
            "science_literature_status": "not_started",
            "science_literature_refs": "",
            "review_status": "exploratory; lexicon v1 pending Arabic scholarly review",
        })
        rows.append(rec)
    d = pd.DataFrame(rows)
    out = WORLD / "nature_passage_dossiers.csv"
    d.to_csv(out, index=False)
    desc = {"domain": "Nature domain.", "surah": "Surah.", "ayah_start": "Passage start.", "ayah_end": "Passage end.",
            "passage_ref": "surah:start-end.", "concepts": "Lexicon concepts (lexical fact, not interpretation).",
            "hadith_reports_explicit": "Distinct reports explicitly and unambiguously quoting an ayah in the passage.",
            "hadith_reports_sunni": "Of which Sunni collections.", "hadith_reports_shia": "Of which Shia collections.",
            "hadith_pointers": "collection#source_row pointers into the raw files.",
            "hadith_collection_status": "Collection-level status of the quoting collections.",
            "hadith_grade": "Report grading: not available in any loaded source.",
            "science_literature_status": "Stage of the scientific-literature review (manual, reviewed).",
            "science_literature_refs": "Citations added by reviewed research only.",
            "review_status": "Overall status of the dossier."}
    desc.update({f"tafsir_{w}_usable": f"Usable {w} entries in the passage." for w in ["jalalayn", "ibn_abbas", "kashani", "qushairi"]})
    write_manifest(out, d, BUILDER, [WORLD / "nature_passages.csv", WORLD / "tafsir_entries.csv",
                                     WORLD / "hadith_quran_quotations.csv", WORLD / "hadith_collections.csv"],
                   ["domain", "surah", "ayah_start"], desc,
                   "Bridge table. Tafsir and hadith are interpretive/transmission history, not scientific validation.")
    pd.set_option("display.width", 250)
    print(f"dossiers: {len(d)}; with explicit hadith quotation: {int((d.hadith_reports_explicit > 0).sum())}")
    nat = d[d.domain != "mathematics_number"]
    print(nat.sort_values("hadith_reports_explicit", ascending=False).head(12)[
        ["domain", "passage_ref", "concepts", "hadith_reports_sunni", "hadith_reports_shia"]].to_string(index=False))


if __name__ == "__main__":
    main()
