# Analysis and Results Registry

Generated from `docs/feature_catalog.json` by `src/build_analysis_registry.py`.
This registry inventories result CSVs and records reviewed methods; it does not endorse their inferential validity or assert findings.

- Result datasets: 210
- Producer families: 60
- Datasets without a mapped producer: 7
- Confirmatory preregistration: none recorded in the reviewed project documentation.

## Families

### `src/analyze_all_surah_trend_robustness`

- **Producer(s):** `src/analyze_all_surah_trend_robustness.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/all_surah_trend_robustness.csv`
  - `results/all_surah_trend_robustness_20plus.csv`
- **Question:** Compare per-surah rank correlations and linear/robust slopes for ayah-order trends.
- **Tested variants:** {'measurements': ['letter_count', 'word_count'], 'correlations': ['Spearman', 'Kendall'], 'slopes': ['ordinary least squares', 'Theil-Sen'], 'minimum_ayahs_per_surah': 5, 'sensitivity_subset': 'surahs with at least 20 ayahs'}
- **Null model:** Default SciPy Spearman and Kendall tests for zero association.
- **Dependence assumptions:** No serial-dependence model is used for ayah-level tests within a surah. The script does not justify independent ayah observations.
- **Effect estimates:** ['Spearman and Kendall correlations', 'OLS and Theil-Sen slopes']
- **Confidence intervals:** Theil-Sen lower/upper bounds are available from the library call but are not saved by this script; no other intervals are reported.
- **Multiplicity scope:** Benjamini-Hochberg adjustment separately across surahs for each of four measurement-by-correlation columns. No correction spans the four families or related scripts.
- **Selection / normalization:** Surahs with fewer than five ayahs are excluded; the 20-ayah output is a post hoc subset of the full results. Word-count normalization is inherited from the input.

### `src/analyze_ayah_length_patterns`

- **Producer(s):** `src/analyze_ayah_length_patterns.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/raw/quran-uthmani.txt`
- **Outputs:**
  - `results/ayah_length_statistics.csv`
  - `results/surah_length_statistics.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_ayah_length_sequences`

- **Producer(s):** `src/analyze_ayah_length_sequences.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/ayah_direction_sequences.csv`
  - `results/ayah_sequence_statistics_by_surah.csv`
  - `results/ayah_three_length_sequences.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_ayah_position_patterns`

- **Producer(s):** `src/analyze_ayah_position_patterns.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/ayah_position_pairwise_tests.csv`
  - `results/ayah_position_summary.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_long_cluster_features`

- **Producer(s):** `src/analyze_long_cluster_features.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_counts_by_surah.csv`, `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/long_cluster_letter_differences.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_morphology_coverage_bias`

- **Producer(s):** `src/analyze_morphology_coverage_bias.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/unified_morphology_word_dataset.csv`
- **Outputs:**
  - `results/root_coverage_bias_tests.csv`
  - `results/root_coverage_by_frequency_group.csv`
  - `results/root_coverage_by_pos.csv`
  - `results/root_coverage_by_surah.csv`
  - `results/root_coverage_by_word_length.csv`
  - `results/root_coverage_by_word_type.csv`
  - `results/root_coverage_word_type_categories.csv`
  - `results/root_missing_word_records.csv`
  - `results/root_never_annotated_word_types.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_sequential_ayah_trends`

- **Producer(s):** `src/analyze_sequential_ayah_trends.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/sequential_ayah_trends.csv`
- **Question:** Estimate within-surah monotonic associations between ayah order and letter/word counts.
- **Tested variants:** {'measurements': ['letter_count', 'word_count'], 'minimum_ayahs_per_surah': 5, 'method': 'Spearman rank correlation'}
- **Null model:** Default SciPy Spearman test for zero rank association.
- **Dependence assumptions:** The per-surah rank test does not model serial dependence among adjacent ayahs; no dependence adjustment is specified.
- **Effect estimates:** ['Per-surah Spearman correlation']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment separately across analyzed surahs for letter and word correlations; no correction across both measures or other related analyses.
- **Selection / normalization:** Surahs with at least five ayahs are included. The script analyzes the stored word_count field without re-deriving its denominator.

### `src/analyze_surah_length_relationships`

- **Producer(s):** `src/analyze_surah_length_relationships.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/surah_length_relationships.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/analyze_surah_length_residuals`

- **Producer(s):** `src/analyze_surah_length_residuals.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/surah_length_relationships.csv`
- **Outputs:**
  - `results/surah_length_residual_analysis.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/audit_morphology_text_alignment`

- **Producer(s):** `src/audit_morphology_text_alignment.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_word_dataset.csv`, `data/processed/morphology_word_dataset.csv`
- **Outputs:**
  - `results/morphology_ayah_count_discrepancies.csv`
  - `results/morphology_ayah_word_count_comparison.csv`
  - `results/morphology_first_ayah_comparison.csv`
  - `results/morphology_master_only_positions.csv`
  - `results/morphology_positional_matches.csv`
  - `results/morphology_source_only_positions.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/audit_quran`

- **Producer(s):** `src/audit_quran.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/surah_letter_matrix.csv`
- **Outputs:**
  - `results/surah_letter_relative_frequencies.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/audit_sequence_null_models`

- **Producer(s):** `src/audit_sequence_null_models.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/block_permutation_continuity.csv`, `results/continuity_detrending_robustness.csv`, `results/detrended_surah_continuity.csv`, `results/surah_order_permutation_tests.csv`, `results/surah_sequence_continuity.csv`
- **Outputs:**
  - `results/sequence_null_model_audit.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/audit_unified_morphology_quality`

- **Producer(s):** `src/audit_unified_morphology_quality.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/unified_morphology_word_dataset.csv`
- **Outputs:**
  - `results/morphology_composite_pos_records.csv`
  - `results/morphology_coverage_by_surah.csv`
  - `results/morphology_grammatical_feature_audit.csv`
  - `results/morphology_grammatical_feature_quality.csv`
  - `results/morphology_lemma_quality_statistics.csv`
  - `results/morphology_missing_grammatical_features.csv`
  - `results/morphology_missing_lemmas.csv`
  - `results/morphology_missing_pos.csv`
  - `results/morphology_missing_roots.csv`
  - `results/morphology_multiple_lemmas.csv`
  - `results/morphology_multiple_pos.csv`
  - `results/morphology_multiple_roots.csv`
  - `results/morphology_pos_quality_statistics.csv`
  - `results/morphology_quality_coverage.csv`
  - `results/morphology_quality_summary.csv`
  - `results/morphology_root_quality_statistics.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/build_cross_scale_feature_inventory`

- **Producer(s):** `src/build_cross_scale_feature_inventory.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/cross_scale_feature_inventory.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/cluster_raw_proportions`

- **Producer(s):** `src/cluster_raw_proportions.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/surah_clusters_raw_k2.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/cluster_surahs`

- **Producer(s):** `src/cluster_surahs.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/surah_clusters.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/compare_surah_ayah_distributions`

- **Producer(s):** `src/compare_surah_ayah_distributions.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/surah_ayah_distribution_comparison.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/confirmatory/natural_world_period`

- **Producer(s):** `src/confirmatory/natural_world_period.py`
- **Review:** pre-registered (frozen f6897f8); real run done once (d06c996): C1-C3 confirmed, S1 reversed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_word_dataset.csv`, `data/processed/morphology_word_dataset.csv`, `data/processed/natural_world_mentions.csv`, `data/processed/revelation/noldeke_order_interim.csv`, `data/validated/surah_revelation.csv`, `data/validated/surah_revelation_exceptions.csv`, `results/exploratory/oaths/oath_objects.csv`
- **Outputs:**
  - `results/confirmatory/natural_world_period/period_sensitivity.csv`
  - `results/confirmatory/natural_world_period/period_tests.csv`
  - `results/confirmatory/natural_world_period_scrambled/period_sensitivity.csv`
  - `results/confirmatory/natural_world_period_scrambled/period_tests.csv`
- **Question:** CONFIRMATORY (pre-registered, docs/natural_world_preregistration.md, frozen f6897f8): Madani vs Makki surahs within ayah-length deciles: C1 share of nature ayahs (OR < 1), C2 ruling frame among nature ayahs (OR > 1), C3 appeal to observation among nature ayahs (OR < 1); secondary S1-S4. The _scrambled outputs are a development run on random labels, not a result.
- **Tested variants:** {'primary': 'C1-C3, CMH OR within length deciles', 'sensitivity': 'exceptions applied, exact length, non-narrative, leave one surah out, without sky/earth-only, surah-level van Elteren, full lexicon (not run)', 'secondary': 'S1 Spearman trend in Makki surahs (Noldeke as sensitivity), S2 nature oaths, S3 D8 aspect effect by period, S4 equivalence of pair order'}
- **Null model:** Period labels permuted across the 114 surahs (28 Madani kept); within length tertiles for the surah-level version.
- **Dependence assumptions:** Ayahs share their surah label, so labels are permuted and resampled at surah level.
- **Effect estimates:** ['CMH odds ratio', 'difference in log OR', 'difference in share', 'Spearman rho', 'stratified AUC']
- **Confidence intervals:** Bootstrap of surahs drawn separately within Makki and Madani (2,000): 95 % for C1-C3, 90 % for the S4 equivalence.
- **Multiplicity scope:** Holm over C1-C3; Holm over S1-S3; S4 decided by its equivalence CI; sensitivities not decisive.
- **Selection / normalization:** Strict lexicon only. Inputs checked against hashes frozen in the pre-registration before the real labels are read. Default run uses scrambled labels and opens no revelation file.

### `src/est_block_permutation_continuity`

- **Producer(s):** `src/est_block_permutation_continuity.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_surah_dataset.csv`
- **Outputs:**
  - `results/block_permutation_continuity.csv`
- **Question:** Assess cubic-detrended lag-1 continuity under block-permuted surah residuals.
- **Tested variants:** {'features': ['mean_letters', 'mean_words', 'median_letters', 'median_words', 'mean_letters_per_word', 'std_letters', 'std_words'], 'polynomial_degree': 3, 'block_sizes': [2, 3, 4, 5, 6], 'surahs': 114, 'permutations_per_test': 10000, 'seed': 42}
- **Null model:** Cubic-detrended residuals are split into consecutive blocks, including a potentially shorter final block; blocks are permuted and lag-1 correlation is recomputed with a plus-one Monte Carlo p-value.
- **Dependence assumptions:** Assumes exchangeable blocks of each selected size. Reordering creates new block-boundary adjacencies, and the final partial block is permuted as if comparable; neither issue is resolved by the script.
- **Effect estimates:** ['Observed Pearson lag-1 correlation of cubic-detrended residuals', 'Permutation-null mean and standard deviation']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment across all feature-by-block-size rows in this output (7 x 5 = 35 tests); no project-wide adjustment.
- **Selection / normalization:** Seven named surah summaries and block sizes 2 through 6 are fixed in the script. No preregistration or further length normalization is recorded.

### `src/examine_two_clusters`

- **Producer(s):** `src/examine_two_clusters.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/surah_clusters_k2.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/atmosphere_pilot`

- **Producer(s):** `src/exploratory/atmosphere_pilot.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`
- **Outputs:**
  - `results/exploratory/atmosphere_pilot/ap1_calibration.csv`
  - `results/exploratory/atmosphere_pilot/ap1_passages.csv`
  - `results/exploratory/atmosphere_pilot/ap1_posthoc_formula.csv`
  - `results/exploratory/atmosphere_pilot/ap1_result.csv`
  - `results/exploratory/atmosphere_pilot/ap1_sensitivity.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/atmosphere_pilot+src/exploratory/atmosphere_pilot_verify`

- **Producer(s):** `src/exploratory/atmosphere_pilot.py`, `src/exploratory/atmosphere_pilot_verify.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `results/exploratory/atmosphere_pilot/ap1_passages.csv`
- **Outputs:**
  - `results/exploratory/atmosphere_pilot/ap1_verification.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/closing_formulas`

- **Producer(s):** `src/exploratory/closing_formulas.py`
- **Review:** exploratory (not pre-registered); precision/recall LLM-judged, human check pending
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/atlas/ayah_atlas.csv`, `data/processed/morphology_word_dataset.csv`
- **Outputs:**
  - `results/exploratory/closing_formulas/closing_formula_recall_ai_judgement.csv`
  - `results/exploratory/closing_formulas/closing_formula_recall_sample.csv`
  - `results/exploratory/closing_formulas/closing_formula_span_sensitivity.csv`
  - `results/exploratory/closing_formulas/closing_formula_tier_counts.csv`
  - `results/exploratory/closing_formulas/closing_formula_type_counts.csv`
  - `results/exploratory/closing_formulas/closing_formula_validation_ai_judgement.csv`
  - `results/exploratory/closing_formulas/closing_formula_validation_metrics.csv`
  - `results/exploratory/closing_formulas/closing_formula_validation_sample.csv`
  - `results/exploratory/closing_formulas/closing_formula_verb_counts.csv`
  - `results/exploratory/closing_formulas/closing_formulas.csv`
- **Question:** EXPLORATORY (A1, Q1; context for Q3/Q5): rule-based detection of verse/passage-closing formulas from QAC v0.4 tags, with a heuristic range of preceding ayahs each formula plausibly closes.
- **Tested variants:** {'rule_families': 21, 'closing_range': 'back to latest of previous formula, ruku start, rhyme-family change; cap 5 ayahs (sensitivity caps 1/3/5/7/10/none)', 'validation_seeds': [20261128, 20261129]}
- **Null model:** None (detection, not inference).
- **Dependence assumptions:** Not applicable.
- **Effect estimates:** ['counts by formula type and verb', 'LLM-judged precision and in-pool recall with Wilson 95% intervals']
- **Confidence intervals:** None, except Wilson intervals where stated.
- **Multiplicity scope:** None; descriptive, no tests.
- **Selection / normalization:** Detection uses QAC prefixes, lemma, POS, aspect, PGN only. Atlas read with an explicit safe column list. No revelation period or order read.

### `src/exploratory/data_gap_facts`

- **Producer(s):** `src/exploratory/data_gap_facts.py`
- **Review:** exploratory (not pre-registered); inventory
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `data/processed/world/ayah_hadith_quotation_counts.csv`, `data/processed/world/hadith_collections.csv`, `data/processed/world/hadith_quran_quotations.csv`, `data/processed/world/nature_passages.csv`, `data/reference/nature_science_lexicon_v1.csv`, `results/exploratory/ml_scout/category_cluster_assignments.csv`, `results/exploratory/ml_scout/style_benchmark_metrics.csv`, `results/exploratory/ml_scout/style_benchmark_sensitivity.csv`
- **Outputs:**
  - `results/exploratory/ml_scout/data_gap_facts.csv`
- **Question:** EXPLORATORY inventory for docs/data_gap_report.md: counts of what existing data can and cannot support for each of the nine research questions. Not a finding.
- **Tested variants:** {'unit': 'counts over QAC morphology, strict nature ayahs and the hadith layer'}
- **Null model:** None (inventory counts; no inference).
- **Dependence assumptions:** Not applicable.
- **Effect estimates:** ['counts']
- **Confidence intervals:** None.
- **Multiplicity scope:** None; no tests.
- **Selection / normalization:** Strict nature ayahs read from Task 2 (surah, ayah only). No revelation period or order is read.

### `src/exploratory/discover_atlas`

- **Producer(s):** `src/exploratory/discover_atlas.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/atlas/ayah_atlas.csv`, `data/processed/atlas/surah_lemma_tfidf_similarity.csv`, `data/processed/morphology_word_dataset.csv`
- **Outputs:**
  - `results/exploratory/atlas_discovery/primary_tests_holm.csv`
  - `results/exploratory/atlas_discovery/q1_rhyme_vs_boundaries.csv`
  - `results/exploratory/atlas_discovery/q2_chronology_within_class.csv`
  - `results/exploratory/atlas_discovery/q2_model_performance.csv`
  - `results/exploratory/atlas_discovery/q3_qiraat_density.csv`
  - `results/exploratory/atlas_discovery/q3_surah_qiraat_rates.csv`
  - `results/exploratory/atlas_discovery/q4_lexical_adjacency.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/explore_nature`

- **Producer(s):** `src/exploratory/explore_nature.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/exploratory/nature_engine/n1_concept_association.csv`
  - `results/exploratory/nature_engine/n2_motifs.csv`
  - `results/exploratory/nature_engine/n3_order.csv`
  - `results/exploratory/nature_engine/n4_domain_rates.csv`
  - `results/exploratory/nature_engine/n5_dense_ayahs.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/hadith_nature`

- **Producer(s):** `src/exploratory/hadith_nature.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_ayah_dataset.csv`, `data/processed/natural_world_mentions.csv`, `data/processed/world/hadith_quran_quotations.csv`
- **Outputs:**
  - `results/exploratory/hadith_nature/loose/d10_ayah_table.csv`
  - `results/exploratory/hadith_nature/loose/d10_by_domain.csv`
  - `results/exploratory/hadith_nature/loose/d10_frame_within_nature.csv`
  - `results/exploratory/hadith_nature/loose/d10_overall.csv`
  - `results/exploratory/hadith_nature/loose/d10_top_quoted_nature_ayahs.csv`
  - `results/exploratory/hadith_nature/strict/d10_ayah_table.csv`
  - `results/exploratory/hadith_nature/strict/d10_by_domain.csv`
  - `results/exploratory/hadith_nature/strict/d10_frame_within_nature.csv`
  - `results/exploratory/hadith_nature/strict/d10_overall.csv`
  - `results/exploratory/hadith_nature/strict/d10_top_quoted_nature_ayahs.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/ml_scout_categories`

- **Producer(s):** `src/exploratory/ml_scout_categories.py`
- **Review:** exploratory (not pre-registered); data-gap scouting
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `data/raw/quran-uthmani.txt`
- **Outputs:**
  - `results/exploratory/ml_scout/category_cluster_assignments.csv`
  - `results/exploratory/ml_scout/category_cluster_examples.csv`
  - `results/exploratory/ml_scout/category_cluster_summary.csv`
  - `results/exploratory/ml_scout/category_cue_mapping.csv`
  - `results/exploratory/ml_scout/category_k_selection.csv`
  - `results/exploratory/ml_scout/category_mapping_quality.csv`
- **Question:** EXPLORATORY data-gap scouting: cluster nature ayahs by framing tokens (nature-word stems removed) and compare clusters with cue proxies for the planned rhetorical_function categories, to suggest missing or redundant annotation categories. Not a finding.
- **Tested variants:** {'unit': 'ayahs with >= 1 strict lexicon match (gloss-dependent entries excluded)', 'features': 'TF-IDF over QAC lemma/POS/aspect/PGN of non-nature words + prefixes/suffixes of all words; LSA 100', 'clustering': 'k-means, k 4..15; primary = most stable k, secondary = most stable k >= 6 (rule added after seeing k=4)', 'seed': 20261128}
- **Null model:** Diagnostic only: NMI between clusters and single-cue function vs 1000 cluster-label permutations.
- **Dependence assumptions:** Not an inferential analysis; adjacent ayahs are not independent.
- **Effect estimates:** ['cue lift per cluster', 'NMI']
- **Confidence intervals:** None.
- **Multiplicity scope:** Not applicable (no hypothesis tests about the Quran).
- **Selection / normalization:** No revelation period/order, restricted data, review labels or gloss text are read. Cue lists are proxies fixed in the builder, not annotations.

### `src/exploratory/ml_scout_lexicon_gaps`

- **Producer(s):** `src/exploratory/ml_scout_lexicon_gaps.py`
- **Review:** exploratory (not pre-registered); data-gap scouting
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `data/raw/quran-uthmani.txt`, `data/reference/nature_science_lexicon_v1.csv`
- **Outputs:**
  - `results/exploratory/ml_scout/embedding_map_points.csv`
  - `results/exploratory/ml_scout/embedding_validity.csv`
  - `results/exploratory/ml_scout/lexicon_gap_candidates.csv`
  - `results/exploratory/ml_scout/lexicon_gap_scores_all.csv`
  - `results/exploratory/ml_scout/lexicon_lemma_gaps.csv`
- **Question:** EXPLORATORY data-gap scouting: which QAC roots sit near the nature lexicon in an in-corpus co-occurrence embedding but are missing from it? Produces a review list for lexicon Step 8; not a finding.
- **Tested variants:** {'embedding': 'PPMI (context smoothing 0.75) + truncated SVD, 100 dims, window +/-5 root-bearing words within a surah', 'min_root_frequency': 5, 'ranking': 'mean CSLS to 5 nearest lexicon roots (raw cosine kept as a column; raw cosine was tried first and dropped for hubness)', 'candidates': 150, 'seed': 20261128}
- **Null model:** Embedding diagnostic only: leave-one-out 5-NN domain accuracy among lexicon roots vs 1000 domain-label permutations; hold-out recall of lexicon roots vs random ranking.
- **Dependence assumptions:** Not an inferential analysis; co-occurrences are not independent.
- **Effect estimates:** ['kNN domain accuracy', 'hold-out recall at 50 and 150']
- **Confidence intervals:** None.
- **Multiplicity scope:** Not applicable (no hypothesis tests about the Quran).
- **Selection / normalization:** No revelation period/order, restricted data, review labels or gloss text are read. Roots with < 5 occurrences are excluded and listed as a gap.

### `src/exploratory/ml_scout_style_benchmark`

- **Producer(s):** `src/exploratory/ml_scout_style_benchmark.py`
- **Review:** exploratory (not pre-registered); data-quality sanity check
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/atlas/ayah_atlas.csv`, `data/processed/morphology_word_dataset.csv`, `data/validated/surah_revelation.csv`
- **Outputs:**
  - `results/exploratory/ml_scout/style_benchmark_checks.csv`
  - `results/exploratory/ml_scout/style_benchmark_coefficients.csv`
  - `results/exploratory/ml_scout/style_benchmark_metrics.csv`
  - `results/exploratory/ml_scout/style_benchmark_sensitivity.csv`
- **Question:** EXPLORATORY sanity benchmark: can style-only features (POS shares, verb aspect/voice, person/number, rhyme class, ayah length) recover the traditional surah-level Meccan/Medinan label clearly above chance? Failure would flag a data problem.
- **Tested variants:** {'feature_sets': ['length_only', 'style_no_length', 'style_full'], 'sensitivity': 'style_full without the PN and INL POS shares (near-lexical), --sensitivity', 'units': ['surah (114 rows)', 'ayah rows, StratifiedGroupKFold by surah, scored per surah'], 'classifier': 'standardised L2 logistic regression, C=0.1, balanced classes', 'cv': '5 folds x 20 repeats', 'seed': 20261128}
- **Null model:** Labels shuffled across surahs (1000 shuffles for surah models, 200 for ayah models), one CV run per shuffle; criterion fixed in advance: AUC > null p95 and p < 0.01.
- **Dependence assumptions:** Ayahs within a surah are dependent; folds and shuffles operate on whole surahs.
- **Effect estimates:** ['surah-level ROC AUC', 'balanced accuracy', 'ayah-level ROC AUC']
- **Confidence intervals:** SD over CV repeats only.
- **Multiplicity scope:** Six model rows plus two sensitivity rows; descriptive sanity check, no correction.
- **Selection / normalization:** No lemma, root, LSA, trigram, nature-lexicon or Task 2 features; no mushaf position or surah size. Only aggregate metrics are written (no per-surah or per-ayah predictions).

### `src/exploratory/musiun_world`

- **Producer(s):** `src/exploratory/musiun_world.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/reference/musiun_51_47_codes.csv`
- **Outputs:**
  - `results/exploratory/musiun_world/d14_by_era_dated_only.csv`
  - `results/exploratory/musiun_world/d14_by_language.csv`
  - `results/exploratory/musiun_world/d14_overall.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/nature_discovery`

- **Producer(s):** `src/exploratory/nature_discovery.py`
- **Review:** exploratory (not pre-registered); several tests post hoc; 3MS referent check pending
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `data/raw/quran-uthmani.txt`, `data/reference/binomial_lemma_animacy_v1.csv`, `data/reference/binomial_lemma_semantics_v1.csv`, `data/reference/binomial_pair_relations_v1_coderA.csv`, `data/reference/binomial_pair_relations_v1_coderB.csv`, `data/reference/binomial_pair_relations_v1_guess.csv`, `data/reference/binomial_pair_relations_v1_input.csv`, `data/reference/binomial_pair_relations_v2_clean_input.csv`, `data/reference/binomial_pair_relations_v2_coderA.csv`, `data/reference/binomial_pair_relations_v2_coderB.csv`, `data/reference/binomial_pair_relations_v2_guess.csv`, `results/exploratory/closing_formulas/closing_formulas.csv`, `results/exploratory/verb_classes/verb_class_candidates.csv`
- **Outputs:**
  - `results/exploratory/nature_discovery/above_below_pairs.csv`
  - `results/exploratory/nature_discovery/above_below_tests.csv`
  - `results/exploratory/nature_discovery/binomial_lemma_semantics.csv`
  - `results/exploratory/nature_discovery/binomial_ml.csv`
  - `results/exploratory/nature_discovery/binomial_pair_relations.csv`
  - `results/exploratory/nature_discovery/binomial_relation_metrics.csv`
  - `results/exploratory/nature_discovery/binomial_relation_tests.csv`
  - `results/exploratory/nature_discovery/binomial_semantic_ml.csv`
  - `results/exploratory/nature_discovery/binomial_semantic_tests.csv`
  - `results/exploratory/nature_discovery/binomial_tests.csv`
  - `results/exploratory/nature_discovery/binomial_tokens.csv`
  - `results/exploratory/nature_discovery/binomial_types.csv`
  - `results/exploratory/nature_discovery/closing_content_enrichment.csv`
  - `results/exploratory/nature_discovery/closing_content_model.csv`
  - `results/exploratory/nature_discovery/earth_sky_ayahs.csv`
  - `results/exploratory/nature_discovery/earth_sky_replication.csv`
  - `results/exploratory/nature_discovery/earth_sky_tests.csv`
  - `results/exploratory/nature_discovery/number_tone.csv`
  - `results/exploratory/nature_discovery/order_linearity.csv`
  - `results/exploratory/nature_discovery/order_ranking.csv`
  - `results/exploratory/nature_discovery/pair_order.csv`
  - `results/exploratory/nature_discovery/voice_class_profile.csv`
  - `results/exploratory/nature_discovery/voice_lemma_profile.csv`
  - `results/exploratory/nature_discovery/voice_narrative_test.csv`
  - `results/exploratory/nature_discovery/voice_switches.csv`
  - `results/exploratory/nature_discovery/voice_tests.csv`
  - `results/exploratory/nature_discovery/voice_transitions.csv`
  - `results/exploratory/nature_discovery/wind_cases.csv`
- **Question:** EXPLORATORY (D1-D7; Q8, Q3, Q6, Q1): order of co-occurring nature concepts, cross-linguistic ordering tendencies in noun binomials (D5), semantic ordering constraints with blind lemma coding (D6), pair-level relations (earlier/cause/greater first) with blind pair coding (D7), divine person (1P/3MS) of action verbs, singular/plural tone of nature nouns, and whether nature content predicts the closing-formula verb beyond the frame.
- **Tested variants:** {'D1': 'pair binomial + surah sign test; linearity and 3-cycle null (within-ayah order shuffle); Bradley-Terry ranking; post hoc earth-first vs lakum', 'D2': 'switch-rate Fisher; within-ayah person-label permutation; lemma binomial scan with relative-clause sensitivity', 'D3': 'Task 2 cue lists (planned), +-1 ayah window, extended lists (not independent)', 'D4': 'surah-grouped 5-fold logistic regression, frame vs frame+content, content shuffled within frame type', 'D5': 'type-level exact binomial per constraint (short/frequent/masculine/singular first), BH over 4; token-level type bootstrap; GroupKFold logistic AUC with type-level label-flip null (spec committed before running)', 'D6': 'type-level exact binomial for animate/concrete/positive first, BH over 3; WordNet class plus blind LLM lemma coding (valence, vertical, class re-check added after run); types<5 sensitivity; token bootstrap; GroupKFold AUC form+semantic', 'D7': 'type-level exact binomial for earlier/cause/greater first on consensus of two blind LLM pair coders, BH over 3; kappa rule (<0.4 unreliable); Quranic-order guesser as memorisation probe; single-token, guess-unknown, single-coder, token-bootstrap sensitivities; post hoc v2 head-gloss recheck after a gloss leak was found'}
- **Null model:** Within-ayah shuffles of concept order (D1) and of person labels (D2); content shuffled within formula type (D4); binomial/Fisher otherwise.
- **Dependence assumptions:** Ayah instances are not independent (stock phrases repeat); D1 adds a surah-level sign test; D4 folds are whole surahs.
- **Effect estimates:** ['share in usual order', 'majority agreement', 'Bradley-Terry strength', 'Fisher odds ratios', '1P shares', 'CV log-loss and accuracy']
- **Confidence intervals:** D5/D6/D7 token shares: type bootstrap 95 % CIs; otherwise permutation and exact p values.
- **Multiplicity scope:** BH within each table (pairs; lemmas; nouns per cue variant; enrichment cells). No correction across tables.
- **Selection / normalization:** Strict lexicon (gloss-dependent entries excluded). Verb classes from the A4 candidate list. 3MS referent not resolved. Post hoc tests are labelled in the outputs and in docs/nature_discovery.md. No revelation period or order read.

### `src/exploratory/nature_questions`

- **Producer(s):** `src/exploratory/nature_questions.py`
- **Review:** exploratory (not pre-registered); planned tests specified before running
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_word_dataset.csv`, `data/processed/morphology_word_dataset.csv`, `data/processed/natural_world_mentions.csv`
- **Outputs:**
  - `results/exploratory/nature_questions/question_domain_profile.csv`
  - `results/exploratory/nature_questions/question_forms.csv`
  - `results/exploratory/nature_questions/question_position.csv`
  - `results/exploratory/nature_questions/question_tests.csv`
- **Question:** EXPLORATORY (D9; Q5): within the same surah and ayah-length decile, are ayahs with a strict nature mention more often questions (H13), more often negated "have you not" questions among questions (H14), and more often with a verb of seeing (H15)? Spec committed (27d0879) before any code ran.
- **Tested variants:** {'H13': 'question (A:INTG+ or INTG stem), strata surah x length decile', 'H14': 'negated question among question ayahs, strata surah', 'H15': "verb ra'aA / n~aZara / >aboSara, strata surah x length decile", 'confound': 'strata x narrative (Task 2 cue) for H13, H15', 'sensitivity': 'H13 exact length, without sky/earth-only, without human-biology-only, prefix only, non-narrative only; H14 surah x length', 'descriptive': 'per lexicon domain OR (2,000 permutations, uncorrected); question forms; question-before-mention share'}
- **Null model:** Nature labels shuffled within stratum.
- **Dependence assumptions:** Ayahs cluster in surahs; strata are within surah, and a surah-resampling bootstrap CI is reported for the planned tests and confound checks.
- **Effect estimates:** ['CMH odds ratio', 'outcome shares in nature and other ayahs']
- **Confidence intervals:** Surah bootstrap 95 % CI (2,000 resamples) for the planned tests and confound checks.
- **Multiplicity scope:** Benjamini-Hochberg over the three planned tests; sensitivities and domain rows reported without correction and not decisive.
- **Selection / normalization:** Strict mention table (data/processed/natural_world_mentions.csv). Questions found by form; rhetorical vs genuine not separated. No revelation period or order read.

### `src/exploratory/oath_detector`

- **Producer(s):** `src/exploratory/oath_detector.py`
- **Review:** exploratory (not pre-registered); every series AI-checked, QAC disagreements await human judgement
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`
- **Outputs:**
  - `results/exploratory/oaths/oath_counts.csv`
  - `results/exploratory/oaths/oath_objects.csv`
  - `results/exploratory/oaths/oath_qac_disagreements.csv`
  - `results/exploratory/oaths/oath_series.csv`
  - `results/exploratory/oaths/oath_series_ai_check.csv`
  - `results/exploratory/oaths/oath_series_human_decisions.csv`
- **Question:** EXPLORATORY (A2, Q7; Q8): oath series detection that repairs QAC's first-waw-only w:P tagging, separates oaths in the divine voice from oaths by people, and lists every disagreement with QAC.
- **Tested variants:** {'openers': 'w:P, ta-llahi, (fa-)la uqsimu, wa-rabbi, la-amru, aqsama/halafa verbs, surah-opening wa- + genitive', 'MAX_GAP': 2, 'REOPEN_WINDOW': 5}
- **Null model:** None (detection).
- **Dependence assumptions:** Not applicable.
- **Effect estimates:** ['series and object counts by type and speaker', 'QAC disagreement counts']
- **Confidence intervals:** None, except Wilson intervals where stated.
- **Multiplicity scope:** None; descriptive, no tests.
- **Selection / normalization:** Reads QAC morphology and the strict nature lexicon only. Speaker attribution is heuristic. No revelation period or order read.

### `src/exploratory/oath_echo`

- **Producer(s):** `src/exploratory/oath_echo.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/atlas/ayah_lemma_lsa.csv`, `data/processed/unified_root_occurrences.csv`, `results/exploratory/oaths/oath_objects.csv`, `results/exploratory/oaths/oath_series.csv`
- **Outputs:**
  - `results/exploratory/oath_echo/d11_per_surah.csv`
  - `results/exploratory/oath_echo/d11_swap_tests.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/passage_segmentation`

- **Producer(s):** `src/exploratory/passage_segmentation.py`
- **Review:** exploratory baseline (not pre-registered); k/m conventions need human review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/atlas/ayah_atlas.csv`, `results/exploratory/closing_formulas/closing_formulas.csv`, `results/exploratory/oaths/oath_series.csv`
- **Outputs:**
  - `results/exploratory/segmentation/passages.csv`
  - `results/exploratory/segmentation/segmentation_stability.csv`
  - `results/exploratory/segmentation/segmentation_summary.csv`
- **Question:** EXPLORATORY BASELINE (A3, Q1/Q8; Q3/Q5/Q9): segmentation of each surah into passages from sustained rhyme changes, ruku starts (Tanzil metadata, editorial), closing-formula ends and oath-series starts.
- **Tested variants:** {'variants': ['rhyme_only', 'ruku_only', 'rhyme_plus_ruku', 'full'], 'k': [2, 3, 5], 'm': [2, 3, 5]}
- **Null model:** None; agreement between variants only (no gold standard).
- **Dependence assumptions:** Boundaries pooled over surahs.
- **Effect estimates:** ['boundary precision/recall/F1 exact and +-1', 'Pk', 'WindowDiff']
- **Confidence intervals:** None, except Wilson intervals where stated.
- **Multiplicity scope:** None; descriptive, no tests.
- **Selection / normalization:** Atlas read with surah, ayah, rhy_rhyme_class, ruku_global_start only. No nature words, no revelation period or order.

### `src/exploratory/period_second_classification`

- **Producer(s):** `src/exploratory/period_second_classification.py`
- **Review:** exploratory (post hoc robustness check of a pre-registered result)
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/exploratory/period_second_classification/noldeke_primary.csv`
- **Question:** EXPLORATORY, POST HOC: do the pre-registered C1-C3 keep their direction under a second Makki/Madani classification (Noldeke via Robinson 2003; ranks 91-114 Madani)? Spec docs/paper/second_classification_check.md written before the script; not part of the pre-registration and cannot change its verdicts.
- **Tested variants:** {'C1-C3': 'frozen confirmatory code, only the surah labels changed (24 Madani)', 'surah_level': 'stratified AUC (f), length tertiles'}
- **Null model:** Surah-label permutation (10,000), 24 Madani labels across 114 surahs.
- **Dependence assumptions:** Labels belong to surahs; permutation and bootstrap are at surah level.
- **Effect estimates:** ['CMH odds ratio within length deciles', 'stratified surah-level AUC']
- **Confidence intervals:** Surah bootstrap 95 % CI (2,000), stratified by period.
- **Multiplicity scope:** Holm over C1-C3 as in the pre-registration; descriptive here.
- **Selection / normalization:** Strict mention table; the same ayah variables as the confirmatory module. Noldeke ranks are an interim secondary transcription.

### `src/exploratory/translation_disagreement`

- **Producer(s):** `src/exploratory/translation_disagreement.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_ayah_dataset.csv`, `data/processed/natural_world_mentions.csv`, `results/exploratory/translation_disagreement/d13_easiest_nature_ayahs.csv`, `results/exploratory/translation_disagreement/d13_hardest_nature_ayahs.csv`
- **Outputs:**
  - `results/exploratory/translation_disagreement/d13_ayah_disagreement.csv`
  - `results/exploratory/translation_disagreement/d13_concept_difficulty.csv`
  - `results/exploratory/translation_disagreement/d13_tests.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/translation_science_drift`

- **Producer(s):** `src/exploratory/translation_science_drift.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/natural_world_mentions.csv`
- **Outputs:**
  - `results/exploratory/translation_science_drift/d12_first_modern_rendering.csv`
  - `results/exploratory/translation_science_drift/d12_item_by_era.csv`
  - `results/exploratory/translation_science_drift/d12_key_item_codes.csv`
  - `results/exploratory/translation_science_drift/d12_modern_index_by_translator.csv`
  - `results/exploratory/translation_science_drift/d12_science_vocab_rates.csv`
  - `results/exploratory/translation_science_drift/d12_trend_tests.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/exploratory/verb_aspect`

- **Producer(s):** `src/exploratory/verb_aspect.py`
- **Review:** exploratory (not pre-registered); primary test planned before running
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/morphology_word_dataset.csv`, `data/processed/natural_world_mentions.csv`, `results/exploratory/verb_classes/verb_class_candidates.csv`
- **Outputs:**
  - `results/exploratory/verb_aspect/aspect_class_profile.csv`
  - `results/exploratory/verb_aspect/aspect_lemma_shifts.csv`
  - `results/exploratory/verb_aspect/aspect_tests.csv`
- **Question:** EXPLORATORY (D8; Q2): within the same verb lemma, is the imperfect (vs perfect) more frequent within 5 words of a strict nature mention than elsewhere? Spec committed (a741477) before any code ran. Per-class contrasts (A4 classes) descriptive only.
- **Tested variants:** {'H12': 'CMH odds ratio stratified by lemma, two-sided within-lemma label permutation (10,000), surah bootstrap CI', 'confound': 'strata lemma x narrative (Task 2 cue)', 'sensitivity': 'window 2 and 10, ayah level, indicative imperfects only, verbs not themselves mentions, active only, 3rd person only', 'descriptive': 'per A4 class within-lemma OR (2,000 permutations, uncorrected); lemma shifts with >= 10 tokens each side'}
- **Null model:** Near/far labels shuffled within lemma.
- **Dependence assumptions:** Tokens cluster in ayahs and surahs; the within-lemma permutation ignores this, so a surah-resampling bootstrap CI is reported for the primary and confound tests.
- **Effect estimates:** ['CMH odds ratio', 'imperfect shares near and far']
- **Confidence intervals:** Surah bootstrap 95 % CI (2,000 resamples) for the primary and confound tests.
- **Multiplicity scope:** One primary test; sensitivities and class rows reported without correction and not decisive.
- **Selection / normalization:** Strict mention table (data/processed/natural_world_mentions.csv). Verb classes are unreviewed A4 LLM proposals. Aspect is not tense (conditional perfects not separated). No revelation period or order read.

### `src/exploratory/verb_class_candidates`

- **Producer(s):** `src/exploratory/verb_class_candidates.py`
- **Review:** candidate list awaiting human approval (not pre-registered)
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/raw/quran-uthmani.txt`, `results/exploratory/ml_scout/lexicon_gap_candidates.csv`
- **Outputs:**
  - `results/exploratory/verb_classes/verb_class_candidates.csv`
  - `results/exploratory/verb_classes/verb_class_gap_overlap.csv`
  - `results/exploratory/verb_classes/verb_class_human_decisions.csv`
  - `results/exploratory/verb_classes/verb_class_summary.csv`
- **Question:** EXPLORATORY CANDIDATES (A4, Q2/Q4; feeds Step 8): QAC verbs within a +-5-word window of strict nature-lexicon words, counted per lemma with aspect and person shares, with LLM-proposed verb classes for human approval.
- **Tested variants:** {'window_k': 5, 'min_window_count': 5, 'classes': ['create', 'send_down', 'bring_forth', 'sustain_provide', 'subjugate', 'destroy_punish', 'praise_prostrate', 'revive_give_life', 'move_flow', 'other']}
- **Null model:** None (candidate list).
- **Dependence assumptions:** Not applicable.
- **Effect estimates:** ['counts per lemma', 'aspect and person shares']
- **Confidence intervals:** None, except Wilson intervals where stated.
- **Multiplicity scope:** None; descriptive, no tests.
- **Selection / normalization:** Strict lexicon (gloss-dependent entries excluded). Classes and glosses are LLM proposals; QAC v0.4 has no glosses. No revelation period or order read.

### `src/investigate_recurring_sequential_patterns`

- **Producer(s):** `src/investigate_recurring_sequential_patterns.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/recurring_sequential_patterns.csv`
  - `results/surah_14_sequential_detail.csv`
  - `results/surah_15_sequential_detail.csv`
  - `results/surah_20_sequential_detail.csv`
  - `results/surah_26_sequential_detail.csv`
  - `results/surah_2_sequential_detail.csv`
  - `results/surah_31_sequential_detail.csv`
  - `results/surah_37_sequential_detail.csv`
  - `results/surah_38_sequential_detail.csv`
  - `results/surah_51_sequential_detail.csv`
  - `results/surah_52_sequential_detail.csv`
  - `results/surah_56_sequential_detail.csv`
  - `results/surah_68_sequential_detail.csv`
  - `results/surah_6_sequential_detail.csv`
  - `results/surah_70_sequential_detail.csv`
  - `results/surah_73_sequential_detail.csv`
  - `results/surah_77_sequential_detail.csv`
- **Question:** Describe within-surah trends and first/second-half differences for a previously selected subset.
- **Tested variants:** {'measurements': ['letter_count', 'word_count'], 'methods': ['OLS slope', 'first-half/second-half mean difference', 'moving average'], 'minimum_ayahs_per_surah': 5, 'moving_average_window': 'max(3, floor(ayah_count/5))'}
- **Null model:** No permutation or resampling null is computed.
- **Dependence assumptions:** No serial-dependence model is applied to within-surah observations.
- **Effect estimates:** ['OLS slopes and R-squared values', 'First-half minus second-half differences']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Regression p-values are emitted for a selected subset without multiplicity correction.
- **Selection / normalization:** The script hard-codes letter and word surah sets described as repeatedly identified by prior Spearman and Kendall results, then analyzes their union. This is outcome-based selection, not an independent replication. Word-count denominator is inherited from the input.

### `src/repeated_pattern_validation`

- **Producer(s):** `src/repeated_pattern_validation.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_counts_by_surah.csv`, `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/repeated_validation_details.csv`
  - `results/repeated_validation_summary.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/test_continuity_detrending_robustness`

- **Producer(s):** `src/test_continuity_detrending_robustness.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_surah_dataset.csv`
- **Outputs:**
  - `results/continuity_detrending_robustness.csv`
- **Question:** Assess lag-1 correlation in surah-level feature residuals across polynomial detrending degrees.
- **Tested variants:** {'features': ['mean_letters', 'mean_words', 'median_letters', 'median_words', 'mean_letters_per_word', 'std_letters', 'std_words'], 'polynomial_degrees': [1, 2, 3, 4], 'surahs': 114, 'permutations_per_test': 10000, 'seed': 42}
- **Null model:** For each feature and degree, randomly permute the fitted residuals over the 114 sorted surah positions and compare the absolute lag-1 correlation; the Monte Carlo p-value uses (extreme + 1)/(N + 1).
- **Dependence assumptions:** Residual values are treated as exchangeable. Permuting individual residuals does not preserve serial dependence, and the script gives no justification for exchangeability.
- **Effect estimates:** ['Pearson lag-1 correlation of detrended residuals', 'Permutation-null mean and standard deviation']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment across all feature-by-degree rows in this output (7 x 4 = 28 tests); no project-wide adjustment.
- **Selection / normalization:** Seven named surah summaries and four polynomial degrees are fixed in the script. No preregistered selection rule or additional length normalization is recorded.

### `src/test_detrended_surah_continuity`

- **Producer(s):** `src/test_detrended_surah_continuity.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_surah_dataset.csv`
- **Outputs:**
  - `results/detrended_surah_continuity.csv`
- **Question:** Assess lag-1 correlation in cubic-detrended surah-level feature residuals.
- **Tested variants:** {'features': ['mean_letters', 'mean_words', 'median_letters', 'median_words', 'mean_letters_per_word', 'std_letters', 'std_words'], 'polynomial_degree': 3, 'surahs': 114, 'permutations_per_test': 10000, 'seed': 42}
- **Null model:** For each feature, randomly permute the fitted cubic residuals across sorted surah positions and compare absolute lag-1 correlation using a plus-one Monte Carlo p-value.
- **Dependence assumptions:** Treats individual residuals as exchangeable; serial dependence is not preserved and no exchangeability justification is supplied.
- **Effect estimates:** ['Raw and detrended Pearson lag-1 correlations', 'Permutation-null mean and standard deviation']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment across the seven feature p-values in this output; no project-wide adjustment.
- **Selection / normalization:** Seven named surah summaries are fixed in the script. No preregistration or additional length normalization is recorded.

### `src/test_global_sequential_trends`

- **Producer(s):** `src/test_global_sequential_trends.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/all_surah_trend_robustness.csv`
- **Outputs:**
  - `results/global_sequential_trend_tests.csv`
- **Question:** Summarize signs of per-surah trend correlations across all eligible and longer-surah subsets.
- **Tested variants:** {'measurements': ['letter', 'word'], 'samples': ['all eligible surahs', 'surahs with at least 20 ayahs'], 'tests': ['Wilcoxon signed-rank', 'binomial sign test']}
- **Null model:** Wilcoxon signed-rank on nonzero correlations and a two-sided binomial sign test with probability 0.5.
- **Dependence assumptions:** Treats the selected per-surah correlations as independent for the aggregate tests; no adjustment for neighboring-surah dependence is specified.
- **Effect estimates:** ['Mean and median per-surah correlation', 'Wilcoxon rank-biserial effect size', 'Positive/negative sign counts']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment across four Wilcoxon tests and separately across four sign tests (2 measures x 2 samples); no project-wide family.
- **Selection / normalization:** The second sample uses surahs with at least 20 ayahs. Inputs are previously computed per-surah correlations, not raw observations.

### `src/test_long_cluster_significance+src/test_long_surahs`

- **Producer(s):** `src/test_long_cluster_significance.py`, `src/test_long_surahs.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_counts_by_surah.csv`, `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/long_cluster_significance.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/test_sequential_trend_outlier_robustness`

- **Producer(s):** `src/test_sequential_trend_outlier_robustness.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/sequential_trend_outlier_robustness.csv`
- **Question:** Compare OLS, Theil-Sen, and leave-one-out slope directions for a fixed subset of surahs.
- **Tested variants:** {'measurements': ['letter_count', 'word_count'], 'methods': ['OLS slope', 'Theil-Sen slope', 'leave-one-out OLS slopes'], 'surahs': [2, 6, 14, 15, 20, 26, 31, 37, 38, 51, 52, 56, 68, 70, 73, 77]}
- **Null model:** No hypothesis test or permutation null is computed.
- **Dependence assumptions:** No serial-dependence adjustment; the analysis uses ordered ayah observations within each selected surah.
- **Effect estimates:** ['OLS and Theil-Sen slopes', 'Leave-one-out slope range and same-direction percentage']
- **Confidence intervals:** Theil-Sen interval bounds are not saved; leave-one-out slope ranges are sensitivity ranges, not confidence intervals.
- **Multiplicity scope:** No p-values or multiplicity correction are computed.
- **Selection / normalization:** Sixteen surahs are hard-coded; the selection rule is not stated in this script. Word-count denominator is inherited from the input.

### `src/test_surah_length_differences`

- **Producer(s):** `src/test_surah_length_differences.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/surah_length_bootstrap_confidence_intervals.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/test_surah_order_structure`

- **Producer(s):** `src/test_surah_order_structure.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_surah_dataset.csv`
- **Outputs:**
  - `results/surah_order_permutation_tests.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/test_surah_sequence_continuity`

- **Producer(s):** `src/test_surah_sequence_continuity.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `data/processed/master_surah_dataset.csv`
- **Outputs:**
  - `results/surah_sequence_continuity.csv`
- **Question:** Assess lag-1 correlation in seven un-detrended surah-level summaries.
- **Tested variants:** {'features': ['mean_letters', 'mean_words', 'median_letters', 'median_words', 'mean_letters_per_word', 'std_letters', 'std_words'], 'surahs': 114, 'permutations_per_test': 10000, 'seed': 42}
- **Null model:** Independently permute the 114 feature values across sorted surah positions; compare absolute lag-1 correlation using a plus-one Monte Carlo p-value.
- **Dependence assumptions:** Treats surah values as exchangeable under the null; permutation does not preserve sequence dependence.
- **Effect estimates:** ['Observed Pearson lag-1 correlation', 'Permutation-null mean and standard deviation']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment across the seven feature p-values in this output; no project-wide adjustment.
- **Selection / normalization:** Seven named summaries are fixed in the script. Mean and median features are not length-normalized by the script; no preregistration is recorded.

### `src/validate_long_cluster_patterns`

- **Producer(s):** `src/validate_long_cluster_patterns.py`
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_counts_by_surah.csv`, `results/surah_letter_relative_frequencies.csv`
- **Outputs:**
  - `results/independent_validation.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `src/validate_sequential_trends`

- **Producer(s):** `src/validate_sequential_trends.py`
- **Review:** static-method-review
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** `results/ayah_length_statistics.csv`
- **Outputs:**
  - `results/sequential_trend_validation_all.csv`
  - `results/sequential_trend_validation_long.csv`
- **Question:** Compare per-surah Spearman and Kendall associations between ayah order and letter/word counts.
- **Tested variants:** {'measurements': ['letter_count', 'word_count'], 'methods': ['Spearman', 'Kendall'], 'minimum_ayahs_per_surah': [5, 20]}
- **Null model:** Default SciPy rank-correlation tests for zero association.
- **Dependence assumptions:** The per-surah tests do not model serial dependence among adjacent ayahs; no dependence adjustment is specified.
- **Effect estimates:** ['Per-surah Spearman and Kendall correlation statistics']
- **Confidence intervals:** None computed or reported by the script.
- **Multiplicity scope:** Benjamini-Hochberg adjustment separately for each measurement and method across eligible surahs; no correction across the four measurement-by-method families or related scripts.
- **Selection / normalization:** Outputs use minimum-ayah thresholds of 5 and 20. The word_count denominator is inherited from the input table.

### `unmapped::results/ayah_counts_by_surah.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/ayah_counts_by_surah.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/exploratory/translation_disagreement/d13_easiest_nature_ayahs.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/exploratory/translation_disagreement/d13_easiest_nature_ayahs.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/exploratory/translation_disagreement/d13_hardest_nature_ayahs.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/exploratory/translation_disagreement/d13_hardest_nature_ayahs.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/letter_frequencies.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/letter_frequencies.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/letter_frequencies_by_ayah.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/letter_frequencies_by_ayah.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/letter_frequencies_by_surah.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/letter_frequencies_by_surah.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

### `unmapped::results/surah_letter_matrix.csv`

- **Producer(s):** Unmapped
- **Review:** catalog-only; method review needed
- **Registration:** No prespecified confirmatory analysis registration is recorded; treat result files as exploratory.
- **Inputs:** Not mapped
- **Outputs:**
  - `results/surah_letter_matrix.csv`
- **Question:** Not registered in the curated analysis metadata.
- **Tested variants:** Not reviewed; inspect the producer before use.
- **Null model:** Not reviewed; not inferred from output column names.
- **Dependence assumptions:** Not reviewed.
- **Effect estimates:** Not reviewed.
- **Confidence intervals:** Not reviewed.
- **Multiplicity scope:** Not reviewed.
- **Selection / normalization:** Not reviewed.

## Result dataset details

### `results/all_surah_trend_robustness.csv`

- **Family:** `src/analyze_all_surah_trend_robustness`
- **Shape:** 109 rows x 20 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fa8c544678d16eb4541b3aa6a518a223e953b5376d1cb22f81d585bca3efb423`
- **p-value columns:** ['letter_kendall_adjusted_p', 'letter_kendall_p', 'letter_spearman_adjusted_p', 'letter_spearman_p', 'word_kendall_adjusted_p', 'word_kendall_p', 'word_spearman_adjusted_p', 'word_spearman_p']
- **Adjustment columns:** ['letter_kendall_adjusted_p', 'letter_spearman_adjusted_p', 'word_kendall_adjusted_p', 'word_spearman_adjusted_p']
- **Possible effect-summary columns:** ['letter_kendall', 'letter_kendall_adjusted_p', 'letter_kendall_p', 'letter_ols_slope', 'letter_spearman', 'letter_spearman_adjusted_p', 'letter_spearman_p', 'letter_theil_slope', 'word_kendall', 'word_kendall_adjusted_p', 'word_kendall_p', 'word_ols_slope', 'word_spearman', 'word_spearman_adjusted_p', 'word_spearman_p', 'word_theil_slope']
- **Interval columns:** None detected by name

### `results/all_surah_trend_robustness_20plus.csv`

- **Family:** `src/analyze_all_surah_trend_robustness`
- **Shape:** 79 rows x 20 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f56d2ded0a3f24ea663c9e7bbc834a12aa141c7079b9d57d58f2307c299ca2c0`
- **p-value columns:** ['letter_kendall_adjusted_p', 'letter_kendall_p', 'letter_spearman_adjusted_p', 'letter_spearman_p', 'word_kendall_adjusted_p', 'word_kendall_p', 'word_spearman_adjusted_p', 'word_spearman_p']
- **Adjustment columns:** ['letter_kendall_adjusted_p', 'letter_spearman_adjusted_p', 'word_kendall_adjusted_p', 'word_spearman_adjusted_p']
- **Possible effect-summary columns:** ['letter_kendall', 'letter_kendall_adjusted_p', 'letter_kendall_p', 'letter_ols_slope', 'letter_spearman', 'letter_spearman_adjusted_p', 'letter_spearman_p', 'letter_theil_slope', 'word_kendall', 'word_kendall_adjusted_p', 'word_kendall_p', 'word_ols_slope', 'word_spearman', 'word_spearman_adjusted_p', 'word_spearman_p', 'word_theil_slope']
- **Interval columns:** None detected by name

### `results/ayah_counts_by_surah.csv`

- **Family:** `unmapped::results/ayah_counts_by_surah.csv`
- **Shape:** 114 rows x 2 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e6ec3bc3f3039855753d58a4413e613168d4bab42870447610ba4c33683ea09b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/ayah_direction_sequences.csv`

- **Family:** `src/analyze_ayah_length_sequences`
- **Shape:** 114 rows x 2 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `361375fb9d6d795a9515c683ebfdaff9647ab07dcf5341b9acade1da66c60180`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/ayah_length_statistics.csv`

- **Family:** `src/analyze_ayah_length_patterns`
- **Shape:** 6236 rows x 5 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `da33da14752da9b2470349e02cf627583ed544f43ebf945c29cde4adf0345c7c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/ayah_position_pairwise_tests.csv`

- **Family:** `src/analyze_ayah_position_patterns`
- **Shape:** 20 rows x 5 columns
- **Primary key candidate:** ['measurement', 'group_1', 'group_2'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8c59473efd1630af05e21b354743242523f28d92c0b16dfcf2b30bd4c876cb96`
- **p-value columns:** ['adjusted_p_value', 'p_value']
- **Adjustment columns:** ['adjusted_p_value']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/ayah_position_summary.csv`

- **Family:** `src/analyze_ayah_position_patterns`
- **Shape:** 5 rows x 4 columns
- **Primary key candidate:** ['position_group'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `116fc605c2f28c4c43ce5821e5c701cff2d442bdbe040966ba52ae932a18606f`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/ayah_sequence_statistics_by_surah.csv`

- **Family:** `src/analyze_ayah_length_sequences`
- **Shape:** 114 rows x 14 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `92cf6e65f4f376afe284bb134cba56497c9c7a16eb2371ec15c0c5e022a1d10d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['beginning_ending_correlation']
- **Interval columns:** None detected by name

### `results/ayah_three_length_sequences.csv`

- **Family:** `src/analyze_ayah_length_sequences`
- **Shape:** 6008 rows x 7 columns
- **Primary key candidate:** ['surah', 'starting_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `edf1540834c8bd27fce98b3041b0ae9212fb1f5e900124439ea5e32d7848f8f2`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/block_permutation_continuity.csv`

- **Family:** `src/est_block_permutation_continuity`
- **Shape:** 35 rows x 8 columns
- **Primary key candidate:** ['feature', 'block_size'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b47870193058e4dba7d30cfc57b9be39123b8c12e1e0483a0fda834bf260d91f`
- **p-value columns:** ['fdr_adjusted_p', 'permutation_p']
- **Adjustment columns:** ['fdr_adjusted_p', 'significant_fdr_05']
- **Possible effect-summary columns:** ['observed_residual_correlation']
- **Interval columns:** None detected by name

### `results/confirmatory/natural_world_period/period_sensitivity.csv`

- **Family:** `src/confirmatory/natural_world_period`
- **Shape:** 21 rows x 10 columns
- **Primary key candidate:** ['test', 'variant'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c6c85986f484aa554f27cb6e0a456659fa83cfa799e061db542bebe775e50969`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/confirmatory/natural_world_period/period_tests.csv`

- **Family:** `src/confirmatory/natural_world_period`
- **Shape:** 8 rows x 19 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `dda28b676e15efb74ab70adc7ec9ff95da083f0def20fb13bdeecacbbedc178c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['ci_high', 'ci_level', 'ci_low']

### `results/confirmatory/natural_world_period_scrambled/period_sensitivity.csv`

- **Family:** `src/confirmatory/natural_world_period`
- **Shape:** 21 rows x 10 columns
- **Primary key candidate:** ['test', 'variant'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3b40f5261e0021c333cfa78e209913b3a95b652ae160352e3bbf605b30153dd2`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/confirmatory/natural_world_period_scrambled/period_tests.csv`

- **Family:** `src/confirmatory/natural_world_period`
- **Shape:** 8 rows x 19 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9c746d3b9f4fb661ee10678864f99e1b085a097e64aa26d0074a62ea15f9986d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['ci_high', 'ci_level', 'ci_low']

### `results/continuity_detrending_robustness.csv`

- **Family:** `src/test_continuity_detrending_robustness`
- **Shape:** 28 rows x 8 columns
- **Primary key candidate:** ['feature', 'detrending_degree'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a40fa3d1b6a16ae7cd0e0111bff1f89fd5c9d07194ccb4f99b89723a0766c6ee`
- **p-value columns:** ['fdr_adjusted_p', 'permutation_p']
- **Adjustment columns:** ['fdr_adjusted_p', 'significant_fdr_05']
- **Possible effect-summary columns:** ['residual_adjacent_correlation']
- **Interval columns:** None detected by name

### `results/cross_scale_feature_inventory.csv`

- **Family:** `src/build_cross_scale_feature_inventory`
- **Shape:** 37 rows x 10 columns
- **Primary key candidate:** ['dataset_name'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e18209b43f46004f004c85bd5e8c06368ee8e61496844b5751d9426cdcc9a530`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/detrended_surah_continuity.csv`

- **Family:** `src/test_detrended_surah_continuity`
- **Shape:** 7 rows x 8 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c4654516d5b13bdc8af2b98a07e3afce15b581df2d3010ab4e9f55adaa8ee597`
- **p-value columns:** ['fdr_adjusted_p', 'permutation_p']
- **Adjustment columns:** ['fdr_adjusted_p', 'significant_fdr_05']
- **Possible effect-summary columns:** ['detrended_adjacent_correlation', 'raw_adjacent_correlation']
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/primary_tests_holm.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 6 rows x 4 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b4d46beea1858622c8ccb4bc113d353d864278dd5784ddd55f7a12a916ee4613`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q1_rhyme_vs_boundaries.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 3 rows x 12 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ba00f4f648420f4e0618850c18e0a7dcf284154d76008539aed081bbd97a95a9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q2_chronology_within_class.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 4 rows x 7 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `eff0921195e1462a481da81868fdc1120fb51535852dd0b2679f4a5828e4d63a`
- **p-value columns:** ['partial_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['partial_rho_length_controlled', 'spearman_rho']
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q2_model_performance.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 3 rows x 3 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `105764e5eaeb6dbe2a782ad3cb1a6316e439d52003ef2349f9d19f1331e34c81`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q3_qiraat_density.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 1 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8bbf0f50ae76a307f3c0e61fd775d02f7f0ddf0fda5e25de5e56c581eb35caa1`
- **p-value columns:** ['spearman_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['spearman_p', 'spearman_rate_vs_revelation_order']
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q3_surah_qiraat_rates.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 114 rows x 6 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8b5d8205dd7dfeff69b0afabec9d2d1079a5409ecef27353325e5cf99e6983ff`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atlas_discovery/q4_lexical_adjacency.csv`

- **Family:** `src/exploratory/discover_atlas`
- **Shape:** 4 rows x 7 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2b544a84aa1e599d222ca9fabde7f5bbb8f31b3b12f1fd9c96ff59133d7c6fe3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_calibration.csv`

- **Family:** `src/exploratory/atmosphere_pilot`
- **Shape:** 2 rows x 5 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `93ee78d656acbd1295a530febd2380942f002cf542ae6dcd48ab988e45d31e40`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['tau_bar']
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_passages.csv`

- **Family:** `src/exploratory/atmosphere_pilot`
- **Shape:** 32 rows x 7 columns
- **Primary key candidate:** ['surah'] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `159a27e7862f9503e23c95247b489c69324f1d33c8445914d1487f2a0b6e6f47`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_posthoc_formula.csv`

- **Family:** `src/exploratory/atmosphere_pilot`
- **Shape:** 2 rows x 6 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `0f190d3b13f475df90eda44680db4229d851130b2c002521b5b08398348c6bb7`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['tau_bar']
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_result.csv`

- **Family:** `src/exploratory/atmosphere_pilot`
- **Shape:** 1 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fe07e03d2bb2472bc77a1b46b43c1dc84018e81c5726e7c0a97d636a8a0bc17e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['tau_bar']
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_sensitivity.csv`

- **Family:** `src/exploratory/atmosphere_pilot`
- **Shape:** 5 rows x 9 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `56091d1ec9a50ca5867e465d127fc6d195860d5b796b5222758604c027d87227`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['tau_bar']
- **Interval columns:** None detected by name

### `results/exploratory/atmosphere_pilot/ap1_verification.csv`

- **Family:** `src/exploratory/atmosphere_pilot+src/exploratory/atmosphere_pilot_verify`
- **Shape:** 1 rows x 7 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b248bef96eaddaacf733858813f927a01f748c55d3b679221bb324b7b9463732`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_recall_ai_judgement.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 50 rows x 3 columns
- **Primary key candidate:** ['review_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `950db0e2db409b43632edf0f26c5bab642c6a8a09ff99026484dfc455f48eeb1`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_recall_sample.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 50 rows x 7 columns
- **Primary key candidate:** ['review_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `4777374e6d4f1f269b75371c29c36691f84433d1c9aca25004ba8535e237bd88`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_span_sensitivity.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 6 rows x 12 columns
- **Primary key candidate:** ['cap_n'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a76a9a8cd5a1e33ea7ecbd96c91a4265ddfb079096aa3f387561e916ec3d1ea9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_tier_counts.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 3 rows x 10 columns
- **Primary key candidate:** ['formula_tier'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `772dbf695978d4ce0d30d5325eb021a3d0424fc331dce610293a7229b55f50f2`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_type_counts.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 22 rows x 9 columns
- **Primary key candidate:** ['formula_type'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3aae980fb367c408fd634a01d394e73e76ca2a46b22d1fdc26edf6e381fc66ef`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_validation_ai_judgement.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 50 rows x 3 columns
- **Primary key candidate:** ['review_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `373272c7ab4e2d87bc4ef48bca72a72adebd730889fccf5ad599ac7f7b4a8aa6`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_validation_metrics.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 3 rows x 8 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9bf4333212a17af3c60dc7fa3a69d77836e52279e279d20abc5099976bf5fed6`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_validation_sample.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 50 rows x 13 columns
- **Primary key candidate:** ['review_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b48759baf798bf7ea80ba99ef9df1ebef06b409b84109bf1f444c181c407e3c8`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formula_verb_counts.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 123 rows x 6 columns
- **Primary key candidate:** ['formula_type', 'head_lemma', 'verb_person'] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f343e1549d66b5d185fa1fde0169e9c1e7653314c412bf4df0394dc79ddf19a9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/closing_formulas/closing_formulas.csv`

- **Family:** `src/exploratory/closing_formulas`
- **Shape:** 473 rows x 24 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_start', 'word_end', 'formula_type'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `88dd894747cb9c61e16ef3ec485354e6ac5da4503637205732bd5a013ab8ff3d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/loose/d10_ayah_table.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 6236 rows x 14 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `6f41aa8971487b493ba6a4828164fb1d0f2b8d21fd60392ff1c2b0c7fd110990`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/loose/d10_by_domain.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 11 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `618f27acc5e0622ae96eea948afc13ee12ec1b8838c205de211e926cec2c743a`
- **p-value columns:** ['holm_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/loose/d10_frame_within_nature.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 6 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3b2dba40934f8261cc872953bb63be917a41fed58b8f4be0ef64bff47c7636da`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/loose/d10_overall.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 3 rows x 11 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c2a4f50e34bae6b87b0e9f8db84dcc8dbaf7ab020b170d8b819c94739a5c154c`
- **p-value columns:** ['logit_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['logit_ci_high', 'logit_ci_low']

### `results/exploratory/hadith_nature/loose/d10_top_quoted_nature_ayahs.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 40 rows x 8 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2a447271149f55bc2f135eb029e371df0bb19a4b979a0150e5badb866e54904a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/strict/d10_ayah_table.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 6236 rows x 14 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `752f2b294f387bfa0f460bedc71aa741c64c857a8549196acbf507fe82741b91`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/strict/d10_by_domain.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 11 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ccfd9137a97fad56ec8b597dc0ea637caef318728e133241a260b8835fe18a8c`
- **p-value columns:** ['holm_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/strict/d10_frame_within_nature.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 6 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `48d153232d4d54b1fd14c7737791baa0582abda5a667a67ce7fe3e7b4eb59f9b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/hadith_nature/strict/d10_overall.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 3 rows x 11 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f01a0e2ec034a65e92e0e3b8cfdee069a9c27ca3f2246e3b57285db7fb74601b`
- **p-value columns:** ['logit_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['logit_ci_high', 'logit_ci_low']

### `results/exploratory/hadith_nature/strict/d10_top_quoted_nature_ayahs.csv`

- **Family:** `src/exploratory/hadith_nature`
- **Shape:** 40 rows x 8 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a331dcefa7f0ded9d692b1b25abdf806979e0211852ac7a60e8d4345949dacc3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_cluster_assignments.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 1733 rows x 16 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `45e265489ad5e76590c4ea6f69af423801ca63202c4e4492e318eec1951c7cf4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_cluster_examples.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 40 rows x 8 columns
- **Primary key candidate:** ['solution', 'cluster', 'example_rank'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `34a51844da96533f9bd60e98e966cae9ca8d22e7a696081d93cedf65e80217ab`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_cluster_summary.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 10 rows x 12 columns
- **Primary key candidate:** ['solution', 'cluster'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `66935470e03a6b49275e6fd667ddfa3a0639ebed4a556d72b9db55ecd5576bb7`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_cue_mapping.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 70 rows x 7 columns
- **Primary key candidate:** ['solution', 'cluster', 'function'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7312e18707e84b10f8bd087389e199d45374b319e677aff8af448bd81f805841`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_k_selection.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 12 rows x 6 columns
- **Primary key candidate:** ['k'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9f0d10af1db53d8098e4e2e8c853bbf5c65fdcf947fc35871858ed58a15cd26e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/category_mapping_quality.csv`

- **Family:** `src/exploratory/ml_scout_categories`
- **Shape:** 22 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `11f7ab7caf2912c5fd37661305dd85668748157530cf1136a1b0881cc877a006`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/data_gap_facts.csv`

- **Family:** `src/exploratory/data_gap_facts`
- **Shape:** 36 rows x 4 columns
- **Primary key candidate:** ['question', 'metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b6f7e3cc921eefb9a02f13975363f342b5bea6c22fc096825011a65a5f2c6e14`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/embedding_map_points.csv`

- **Family:** `src/exploratory/ml_scout_lexicon_gaps`
- **Shape:** 833 rows x 10 columns
- **Primary key candidate:** ['root_bw'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9f3c88f738812e3e13773e60e0ee03f9e6aaebdf6084d2c54e708a478edd88c2`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/embedding_validity.csv`

- **Family:** `src/exploratory/ml_scout_lexicon_gaps`
- **Shape:** 17 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ec4a646a82c2172691f061eff893aed79be215b411d02b0822f242d46f89e65e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/lexicon_gap_candidates.csv`

- **Family:** `src/exploratory/ml_scout_lexicon_gaps`
- **Shape:** 150 rows x 22 columns
- **Primary key candidate:** ['root_bw'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `48c4009fab5ced2c2692644094c22b94f15a055fbe60b3e7696de09f52c12b5f`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['neighbourhood_lexicon_share']
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/lexicon_gap_scores_all.csv`

- **Family:** `src/exploratory/ml_scout_lexicon_gaps`
- **Shape:** 721 rows x 15 columns
- **Primary key candidate:** ['root_bw'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `cd1856990da8939a34eaa509a3ee9dc91b479439548d8c888c1d67bbd1c87037`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['neighbourhood_lexicon_share']
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/lexicon_lemma_gaps.csv`

- **Family:** `src/exploratory/ml_scout_lexicon_gaps`
- **Shape:** 92 rows x 6 columns
- **Primary key candidate:** ['root', 'lemma'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2ce4cc15e4d2798f88aa8cda86a4a2caee63aa432f80a152639efecd3a739608`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/style_benchmark_checks.csv`

- **Family:** `src/exploratory/ml_scout_style_benchmark`
- **Shape:** 5 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `331bdd6fadc8ccc1d4d6c5b5150d183d49fd1eed422cea84bbf72ed489ede803`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/style_benchmark_coefficients.csv`

- **Family:** `src/exploratory/ml_scout_style_benchmark`
- **Shape:** 73 rows x 4 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8b107d28207792489bd66d9013286b20acd0f8048dacef27f3c67b7f418fcbf6`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/style_benchmark_metrics.csv`

- **Family:** `src/exploratory/ml_scout_style_benchmark`
- **Shape:** 6 rows x 12 columns
- **Primary key candidate:** ['unit', 'feature_set'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `42c29a6defb14d5adb7bbf60ef1ff6854c745b01f7ea3697554d8c3b47833b3e`
- **p-value columns:** ['perm_p_value']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/ml_scout/style_benchmark_sensitivity.csv`

- **Family:** `src/exploratory/ml_scout_style_benchmark`
- **Shape:** 4 rows x 9 columns
- **Primary key candidate:** ['unit', 'variant'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3d63c1049d9ccf3afa05642054d8e4378ccd7311a6e2482fb0f46c1c4748ae32`
- **p-value columns:** ['perm_p_value']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/musiun_world/d14_by_era_dated_only.csv`

- **Family:** `src/exploratory/musiun_world`
- **Shape:** 3 rows x 6 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `1b42ee3e2117f24b127671b8e76fbf3f41bfb152f72417ef33032274bff1e275`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/musiun_world/d14_by_language.csv`

- **Family:** `src/exploratory/musiun_world`
- **Shape:** 32 rows x 8 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `db8269699843099fc38bbb084038e99563e633eb8253bec0142cfb46e3493b4f`
- **p-value columns:** ['share_P']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/musiun_world/d14_overall.csv`

- **Family:** `src/exploratory/musiun_world`
- **Shape:** 4 rows x 2 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `aa679f1fbd1c122a4d30b9af7cef93f3ea02b0ffa9b03ca9131adca370d8eb8a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/above_below_pairs.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 11 rows x 5 columns
- **Primary key candidate:** ['heavens_concept', 'terrestrial_concept'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b59fa1db80bf118e4713ef1d30f19a2fa127f93aa4a77dcc7594b0133d0c6741`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/above_below_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 3 rows x 10 columns
- **Primary key candidate:** ['subset'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7dcb6f98f4676683f10e6e9bcc0d93a7ced7c134e722d848dca8db772bb1d900`
- **p-value columns:** ['instance_binom_p', 'pair_sign_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_lemma_semantics.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 617 rows x 10 columns
- **Primary key candidate:** ['lemma'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `cebcc93027155e8bede8ad905efcafa9f4d50b2a1f8aa6b663c003ec94bb1680`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_ml.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 11 rows x 2 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9366cb71e401989fb186b7c4fc8cb7d10a980b55a87243a4048dc4378075220d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_pair_relations.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 564 rows x 21 columns
- **Primary key candidate:** ['type'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `d50eb482f96d7f7baf372c12804a3012a1bcd55f095ed0008ac5a66abe69bb52`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_relation_metrics.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 38 rows x 4 columns
- **Primary key candidate:** ['metric', 'subset'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `973ae894d5e1d6c67fb9ac37a620e7aff734ecda213e5643ba992019a37b15fe`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_relation_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 35 rows x 16 columns
- **Primary key candidate:** ['subset', 'test', 'unit'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `33933ff987e64d1e8f6f1a1209942a8487bbc113a91925924d81f9be451c663c`
- **p-value columns:** ['binom_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['boot_ci_high', 'boot_ci_low']

### `results/exploratory/nature_discovery/binomial_semantic_ml.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 20 rows x 3 columns
- **Primary key candidate:** ['model', 'metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `00c33deadd6666667ff8e86fc7784c5499872579348c0c5d7d0e88cedd52e114`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_semantic_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 23 rows x 12 columns
- **Primary key candidate:** ['subset', 'test', 'unit'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7fde40ac77bcbf52bf05b1177fc23abd4a107b9321a0b0b8068abb86d314f0e1`
- **p-value columns:** ['binom_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['boot_ci_high', 'boot_ci_low']

### `results/exploratory/nature_discovery/binomial_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 17 rows x 12 columns
- **Primary key candidate:** ['subset', 'test', 'unit'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `31029b3bbbd8504cc3cf532e2df261f6770ae2e687126494cd0b14b7ea0376d7`
- **p-value columns:** ['binom_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['boot_ci_high', 'boot_ci_low']

### `results/exploratory/nature_discovery/binomial_tokens.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 1068 rows x 18 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_first'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `14984c41de83e6f08b291c61d357f24794dacb2a3b3fb2a0ead8d3cf8d048a2a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/binomial_types.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 564 rows x 16 columns
- **Primary key candidate:** ['type'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `efd63e82f48ea55437be58d0043cdbc49e365709c07600ee8ea988d50cdca64b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/closing_content_enrichment.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 252 rows x 10 columns
- **Primary key candidate:** ['feature_kind', 'feature', 'verb_root'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ef425bb35c42565854abdd09b1b2d921b26df931468a0a1b3008b4888338fff2`
- **p-value columns:** ['fisher_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/closing_content_model.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 13 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `092eaaddd662ad83f117ac3abfd2085eaf70bdd15cd4a343644426cd1cd81428`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/earth_sky_ayahs.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 222 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `467a6541cd6b19d7ca672e603c824c8cf4ed20520c7c2a16ad44b97f11e2cf18`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/earth_sky_replication.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 2 rows x 12 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `283cc486cd502da2f6da6038ba949aa0072b85f78e35421f643efcd9334bee61`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/earth_sky_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 2 rows x 10 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `751883ab10d61cfb4d505446239170b91a48a65205a52ab7c6992fe0ecab9ad6`
- **p-value columns:** ['fisher_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/number_tone.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 57 rows x 15 columns
- **Primary key candidate:** ['lemma', 'cue_variant'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5c2b82b14f6060e13a1a659d08c03e0ff36ead3859b4ed2c0dbafeee980088e3`
- **p-value columns:** ['bless_fisher_p', 'punish_fisher_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/order_linearity.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 9 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9d1f0f353e44cff8a35b18c9cfcd90bb59f4e5940b7b59c742e447264e7df2d6`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/order_ranking.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 61 rows x 8 columns
- **Primary key candidate:** ['concept'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8de5c9175cf1112390df6409e476839986562f3e39a3a381ca6494927f15ef7c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/pair_order.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 36 rows x 15 columns
- **Primary key candidate:** ['usual_first', 'usual_second'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c4ee77da55147eec655a3b9672ed07dede891d0bcd09fa0f798e090422f7cf9d`
- **p-value columns:** ['binom_p', 'surah_sign_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_class_profile.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 8 rows x 8 columns
- **Primary key candidate:** ['verb_class'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7b9742c9618d2b1fc09a571a06ef2721d4ec032e3d6aea658608a12b1ac3e949`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_lemma_profile.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 31 rows x 12 columns
- **Primary key candidate:** ['lemma'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5e62b9d564e9f43b58211bb76fb9c955fb025b76b767cf88875d35405e7a21a9`
- **p-value columns:** ['binom_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_narrative_test.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 2 rows x 10 columns
- **Primary key candidate:** ['subset'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7cfa77082b2bd5ef9df17030c2fcba8c1c6912e93cb6108369dfc25310782c8b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_switches.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 35 rows x 13 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_from'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ad081d5685a0c66935fb688b3e4dda325d9926a726b83119be4b56fbb8b5a0a3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_tests.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 5 rows x 7 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `277634dd4fcd3d55406cacff34913b678f9a996634fd8776f8a32f25357f64d5`
- **p-value columns:** ['p_value']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/voice_transitions.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 354 rows x 12 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_from'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `48d8bc0f07ab54a841186ad4cacadc63eecc42383332b3b9dd6840242bff6cbf`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_discovery/wind_cases.csv`

- **Family:** `src/exploratory/nature_discovery`
- **Shape:** 29 rows x 9 columns
- **Primary key candidate:** ['surah', 'ayah', 'word'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f3a8d9a442b36f7b125de775d4d798399ed6030baef00c97ba6080e868119f5c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_engine/n1_concept_association.csv`

- **Family:** `src/exploratory/explore_nature`
- **Shape:** 1830 rows x 10 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `90923c7833d0d496a38ac5a7d2db19b00fb8b661d144ab9e573ff3954c12af13`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['p_upper']

### `results/exploratory/nature_engine/n2_motifs.csv`

- **Family:** `src/exploratory/explore_nature`
- **Shape:** 2 rows x 5 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `298179291694c34e3ac2fa8a375d90e376d5e4cd9113a35963f4b0a77d362ceb`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_engine/n3_order.csv`

- **Family:** `src/exploratory/explore_nature`
- **Shape:** 86 rows x 7 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `dd9446f64c627cc543962dc91d2e2489538c00420b8c15d6bfc85bb75bb3bb64`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_engine/n4_domain_rates.csv`

- **Family:** `src/exploratory/explore_nature`
- **Shape:** 11 rows x 10 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fdc5711842756576797cf239c94058fd4fae37360d24263849356c2201e3ce14`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['p_spearman', 'q_spearman', 'spearman_vs_revelation_order']
- **Interval columns:** None detected by name

### `results/exploratory/nature_engine/n5_dense_ayahs.csv`

- **Family:** `src/exploratory/explore_nature`
- **Shape:** 60 rows x 5 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `86428828a682868e332b26e1242f2701020e205fbcbc949383d7b10acd0f92d8`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_questions/question_domain_profile.csv`

- **Family:** `src/exploratory/nature_questions`
- **Shape:** 11 rows x 8 columns
- **Primary key candidate:** ['domain'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2faec39e00d7ae304cccf81321f367fed849384dd883cf38e975f83fc68e5544`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_questions/question_forms.csv`

- **Family:** `src/exploratory/nature_questions`
- **Shape:** 123 rows x 5 columns
- **Primary key candidate:** ['question_form_lemma'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `31d1193b60b1b01c10084ec93221bf77e55a31a567f7538a6945d219aaa81704`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_questions/question_position.csv`

- **Family:** `src/exploratory/nature_questions`
- **Shape:** 1 rows x 4 columns
- **Primary key candidate:** ['nature_question_ayahs'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `812a63742f04924b45814547a599bde83b287b55d9103b66ebe969cd66f6f5a4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/nature_questions/question_tests.csv`

- **Family:** `src/exploratory/nature_questions`
- **Shape:** 11 rows x 16 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `afc10b252324da59623b37eb32db1fffc3c36628f9c8cc2d2e87d0a0866b55c8`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['boot_ci_high', 'boot_ci_low']

### `results/exploratory/oath_echo/d11_per_surah.csv`

- **Family:** `src/exploratory/oath_echo`
- **Shape:** 27 rows x 9 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `026c2133e41a8a4cd1d91a3478d8d22749f7ce1ba69ff0167f946eb40a1a9569`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oath_echo/d11_swap_tests.csv`

- **Family:** `src/exploratory/oath_echo`
- **Shape:** 5 rows x 6 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `95b675963f94f51d5b8120ae03d1be2da483c080ce30900177982190c5d2a488`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_counts.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 67 rows x 3 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `d50b31bdc30c36c3f6369ba9e2ff28d23d5425bd4137e243a288fadc176d2781`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_objects.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 121 rows x 22 columns
- **Primary key candidate:** ['series_id', 'position_in_series'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c23d7d4f90644c926c71a5a0bc0fff5f0ba4f8acd9a821aec6e10ccc01d023b0`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_qac_disagreements.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 61 rows x 11 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9288ae06aea6c5489112b8166fff0c728ec76083e5f304e66b66e7415c0085d9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_series.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 77 rows x 18 columns
- **Primary key candidate:** ['series_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fdb8f2282a5cd974fdf2ff77f8b0d782028cf13eeebbb17176d63caee183f9a3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_series_ai_check.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 77 rows x 5 columns
- **Primary key candidate:** ['series_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b33e4ad642af29c9f2dbfe6ac913af52a4be21f21b1fe4c43fe9fd2cd0875ad1`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/oaths/oath_series_human_decisions.csv`

- **Family:** `src/exploratory/oath_detector`
- **Shape:** 4 rows x 6 columns
- **Primary key candidate:** ['series_id', 'decision_field'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `4ca4831927ea32d1d0f6ee420e1020b17bccb457937cba4d12f279ce225384dc`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/period_second_classification/noldeke_primary.csv`

- **Family:** `src/exploratory/period_second_classification`
- **Shape:** 3 rows x 16 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `deb0997a46f3364b253e09f4465b2d145b466eff93e5252f7d01fe72ff39bbf2`
- **p-value columns:** ['surah_level_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['ci_high', 'ci_low']

### `results/exploratory/segmentation/passages.csv`

- **Family:** `src/exploratory/passage_segmentation`
- **Shape:** 10091 rows x 8 columns
- **Primary key candidate:** ['variant', 'passage_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5ed4fc50262b293c7e278f2c472c36cb7505aea47f0c371124ca092c58444332`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/segmentation/segmentation_stability.csv`

- **Family:** `src/exploratory/passage_segmentation`
- **Shape:** 132 rows x 13 columns
- **Primary key candidate:** ['reference_variant', 'hypothesis_variant'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e0209689f6bbf3f85d8f54e0dc12ab04a189f885d9a2b2e72ae2f07183098911`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/segmentation/segmentation_summary.csv`

- **Family:** `src/exploratory/passage_segmentation`
- **Shape:** 178 rows x 4 columns
- **Primary key candidate:** ['section', 'variant', 'metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a6a54b5d2f70336c69c1699fc1eefbaea3c95172d7f64679e960f052bf27b287`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_disagreement/d13_ayah_disagreement.csv`

- **Family:** `src/exploratory/translation_disagreement`
- **Shape:** 6236 rows x 13 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2e8b104ada35edf23187cd7a667c39f9345adaf214697bb784b89bb5402edc53`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_disagreement/d13_concept_difficulty.csv`

- **Family:** `src/exploratory/translation_disagreement`
- **Shape:** 54 rows x 4 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `60ebdfc2544bb2e4558fa3dad6ba066764e21a205755be41a24c5286e7343fe5`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_disagreement/d13_easiest_nature_ayahs.csv`

- **Family:** `unmapped::results/exploratory/translation_disagreement/d13_easiest_nature_ayahs.csv`
- **Shape:** 15 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5432a82bfce3ac3ea8ee76113b148b56208adf3928061d0bffee0bbe7a85f2f2`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_disagreement/d13_hardest_nature_ayahs.csv`

- **Family:** `unmapped::results/exploratory/translation_disagreement/d13_hardest_nature_ayahs.csv`
- **Shape:** 30 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2c287f46740af7d3440fbf499d2b491375ae191b30859d55f9c06b67f2dc5de4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_disagreement/d13_tests.csv`

- **Family:** `src/exploratory/translation_disagreement`
- **Shape:** 12 rows x 9 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `cc00c38df44e6fbb382b87aa940a13e7dcde1d262fe8b2f1d0057adfd7deaeec`
- **p-value columns:** ['holm_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['ci_high', 'ci_low']

### `results/exploratory/translation_science_drift/d12_first_modern_rendering.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 8 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e806083d3487797cde53b5219e56937a432d9db8328787f4f28996e5ab3c72f3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_science_drift/d12_item_by_era.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 10 rows x 3 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2e600edaee1e7e7adb249e99d586b37a2e78de7a7683dcf207a03afb85a4924b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_science_drift/d12_key_item_codes.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 405 rows x 8 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `0a9ef37af57f523e37417a09cdf612dd4edca84330c07daf0aaeb71431f77b79`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_science_drift/d12_modern_index_by_translator.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 27 rows x 14 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `4aaa34f054afab70f6adc5f4ffebfe57698d51136f91f3b93613b4d4f26bdf02`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_science_drift/d12_science_vocab_rates.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 54 rows x 7 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `af469c1b6ab2dbb5725eb621c23ce07980889b58b350f8cce4369c35c73d7a73`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/translation_science_drift/d12_trend_tests.csv`

- **Family:** `src/exploratory/translation_science_drift`
- **Shape:** 7 rows x 5 columns
- **Primary key candidate:** [] (unique: False)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `66136257f54e17cbea68e7a73e4edb3d999729efdeebb205e4563dbef13e9c48`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['rho']
- **Interval columns:** None detected by name

### `results/exploratory/verb_aspect/aspect_class_profile.csv`

- **Family:** `src/exploratory/verb_aspect`
- **Shape:** 11 rows x 15 columns
- **Primary key candidate:** ['verb_class'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ca98ae3f09e9aefeb2f9c48186ce46d875629910106fff8f682153b1ac70dee4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/verb_aspect/aspect_lemma_shifts.csv`

- **Family:** `src/exploratory/verb_aspect`
- **Shape:** 56 rows x 6 columns
- **Primary key candidate:** ['lemma'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `45ef42640781200cc06aed66dbf540afb941e0b1484f2f1074cd87fb8e1efae9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/verb_aspect/aspect_tests.csv`

- **Family:** `src/exploratory/verb_aspect`
- **Shape:** 9 rows x 13 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9b56262f5fdc84ec076f01461276a0315296483b3b9eb3a2a7be8d72355d67c7`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['boot_ci_high', 'boot_ci_low']

### `results/exploratory/verb_classes/verb_class_candidates.csv`

- **Family:** `src/exploratory/verb_class_candidates`
- **Shape:** 176 rows x 26 columns
- **Primary key candidate:** ['lemma_bw'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e44438da3f01efb91748d226bf5911dc8b8723e3bbd10a737ba8763ddca06022`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['confidence']

### `results/exploratory/verb_classes/verb_class_gap_overlap.csv`

- **Family:** `src/exploratory/verb_class_candidates`
- **Shape:** 57 rows x 9 columns
- **Primary key candidate:** ['lemma_bw'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `06aa5483c41ac1428a46f520de04a9716624904ab86044b045f03cc01ab05f4f`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['confidence']

### `results/exploratory/verb_classes/verb_class_human_decisions.csv`

- **Family:** `src/exploratory/verb_class_candidates`
- **Shape:** 2 rows x 8 columns
- **Primary key candidate:** ['decision_id'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `22324c6a4509611c6c651b7af56f944591fe4f662687b2e02a39045a1a2a3fed`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/exploratory/verb_classes/verb_class_summary.csv`

- **Family:** `src/exploratory/verb_class_candidates`
- **Shape:** 10 rows x 16 columns
- **Primary key candidate:** ['proposed_class'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ec99f4fb612ad283648d17dde770efb9ef48e22bf0452c3433bc5aaa3a4d830d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/global_sequential_trend_tests.csv`

- **Family:** `src/test_global_sequential_trends`
- **Shape:** 4 rows x 12 columns
- **Primary key candidate:** ['sample', 'measure'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `18a6dfb594c189ef10a049f00c3c35def2657f95975f69633df0b079fda12586`
- **p-value columns:** ['sign_adjusted_p', 'sign_test_p', 'wilcoxon_adjusted_p', 'wilcoxon_p']
- **Adjustment columns:** ['sign_adjusted_p', 'wilcoxon_adjusted_p']
- **Possible effect-summary columns:** ['mean_correlation', 'median_correlation', 'rank_biserial']
- **Interval columns:** None detected by name

### `results/independent_validation.csv`

- **Family:** `src/validate_long_cluster_patterns`
- **Shape:** 18 rows x 6 columns
- **Primary key candidate:** ['letter'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9d9e74ad1a4fe50b63101d82e1d57b3776e7dba722eafc9f55dd11614166fef2`
- **p-value columns:** ['adjusted_p_value', 'p_value']
- **Adjustment columns:** ['adjusted_p_value']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/letter_frequencies.csv`

- **Family:** `unmapped::results/letter_frequencies.csv`
- **Shape:** 36 rows x 3 columns
- **Primary key candidate:** ['letter'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9299951832e26d1826c3ca1f88a230cc739d04c69b7a223421aa106d9d89e5a8`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/letter_frequencies_by_ayah.csv`

- **Family:** `unmapped::results/letter_frequencies_by_ayah.csv`
- **Shape:** 117196 rows x 5 columns
- **Primary key candidate:** ['surah', 'ayah', 'letter'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `beff05941cef79b67bfc79285c53ecacc6a86103f6ce8e905e000c5035b16197`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/letter_frequencies_by_surah.csv`

- **Family:** `unmapped::results/letter_frequencies_by_surah.csv`
- **Shape:** 3843 rows x 4 columns
- **Primary key candidate:** ['surah', 'letter'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9bdfc90a0bd8246c3b79b9ef797dbcc343456ab6eb1d0a8c7072ce33be694248`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/long_cluster_letter_differences.csv`

- **Family:** `src/analyze_long_cluster_features`
- **Shape:** 36 rows x 5 columns
- **Primary key candidate:** ['Unnamed: 0'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `b17e5688f7141127cc596181ffb0cc6f118480f5452bcd9d9a825a389a4a2396`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/long_cluster_significance.csv`

- **Family:** `src/test_long_cluster_significance+src/test_long_surahs`
- **Shape:** 36 rows x 6 columns
- **Primary key candidate:** ['letter'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `33480a7baa822d0a384909f27c16e44cabce74bde940286d45018d75ba23065f`
- **p-value columns:** ['adjusted_p_value', 'p_value']
- **Adjustment columns:** ['adjusted_p_value']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_ayah_count_discrepancies.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 0 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `75ce77f1a393060524b57b5132b1db53bfad874fce38b05aff7c918fac04861c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_ayah_word_count_comparison.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 6236 rows x 6 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `dd77c812fd77820b6e98fe843caafb0d3ade2a38c38039ea30e7b2db685983a9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_composite_pos_records.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 485 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7a63b60ee4d7605a712a19edfe1b27627497c8ccf28a380ebc74fa1f169e2898`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_coverage_by_surah.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 114 rows x 10 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `51737536c2b57b1405ae532ad9775c631693d8e7b2acdb046ae2a4b64443213c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_first_ayah_comparison.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 114 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c4d1b70cb4f2a43a90651f85b6187a038a8258d32c0c76c02c47ea5789c7f029`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_grammatical_feature_audit.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 186701 rows x 5 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah', 'feature'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3e21b823177dbe5928cb3ee3bcb1768c484b1d24ae76a9d6c0f439bf1af49b86`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_grammatical_feature_quality.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 95 rows x 5 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `016203416dc512a35d620471a5eef01a7ebd7da7ef73edea821fe8818ac8b2d4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_lemma_quality_statistics.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 4854 rows x 5 columns
- **Primary key candidate:** ['lemma'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5df9948077599dc240e8e0e28e598f2f031fa06c05fead9ba2a3740d381e1a3b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_master_only_positions.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 0 rows x 63 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `86e072f2788a956eb65d2f6b347ca583695c692edab04f3050d4416fbe42248c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_missing_grammatical_features.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 11736 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fe8453049b8acb97eb21d7c117a7b519000532b0c2770cfd5a50d4d059ff323a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_missing_lemmas.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 3759 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `9b60c2a496d556685583bc5b9982f2c658e7086750d151ee514cff8acc78747d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_missing_pos.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 452 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fb3a52b31e884224c6dcc8c63dbfc9ef5ec129e372244967c541d24dbffef9c1`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_missing_roots.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 27914 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `fe81047a5c9c07d6d2505c7392c7425c277af6e35ea79ea4a6996a23ae2981db`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_multiple_lemmas.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 486 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `39b0d64183a5666c7cbd7a46f2c91a36ff4792b518c67791bb824413db6a54a0`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_multiple_pos.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 485 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7a63b60ee4d7605a712a19edfe1b27627497c8ccf28a380ebc74fa1f169e2898`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_multiple_roots.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 1 rows x 43 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `df9af8bb55f31b5ac7f413bf3b23394cfb5d3755c4c77b3a8e12eae02a10d4e9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_pos_quality_statistics.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 53 rows x 5 columns
- **Primary key candidate:** ['part_of_speech'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e181ed53918214c9c535a6dd70032434a1dd9bbe7784fdb12b2eea8d6ff91c3c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_positional_matches.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 77881 rows x 63 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2e20893bb45812c6ae9afcbd0e31c660d8c4f4c4b8f0a16ab3fcb9fd48b968b9`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_quality_coverage.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 4 rows x 4 columns
- **Primary key candidate:** ['field'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a4d805d1a28b15f1da0c880d304c9133045fe6263eff16614f9afa1f70802242`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_quality_summary.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 12 rows x 2 columns
- **Primary key candidate:** ['metric'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `6a8a74c546c21e21c1ec32f94cf1aa9483b64fa389a490803e6c4f97a2b6d0a5`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_root_quality_statistics.csv`

- **Family:** `src/audit_unified_morphology_quality`
- **Shape:** 1643 rows x 5 columns
- **Primary key candidate:** ['root'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8a00e211758c58e2a6a5f8f815e060b7a9fbe15394eb77a2fc04b3c8431e0d83`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/morphology_source_only_positions.csv`

- **Family:** `src/audit_morphology_text_alignment`
- **Shape:** 0 rows x 63 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `86e072f2788a956eb65d2f6b347ca583695c692edab04f3050d4416fbe42248c`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/recurring_sequential_patterns.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 16 rows x 14 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `6068b26cb7470b3acc44a185c98815c2f964d8d2a153733bb52532dd0e4516d3`
- **p-value columns:** ['letter_regression_p', 'word_regression_p']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['letter_r_squared', 'letter_slope', 'word_r_squared', 'word_slope']
- **Interval columns:** None detected by name

### `results/repeated_validation_details.csv`

- **Family:** `src/repeated_pattern_validation`
- **Shape:** 1476 rows x 8 columns
- **Primary key candidate:** ['seed', 'letter'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `caba0416aca54d5b071efb11d56af3834ef2e3fa5848882d8e652f6f592e3c83`
- **p-value columns:** ['adjusted_p_value', 'p_value']
- **Adjustment columns:** ['adjusted_p_value']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/repeated_validation_summary.csv`

- **Family:** `src/repeated_pattern_validation`
- **Shape:** 36 rows x 5 columns
- **Primary key candidate:** ['letter'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a20f555499d80a59632c996f8657374a772f03546a6d110886d70a41cf5dd474`
- **p-value columns:** ['mean_adjusted_p']
- **Adjustment columns:** ['mean_adjusted_p']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_bias_tests.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 3 rows x 3 columns
- **Primary key candidate:** ['test'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8b8e174a4b0fde3ae4747a0fdb915c5263a94071ab95f6eddcb2b361d03e76e2`
- **p-value columns:** ['p_value']
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_by_frequency_group.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 9 rows x 6 columns
- **Primary key candidate:** ['frequency_group'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `6539e0ecf35504201699dcf7efecf128c3222790756342cb12256dc6ddf28761`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_by_pos.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 34 rows x 5 columns
- **Primary key candidate:** ['POS_labels'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c2d43225d3301cd3ed2ea53110f29ba485144124858f277891a9b3f3e487fd2d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_by_surah.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 114 rows x 5 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `a33c6901beb5ceb023713b7ebcb2ea47193f7f318b1106cf6b5dc3a47b9ac690`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_by_word_length.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 11 rows x 5 columns
- **Primary key candidate:** ['word_length'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f22019573386d5ecf9bcdcd0934d5358788860151f4b1f7954910b6a4fe6de5e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_by_word_type.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 14810 rows x 6 columns
- **Primary key candidate:** ['normalized_word'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `1e71dd39a3efbe2c33c5133ffbc79fa5877bec552da2f63efee5a48460f83369`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_coverage_word_type_categories.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 3 rows x 5 columns
- **Primary key candidate:** ['coverage_category'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f9661c3ceba599fea417f5ba4891974ce081fbf622b1a7361cbc40cef5d79a48`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_missing_word_records.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 27914 rows x 46 columns
- **Primary key candidate:** ['surah', 'ayah', 'word_position_in_ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `918372fbf47257d2f711ad8e549a9d2bae642836dde6ee6902138d755f166b29`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/root_never_annotated_word_types.csv`

- **Family:** `src/analyze_morphology_coverage_bias`
- **Shape:** 698 rows x 8 columns
- **Primary key candidate:** ['normalized_word'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ada8732de35fe38688768188a74da5a4e1506fff06392047d631b3449344fdc6`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/sequence_null_model_audit.csv`

- **Family:** `src/audit_sequence_null_models`
- **Shape:** 90 rows x 10 columns
- **Primary key candidate:** ['feature', 'method'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `3acf7ece086c4292fb710dd83d88d9108358619fa1e5cb292b4ddf4e2afa99be`
- **p-value columns:** ['adjusted_p', 'p_value']
- **Adjustment columns:** ['adjusted_p', 'significant_adjusted']
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/sequential_ayah_trends.csv`

- **Family:** `src/analyze_sequential_ayah_trends`
- **Shape:** 109 rows x 8 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `52646f034a6984abaaa986492c47ab1f17a84943c590c17ba9692dd77585a450`
- **p-value columns:** ['letter_adjusted_p', 'letter_p_value', 'word_adjusted_p', 'word_p_value']
- **Adjustment columns:** ['letter_adjusted_p', 'word_adjusted_p']
- **Possible effect-summary columns:** ['letter_correlation', 'word_correlation']
- **Interval columns:** None detected by name

### `results/sequential_trend_outlier_robustness.csv`

- **Family:** `src/test_sequential_trend_outlier_robustness`
- **Shape:** 16 rows x 16 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `94fb9f5444ff974702fb4dda2c7b5cb134006b455419e55cfd9a51cb660c61d7`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** ['letter_loo_max_slope', 'letter_loo_min_slope', 'letter_ols_slope', 'letter_theil_slope', 'word_loo_max_slope', 'word_loo_min_slope', 'word_ols_slope', 'word_theil_slope']
- **Interval columns:** None detected by name

### `results/sequential_trend_validation_all.csv`

- **Family:** `src/validate_sequential_trends`
- **Shape:** 109 rows x 14 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `75aae1dd1cda4022b00c84cb4c35f17fb6700ae54ae7fb644d02d86d9d1507fd`
- **p-value columns:** ['letter_kendall_p', 'letter_spearman_p', 'word_kendall_p', 'word_spearman_p']
- **Adjustment columns:** ['letter_kendall_adjusted', 'letter_spearman_adjusted', 'word_kendall_adjusted', 'word_spearman_adjusted']
- **Possible effect-summary columns:** ['letter_kendall', 'letter_kendall_adjusted', 'letter_kendall_p', 'letter_spearman', 'letter_spearman_adjusted', 'letter_spearman_p', 'word_kendall', 'word_kendall_adjusted', 'word_kendall_p', 'word_spearman', 'word_spearman_adjusted', 'word_spearman_p']
- **Interval columns:** None detected by name

### `results/sequential_trend_validation_long.csv`

- **Family:** `src/validate_sequential_trends`
- **Shape:** 79 rows x 14 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `135edc1eb716b4498850e093221a2ee81f8c190f44a1e82f20408b7369cb1750`
- **p-value columns:** ['letter_kendall_p', 'letter_spearman_p', 'word_kendall_p', 'word_spearman_p']
- **Adjustment columns:** ['letter_kendall_adjusted', 'letter_spearman_adjusted', 'word_kendall_adjusted', 'word_spearman_adjusted']
- **Possible effect-summary columns:** ['letter_kendall', 'letter_kendall_adjusted', 'letter_kendall_p', 'letter_spearman', 'letter_spearman_adjusted', 'letter_spearman_p', 'word_kendall', 'word_kendall_adjusted', 'word_kendall_p', 'word_spearman', 'word_spearman_adjusted', 'word_spearman_p']
- **Interval columns:** None detected by name

### `results/surah_14_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 52 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `2431613b2064bd9feddc05c96b6f0403fabf74f34af6d389302562acee447ebb`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_15_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 99 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8771328b0ceb98a35723c32a829d276312c74d45038291ae615585ab94699f03`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_20_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 135 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `575a4b3b2c774cf9dcedd08c67498d41ca559741630d58c2fce9feb54452202a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_26_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 227 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `73df8c42a8c015a1c228a87f76c9b639a87cd6ab4c1e9378c9286f72dfcddd35`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_2_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 286 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ede80dd66f9664cef869082090a7a34700684ae590683ecf7a456a341e24769e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_31_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 34 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `cd33794cb5ad0847a148901b5d9aaf8cc57c32ad9899737ddda28504ffe2cca3`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_37_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 182 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `6fd580cd1004c89f2b8710848223407e566b19f93b46c9582ceb46110348f08a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_38_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 88 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `8d0269c4e096afba5cf8357f2e79a83d44e0b1471f02a3dcdb8f9c7b1116b195`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_51_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 60 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `94c556df43ea4df67c51d92c9f10b3da5f9393e55590c7b8907dca9b1f4a81c0`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_52_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 49 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `02beb85bfa1b8eb14fb173c90dd7f629e8836a455f2a6cd03fa83dce82d03737`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_56_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 96 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5c3d6b92573342e122d6dd6d9749f37b6fec64d09b633f195affd2b0b5106c1e`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_68_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 52 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `518bef848642c46ef53d4a9ad071dd58ff6c272207e2984c5a50adb16d3cd6bd`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_6_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 165 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `072d6f54ffa36b1526076b913f2353972f5e6361bc8e484427c73dce5a1d5c99`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_70_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 44 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c1359a678522cfeb4809e8fbc4798a464caab66b4eb77536863aa0743f48bb6a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_73_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 20 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `874d19b7d08f1b278886cf2606990a11d90e0e28956cd81e0c729c5d790df0af`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_77_sequential_detail.csv`

- **Family:** `src/investigate_recurring_sequential_patterns`
- **Shape:** 50 rows x 7 columns
- **Primary key candidate:** ['surah', 'ayah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7a7d2304d449e806bd776f36cf02b2559779ecc816e59c1708b0471bf09061d4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_ayah_distribution_comparison.csv`

- **Family:** `src/compare_surah_ayah_distributions`
- **Shape:** 114 rows x 16 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `d247fa440a3bb407a259af499db5d2d6ab21625e38824abb739ca4469b0ca94f`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_clusters.csv`

- **Family:** `src/cluster_surahs`
- **Shape:** 114 rows x 2 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `c2825772d04ce46aad939dde43cf208ecfa860583caed1a691513d85853b522a`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_clusters_k2.csv`

- **Family:** `src/examine_two_clusters`
- **Shape:** 114 rows x 2 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `05d0a7a3692abb523c460e6e5c482d6b57bae89abf81f73395c7e52ce8eecfef`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_clusters_raw_k2.csv`

- **Family:** `src/cluster_raw_proportions`
- **Shape:** 114 rows x 2 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `f15a5af82477c8e003c8fea2e6e203c20b7890303984076bf514d367b0ca25a4`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_length_bootstrap_confidence_intervals.csv`

- **Family:** `src/test_surah_length_differences`
- **Shape:** 114 rows x 8 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `233907301b93e6a50c0cd6037091fb88c0a9ba6d6e150ae2b90fb83a54a7cbd7`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** ['letter_ci_lower', 'letter_ci_upper', 'word_ci_lower', 'word_ci_upper']

### `results/surah_length_relationships.csv`

- **Family:** `src/analyze_surah_length_relationships`
- **Shape:** 114 rows x 10 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `ba3c5e8ecb793d3fff3e81f3cb9bc3486680b2fb98b2d76e2c90b9378938760d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_length_residual_analysis.csv`

- **Family:** `src/analyze_surah_length_residuals`
- **Shape:** 114 rows x 15 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `faf91e126c060e50f5dd37334f083a6d1371e2dcbdb0747f4fab36fe33abd13b`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_length_statistics.csv`

- **Family:** `src/analyze_ayah_length_patterns`
- **Shape:** 114 rows x 8 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `e02ee6e3e517652ed968edd4ee7931f4d215e55c3042c87f78b93badfb57917d`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_letter_matrix.csv`

- **Family:** `unmapped::results/surah_letter_matrix.csv`
- **Shape:** 114 rows x 37 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `5558f647a19520c8a1979ed710d431fc5cf1a6df4c001ca583b1e6c755ed90c5`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_letter_relative_frequencies.csv`

- **Family:** `src/audit_quran`
- **Shape:** 114 rows x 37 columns
- **Primary key candidate:** ['surah'] (unique: True)
- **Research class / validation:** exploratory / analysis-output; not a validated feature dataset
- **Source SHA-256:** `7e52e138e088f2fa77d48817df11c35c4cbe145865082d35245d9404d058f491`
- **p-value columns:** None detected by name
- **Adjustment columns:** None detected by name
- **Possible effect-summary columns:** None detected by name
- **Interval columns:** None detected by name

### `results/surah_order_permutation_tests.csv`

- **Family:** `src/test_surah_order_structure`
- **Shape:** 13 rows x 8 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `644435f57f95cad2bf03907a1b2489d42a41fc7bbd7207b2f97402f8af9a2fc6`
- **p-value columns:** ['fdr_adjusted_p', 'permutation_p']
- **Adjustment columns:** ['fdr_adjusted_p', 'significant_fdr_05']
- **Possible effect-summary columns:** ['observed_spearman']
- **Interval columns:** None detected by name

### `results/surah_sequence_continuity.csv`

- **Family:** `src/test_surah_sequence_continuity`
- **Shape:** 7 rows x 7 columns
- **Primary key candidate:** ['feature'] (unique: True)
- **Research class / validation:** inferential / analysis-output; not a validated feature dataset
- **Source SHA-256:** `750fdca29e2c8ae6d978ec0115c1302c094279098a2f660906506229e8c600a6`
- **p-value columns:** ['fdr_adjusted_p', 'permutation_p']
- **Adjustment columns:** ['fdr_adjusted_p', 'significant_fdr_05']
- **Possible effect-summary columns:** ['lag1_correlation']
- **Interval columns:** None detected by name
