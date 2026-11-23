# Integrated research dataset architecture

## Layers

| Layer | Intended use | Current rule |
| --- | --- | --- |
| `data/raw/` | Source inputs | Immutable; verify using `data/raw/SHA256SUMS.txt`. |
| `data/processed/` | Parsed source tables and legacy derived tables | Preserve existing conventions; do not assume every table is validated. |
| `data/validated/` | Audited, source-backed feature tables | Keep modular and join by canonical identifiers. |
| `results/` | Exploratory and inferential analysis outputs | Never use as validated feature inputs without a separate audit. |

`docs/feature_catalog.json` is the machine-readable inventory and
`docs/feature_catalog.md` is its human-readable counterpart. The catalog
records every CSV under `data/` and `results/`, raw source files, data hashes,
builder/audit/test script hashes, row and column counts, definitions, keys,
sources, validation status, and limitations. Columns whose semantics are not
verified remain explicitly undocumented. The hashes describe the files in the
current worktree; regenerate the catalog after committing source and derived
inputs before treating it as a release snapshot.

`docs/analysis_registry.json` and `docs/analysis_registry.md` inventory every
result CSV, group outputs by their mapped producer, record source hashes, and
document reviewed statistical methods. Unmapped producers and unreviewed
method metadata remain explicit gaps; a result's inferential class does not
make it confirmatory or validated.

## Canonical occurrence keys

| Unit | Canonical key | Definition |
| --- | --- | --- |
| Surah | `surah` | Integer 1–114. |
| Ayah | `(surah, ayah)` | Canonical coordinate from the preserved text source. |
| Word occurrence | `(surah, ayah, word_position_in_ayah)` | One-based position after retaining whitespace tokens containing at least one Unicode `Lo` character. |
| Letter occurrence | `(surah, ayah, word_position_in_ayah, word_letter_position)` | One-based letter-bearing word position and one-based `Lo` letter position within it. |
| Morphology segment | `(surah, ayah, word_position_in_ayah, segment_position)` | Source segment position after the documented source-to-master alignment policy. |

Use one-to-one ayah joins for ayah feature families; many-to-one joins from
word and letter occurrences to ayahs; many-to-one joins from letters to word
occurrences; and one-to-one left joins from the complete master word table to
the aligned morphology word table. Aggregate to surah only after retaining
coverage and alignment denominators. Do not join by text, row order, or the
legacy letter `word_position` field.

## Higher-order lexical sequence layer

The new within-ayah trigram family extends ordered lexical context beyond
`word_adjacency_pairs.csv` without replacing or relabeling pairwise features.
Occurrences use the canonical ayah key plus the one-based starting word
position; the next two words must be consecutive and remain in the same ayah.
The family also includes sparse observed-trigram frequencies and one
information summary row per ayah. Definitions, candidate-gap comparison,
normalization, entropy handling, and leakage limits are in
[`computational_dimension_gap_assessment.md`](./computational_dimension_gap_assessment.md).

## Within-word letter-transition layer

The letter-bigram family represents ordered adjacent Lo-letter pairs inside
canonical words. Occurrences use the canonical word key plus the one-based
starting letter position; they never cross word boundaries. Sparse pair
frequencies and per-word transition entropy are separate grains from letter
marginals and lexical word trigrams. One-letter words retain a feature row but
have no transition windows, so their entropy is undefined.

## Morphology coordinates and dataset grain

`morphology_word_dataset.csv` is the canonical morphology join: one row per
master word key, with only strict one-to-one annotations populated. It has
77,881 canonical word rows and 77,425 annotated rows. The 448 basmalah tokens
omitted by the source and 8 master tokens quarantined for four source
tokenization differences remain unannotated; consult the alignment audit
rather than inferring a linguistic absence.

The raw `morphology_segments.csv` and `morphology_by_word.csv` tables, along
with `root_occurrences.csv` and `lemma_occurrences.csv`, retain morphology
source word positions. Their `word_position_in_ayah` is not the canonical
master position and must not be used as a direct master-word join key.
`root_occurrences.csv` and `lemma_occurrences.csv` are expanded by label.
Use `morphology_word_dataset.csv` and its explicit
`morphology_source_word_position` field when joining aligned annotations to
canonical word occurrences.

`unified_morphology_word_dataset.csv` is an overlapping, full-word view
rebuilt from the master word table and the aligned morphology dataset. Its
annotation flags now match the strict source table exactly; blank morphology
strings do not mean a fabricated or imputed annotation, and
`has_morphology_annotation` is the coverage indicator. This selected-field
view does not replace the strict table, which retains additional alignment
and empty-form details.

The unified root and lemma occurrence exports retain one row per canonical
word occurrence and leave multiple labels pipe-delimited. Their frequency
tables group the complete pipe-delimited string, rather than exploding it
into separate root or lemma categories. Thus they have a different grain
from the source-coordinate, label-expanded `root_occurrences.csv` and
`lemma_occurrences.csv`; do not combine their counts as if they were the same
measure. The current unified layer contains 49,964 root-bearing and 74,118
lemma-bearing word occurrences. The POS frequency tables similarly group
pipe-delimited POS combinations.

The integration audit found the previous unified outputs stale: 668 annotation
flags disagreed with the rebuilt strict morphology table, and missing values
had caused the unified root and lemma occurrence exports to include all 77,881
words. The builder now handles null and blank labels explicitly and preserves
boolean flags. The independent integration audit and tests verify flag
equality, unique canonical keys, and root/lemma label reconciliation.
Rebuilding resolved the flag disagreements and produced the coverage counts
above.

## Established convention mismatch

The legacy `master_ayah_dataset.csv.word_count` is the raw whitespace-token
count. It is retained for compatibility and is now explicitly aliased as
`raw_whitespace_token_count`. The table additionally exposes
`letter_bearing_word_count`, computed by counting canonical rows in
`master_word_dataset.csv`. Current totals are 82,459 raw whitespace tokens and
77,881 letter-bearing word occurrences; the per-ayah counts differ in 2,719
ayahs. These are distinct token units, not an instruction to impute or force
agreement. Existing master-ayah `word_count`-based derivatives remain unchanged.

`advanced_ayah_features.csv` replaces its current `word_count` with the
letter-bearing count after inheriting adjacent-count differences, ratios,
moving averages, direction, and `average_letters_per_word` from the legacy
ayah table. Those inherited neighboring fields still use raw whitespace-token
counts, while current `word_count`, `letters_per_word`, and
`word_count_per_letter` use letter-bearing occurrences. The catalog records
this mixed denominator explicitly; do not treat these similarly named fields
as a single consistent series.

Likewise, `master_letter_dataset.csv.word_position` is preserved as a
compatibility alias for `raw_whitespace_word_position`. It is not a canonical
word join key: tokens without a letter can create gaps. The builder now adds
`word_position_in_ayah`, which aligns to the master word-occurrence key.
Original values are preserved and no dataset is deleted or consolidated.

## Build and validation

Run `./.venv/bin/python src/build_research_features.py` from the repository
root. The entry point runs project scripts as modules and rebuilds the master
letter table from raw text, the master ayah table from raw text plus canonical
word and letter tables, then
the surah and advanced ayah tables; builds the word-trigram family from the
existing canonical word table and the letter-bigram family from canonical
word and letter tables; rebuilds morphology-derived tables from
the preserved morphology source and aligned unified morphology view; rebuilds
the validated ayah and surah morphology families; runs morphology,
raw-checksum, ayah-coordinate, feature, and integration audits; regenerates
the dataset catalog and analysis registry; and runs the test suite. It does
not rebuild the canonical master word dataset. That table must already be
present. The master ayah builder no longer depends on the exploratory
`results/ayah_length_statistics.csv` output; its raw token count is recomputed
directly from the preserved text.

Validated morphology tables have per-family JSON manifests containing input
hashes and data dictionaries. The catalog records hashes for datasets and
their mapped build, audit, and test scripts. An artifact should be called
validated only after its declared keys, sources, denominators, audit, and tests
are reviewed; a `data/processed/` location alone does not imply validation.

## Catalog limitations surfaced by the inventory

- Most legacy processed and result tables still have no family manifest or
  explicit key declaration. Unverified column semantics remain marked as
  documentation gaps.
- Key inference in the catalog is a best-effort candidate check. A unique
  combination is not proof that the project intended it as a primary key.
- Result datasets without a discoverable producer remain individually
  unmapped in the analysis registry; many analysis families still need manual
  method review.
- Exploratory result files may overlap; the catalog records them but does not
  delete, rename, or consolidate them.
