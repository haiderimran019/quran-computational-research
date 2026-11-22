# Word Count Convention Specification

**Document status:** Draft v1  
**Research stage:** Pre-audit  
**Purpose:** Establish explicit, reproducible rules for comparing word counts across Qur'anic text sources.

## 1. Research objective

Investigate the difference between the current master word dataset (77,881 records), the raw Uthmani text, and the Quranic Arabic Corpus morphology source.

The objective is to establish where differences originate, not to force agreement with a previously published word count.

## 2. Source files

### Source A: Tanzil Uthmani text
- File: `data/raw/quran-uthmani.txt`
- Format: Surah number, ayah number, Arabic text.
- Original source must remain unchanged.

### Source B: Quranic Arabic Corpus morphology
- File: `data/raw/quranic-corpus-morphology-0.4.txt`
- Contains morphological segments with word and segment coordinates.
- Multiple segments may belong to one orthographic word.

### Existing derived dataset
- File: `data/processed/master_word_dataset.csv`
- Current record count: 77,881.
- This is an existing derived dataset, not an independent source of truth.

## 3. Word-count definitions

We will distinguish the following units.

**Orthographic token:** A whitespace-delimited token extracted from the source text after applying an explicitly documented tokenization rule.

**Linguistic word:** A word considered as a linguistic unit. Clitics and attached particles may be analyzed separately where the source provides that distinction.

**Morphological segment:** A segment identified by the Quranic Arabic Corpus, such as a prefix, stem, or suffix.

These units must not be treated as interchangeable.

## 4. Initial counting policy

For the first audit:

1. Preserve original source text.
2. Record the original whitespace-delimited token count.
3. Identify tokens containing Arabic letters.
4. Record tokens containing no Arabic letters separately.
5. Do not silently discard punctuation, symbols, or unusual Unicode characters.
6. Do not split attached clitics into separate words.
7. Do not merge or split tokens to force agreement with another source.
8. Preserve basmalah occurrences according to their actual presence in the source.
9. Treat muqatta'at as text tokens where present.
10. Keep morphological segments separate from orthographic token counts.

## 5. Basmalah policy

Basmalah occurrences must be audited independently.

In particular:
- Surah 1 contains the basmalah as its first ayah.
- Surah 9 does not begin with a basmalah.
- Surah 27:30 contains a basmalah within an ayah.

We will not assume that basmalah treatment is identical across all editions or counting conventions.

## 6. Unicode and orthographic policy

The audit must inspect and report:
- Arabic letters.
- Combining diacritics.
- Hamza variants.
- Alif variants.
- Small high letters and dagger alif.
- Quranic annotation and pause marks.
- End-of-ayah symbols.
- Tatweel.
- Whitespace characters.
- Other non-Arabic characters.

Normalization must be implemented through named, versioned functions. The original source must never be overwritten.

## 7. Comparison methodology

Comparisons will be performed at multiple levels:

1. Whole-Qur'an totals.
2. Surah-level counts.
3. Ayah-level counts.
4. Individual token sequences.
5. Morphological word and segment coordinates.

When token sequences differ, use sequence alignment rather than assuming that tokens at the same position correspond.

Discrepancies must be classified, where possible, as:
- Exact match.
- Diacritic-only difference.
- Orthographic difference.
- Token split.
- Token merge.
- Insertion.
- Deletion.
- Unresolved discrepancy.

## 8. Hypotheses to investigate

These are hypotheses, not established explanations:

- H1: The existing word count differs because of tokenization conventions.
- H2: Non-letter tokens contribute to the difference.
- H3: Orthographic differences account for some mismatches.
- H4: Basmalah treatment contributes to count differences.
- H5: Morphological segmentation explains differences between morphology records and orthographic tokens.
- H6: Unicode normalization and Quranic annotation marks affect token extraction.

No hypothesis will be accepted without evidence from the audit.

## 9. Data integrity requirements

- Raw files remain unchanged.
- SHA-256 checksums must remain verifiable.
- Every derived dataset must record its source and processing convention.
- Every counting rule must be reproducible.
- Discrepancies must be reported rather than silently corrected.
- All changes to canonical conventions must be documented.

## 10. Decision policy

No canonical word-count convention will be selected until the source comparison and discrepancy audit are complete.

The final decision must document:
- Selected source.
- Tokenization convention.
- Normalization convention.
- Basmalah treatment.
- Known limitations.
- Unresolved discrepancies.
- Version of the resulting dataset.

**Current status:** Pre-audit specification. No canonical word-count decision has been made.