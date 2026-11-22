# Morphology alignment audit

## Status

Validated on the raw Quranic Arabic Corpus morphology source and the current
master word dataset. This audit does not alter either raw source.

## Findings

- The source contains 128,219 morphological segments, including 208 empty-form
  annotations. All 208 are `PRON` suffixes and are preserved at segment and
  word levels.
- The previous whitespace-based parser misclassified those same 208 tab-delimited
  empty forms as malformed. The parser now preserves empty fields, and the
  malformed-line report has a stable schema with zero records.
- The source acquisition date is not recorded. Metadata records the source
  file's first repository commit date (`2026-11-22`) separately rather than
  substituting a build-time date.
- The master dataset contains 77,881 word occurrences.
- The morphology source contains 77,429 word locations.
- The prior coordinate-only merge was semantically invalid at the beginning of
  112 surahs: the master text includes a four-token basmalah while the source
  coordinates begin after it.
- 448 master tokens are consequently intentional source omissions: four
  surah-initial basmalah tokens for every surah except 1 and 9.
- Four source tokens combine two master tokens, yielding eight master-token
  records that cannot receive a copied annotation without fabricating a
  one-to-one relation. These are at `2:181`, `8:6`, `13:37`, and `37:130`.

## Alignment policy

The morphology builder now maps post-basmalah positions by a verified offset
of four tokens, leaves the 448 source-omitted basmalah tokens unannotated, and
quarantines the four many-to-one tokenization differences. It produces:

- `data/processed/morphology_alignment_audit.csv`
- `data/processed/morphology_unmatched_master_words.csv`
- `data/processed/morphology_unmatched_source_words.csv`

Strict one-to-one morphology coverage is 77,425 of 77,881 master tokens
(99.4145%). This is not a claim that the remaining tokens lack linguistic
content; it is a provenance safeguard against assigning annotations across
incompatible token boundaries.

## Reproducible commands

```sh
./.venv/bin/python src/build_morphology_dataset.py
./.venv/bin/python src/audit/audit_dataset_inventory.py
./.venv/bin/python src/audit/audit_ayah_alignment.py
./.venv/bin/python src/audit/audit_morphology_alignment.py
./.venv/bin/python -m unittest discover -s tests -v
```

## Research gate

Do not begin ML work until all commands above pass, checksums in
`data/raw/SHA256SUMS.txt` verify, and any new raw source is separately audited.
