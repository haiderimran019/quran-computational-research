# Statistical research-readiness assessment

**Scope:** Static review of the existing result schemas and sequential
continuity analysis scripts. No new hypothesis tests were run and no
statistical finding is asserted here.

## Demonstrated strengths

- Several scripts use fixed random seeds, plus-one Monte Carlo permutation
  p-values, and Benjamini–Hochberg adjusted values.
- Sequential trend checks include rank-based estimates and outlier
  sensitivity analyses.
- The repository includes polynomial detrending robustness and block-size
  permutation outputs rather than relying on one specification alone.
- Some effect-size summaries and bootstrap intervals exist for selected
  outputs.

## Gaps requiring resolution before confirmatory claims

1. `src/test_continuity_detrending_robustness.py` evaluates seven features at
   four polynomial degrees and adjusts within those 28 tests. It permutes
   fitted residual values as if exchangeable. This breaks serial structure and
   does not establish that the fitted-residual permutation is a valid null for
   ordered continuity. The script reports correlations and p-values, but no
   confidence intervals or full analysis manifest.
2. `src/est_block_permutation_continuity.py` adds block sizes 2–6, but its
   shuffled blocks change boundary adjacencies and use a partial final block.
   This is a sensitivity analysis, not a generally justified dependence-aware
   null without a stated exchangeability argument. Its FDR family spans the
   feature-by-block rows in that output only.
3. Multiple scripts and result files examine overlapping features, subsets,
   detrending degrees, length thresholds, and analysis choices. Per-script
   FDR does not account for the overall exploratory search. A repository-wide
   output registry now exists, but it does not establish a pre-specified
   confirmatory analysis record or account for the full exploratory search.
4. Results do not consistently record effect-size intervals, null-model
   rationale, assumptions, exact input hashes, selection criteria, and
   correction family. Some outputs report p-values with limited uncertainty
   context. Inference cannot be reconstructed from a result CSV alone.
5. Ayahs within a surah and neighboring surahs are ordered and potentially
   dependent. A row permutation or ordinary independent-sample test should not
   be treated as valid without an explicit design that handles the dependence.
6. Length and coverage controls vary by analysis. The established distinction
   between 82,459 raw whitespace tokens and 77,881 letter-bearing word
   occurrences must be respected; models that use an unlabeled legacy
   `word_count` risk denominator misinterpretation.

## Registry checkpoint

- `docs/analysis_registry.json` and `docs/analysis_registry.md` register every
  result CSV and group outputs by their mapped producer. They include input
  and producer hashes, output hashes, result-schema indicators, and explicit
  unresolved producer records.
- Static method metadata was added for continuity/detrending and sequential
  trend scripts, including tested variants, nulls, dependence assumptions,
  effect summaries, interval availability, selection, and multiplicity scope.
- The registry does not run or reinterpret tests. Results remain exploratory;
  unmapped or unreviewed families are not presented as having known methods.

## Next statistical infrastructure

- Resolve unmapped producers and manually review remaining analysis families.
- Keep any future confirmatory analysis separate from exploratory results and
  lock its feature family and selection rules before examining new test
  results.
- Keep any future confirmatory analysis separate from exploratory results and
  lock its feature family and selection rules before examining new test
  results.
- Require dependence-aware resampling rationale and sensitivity reporting;
  document finite-sample and Monte Carlo uncertainty.
- Report effect sizes and uncertainty intervals alongside adjusted p-values,
  and record all tested variants, including inconclusive results.
- Do not infer religious or textual conclusions from statistical coincidence;
  do not begin model training in this phase.
