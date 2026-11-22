# Validated Ayah Morphology Features

## Purpose

`data/validated/ayah_morphology_features.csv` is the validated ayah-level
aggregation layer for source-backed Quranic Arabic Corpus morphology. It joins
no new source and makes no linguistic inference. It converts the already
audited, word-level morphology table into one deterministic record per ayah.

## Inputs and provenance

- Input: `data/processed/morphology_word_dataset.csv`.
- Builder: `src/build_validated_ayah_morphology_features.py`.
- Every build writes a JSON manifest containing the exact input SHA-256,
  schema, source path, and feature descriptions.
- The output is in `data/validated/`, deliberately separate from `data/raw/`
  and the legacy processing layer. It is not an exploratory result or an
  inferential/statistical table.

## Alignment safeguards

Only words with `has_morphology_annotation == True` contribute morphology,
root, lemma, POS, and segment totals. The 456 non-one-to-one cases remain
separate coverage fields:

- 448 master basmalah tokens omitted by the source convention;
- 8 master tokens involved in four source-token/multiple-master-token cases.

The 208 zero-surface-form `PRON` suffix annotations are counted in
`morphology_empty_form_segment_count`; they are never discarded as missing
data.

## Dataset columns

The machine-readable data dictionary is
`data/validated/ayah_morphology_features.manifest.json`. Key groups are:

- identity: `surah`, `ayah`;
- coverage: `master_word_count`, annotation count, unannotated count, source
  omission count, tokenization difference count, and annotation coverage;
- morphology structure: segment, surface-segment, empty-form, prefix, stem,
  suffix, and multi-analysis counts;
- lexical annotation: counts of root/lemma/POS-annotated words and distinct
  root/lemma/POS values.

## Reproduction and audit

```sh
./.venv/bin/python src/build_validated_ayah_morphology_features.py
./.venv/bin/python src/audit/audit_ayah_morphology_features.py
./.venv/bin/python -m unittest discover -s tests -v
```

The independent audit reaggregates key coverage and empty-form totals directly
from the word-level source, checks ayah keys, recomputes coverage, and verifies
manifest provenance.

## Research-use guardrails

Coverage variables must be retained whenever morphology-derived features are
analysed. Do not interpret zero counts as linguistic absences in ayahs with
non-one-to-one source alignment, and do not use this layer as an ML target or
as evidence of a hypothesis without a pre-specified analysis plan and suitable
multiple-testing controls.
