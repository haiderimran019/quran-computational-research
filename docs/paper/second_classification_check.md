# Robustness check: a second Makki/Madani classification (exploratory, post hoc)

**Status:** specified 2026-12-17, after the single pre-registered run (`d06c996`). This check
is **not part of the pre-registration**. Its results are exploratory and cannot change any
confirmatory verdict. It was asked for while drafting the paper, to show whether the results
depend on which traditional classification is used.

**Order of work:** this specification was written before the script was written or run. It was
not committed before the run (the project's usual safeguard). What limits the freedom here is
that nothing new is chosen: the code, variables, strata, seed, test and number of permutations
are exactly those of the pre-registered primary analysis; only the surah labels change.

## Classification used in the pre-registration

Tanzil's "Revelation Order" table, which says it follows al-Zanjānī's *Tārīkh al-Qurʾān*:
86 Makki and 28 Madani surahs. This was chosen in advance (`docs/revelation_sources.md`,
decision 2026-11-27) because it is machine-readable, has a fixed raw copy with a hash, and agrees
114/114 with two other transcriptions of the traditional (Egyptian standard) list. Those three
sources are probably not independent of each other.

## Second classification

Nöldeke's chronology, as tabulated by Robinson (2003, *Discovering the Qur'an*, pp. 25–97) and
transcribed in Wikipedia's "List of chapters in the Quran" (revision 1385978971). The repository
holds it as `data/processed/revelation/noldeke_order_interim.csv`, status
`interim_unverified_secondary` (no second machine-readable source to cross-check).

* Nöldeke places 90 surahs in three Meccan periods and 24 in a Medinan period, so his Medinan
  surahs are ranks 91–114. In this file they are 2, 98, 64, 62, 8, 47, 3, 61, 57, 4, 65, 59, 33,
  63, 24, 58, 22, 48, 66, 60, 110, 49, 9, 5.
* Every Nöldeke-Medinan surah is also Tanzil-Medinan. The only disagreement: **13 (al-Raʿd),
  55 (al-Raḥmān), 76 (al-Insān) and 99 (al-Zalzala)** are Madani in Tanzil and Meccan in Nöldeke.

## What is run

C1, C2 and C3 exactly as in the pre-registration (section 5): CMH common odds ratio within
verse-length deciles; two-sided p from 10,000 surah-label permutations (24 Madani labels shuffled
across 114 surahs); 95 % CI from 2,000 surah bootstraps stratified by period; Holm over the three
tests; seed 20261218. Plus the surah-level check (f), with the same settings. No exception
verses are applied (Nöldeke's table has none).

Reported: the three odds ratios, CIs, Holm p values, and the surah-level AUCs, beside the
pre-registered values. Any difference in direction or significance is reported as it comes out.
