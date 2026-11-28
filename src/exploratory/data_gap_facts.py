"""Facts cited in docs/data_gap_report.md (ML scout, Task 4). EXPLORATORY.

Inventory counts only: what the existing data can and cannot support for each
of the nine research questions (docs/research_questions.md). No revelation
period or order is read, and nothing here is compared across period.

Strict nature ayahs = the 1,733 ayahs in Task 2's
results/exploratory/ml_scout/category_cluster_assignments.csv (strict lexicon
match; only surah and ayah are read from it).

Writes results/exploratory/ml_scout/data_gap_facts.csv (+ manifest).
"""
from __future__ import annotations

import pandas as pd

from src.atlas.common import PROCESSED, ROOT, write_manifest

MORPH = PROCESSED / "morphology_word_dataset.csv"
NATURE = ROOT / "results/exploratory/ml_scout/category_cluster_assignments.csv"
HADITH = PROCESSED / "world/ayah_hadith_quotation_counts.csv"
COLLECTIONS = PROCESSED / "world/hadith_collections.csv"
QUOTES = PROCESSED / "world/hadith_quran_quotations.csv"
PASSAGES = PROCESSED / "world/nature_passages.csv"
LEXICON = ROOT / "data/reference/nature_science_lexicon_v1.csv"
STYLE = ROOT / "results/exploratory/ml_scout/style_benchmark_metrics.csv"
SENS = ROOT / "results/exploratory/ml_scout/style_benchmark_sensitivity.csv"
OUT = ROOT / "results/exploratory/ml_scout/data_gap_facts.csv"
BUILDER = "src/exploratory/data_gap_facts.py"


def facts():
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word", "lemma",
                                    "raw_morphology_analysis", "morphology_alignment_status"])
    m = (m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
         .sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(drop=True))
    raw = m.raw_morphology_analysis.fillna("")
    nat = set(map(tuple, pd.read_csv(NATURE, usecols=["surah", "ayah"]).values))
    m["nat"] = [(s, a) in nat for s, a in zip(m.surah, m.ayah)]
    rows = []

    def add(q, metric, value, note):
        rows.append({"question": q, "metric": metric, "value": value, "note": note})

    add("all", "strict_nature_ayahs", len(nat), "Task 2 unit (strict lexicon match)")
    lex = pd.read_csv(LEXICON)
    add("all", "lexicon_concepts", len(lex), "nature_science_lexicon_v1")
    add("all", "lexicon_gloss_dependent", int(lex.gloss_regex.notna().sum()), "await the blind gloss review")

    # Q1 closing formulas
    last = m.groupby(["surah", "ayah"]).last().reset_index()
    lr = last.raw_morphology_analysis.fillna("")
    impf = lr.str.contains("POS:V") & lr.str.contains(r"\|IMPF\b")
    isnat = pd.Series([(s, a) in nat for s, a in zip(last.surah, last.ayah)])
    add("Q1", "ayahs_ending_in_imperfect_verb", int(impf.sum()), "all 6,236 ayahs; final word is an IMPF verb")
    add("Q1", "nature_ayahs_ending_in_imperfect_verb", int((impf & isnat).sum()), "of the strict nature ayahs")
    lem = m.groupby(["surah", "ayah"]).lemma.apply(lambda x: set(x.dropna()))
    frame = lem[lem.apply(lambda s: "'aAyap" in s and "qawom" in s)]
    add("Q1", "ayahs_with_aya_and_qawm", len(frame), "lemmas 'aAyap and qawom in one ayah (frame proxy)")
    add("Q1", "nature_ayahs_with_aya_and_qawm", sum(k in nat for k in frame.index), "same, strict nature ayahs")

    # Q2/Q3 verb person on stems in nature ayahs (any referent)
    pgn = raw.str.extract(r"STEM\|POS:V\|[^ ]*?\|([123][MF]?[SDP])\b")[0]
    for tag in ("1P", "1S", "3MS", "2MP"):
        n = m[(pgn == tag) & m.nat][["surah", "ayah"]].drop_duplicates().shape[0]
        add("Q3", f"nature_ayahs_with_{tag}_verb", n, "any referent; divine vs human not resolved")

    # Q6 near-synonyms
    riyh = raw[m.lemma == "riyH"].str.extract(r"LEM:riyH\|ROOT:[^|]+\|([^ |]+)")[0]
    add("Q6", "riyH_singular_F", int((riyh == "F").sum()), "QAC number feature on lemma riyH")
    add("Q6", "riyH_plural_FP", int((riyh == "FP").sum()), "same")
    add("Q6", "maTar_tokens", int((m.lemma == "m~aTar").sum()), "lemma m~aTar")
    add("Q6", "ghayth_tokens", int((m.lemma == "gayov").sum()), "lemma gayov")

    # Q7 oaths
    wp = raw.str.contains(r"PREFIX\|w:P\+")
    add("Q7", "oath_waw_tokens", int(wp.sum()), "QAC prefix w:P")
    add("Q7", "oath_waw_surahs", int(m[wp].surah.nunique()), "surahs with any w:P")
    first = m.groupby(["surah", "ayah"]).first().reset_index()
    fr = first.raw_morphology_analysis.fillna("")
    first["oath"] = fr.str.contains(r"w:P\+")
    first["cont"] = fr.str.contains(r"^PREFIX\|[wf]:CONJ\+ \|\| PREFIX\|Al\+ \|\| STEM\|POS:(?:N|ADJ)")
    add("Q7", "ayahs_opening_with_oath_waw", int(first.oath.sum()), "first non-basmala word has w:P")
    cont = 0
    for _, g in first.groupby("surah"):
        chain = False
        for o, c in zip(g.oath, g.cont):
            if o:
                chain = True
            elif chain and c:
                cont += 1
            else:
                chain = False
    add("Q7", "untagged_series_continuations_lower_bound", cont,
        "ayahs opening wa-/fa- + al- + noun inside a series begun by a w:P ayah (e.g. 91:2); "
        "misses indefinite nouns (52:2)")
    op = first[(first.ayah == 1) & fr.str.match(r"^PREFIX\|w:")]
    add("Q7", "surahs_opening_with_wa_prefix", len(op), "first word of ayah 1 carries wa-")
    add("Q7", "of_which_untagged_as_oath", int((~op.oath).sum()),
        "surahs " + ", ".join(map(str, op[~op.oath].surah)))
    q = m.index[m.lemma == ">aqosamu"]
    la = [i for i in q if "LEM:laA" in raw[i - 1] and raw[i].rstrip().endswith("1S")]
    add("Q7", "aqsama_tokens", len(q), "lemma >aqosamu, all persons")
    add("Q7", "la_uqsimu_tokens", len(la),
        "1S preceded by laA: " + ", ".join(f"{m.surah[i]}:{m.ayah[i]}" for i in la))
    add("Q7", "ta_oath_tokens", int(raw.str.contains(r"PREFIX\|ta\+ \|\| STEM\|POS:PN\|LEM:\{ll~ah").sum()),
        "ta-llahi (prefix ta+ on Allah)")

    # Q8 passages
    add("Q8", "nature_passages_rows", len(pd.read_csv(PASSAGES)),
        "domain runs (gap<=1 ayah) from gloss-rule matches; not a passage segmentation")

    # Q9 hadith
    h = pd.read_csv(HADITH)
    hn = pd.Series([(s, a) in nat for s, a in zip(h.surah, h.ayah)])
    for c in ("hq_spans_unambiguous", "hq_spans_unambiguous_explicit"):
        add("Q9", f"ayahs_{c}_gt0", int((h[c] > 0).sum()), "all ayahs")
        add("Q9", f"nature_ayahs_{c}_gt0", int(((h[c] > 0) & hn).sum()), "strict nature ayahs")
    col = pd.read_csv(COLLECTIONS)
    for t, g in col.groupby("tradition"):
        add("Q9", f"collections_{t.split()[0].lower()}", len(g), f"{int(g.n_reports.sum())} reports; "
            f"size range {int(g.n_reports.min())}-{int(g.n_reports.max())}")
    add("Q9", "collections_with_report_grades", int(col.report_grading_available.sum()), "of all collections")
    qq = pd.read_csv(QUOTES, usecols=["formulaic"])
    add("Q9", "quotation_spans_formulaic_share", round(float(qq.formulaic.mean()), 4), "flagged formulaic")

    # Length control (Task 3)
    st = pd.read_csv(STYLE).set_index(["unit", "feature_set"]).surah_auc_mean
    add("all", "surah_auc_length_only", round(float(st["surah", "length_only"]), 4), "Task 3")
    add("all", "surah_auc_style_full", round(float(st["surah", "style_full"]), 4), "Task 3")
    if SENS.exists():
        se = pd.read_csv(SENS).set_index(["unit", "variant"]).auc_change_vs_style_full
        add("all", "surah_auc_change_without_pn_inl", round(float(se["surah", "style_full_minus_pn_inl"]), 4),
            "Task 3 sensitivity")
    for r in rows:      # integers stay integers in the CSV (pandas would upcast the column to float)
        r["value"] = str(int(r["value"])) if float(r["value"]).is_integer() else str(r["value"])
    return pd.DataFrame(rows)


def main():
    df = facts()
    df.to_csv(OUT, index=False)
    write_manifest(OUT, df, BUILDER, [MORPH, NATURE, HADITH, COLLECTIONS, QUOTES, PASSAGES, LEXICON, STYLE, SENS],
                   ["question", "metric"],
                   {"question": "Research question served (docs/research_questions.md) or 'all'",
                    "metric": "Fact name", "value": "Computed value", "note": "Definition"},
                   "Inventory counts for the data-gap report; no period or order data read.",
                   extra={"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"})
    pd.set_option("display.width", 250, "display.max_colwidth", 90)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
