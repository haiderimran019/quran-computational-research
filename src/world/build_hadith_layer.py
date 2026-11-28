"""Hadith layer: traceable Quran quotations in hadith collections, with
collection status and narrator-chain profiles. No grade is invented.

What this layer is
------------------
It records where Quranic text appears inside hadith reports, how explicitly
it is cited, and what is documented about each report's provenance. It shows
which passages the tradition engaged with. It does not establish the
authenticity of any report, and it is not scientific evidence.

Sources (read-only; texts are NOT copied into outputs, only pointers)
  * Six Sunni books: QURAN-NLP kaggle_hadiths_clean.csv (Arabic + English,
    structured narrator ids) + kaggle_rawis.csv (narrator biographies).
    The rawis ``grade`` field is a GENERATION (tabaqa) label, not a
    reliability verdict; it is reported as such.
  * Muwatta Malik, Musnad Ahmad, Sunan al-Darimi: QURAN-NLP arabic_hadith
    (Arabic only, one report per row; the other six books in that folder are
    skipped to avoid double counting).
  * Thaqalayn: 27 Shia works (Arabic + English, author, translator, chapter).
  Hadith-level grading: NOT AVAILABLE in any source -> ``grade`` column is
  always "not_available". Collection status (e.g. Sahihayn) is a property of
  the collection, recorded separately, and is not a per-report grade.

Quotation detection
-------------------
Quran reference: Tanzil Simple (imla'i orthography, closest to hadith
spelling) skeleton_v1 tokens, surah-initial basmala excluded. Hadith text ->
skeleton_v1 tokens. Matches are maximal runs of shared consecutive 5-grams on
one Quran diagonal within a surah (span >= 5 tokens). For each hadith span:
  * n_candidate_locations: distinct Quran locations matching the same hadith
    tokens (> 1 = repeated Quranic phrase; ayah cannot be pinned down)
  * formulaic: every 5-gram of the span occurs >= 3 times in the Quran
  * citation_marker: a citation verb/phrase in the 8 tokens before the span
    (qara'a, tala, anzala, nazalat, qawluhu, ta'ala, qala allah, al-aya)

Outputs (data/processed/world/)
  * hadith_collections.csv        registry
  * hadith_quran_quotations.csv   one row per (report, span, candidate location)
  * hadith_isnad_profiles.csv     six books: chain generation profile per report
  * ayah_hadith_quotation_counts.csv  6236 rows
"""
from __future__ import annotations

import glob
import os
import re
from collections import defaultdict

import numpy as np
import pandas as pd

from src.atlas.common import ATLAS, GITHUB, ROOT, skeleton_v1, write_manifest

WORLD = ROOT / "data/processed/world"
H = GITHUB / "QURAN-NLP/data/hadith"
K6 = H / "kaggle_hadiths_clean.csv"
RAWI = H / "kaggle_rawis.csv"
EXTRA = {"muwatta": ("Maliks Muwatta.csv", "Muwatta Malik", "Malik ibn Anas (d. 179/795)"),
         "musnad_ahmad": ("Musnad Ahmad ibn Hanbal.csv", "Musnad Ahmad", "Ahmad ibn Hanbal (d. 241/855)"),
         "darimi": ("Sunan al Darami.csv", "Sunan al-Darimi", "al-Darimi (d. 255/869)")}
K6_META = {
    "Sahih Bukhari": ("bukhari", "al-Bukhari (d. 256/870)", "Sahihayn: collection compiled under its author's authenticity criteria"),
    "Sahih Muslim": ("muslim", "Muslim ibn al-Hajjaj (d. 261/875)", "Sahihayn: collection compiled under its author's authenticity criteria"),
    "Sunan an-Nasa'i": ("nasai", "al-Nasa'i (d. 303/915)", "Sunan: mixed grades; per-report grading required"),
    "Sunan Abi Da'ud": ("abu_dawud", "Abu Dawud (d. 275/889)", "Sunan: mixed grades; per-report grading required"),
    "Sunan Ibn Majah": ("ibn_majah", "Ibn Majah (d. 273/887)", "Sunan: mixed grades; per-report grading required"),
    "Jami' al-Tirmidhi": ("tirmidhi", "al-Tirmidhi (d. 279/892)", "Jami': mixed grades; author often states his own grade in-text"),
}
BUILDER = "src/world/build_hadith_layer.py"
N = 5
MARKERS = ["قرا", "يقرا", "فقرا", "تلا", "فتلا", "يتلو", "انزل", "فانزل", "نزلت", "فنزلت", "قوله", "تعالي",
           "الايه", "الايات"]


def toks(text):
    return [t for t in (skeleton_v1(w) for w in str(text).split()) if t]


def quran_index():
    ed = pd.read_csv(ATLAS / "ayah_text_editions.csv", usecols=["edition", "surah", "ayah", "skeleton_tokens"])
    q = ed[ed.edition == "tanzil_simple"].sort_values(["surah", "ayah"])
    tok, loc = [], []
    for r in q.itertuples():
        t = str(r.skeleton_tokens).split() if isinstance(r.skeleton_tokens, str) else []
        for k, w in enumerate(t, 1):
            tok.append(w)
            loc.append((r.surah, r.ayah, k))
    grams = defaultdict(list)
    for i in range(len(tok) - N + 1):
        if loc[i][0] == loc[i + N - 1][0]:
            grams[tuple(tok[i:i + N])].append(i)
    return tok, loc, grams


def find_spans(ht, loc, grams):
    hits = defaultdict(list)                 # diagonal -> hadith positions
    for i in range(len(ht) - N + 1):
        for g in grams.get(tuple(ht[i:i + N]), ()):
            hits[g - i].append(i)
    spans = []
    for d, pos in hits.items():
        pos.sort()
        start = prev = pos[0]
        for p in pos[1:] + [None]:
            if p is not None and p == prev + 1:
                prev = p
                continue
            spans.append((start, prev + N - 1, start + d, prev + d + N - 1))
            if p is not None:
                start = prev = p
    # group candidate locations by identical hadith interval
    by_h = defaultdict(list)
    for hs, he, qs, qe in spans:
        if loc[qs][0] == loc[qe][0]:
            by_h[(hs, he)].append((qs, qe))
    # drop hadith intervals strictly contained in a longer interval
    keys = sorted(by_h, key=lambda k: -(k[1] - k[0]))
    kept = []
    for k in keys:
        if not any(k[0] >= o[0] and k[1] <= o[1] and k != o for o in kept):
            kept.append(k)
    return [(k, by_h[k]) for k in kept]


def main():
    qtok, qloc, grams = quran_index()
    gcount = {g: len(v) for g, v in grams.items()}
    reports = []      # (collection, key dict, arabic text)
    k6 = pd.read_csv(K6)
    k6["source"] = k6.source.str.strip()
    for r in k6.itertuples():
        reports.append((K6_META[r.source][0], {"source_row": r.Index, "hadith_no": r.hadith_no,
                                                "chapter": r.chapter, "hadith_id": r.hadith_id}, r.text_ar))
    for slug, (fn, _, _) in EXTRA.items():
        d = pd.read_csv(H / "arabic_hadith" / fn)
        for i, t in enumerate(d.iloc[:, 0]):
            reports.append((slug, {"source_row": i, "hadith_no": i + 1, "chapter": "", "hadith_id": ""}, t))
    thaq_meta = []
    for f in sorted(glob.glob(str(H / "thaqalayn" / "*.csv"))):
        d = pd.read_csv(f)
        slug = "thaq_" + re.sub(r"[^a-z0-9]+", "_", os.path.basename(f)[:-4].lower()).strip("_")
        thaq_meta.append((slug, d.title.iloc[0], d.author.iloc[0], d.translator.iloc[0], len(d), os.path.basename(f)))
        for i, r in enumerate(d.itertuples()):
            reports.append((slug, {"source_row": i, "hadith_no": r.hadees_number, "chapter": r.chapter,
                                   "hadith_id": ""}, r.hadees_arabic))
    print(f"reports scanned: {len(reports):,}")

    rows = []
    for coll, key, text in reports:
        ht = toks(text)
        if len(ht) < N:
            continue
        for (hs, he), cands in find_spans(ht, qloc, grams):
            win = ht[max(0, hs - 8):hs]
            pre = set(win)
            marker = next((m for m in MARKERS if m in pre), "")
            # 'qala Allah' only as an ADJACENT bigram: 'Allah' alone occurs in
            # every 'rasul Allah' / blessing formula and caused false positives.
            bigrams = set(zip(win, win[1:]))
            if not marker and (("قال", "الله") in bigrams or ("يقول", "الله") in bigrams):
                marker = "قال الله"
            form = all(gcount.get(tuple(ht[i:i + N]), 0) >= 3 for i in range(hs, he - N + 2))
            for qs, qe in cands:
                rows.append({"collection": coll, **key, "span_tokens": he - hs + 1,
                             "hadith_token_start": hs + 1,
                             "surah": qloc[qs][0], "ayah_start": qloc[qs][1], "ayah_token_start": qloc[qs][2],
                             "ayah_end": qloc[qe][1], "ayah_token_end": qloc[qe][2],
                             "n_candidate_locations": len(cands), "formulaic": form,
                             "citation_marker": marker,
                             "quoted_skeleton": " ".join(qtok[qs:qe + 1])})
    qq = pd.DataFrame(rows)
    qq["grade"] = "not_available"
    qq["unambiguous_explicit"] = (qq.n_candidate_locations == 1) & ~qq.formulaic & (qq.citation_marker != "")
    print(f"quotation rows: {len(qq):,}; unambiguous explicit: {int(qq.unambiguous_explicit.sum()):,}")

    # isnad generation profiles for six books
    rawi = pd.read_csv(RAWI, usecols=["scholar_indx", "name", "grade"]).set_index("scholar_indx")
    gen = rawi.grade.fillna("").str.extract(r"\[(\d+)(?:st|nd|rd|th) [Gg]eneration\]")[0].astype(float)
    tier = rawi.grade.fillna("").map(lambda g: "prophet" if "Rasool" in g else "companion" if g.startswith("Comp")
                                     else "follower" if g.startswith("Follower") else "successor" if g.startswith("Succ")
                                     else "later" if "Century" in g else "other")
    iso = []
    for r in k6.itertuples():
        ids = [int(x) for x in str(r.chain_indx).replace(" ", "").split(",") if x.strip().isdigit()]
        found = [i for i in ids if i in rawi.index]
        tiers = [tier[i] for i in found]
        gens = [gen[i] for i in found if not np.isnan(gen[i])]
        iso.append({"collection": K6_META[r.source][0], "source_row": r.Index, "hadith_no": r.hadith_no,
                    "chain_length": len(ids), "narrators_resolved": len(found),
                    "reaches_companion": "companion" in tiers, "reaches_prophet": "prophet" in tiers,
                    "tiers_compiler_to_source": " > ".join(tiers),
                    "generations_monotone": all(a >= b for a, b in zip(gens, gens[1:])) if len(gens) > 1 else np.nan,
                    "narrator_names": " > ".join(str(rawi.name[i]).split("(")[0].strip() for i in found)})
    iso = pd.DataFrame(iso)

    # registry
    reg = [{"collection": v[0], "title": k, "compiler": v[1], "tradition": "Sunni", "collection_status": v[2],
            "language": "Arabic+English", "translator": "unspecified in source", "isnad_structured": True,
            "report_grading_available": False, "source_path": str(K6.relative_to(ROOT)),
            "n_reports": int((k6.source == k).sum())} for k, v in K6_META.items()]
    for slug, (fn, title, comp) in EXTRA.items():
        reg.append({"collection": slug, "title": title, "compiler": comp, "tradition": "Sunni",
                    "collection_status": "mixed grades; per-report grading required", "language": "Arabic",
                    "translator": "", "isnad_structured": False, "report_grading_available": False,
                    "source_path": str((H / "arabic_hadith" / fn).relative_to(ROOT)),
                    "n_reports": int(sum(1 for c, _, _ in reports if c == slug))})
    for slug, title, author, tr, n, fn in thaq_meta:
        reg.append({"collection": slug, "title": title, "compiler": author, "tradition": "Shia (Imami)",
                    "collection_status": "mixed grades; per-report grading required", "language": "Arabic+English",
                    "translator": tr, "isnad_structured": False, "report_grading_available": False,
                    "source_path": str((H / "thaqalayn" / fn).relative_to(ROOT)), "n_reports": n})
    reg = pd.DataFrame(reg)
    trad = reg.set_index("collection").tradition
    qq["tradition"] = qq.collection.map(trad)

    # ayah-level counts (span start ayah; unambiguous only for the strict counts)
    base = pd.read_csv(ATLAS / "ayah_structure.csv", usecols=["surah", "ayah"])
    def cnt(df, name):
        return df.groupby(["surah", "ayah_start"]).size().rename(name)
    un = qq[qq.n_candidate_locations == 1]
    ex = qq[qq.unambiguous_explicit]
    ay = base.set_index(["surah", "ayah"])
    for nm, df in [("hq_spans_all_candidates", qq), ("hq_spans_unambiguous", un), ("hq_spans_unambiguous_explicit", ex),
                   ("hq_explicit_sunni", ex[ex.tradition == "Sunni"]), ("hq_explicit_shia", ex[ex.tradition != "Sunni"])]:
        ay = ay.join(cnt(df, nm).rename_axis(["surah", "ayah"]))
    ay["hq_reports_unambiguous_explicit"] = ex.groupby(["surah", "ayah_start"]).apply(
        lambda g: g[["collection", "source_row"]].drop_duplicates().shape[0], include_groups=False
    ).rename_axis(["surah", "ayah"]).reindex(ay.index)
    ay = ay.fillna(0).astype(int).reset_index()

    pol = ("Pointers only; texts remain in raw sources. No hadith grade is available or inferred. "
           "Collection status is a collection property. Quotation evidences engagement, not authenticity.")
    inp = [K6, RAWI, ATLAS / "ayah_text_editions.csv"] + [H / "arabic_hadith" / v[0] for v in EXTRA.values()]
    qdesc = {"collection": "Collection slug (hadith_collections.csv).", "source_row": "0-based row in the source file.",
             "hadith_no": "Hadith number as given in the source.", "chapter": "Chapter as given in the source.",
             "hadith_id": "Source hadith_id (six books only).", "span_tokens": "Matched span length in tokens.",
             "hadith_token_start": "1-based token offset of the span in the report.",
             "surah": "Quran surah.", "ayah_start": "Ayah where the span starts.",
             "ayah_token_start": "Token offset in ayah_start (Tanzil Simple, basmala excluded).",
             "ayah_end": "Ayah where the span ends.", "ayah_token_end": "Token offset in ayah_end.",
             "n_candidate_locations": "Distinct Quran locations matching the same report tokens.",
             "formulaic": "Every 5-gram of the span occurs >= 3 times in the Quran.",
             "citation_marker": "Citation marker found within 8 tokens before the span ('' = none).",
             "quoted_skeleton": "Matched Quran text (skeleton_v1).", "grade": "Report grade: not_available in any source.",
             "unambiguous_explicit": "Single location, not formulaic, and explicitly cited.",
             "tradition": "Sunni or Shia (Imami)."}
    assert reg.collection.is_unique
    reg.to_csv(WORLD / "hadith_collections.csv", index=False)
    write_manifest(WORLD / "hadith_collections.csv", reg, BUILDER, inp, ["collection"],
                   {c: f"Registry field: {c}." for c in reg.columns}, pol)
    qq.to_csv(WORLD / "hadith_quran_quotations.csv", index=False)
    write_manifest(WORLD / "hadith_quran_quotations.csv", qq, BUILDER, inp,
                   ["collection", "source_row", "hadith_token_start", "surah", "ayah_start", "ayah_token_start"], qdesc, pol)
    iso.to_csv(WORLD / "hadith_isnad_profiles.csv", index=False)
    write_manifest(WORLD / "hadith_isnad_profiles.csv", iso, BUILDER, [K6, RAWI], ["collection", "source_row"], {
        "collection": "Collection.", "source_row": "0-based physical data row in kaggle_hadiths_clean.csv (source id column is not unique).", "hadith_no": "Hadith number.",
        "chain_length": "Narrator ids listed.", "narrators_resolved": "Ids found in kaggle_rawis.csv.",
        "reaches_companion": "A Companion-tier narrator is in the chain.",
        "reaches_prophet": "The Prophet is listed as the chain's source.",
        "tiers_compiler_to_source": "Generation tiers in listed order (GENERATION labels, not reliability).",
        "generations_monotone": "Numbered generations never increase along the chain (NaN if <2 numbered).",
        "narrator_names": "Resolved narrator names."}, pol + " Tier = tabaqa (generation), not a reliability grade.")
    ay.to_csv(WORLD / "ayah_hadith_quotation_counts.csv", index=False)
    write_manifest(WORLD / "ayah_hadith_quotation_counts.csv", ay, BUILDER, inp, ["surah", "ayah"], {
        "surah": "Surah.", "ayah": "Ayah.",
        "hq_spans_all_candidates": "Spans starting here, counting every candidate location.",
        "hq_spans_unambiguous": "Spans pinned to this ayah alone.",
        "hq_spans_unambiguous_explicit": "Unambiguous, non-formulaic, explicitly cited spans.",
        "hq_explicit_sunni": "As above, Sunni collections.", "hq_explicit_shia": "As above, Shia collections.",
        "hq_reports_unambiguous_explicit": "Distinct reports with such a span."}, pol)
    pd.set_option("display.width", 250)
    print(qq.groupby("tradition").agg(rows=("surah", "size"), explicit=("unambiguous_explicit", "sum")).to_string())
    print(iso[["reaches_companion", "reaches_prophet", "generations_monotone"]].mean().to_string())
    top = ay.sort_values("hq_reports_unambiguous_explicit", ascending=False).head(15)
    print(top[["surah", "ayah", "hq_reports_unambiguous_explicit", "hq_explicit_sunni", "hq_explicit_shia"]].to_string(index=False))


if __name__ == "__main__":
    main()
