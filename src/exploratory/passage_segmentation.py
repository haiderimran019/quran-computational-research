"""BASELINE passage segmentation of each surah (EXPLORATORY, not pre-registered).

Serves Q1 and Q8 (passage units); also Q3, Q5, Q9. No nature words and no
revelation period/order are used anywhere.

Candidate boundary = "a new passage may START at ayah a" (a > 1). Sources:
  rhyme    a begins a new rhyme-FAMILY run and the new run lasts >= k ayahs
           (to ignore single-ayah flicker). The family is the SAME rule as A1
           (src/exploratory/closing_formulas.py load_atlas): atlas
           rhy_rhyme_pre_vowel with waw and ya merged, plus rhy_rhyme_consonant,
           so -un and -in rhyme together (columns built by
           src/atlas/build_angles.py from the Tanzil Uthmani text).
  ruku     atlas ruku_global_start (src/atlas/build_structure.py, from Tanzil
           metadata quran-data.xml, CC BY 3.0). A later editorial division.
  formula  ayah a-1 has is_ayah_final True in
           results/exploratory/closing_formulas/closing_formulas.csv (if present).
  oath     a == ayah_start in results/exploratory/oaths/oath_series.csv (if present).

Combination rule (deterministic): union of the candidate sets of the variant,
processed in PRIORITY order: more nominating sources first, then candidates
nominated by rhyme or ruku before formula/oath-only ones, then position. A
candidate is accepted if every passage stays >= m ayahs given the starts
already accepted (|a - s| >= m for every accepted s, including 1) and it
leaves >= m ayahs to the end of the surah. So a surah with fewer than 2m
ayahs is one passage, and a single-source start can never block a
multi-source candidate. Defaults k=3, m=3: a run of 1-2 ayahs
is flicker, and passages under 3 ayahs are too short to be a unit of discourse;
chosen a priori, not tuned on any outcome.

Run: python -W ignore -m src.exploratory.passage_segmentation
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

from src.atlas.common import ATLAS, EXPLORATORY, ROOT, write_manifest

OUT = EXPLORATORY / "segmentation"
FORMULA_CSV = EXPLORATORY / "closing_formulas" / "closing_formulas.csv"
OATH_CSV = EXPLORATORY / "oaths" / "oath_series.csv"
ATLAS_CSV = ATLAS / "ayah_atlas.csv"
# Explicit allow-list. Revelation type/order columns are never requested.
# rhy_rhyme_class is read only for the descriptive unmerged rhyme-vs-ruku rows.
ATLAS_USECOLS = ["surah", "ayah", "rhy_rhyme_pre_vowel", "rhy_rhyme_consonant", "rhy_rhyme_class",
                 "ruku_global_start"]
STRONG = frozenset({"rhyme", "ruku"})
K_DEFAULT, M_DEFAULT = 3, 3
TOL = 1


# ---------------------------------------------------------------- candidates
def rhyme_family(atlas: pd.DataFrame) -> pd.Series:
    """Rhyme family per ayah, identical to A1 closing_formulas.load_atlas:
    pre-vowel waw/ya merged ('-un and -in rhyme together') + rhyme consonant."""
    pre = atlas.rhy_rhyme_pre_vowel.fillna("").replace({"و": "W", "ي": "W"})   # -un and -in rhyme together
    return pre + atlas.rhy_rhyme_consonant.fillna("")


def rhyme_starts(classes: list[str], k: int) -> set[int]:
    """1-based ayahs starting a new rhyme run that lasts >= k ayahs."""
    n, out, i = len(classes), set(), 1
    while i < n:
        if classes[i] != classes[i - 1]:
            j = i
            while j < n and classes[j] == classes[i]:
                j += 1
            if j - i >= k:
                out.add(i + 1)
            i = j
        else:
            i += 1
    return out


def load_optional(formula_csv: Path = FORMULA_CSV, oath_csv: Path = OATH_CSV):
    """Return (formula_starts, oath_starts) as dict surah -> set, or None if absent."""
    fo = oa = None
    if Path(formula_csv).exists():
        f = pd.read_csv(formula_csv, usecols=["surah", "ayah", "is_ayah_final"])
        f = f[f.is_ayah_final.astype(str).str.lower() == "true"]
        fo = {}
        for s, a in zip(f.surah, f.ayah):
            fo.setdefault(int(s), set()).add(int(a) + 1)
    if Path(oath_csv).exists():
        o = pd.read_csv(oath_csv, usecols=["surah", "ayah_start"])
        oa = {}
        for s, a in zip(o.surah, o.ayah_start):
            oa.setdefault(int(s), set()).add(int(a))
    return fo, oa


def priority(a: int, srcs: set[str]) -> tuple:
    """Sort key: more sources first, then rhyme/ruku before formula/oath only, then position."""
    return (-len(srcs), 0 if srcs & STRONG else 1, a)


def accept(n: int, cands: dict[int, set[str]], m: int) -> list[int]:
    """Priority-ordered acceptance with minimum passage length m (see module doc)."""
    starts = [1]
    for a in sorted((a for a in cands if 1 < a <= n), key=lambda a: priority(a, cands[a])):
        if n - a + 1 >= m and all(abs(a - s) >= m for s in starts):
            starts.append(a)
    return sorted(starts)


def rejected_multi(n: int, cands: dict[int, set[str]], starts: list[int], m: int) -> dict[str, int]:
    """Classify rejected candidates with >= 2 sources:
    blocked_by_surah_edge  fewer than m ayahs after ayah 1 or before the surah end;
    displaced_by_fewer_sources  every accepted start within m-1 ayahs has fewer sources
        (0 by construction under the priority rule);
    blocked_by_equal_or_more_sources  the rest."""
    acc = set(starts)
    out = {"n_multi_source_candidates": 0, "n_multi_source_rejected": 0,
           "n_multi_source_blocked_by_surah_edge": 0, "n_multi_source_displaced_by_fewer_sources": 0,
           "n_multi_source_blocked_by_equal_or_more_sources": 0}
    for a, src in cands.items():
        if len(src) < 2 or not 1 < a <= n:
            continue
        out["n_multi_source_candidates"] += 1
        if a in acc:
            continue
        out["n_multi_source_rejected"] += 1
        near = [s for s in acc if s > 1 and abs(a - s) < m]
        if a - 1 < m or n - a + 1 < m:
            out["n_multi_source_blocked_by_surah_edge"] += 1
        elif near and all(len(cands[s]) < len(src) for s in near):
            out["n_multi_source_displaced_by_fewer_sources"] += 1
        else:
            out["n_multi_source_blocked_by_equal_or_more_sources"] += 1
    return out


def candidates(n, classes, ruku_start, formula, oath, sources, k):
    """dict ayah -> set of nominating sources for one surah (classes = rhyme family per ayah)."""
    cands: dict[int, set[str]] = {}

    def add(a, name):
        if 1 < a <= n:
            cands.setdefault(a, set()).add(name)

    if "rhyme" in sources:
        for a in rhyme_starts(classes, k):
            add(a, "rhyme")
    if "ruku" in sources:
        for a in ruku_start:
            add(a, "ruku")
    if "formula" in sources and formula:
        for a in formula:
            add(a, "formula")
    if "oath" in sources and oath:
        for a in oath:
            add(a, "oath")
    return cands


def segment_surah(n, classes, ruku_start, formula, oath, sources, k, m):
    """Return list of (start, source-string) for one surah."""
    cands = candidates(n, classes, ruku_start, formula, oath, sources, k)
    starts = accept(n, cands, m)
    return [(a, "surah_start" if a == 1 else ";".join(sorted(cands[a]))) for a in starts]


# ------------------------------------------------------------------ variants
def variant_specs(has_formula: bool, has_oath: bool):
    base = ["rhyme", "ruku"]
    full = base + (["formula"] if has_formula else []) + (["oath"] if has_oath else [])
    specs = {
        "rhyme_only": (["rhyme"], K_DEFAULT, M_DEFAULT),
        "ruku_only": (["ruku"], K_DEFAULT, M_DEFAULT),
        "rhyme_plus_ruku": (base, K_DEFAULT, M_DEFAULT),
        "full": (full, K_DEFAULT, M_DEFAULT),
    }
    for name, srcs in [("rhyme_plus_ruku", base)] + ([("full", full)] if len(full) > 2 else []):
        specs[f"{name}_k2"] = (srcs, 2, M_DEFAULT)
        specs[f"{name}_k5"] = (srcs, 5, M_DEFAULT)
        specs[f"{name}_m2"] = (srcs, K_DEFAULT, 2)
        specs[f"{name}_m5"] = (srcs, K_DEFAULT, 5)
    return specs


def build_segmentations(atlas: pd.DataFrame, formula, oath, specs):
    """-> (dict variant -> dict surah -> list of (start, src), surah sizes,
    dict variant -> rejected multi-source candidate counts)."""
    atlas = atlas.sort_values(["surah", "ayah"]).reset_index(drop=True)
    atlas = atlas.assign(rhyme_family=rhyme_family(atlas))
    out = {v: {} for v in specs}
    rej = {v: {} for v in specs}
    sizes = {}
    for s, g in atlas.groupby("surah", sort=True):
        n = len(g)
        sizes[int(s)] = n
        fam = g.rhyme_family.tolist()
        ru = {int(a) for a, f in zip(g.ayah, g.ruku_global_start) if f and a > 1}
        for v, (srcs, k, m) in specs.items():
            cands = candidates(n, fam, ru, (formula or {}).get(int(s)), (oath or {}).get(int(s)), srcs, k)
            starts = accept(n, cands, m)
            out[v][int(s)] = [(a, "surah_start" if a == 1 else ";".join(sorted(cands[a]))) for a in starts]
            for key, val in rejected_multi(n, cands, starts, m).items():
                rej[v][key] = rej[v].get(key, 0) + val
    return out, sizes, rej


# ------------------------------------------------------------------- metrics
def boundary_set(seg):
    """{(surah, start)} for starts > 1."""
    return {(s, a) for s, lst in seg.items() for a, _ in lst if a > 1}


def prf(ref, hyp, tol=0):
    def near(b, pool):
        s, a = b
        return any((s, a + d) in pool for d in range(-tol, tol + 1))
    tp_p = sum(near(b, ref) for b in hyp)
    tp_r = sum(near(b, hyp) for b in ref)
    p = tp_p / len(hyp) if hyp else np.nan
    r = tp_r / len(ref) if ref else np.nan
    f = 2 * p * r / (p + r) if p == p and r == r and (p + r) > 0 else np.nan
    return p, r, f


def labels(seg_s, n):
    """segment index per ayah (0-based list length n)."""
    lab, idx = [], -1
    starts = {a for a, _ in seg_s}
    for a in range(1, n + 1):
        if a in starts:
            idx += 1
        lab.append(idx)
    return lab


def pk_wd(ref, hyp, sizes, k):
    """Pooled Pk and WindowDiff (ref/hyp: surah -> segs); windows of k ayahs
    slide inside each surah (no windows across surahs).
    Pk: window (i, i+k) disagrees if ref and hyp differ on 'same segment'.
    WindowDiff: window of k+1 ayahs i..i+k disagrees if the number of
    boundaries inside differs between ref and hyp."""
    pk_err = pk_n = wd_err = wd_n = 0
    for s, n in sizes.items():
        lr, lh = labels(ref[s], n), labels(hyp[s], n)
        for i in range(0, n - k):
            pk_n += 1
            pk_err += (lr[i] == lr[i + k]) != (lh[i] == lh[i + k])
            wd_n += 1
            wd_err += (lr[i + k] - lr[i]) != (lh[i + k] - lh[i])
    return (pk_err / pk_n if pk_n else np.nan, wd_err / wd_n if wd_n else np.nan)


def window_k(seg, sizes):
    n_pass = sum(len(v) for v in seg.values())
    return max(2, int(round(sum(sizes.values()) / (2 * n_pass))))


# --------------------------------------------------------------------- main
def run(atlas_csv=ATLAS_CSV, formula_csv=FORMULA_CSV, oath_csv=OATH_CSV, out_dir=OUT, write=True):
    atlas = pd.read_csv(atlas_csv, usecols=ATLAS_USECOLS)
    formula, oath = load_optional(formula_csv, oath_csv)
    specs = variant_specs(formula is not None, oath is not None)
    segs, sizes, rej = build_segmentations(atlas, formula, oath, specs)
    used = {v: ";".join(srcs) for v, (srcs, _, _) in specs.items()}

    rows = []
    for v in specs:
        for s in sorted(sizes):
            lst = segs[v][s]
            for i, (a, src) in enumerate(lst):
                end = lst[i + 1][0] - 1 if i + 1 < len(lst) else sizes[s]
                rows.append({"variant": v, "passage_id": f"{v}:S{s:03d}:P{i + 1:02d}", "surah": s,
                             "ayah_start": a, "ayah_end": end, "n_ayahs": end - a + 1,
                             "start_boundary_sources": src, "sources_used": used[v]})
    passages = pd.DataFrame(rows)

    bsets = {v: boundary_set(segs[v]) for v in specs}
    kref = {v: window_k(segs[v], sizes) for v in specs}
    st = []
    for r, h in itertools.permutations(list(specs), 2):
        pk, wd = pk_wd(segs[r], segs[h], sizes, kref[r])
        p0, r0, f0 = prf(bsets[r], bsets[h], 0)
        p1, r1, f1 = prf(bsets[r], bsets[h], TOL)
        st.append({"reference_variant": r, "hypothesis_variant": h, "n_ref_boundaries": len(bsets[r]),
                   "n_hyp_boundaries": len(bsets[h]), "precision_exact": p0, "recall_exact": r0, "f1_exact": f0,
                   "precision_pm1": p1, "recall_pm1": r1, "f1_pm1": f1,
                   "window_k": kref[r], "pk": pk, "windowdiff": wd})
    stab = pd.DataFrame(st)

    # summary (long format)
    sm = []

    def add(section, variant, metric, value):
        sm.append({"section": section, "variant": variant, "metric": metric, "value": value})

    for v in specs:
        d = passages[passages.variant == v]
        add("variant_shape", v, "n_passages", len(d))
        add("variant_shape", v, "n_boundaries", len(bsets[v]))
        add("variant_shape", v, "mean_passage_ayahs", d.n_ayahs.mean())
        add("variant_shape", v, "median_passage_ayahs", d.n_ayahs.median())
        add("variant_shape", v, "min_passage_ayahs", d.n_ayahs.min())
        add("variant_shape", v, "max_passage_ayahs", d.n_ayahs.max())
        add("variant_shape", v, "n_single_passage_surahs", int((d.groupby("surah").size() == 1).sum()))
    for v in specs:
        for key, val in rej[v].items():
            add("acceptance", v, key, val)
    for src in ["rhyme", "ruku", "formula", "oath"]:
        d = passages[(passages.variant == "full") & (passages.start_boundary_sources.str.split(";").apply(lambda x: src in x))]
        add("full_boundary_sources", "full", f"n_starts_nominated_by_{src}", len(d))
    add("inputs_present", "full", "closing_formulas_present", int(formula is not None))
    add("inputs_present", "full", "oaths_present", int(oath is not None))
    # rhyme vs ruku coincidence (descriptive; test already in discover_atlas.py Q1).
    # Primary rows use the merged rhyme family; the unmerged class is kept for comparison.
    ru_all, rh_all = set(), {}
    at = atlas.sort_values(["surah", "ayah"]).reset_index(drop=True)
    at = at.assign(rhyme_family=rhyme_family(at))
    for s, g in at.groupby("surah"):
        ru_all |= {(int(s), int(a)) for a, f in zip(g.ayah, g.ruku_global_start) if f and a > 1}
        for col, name in (("rhyme_family", "rhyme_family"), ("rhy_rhyme_class", "rhyme_class_unmerged")):
            cls = g[col].astype(str).tolist()
            for k in (1, K_DEFAULT):
                rh_all.setdefault((name, k), set()).update((int(s), a) for a in rhyme_starts(cls, k))
    for (name, k), rb in sorted(rh_all.items()):
        tag = f"{name}_run>={k}"
        add("rhyme_vs_ruku", tag, "n_rhyme_boundaries", len(rb))
        add("rhyme_vs_ruku", tag, "n_ruku_boundaries", len(ru_all))
        add("rhyme_vs_ruku", tag, "n_exact_coincide", len(rb & ru_all))
        p0, r0, _ = prf(ru_all, rb, 0)
        p1, r1, _ = prf(ru_all, rb, TOL)
        add("rhyme_vs_ruku", tag, "share_of_ruku_starts_with_rhyme_start_exact", r0)
        add("rhyme_vs_ruku", tag, "share_of_rhyme_starts_that_are_ruku_starts_exact", p0)
        add("rhyme_vs_ruku", tag, "share_of_ruku_starts_with_rhyme_start_pm1", r1)
        add("rhyme_vs_ruku", tag, "share_of_rhyme_starts_within_1_of_ruku_start", p1)
    summ = pd.DataFrame(sm)

    if write:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        def w(df, name, keys, desc):
            df = df.copy()
            for c in df.columns:
                if df[c].dtype.kind == "f":
                    df[c] = df[c].round(10)
            p = out_dir / name
            df.to_csv(p, index=False, lineterminator="\n")
            inputs = [ATLAS_CSV] + [x for x in (FORMULA_CSV, OATH_CSV) if Path(x).exists()]
            write_manifest(p, df, "src/exploratory/passage_segmentation.py", inputs, keys, desc,
                           "BASELINE passage segmentation from rhyme-family, ruku and (if present) formula/oath boundaries, "
                           "priority-ordered acceptance. "
                           "No nature words, no revelation period/order, no third-party text.",
                           extra={"dataset_layer": "results/exploratory",
                                  "status": "exploratory (not pre-registered)",
                                  "parameters": {"k_default": K_DEFAULT, "m_default": M_DEFAULT, "tolerance": TOL,
                                                 "closing_formulas_used": formula is not None,
                                                 "oaths_used": oath is not None,
                                                 "atlas_columns": ATLAS_USECOLS,
                                                 "rhyme_rule": "family = rhy_rhyme_pre_vowel (waw/ya merged) + "
                                                               "rhy_rhyme_consonant, as A1 closing_formulas.load_atlas",
                                                 "acceptance_rule": "priority: more sources, then rhyme/ruku before "
                                                                    "formula/oath-only, then position; keep every passage >= m",
                                                 "variants": {v: {"sources": s, "k": k, "m": m} for v, (s, k, m) in specs.items()}}})
        w(passages, "passages.csv", ["variant", "passage_id"], {
            "variant": "Named segmentation variant.", "passage_id": "variant:Ssss:Pnn.",
            "surah": "Surah number.", "ayah_start": "First ayah of passage.", "ayah_end": "Last ayah of passage.",
            "n_ayahs": "Passage length in ayahs.",
            "start_boundary_sources": "Sources nominating this start (surah_start, rhyme, ruku, formula, oath; ';' separated).",
            "sources_used": "Sources enabled in this variant that were available."})
        w(stab, "segmentation_stability.csv", ["reference_variant", "hypothesis_variant"], {
            "reference_variant": "Variant treated as reference.", "hypothesis_variant": "Variant compared to it.",
            "n_ref_boundaries": "Internal passage starts (ayah>1) in reference.", "n_hyp_boundaries": "Same, hypothesis.",
            "precision_exact": "Share of hypothesis boundaries equal to a reference boundary.",
            "recall_exact": "Share of reference boundaries found exactly.", "f1_exact": "Harmonic mean.",
            "precision_pm1": "As precision_exact, tolerance +-1 ayah.", "recall_pm1": "As recall_exact, +-1 ayah.",
            "f1_pm1": "F1 with +-1 tolerance.", "window_k": "Pk window = max(2, round(half mean reference passage length)).",
            "pk": "Pk error, pooled over surahs, window k.", "windowdiff": "WindowDiff error, pooled, window k+1 ayahs."})
        w(summ, "segmentation_summary.csv", ["section", "variant", "metric"], {
            "section": "Block of the summary.", "variant": "Variant, or rhyme definition and run threshold, the metric describes.",
            "metric": "Metric name.", "value": "Computed value."})
    return passages, stab, summ


if __name__ == "__main__":
    p, s, m = run()
    print(m.to_string())
