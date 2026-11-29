# Baseline passage segmentation

**Status: EXPLORATORY (not pre-registered). This is a BASELINE.** No nature words, no revelation
period or order, and no third-party text are used.

**Serves:** Q1 (verse-ending cognition: links a closing formula to the passage it closes) and
Q8 (passage units). Also Q3 (iltifat across passage edges), Q5 and Q9.

Script: `src/exploratory/passage_segmentation.py`. Tests: `tests/test_passage_segmentation.py`.
Outputs: `results/exploratory/segmentation/` (`passages.csv`, `segmentation_stability.csv`,
`segmentation_summary.csv`, each with a manifest).

## Inputs

* `data/processed/atlas/ayah_atlas.csv`, read with an explicit column list
  (`surah, ayah, rhy_rhyme_pre_vowel, rhy_rhyme_consonant, rhy_rhyme_class, ruku_global_start`).
* The rhyme columns are built by `src/atlas/build_angles.py` from the Tanzil Uthmani text.
  `rhy_rhyme_pre_vowel` is the long-vowel letter (alif, waw, ya) before the last skeleton letter,
  `rhy_rhyme_consonant` is that letter, and `rhy_rhyme_class` is the two joined.
* **Rhyme family** (used for all boundaries): the same rule as A1
  (`src/exploratory/closing_formulas.py`, `load_atlas`): pre-vowel waw and ya are merged, then the
  consonant is appended, so -ūn (ون) and -īn (ين) rhyme together. A test checks that A3's family
  equals A1's `rhyme_family` for every ayah. `rhy_rhyme_class` (unmerged) is read only for the
  descriptive rhyme-versus-rukuʿ comparison rows.
* `ruku_global_start` is built by `src/atlas/build_structure.py` from
  `data/raw/tanzil_metadata/quran-data.xml` (CC BY 3.0, Tanzil.info; the atlas manifest records
  the licence). The rukuʿ is a later editorial division, not part of the text.
* Optional, used only if the file exists:
  `results/exploratory/closing_formulas/closing_formulas.csv` (`surah, ayah, is_ayah_final`) and
  `results/exploratory/oaths/oath_series.csv` (`surah, ayah_start`).
  The manifest parameters and the `sources_used` column say which were used.

## Rule

A candidate boundary means "a new passage may start at ayah a" (a > 1).

* **rhyme:** a starts a new rhyme-family run, and that run lasts at least k ayahs.
* **ruku:** a is a rukuʿ start.
* **formula:** ayah a-1 has `is_ayah_final` True (the passage may end there).
* **oath:** a is an `ayah_start` of an oath series.

The variant takes the union of its sources. Candidates are then processed in **priority order**:

1. more nominating sources first;
2. at equal count, a candidate nominated by rhyme or rukuʿ before one nominated only by
   formula and/or oath;
3. then by position (earlier first).

A candidate is accepted if every passage stays at least m ayahs long given the starts already
accepted (it is at least m ayahs from every accepted start, including ayah 1, on both sides) and it
leaves at least m ayahs to the surah end. A surah shorter than 2m ayahs is therefore one passage,
and a single-source start can never block a candidate with more sources. With one source type
(`rhyme_only`, `ruku_only`) the rule is the same as a left-to-right scan.

The earlier version scanned left to right, so an early single-source start could block a
multi-source candidate within m-1 ayahs (for example a formula-only start at 7:58 blocked the
rukuʿ+formula start at 7:59). Recomputed with that old rule and the unmerged class, 27
multi-source candidates in `full` were displaced this way. Under the priority rule the count is
**0 in every variant** (`segmentation_summary.csv`, section `acceptance`, metric
`n_multi_source_displaced_by_fewer_sources`). In `full`, all 107 multi-source candidates are
accepted. The only rejected multi-source candidates are in perturbation variants: `full_k2` 9
(5 at a surah edge, 4 blocked by a start with as many or more sources), `full_m5` 4 (2 and 2),
`rhyme_plus_ruku_k2` 1 (blocked), `rhyme_plus_ruku_m5` 1 (surah edge).

Defaults: **k = 3, m = 3**. Rationale, fixed in advance: a rhyme run of one or two ayahs is
flicker; a passage of under three ayahs is too short to be a unit of discourse. They were not
tuned on any outcome. Perturbations use k = 2, 5 and m = 2, 5.

Variants: `rhyme_only`, `ruku_only`, `rhyme_plus_ruku`, `full` (adds formula/oath if present;
equal to `rhyme_plus_ruku` otherwise), and `<base>_k2/_k5/_m2/_m5` for `rhyme_plus_ruku` (and for
`full` when formula or oath files exist).

## Agreement measures (implemented in the script)

* Boundary precision, recall and F1 over internal starts (ayah > 1), pooled over surahs; exact and
  within ±1 ayah. Reference and hypothesis are swapped for the other direction.
* **Pk:** window k = max(2, round(half the mean reference passage length)). For each position
  inside a surah, compare "same passage" for ayahs i and i+k in reference and hypothesis. Share of
  disagreements, pooled. Windows do not cross surahs.
* **WindowDiff:** windows of k+1 ayahs; a disagreement when the number of boundaries inside differs.

## Results (computed from the outputs)

This run used both optional inputs: `results/exploratory/closing_formulas/closing_formulas.csv`
and `results/exploratory/oaths/oath_series.csv` (recorded in the manifest and in
`segmentation_summary.csv`, section `inputs_present`).

| Variant | Passages | Boundaries | Mean ayahs | Median | Max |
|---|---|---|---|---|---|
| full | 973 | 859 | 6.41 | 6 | 30 |
| full_k2 | 1105 | 991 | 5.64 | 5 | 26 |
| full_k5 | 851 | 737 | 7.33 | 6 | 30 |
| full_m2 | 1143 | 1029 | 5.46 | 5 | 30 |
| full_m5 | 741 | 627 | 8.42 | 8 | 30 |
| rhyme_only | 576 | 462 | 10.83 | 8 | 70 |
| ruku_only | 553 | 439 | 11.28 | 10 | 53 |
| rhyme_plus_ruku | 846 | 732 | 7.37 | 6 | 30 |
| rhyme_plus_ruku_k2 | 991 | 877 | 6.29 | 5 | 26 |
| rhyme_plus_ruku_k5 | 706 | 592 | 8.83 | 8 | 30 |
| rhyme_plus_ruku_m2 | 911 | 797 | 6.85 | 6 | 30 |
| rhyme_plus_ruku_m5 | 695 | 581 | 8.97 | 8 | 30 |

Single-passage surahs: 26 (rhyme_only), 37 (ruku_only), 22 (rhyme_plus_ruku), 21 (full).

In `full`, the 859 accepted boundaries were nominated by: rhyme 394, rukuʿ 382, closing formula
162, oath 30 (a boundary can have more than one source). Against `rhyme_plus_ruku`, `full` has
boundary F1 0.899 exact and 0.911 within ±1, Pk 0.080: adding formulas and oaths mainly adds
boundaries (732 → 859) rather than moving existing ones.

Effect of the two changes. Before them (unmerged class, left-to-right scan) `full` had 899
boundaries, 403 of them nominated by rhyme. 182 of those 403 were a switch between -ūn and -īn
only, which the merged family no longer counts. The priority rule moves boundaries from
formula-only starts to rukuʿ starts (formula 237 → 162, rukuʿ 335 → 382).

**Rhyme versus rukuʿ (descriptive).** `discover_atlas.py` (Q1) already tested whether rhyme
changes coincide with rukuʿ starts more than chance. That test is not repeated. 442 ayahs start a
rukuʿ inside a surah. The rows below use the merged family (as the boundaries do), with the
unmerged class for comparison (`segmentation_summary.csv`, section `rhyme_vs_ruku`, variants
`rhyme_family_run>=k` and `rhyme_class_unmerged_run>=k`).

| Rhyme definition | Rhyme starts | Exact coincide with rukuʿ | Rukuʿ starts with rhyme start, exact | within ±1 | Rhyme starts within ±1 of rukuʿ |
|---|---|---|---|---|---|
| family, run ≥ 1 | 2,216 | 204 | 46.2% | 62.0% | 24.3% |
| family, run ≥ 3 | 485 | 46 | 10.4% | 26.2% | 23.9% |
| unmerged class, run ≥ 1 | 3,366 | 302 | 68.3% | 87.8% | 23.7% |
| unmerged class, run ≥ 3 | 522 | 51 | 11.5% | 27.6% | 23.2% |

Merging -ūn/-īn removes 1,150 of the 3,366 single-ayah rhyme changes. 98 of the 302 exact
rukuʿ coincidences were -ūn/-īn switches only. Sustained (run ≥ 3) shifts barely move (522 → 485).

**Stability, reference `rhyme_plus_ruku`.**

| Hypothesis | F1 exact | F1 ±1 | Pk | WindowDiff |
|---|---|---|---|---|
| full | 0.899 | 0.911 | 0.080 | 0.092 |
| rhyme_only | 0.675 | 0.735 | 0.204 | 0.213 |
| ruku_only | 0.640 | 0.699 | 0.218 | 0.228 |
| k2 | 0.835 | 0.863 | 0.107 | 0.122 |
| k5 | 0.856 | 0.878 | 0.097 | 0.104 |
| m2 | 0.957 | 0.957 | 0.021 | 0.041 |
| m5 | 0.859 | 0.870 | 0.099 | 0.111 |

Reference window k is 4 ayahs. `rhyme_only` against `ruku_only`: F1 exact 0.102, F1 ±1 0.257,
Pk 0.473 (k = 5) and 0.498 (k = 6, reversed). The two sources mostly disagree. With the merged
family the union is less sensitive to k than before (F1 exact for k2 0.724 → 0.835, k5
0.774 → 0.856), and still little sensitive to m.

## Limitations

* The rukuʿ is an editorial division. Rhyme is a surface sound feature. Neither is a validated
  discourse boundary. There is no gold standard, so agreement shows stability, not correctness.
* Rhyme class uses the last letters of the Uthmani skeleton only, not recitation.
* Formula and oath boundaries come from two heuristic builds (A1, A2) whose own validation is
  pending human checks; errors there propagate here.
* Priority acceptance still depends on order among candidates with the same priority (same
  number of sources and tier): the earlier one wins. Source count is a crude strength measure;
  two weak sources outrank one strong one.
* The rhyme family merges -ūn and -īn only (pre-vowel waw/ya), as in A1. Other near-rhymes
  (for example -īm with -īn) remain distinct.
* Pk and WindowDiff are pooled over surahs, so long surahs weigh more.
* k and m are conventions. The table above shows how much the result moves.

## Needs human review

* Whether k = 3 and m = 3 are sensible; a hand check of a few surahs (for example 2, 3, 55, 77).
  The tests pin hand-derived answers for surahs 49, 59, 62, 63, 100 and 107.
* Whether a closing formula should end a passage in every case or only some formula classes
  (the rule uses any `is_ayah_final` True; this may be dense).
* Whether oath series should always start a passage.
