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
  (`surah, ayah, rhy_rhyme_class, ruku_global_start`).
* `rhy_rhyme_class` is built by `src/atlas/build_angles.py` from the Tanzil Uthmani text. It is the
  long-vowel letter (alif, waw, ya) before the last skeleton letter, plus that letter.
* `ruku_global_start` is built by `src/atlas/build_structure.py` from
  `data/raw/tanzil_metadata/quran-data.xml` (CC BY 3.0, Tanzil.info; the atlas manifest records
  the licence). The rukuʿ is a later editorial division, not part of the text.
* Optional, used only if the file exists:
  `results/exploratory/closing_formulas/closing_formulas.csv` (`surah, ayah, is_ayah_final`) and
  `results/exploratory/oaths/oath_series.csv` (`surah, ayah_start`).
  The manifest parameters and the `sources_used` column say which were used.

## Rule

A candidate boundary means "a new passage may start at ayah a" (a > 1).

* **rhyme:** a starts a new rhyme-class run, and that run lasts at least k ayahs.
* **ruku:** a is a rukuʿ start.
* **formula:** ayah a-1 has `is_ayah_final` True (the passage may end there).
* **oath:** a is an `ayah_start` of an oath series.

The variant takes the union of its sources. It scans candidates left to right and accepts one if
it is at least m ayahs after the last accepted start and leaves at least m ayahs to the surah end.
A surah shorter than 2m ayahs is therefore one passage.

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
| full | 1013 | 899 | 6.16 | 5 | 30 |
| full_k2 | 1241 | 1127 | 5.02 | 4 | 22 |
| full_k5 | 830 | 716 | 7.51 | 6 | 38 |
| full_m2 | 1170 | 1056 | 5.33 | 4 | 30 |
| full_m5 | 770 | 656 | 8.10 | 7 | 30 |
| rhyme_only | 619 | 505 | 10.07 | 8 | 81 |
| ruku_only | 553 | 439 | 11.28 | 10 | 53 |
| rhyme_plus_ruku | 878 | 764 | 7.10 | 6 | 30 |
| rhyme_plus_ruku_k2 | 1150 | 1036 | 5.42 | 5 | 22 |
| rhyme_plus_ruku_k5 | 650 | 536 | 9.59 | 8 | 53 |
| rhyme_plus_ruku_m2 | 949 | 835 | 6.57 | 6 | 30 |
| rhyme_plus_ruku_m5 | 717 | 603 | 8.70 | 8 | 30 |

Single-passage surahs: 31 (rhyme_only), 37 (ruku_only), 25 (rhyme_plus_ruku), 24 (full).

In `full`, the 899 accepted boundaries were nominated by: rhyme 403, rukuʿ 335, closing formula
237, oath 31 (a boundary can have more than one source). Against `rhyme_plus_ruku`, `full` has
boundary F1 0.824 exact and 0.886 within ±1, Pk 0.093: adding formulas and oaths mainly adds
boundaries (764 → 899) rather than moving existing ones.

**Rhyme versus rukuʿ (descriptive).** `discover_atlas.py` (Q1) already tested whether rhyme
changes coincide with rukuʿ starts more than chance. That test is not repeated. Here, 442 ayahs
start a rukuʿ inside a surah. Of 3,366 rhyme changes (k = 1), 302 coincide exactly with a rukuʿ
start. 68.3% of rukuʿ starts have a rhyme change at that ayah, and 87.8% within ±1. With k = 3
(522 sustained rhyme shifts) only 51 coincide exactly. 11.5% of rukuʿ starts have one exactly,
27.6% within ±1.

**Stability, reference `rhyme_plus_ruku`.**

| Hypothesis | F1 exact | F1 ±1 | Pk | WindowDiff |
|---|---|---|---|---|
| rhyme_only | 0.692 | 0.747 | 0.199 | 0.211 |
| ruku_only | 0.625 | 0.683 | 0.238 | 0.250 |
| k2 | 0.724 | 0.767 | 0.199 | 0.225 |
| k5 | 0.774 | 0.808 | 0.157 | 0.168 |
| m2 | 0.954 | 0.956 | 0.023 | 0.045 |
| m5 | 0.856 | 0.866 | 0.104 | 0.119 |

Reference window k is 4 ayahs. `rhyme_only` against `ruku_only`: F1 exact 0.108, F1 ±1 0.256,
Pk 0.485 (k = 5) and 0.508 (k = 6, reversed). The two sources mostly disagree. The union is
sensitive to k, much less to m.

## Limitations

* The rukuʿ is an editorial division. Rhyme is a surface sound feature. Neither is a validated
  discourse boundary. There is no gold standard, so agreement shows stability, not correctness.
* Rhyme class uses the last letters of the Uthmani skeleton only, not recitation.
* Formula and oath boundaries come from two heuristic builds (A1, A2) whose own validation is
  pending human checks; errors there propagate here.
* Greedy left-to-right acceptance depends on order: an early weak boundary can block a later one.
* Pk and WindowDiff are pooled over surahs, so long surahs weigh more.
* k and m are conventions. The table above shows how much the result moves.

## Needs human review

* Whether k = 3 and m = 3 are sensible; a hand check of a few surahs (for example 2, 3, 55, 77).
* Whether a closing formula should end a passage in every case or only some formula classes
  (the rule uses any `is_ayah_final` True; this may be dense).
* Whether oath series should always start a passage.
