# S1. Is bringing science into nature verses a modern invention?

**Layers:** measures what scholars wrote (b). It says nothing about whether a scientific reading is right.

**Hypotheses**
- **H1a.** Medieval authors (died 500-1299 AH) already cited the natural philosophy of their time more on nature verses than on plain verses.
- **H1b.** The nature-minus-plain gap is larger in modern works (died 1320 AH or later) than in medieval ones.

**Data.** `tafsir.parquet`; entries spanning at most 3 verses. Groups from `src/kg/study_sets.py`. An entry is *nature* if any of
its verses is core nature, *plain* if all are plain. Works: not "gloss", at least 20 nature and 100 plain entries
(62 works; 32 medieval, 14 modern). Text is normalised and `SURAH_NAME_WORDS` removed. Terms: `prereg/lists/science_terms.csv`.

**Measure.** Per work and group: g = log((terms + 0.5) / (words + 0.5)). Gap = g(nature) - g(plain).
H1a uses the "old" list. H1b uses "old" + "modern" together, so old and new science count equally.

**Test.**
- H1a: mean gap over the 32 medieval works. Null: shuffle nature/plain labels over verses inside surah x verse-length fifth,
  the same shuffle for all works, 2,000 times. One-sided (greater).
- H1b: mean modern gap minus mean medieval gap. Null: shuffle the era label over the 46 works, 10,000 times. One-sided (greater).

**Controls.** (1) The "placebo" grammar terms, same tests: should show no gap. (2) "modern_other" social terms: if their nature gap
rises as much, H1b only reflects modern style. (3) Legal verses instead of plain. (4) Repeat with sentences copied from earlier works
(8+ word runs on the same verse) removed. (5) Leave out each work in turn.

**What "no" means.** H1a is "no" if adjusted p >= 0.05 or the mean rate ratio is below 1.25. H1b the same. Read together:

| H1a | H1b | Conclusion |
|---|---|---|
| yes | no | an old habit, not a modern invention |
| yes | yes | an old habit that grew |
| no | yes | a modern invention |
| no | no | no special link between nature verses and science |

If a placebo gap is more than half the science gap, the result is not claimed.

**Already seen.** About 20 verses read by eye in Phase 4, including Ibn Ashur and Tantawi using modern science, and Alusi and Razi
citing philosophers. So both directions were half expected. No rates were computed.
