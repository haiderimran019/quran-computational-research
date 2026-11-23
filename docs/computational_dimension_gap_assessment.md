# Computational dimension gap assessment

## What the repository already captures

| Dimension | Existing coverage |
| --- | --- |
| Letter representation | Per-ayah and per-surah letter counts/frequencies, letter diversity and entropy, canonical letter positions. Explicit within-word letter-transition tables are absent. |
| Word representation | Canonical word occurrences, lengths, normalized forms, global/surah frequency, repeated-word positions, and ayah/surah summaries. |
| Pairwise lexical relations | Directed adjacent-word pairs and within-ayah co-occurrence with Jaccard, lift, and PMI summaries. |
| Morphology | Strictly aligned word-level lemma, root, POS, segment, and grammatical annotations, plus ayah/surah aggregates. |
| Text organization | Canonical surah/ayah/word coordinates, relative positions, length sequences, local peaks, and selected trend analyses. |
| Information measures | Letter-distribution and word-length entropy/diversity measures; these do not encode ordered lexical triples. |

The existing directed adjacency table represents ordered pairs, not
three-word sequences. The catalog and script search found no lexical trigram
occurrence, trigram frequency, or per-ayah trigram entropy dataset.
`src/test_continuity_detrending_robustness.py` analyzes adjacent-surah
correlations of structural summaries; it does not represent lexical word
order.

## Candidate gaps and selection

| Candidate | Gap status | Decision |
| --- | --- | --- |
| Ordered lexical sequences of length three | Absent; pairwise adjacency cannot identify the middle-to-next transition conditional on two preceding words. | Build sparse within-ayah trigram occurrences, corpus counts, and per-ayah information summaries. |
| Within-word letter transitions | Canonical letter order is available, but no explicit ordered letter-pair representation or per-word transition entropy exists. | Build sparse within-word letter bigrams and per-word transition summaries; keep these distinct from lexical word trigrams. |
| Local-versus-global trigram variation | Absent at trigram order; existing word frequency and pairwise co-occurrence are different grains. | Include per-ayah trigram entropy and a separate corpus frequency table; do not treat corpus frequencies as prediction-safe features. |
| Conditional/Markov entropy | No reviewed estimator, smoothing rule, or train/test protocol is established. | Defer; a defensible estimator requires an explicit null and held-out-data design. |
| Longer n-grams | Not present, but sparse support would grow quickly and adds little without a concrete analysis question. | Defer until trigram coverage is evaluated. |
| Cross-ayah lexical transitions | Not represented, and a boundary transition would conflate adjacent ayahs with within-ayah sequence structure. | Exclude from this family. |
| Generic fractal or multiscale complexity scores | No clear independent target or validation rule is established from the present data. | Defer rather than add arbitrary scalar features. |

Trigrams add ordered context beyond the existing pairwise tables and can be
independently reconstructed from canonical word coordinates. They are also a
sparse representation: only observed triples are stored. No model is trained
and no religious or textual interpretation is inferred from frequency.

## New family: within-ayah normalized-word trigrams

The builder uses `master_word_dataset.csv` and its `normalized_word` column,
which retains Unicode `Lo` characters from each source token. For every ayah,
it emits sliding windows `(w_i, w_(i+1), w_(i+2))` only when all three
positions are consecutive within that ayah. No window crosses an ayah
boundary.

Outputs:

- `data/processed/word_trigram_occurrences.csv`: one sparse row per observed
  window, keyed by `(surah, ayah, trigram_start_word_position_in_ayah)`.
- `data/processed/word_trigram_frequencies.csv`: observed ordered triples
  with corpus occurrence, ayah, and surah counts.
- `data/processed/ayah_word_trigram_features.csv`: one row per canonical
  ayah, with window count, distinct triple count, Shannon entropy in bits,
  normalized entropy, and an explicit window-availability flag.

For within-ayah trigram probabilities `p_t`, entropy is
`H = -sum_t p_t * log2(p_t)`. Normalized entropy is
`H / log2(K)` when there are `K > 1` distinct triples, zero for non-empty
single-type support, and missing when there are no windows. Missing entropy
is therefore not imputed as zero.

Current source coverage yields 65,411 occurrences, 53,173 distinct triples,
6,236 ayah feature rows, and 163 ayahs without a trigram window. The
corpus-wide frequency table is descriptive; recompute its vocabulary and
counts on training partitions before using it in any future predictive task
to avoid leakage.

## New family: within-word letter bigrams

The builder uses `master_letter_dataset.csv` and its canonical word and
one-based letter positions. Each observed pair `(l_i, l_(i+1))` is restricted
to consecutive letters in the same canonical word; it never crosses a word
boundary. This adds explicit ordered transition statistics that are not
present in the marginal letter counts, while remaining fully reconstructible
from the source letter sequence.

Outputs:

- `data/processed/letter_bigram_occurrences.csv`: sparse pair occurrences
  keyed by `(surah, ayah, word_position_in_ayah, bigram_start_letter_position)`.
- `data/processed/letter_bigram_frequencies.csv`: ordered letter-pair
  occurrence counts and distinct word-occurrence, ayah, and surah coverage.
- `data/processed/word_letter_bigram_features.csv`: one row per canonical
  word, with window count, distinct pair count, Shannon entropy in bits,
  normalized entropy, and an explicit window-availability flag.

Entropy uses the same Shannon formula and support-size normalization as the
trigram family, but its sample space is within-word letter pairs. A
single-letter word has no transition windows; its entropy remains missing,
not zero. The current source yields 249,633 pair occurrences, 910 distinct
ordered pairs, 77,881 word rows, and 3 words without a pair. The global pair
frequency table is descriptive and must be recomputed within training folds
before any future predictive use.

These are new statistical representations, not new source information: the
canonical words and letters already preserve order. Their utility is sparse
transition/count access and explicitly tested local entropy, rather than a
claim that the underlying text was absent from the source tables.

To build only the new families without rerunning existing feature builders:

```sh
./.venv/bin/python -m src.build_word_trigram_features
./.venv/bin/python -m src.audit.audit_word_trigram_features
./.venv/bin/python -m src.build_letter_bigram_features
./.venv/bin/python -m src.audit.audit_letter_bigram_features
./.venv/bin/python -m src.build_feature_catalog
```
