# Surah Morphology Features

## Dataset

`data/processed/surah_morphology_features.csv` has exactly one row per
canonical surah. It is a deterministic aggregate of:

- `data/validated/ayah_morphology_features.csv` for structural and coverage
  totals;
- `data/processed/morphology_word_dataset.csv` for source-backed root, lemma,
  part-of-speech, and grammatical-feature distributions.

The JSON manifest alongside the CSV is the complete data dictionary: it lists
every static and source-derived dynamic column, its dtype, definition, inputs,
input hashes, row unit, and provenance policy.

## Aggregation rules

- `master_word_count`, coverage fields, segment fields, and composition fields
  are sums from the validated ayah layer.
- Only `has_morphology_annotation == True` words contribute root, lemma, POS,
  grammatical-feature, prefix, stem, suffix, and segment-derived linguistic
  features.
- Pipe-delimited multiple values on a word are split into distinct values. A
  duplicated value within one word is counted once because the word-level
  source table already deduplicates values during segment aggregation.
- Root/lemma/POS/grammar entropy is Shannon entropy (base 2); Gini-Simpson is
  `1 - sum(p_i^2)`. Frequency, diversity, and rates are separate columns.
- POS category proportions use total POS occurrences as their denominator.
  Grammatical-feature rates use strict annotated words as their denominator;
  their sum is not expected to equal one because a word can bear multiple
  features.

## Missingness and safeguards

The 448 source-omitted basmalah tokens and eight master tokens in four
many-to-one source tokenization cases are retained as explicit coverage counts.
They are not treated as zero morphology, root, lemma, POS, or grammar.

The 208 zero-surface-form `PRON` suffix annotations remain included in
`morphology_empty_form_segment_count`. Zeros in the distribution columns mean
that no strict source annotation was observed for that category in the surah;
they do not imply a claim about unaligned tokens.

## Reproduction

```sh
./.venv/bin/python src/build_surah_morphology_features.py
./.venv/bin/python src/audit/audit_surah_morphology.py
./.venv/bin/python -m unittest discover -s tests -v
```
