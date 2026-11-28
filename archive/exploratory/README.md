# Archived exploratory analyses

Files here are **kept for transparency and history, not for use**. They are excluded from the
feature catalog and the analysis registry (which scan only `data/`, `results/`, `src/`, `tests/`),
are not maintained, and must not be cited as findings or used as inputs.

Files were moved with `git mv`, so their full history is preserved (`git log --follow <file>`).

## `global_numerical_architecture/` (archived 2026-11-27)

**Script:** `analyze_global_numerical_architecture.py` (formerly `src/`).
**Outputs (11, formerly `results/`):** `surah_number_properties.csv`,
`surah_feature_arithmetic.csv`, `ayah_feature_arithmetic.csv`,
`surah_feature_prime_summary.csv`, `surah_remainder_distributions.csv`,
`surah_digit_analysis.csv`, `surah_number_relationships.csv`,
`global_numerical_totals.csv`, `surah_numeric_feature_distributions.csv`,
`surah_numeric_spearman_matrix.csv`, `surah_numeric_correlation_pairs.csv`.

**Why archived.** The script tests surah numbers and per-surah / per-ayah count values for
primality, parity, digit sums, digit products, reversed digits and remainders modulo 7, 19,
23 and 97. These are numerology-style properties. Their outputs:

* have no stated hypothesis, null model or multiplicity correction, so any "pattern"
  among them reflects the size of the search space, not a finding;
* depend on counting conventions that are not unique (see
  `docs/word_count_conventions.md`: word and letter totals change with the edition and the
  letter rule) and on the Kufi verse division (other classical systems give other ayah counts);
* fall outside the project's research rules, which exclude claims of numerical significance.

The family was archived **as a unit**. Four outputs are descriptive (global totals, feature
distributions, the Spearman matrix and the correlation pairs), but they are by-products of the
same script, and leaving them in `results/` would orphan them without a producer. Canonical totals
are maintained by the audited master tables instead.

**Not runnable from here, by design.** The script resolves paths relative to its own location,
so run from this folder it cannot find `data/processed/` and stops before writing anything. It
therefore cannot overwrite live results. To rerun it historically, check out a commit before the
archive move.
