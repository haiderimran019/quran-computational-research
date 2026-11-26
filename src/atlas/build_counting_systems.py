"""Ayah boundaries under the seven classical verse-counting systems.

Source: corpus_coranicum_variants_dataset/data/ayah_numbering_variants.csv
(Corpus Coranicum via A. R. Nizamani, data CC BY-SA 4.0). Each row is a
location (Kufi surah/verse/word position) where the systems disagree; values
are +1 (verse break after that word) or -1 (no break).

Why this matters: any count that depends on ayah boundaries (ayah totals,
per-ayah word/letter counts, ayah-final rhyme) is convention-dependent. This
layer lets every such finding be re-run under all seven systems.

Integrity test: totals derived per system must equal the totals documented by
the source (Kufi 6236, Madani-1 6214, Madani-2 6217, Makki 6210, Basri 6204,
Dimashqi 6226, Himsi 6230). A mismatch is reported, not patched.

Outputs (data/processed/atlas/):
  * counting_system_breaks.csv            one row per (location, system)
  * surah_ayah_counts_by_counting_system.csv  114 rows
  * ayah_counting_system_features.csv     6236 rows (Kufi ayahs)
"""
from __future__ import annotations

import pandas as pd

from .common import ATLAS, GITHUB, write_manifest

SRC = GITHUB / "corpus_coranicum_variants_dataset/data/ayah_numbering_variants.csv"
STRUCT = ATLAS / "ayah_structure.csv"
SYSTEMS = ["kufi", "madani1", "madani2", "makki", "basari", "dimashqi", "himsi"]
DOCUMENTED_TOTALS = {"kufi": 6236, "madani1": 6214, "madani2": 6217, "makki": 6210,
                     "basari": 6204, "dimashqi": 6226, "himsi": 6230}
BUILDER = "src/atlas/build_counting_systems.py"


def main():
    v = pd.read_csv(SRC)
    struct = pd.read_csv(STRUCT, usecols=["surah", "ayah"])
    # word_position refers to Cairo word numbering; a kufi=+1 row should sit at
    # the last word of its Kufi ayah. Check against the Cairo edition counts.
    ed = pd.read_csv(ATLAS / "ayah_text_editions.csv",
                     usecols=["edition", "surah", "ayah", "word_token_count_ex_basmala"])
    cairo = ed[ed.edition == "cairo1924_cc"].set_index(["surah", "ayah"]).word_token_count_ex_basmala
    v["cairo_ayah_word_count"] = [cairo.get((s, a)) for s, a in zip(v.surah, v.verse)]
    v["is_kufi_ayah_end"] = v.word_position == v.cairo_ayah_word_count
    bad = v[(v.kufi == 1) != v.is_kufi_ayah_end]
    print(f"locations={len(v)}  kufi-flag vs Cairo-ayah-end inconsistencies={len(bad)}")

    long = v.melt(id_vars=["surah", "verse", "word_position", "is_kufi_ayah_end"],
                  value_vars=SYSTEMS, var_name="system", value_name="break_value")
    long["has_break"] = long.break_value == 1
    long = long.rename(columns={"verse": "kufi_ayah"})

    # Surah-level ayah counts per system.
    base = struct.groupby("surah").size().rename("kufi_base")
    counts = pd.DataFrame({"surah": range(1, 115)}).set_index("surah")
    for sname in SYSTEMS:
        k, x = v.kufi, v[sname]
        plus = v[(k == -1) & (x == 1)].groupby("surah").size()
        minus = v[(k == 1) & (x == -1)].groupby("surah").size()
        counts[f"ayahs_{sname}"] = base.add(plus, fill_value=0).sub(minus, fill_value=0).astype(int)
    counts["n_systems_distinct_counts"] = counts.nunique(axis=1)
    counts = counts.reset_index()
    totals = {s: int(counts[f"ayahs_{s}"].sum()) for s in SYSTEMS}
    check = {s: (totals[s], DOCUMENTED_TOTALS[s], totals[s] == DOCUMENTED_TOTALS[s]) for s in SYSTEMS}
    for s, (got, doc, ok) in check.items():
        print(f"{s:9s} derived={got} documented={doc} {'OK' if ok else 'MISMATCH'}")

    # Ayah-level features on Kufi ayahs.
    end_rows = v[v.kufi == 1]
    inner = v[v.kufi == -1]
    feat = struct.copy()
    endmap = {(r.surah, r.verse): r for r in end_rows.itertuples()}
    feat["counting_variant_at_end"] = [(s, a) in endmap for s, a in zip(feat.surah, feat.ayah)]
    feat["n_systems_breaking_at_end"] = [
        sum(getattr(endmap[(s, a)], x) == 1 for x in SYSTEMS) if (s, a) in endmap else 7
        for s, a in zip(feat.surah, feat.ayah)]
    inner = inner.assign(n_sys=(inner[SYSTEMS] == 1).sum(axis=1))
    ib = inner.groupby(["surah", "verse"])
    sizes, maxes = ib.size(), ib.n_sys.max()
    keys = list(zip(feat.surah, feat.ayah))
    feat["n_internal_variant_breaks"] = [int(sizes.get(k, 0)) for k in keys]
    feat["max_systems_breaking_internally"] = [int(maxes.get(k, 0)) for k in keys]
    feat["boundary_unanimous"] = (feat.n_systems_breaking_at_end == 7) & (feat.n_internal_variant_breaks == 0)

    out_b, out_c, out_f = (ATLAS / "counting_system_breaks.csv",
                           ATLAS / "surah_ayah_counts_by_counting_system.csv",
                           ATLAS / "ayah_counting_system_features.csv")
    long.to_csv(out_b, index=False)
    counts.to_csv(out_c, index=False)
    feat.to_csv(out_f, index=False)
    pol = "Source values copied verbatim; totals validated against documented system totals."
    extra = {"derived_vs_documented_totals": {s: {"derived": g, "documented": d, "match": ok}
                                              for s, (g, d, ok) in check.items()},
             "kufi_flag_vs_cairo_ayah_end_inconsistencies": int(len(bad))}
    write_manifest(out_b, long, BUILDER, [SRC], ["surah", "kufi_ayah", "word_position", "system"], {
        "surah": "Surah.", "kufi_ayah": "Kufi (Hafs) ayah containing the word.",
        "word_position": "Cairo word position within the Kufi ayah.",
        "is_kufi_ayah_end": "Word is the last Cairo word of the Kufi ayah.",
        "system": "Counting system.", "break_value": "Source value: +1 break, -1 no break.",
        "has_break": "break_value == +1.",
    }, pol, extra)
    cdesc = {"surah": "Surah.", "n_systems_distinct_counts": "Distinct ayah totals across the 7 systems."}
    cdesc.update({f"ayahs_{s}": f"Ayah count of the surah under the {s} system." for s in SYSTEMS})
    write_manifest(out_c, counts, BUILDER, [SRC, STRUCT], ["surah"], cdesc, pol, extra)
    write_manifest(out_f, feat, BUILDER, [SRC, STRUCT], ["surah", "ayah"], {
        "surah": "Surah.", "ayah": "Kufi ayah.",
        "counting_variant_at_end": "Some system disputes the break at the end of this ayah.",
        "n_systems_breaking_at_end": "Systems (of 7) that end a verse here.",
        "n_internal_variant_breaks": "Positions inside this Kufi ayah where some system breaks.",
        "max_systems_breaking_internally": "Max systems agreeing on any internal break.",
        "boundary_unanimous": "All 7 systems end here and none break inside.",
    }, pol, extra)


if __name__ == "__main__":
    main()
