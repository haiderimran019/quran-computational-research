# Ayah Morphology Composition Features

`data/validated/ayah_morphology_composition_features.csv` expands the validated
ayah coverage layer into source-backed root, lemma, POS, and grammatical-feature
distribution features. It does not replace the coverage layer: its coverage
columns must accompany linguistic analysis because only strict one-to-one
annotations contribute to its values.

Dynamic POS columns contain counts and proportions per POS category. Dynamic
grammatical-feature columns contain counts and rates per strict annotated word;
their rates do not sum to one because a word can have multiple features. Root,
lemma, POS, and grammar summaries expose occurrence counts, distinct values,
Shannon entropy, and Gini-Simpson diversity.
The family also reports segment, surface-form, empty-form, prefix-word,
stem-word, and suffix-word totals inherited from the validated ayah layer.
Compact prefix, stem, and suffix summaries expose source-form occurrence counts,
distinct values, Shannon entropy, and Gini-Simpson diversity without
inventing a fixed value category for every surface form.

The adjacent JSON manifest is the complete machine-readable data dictionary,
including every dynamic column, source hashes, and aggregation rule. Rebuild
and verify with:

```sh
./.venv/bin/python src/build_ayah_morphology_composition.py
./.venv/bin/python src/audit/audit_ayah_morphology_composition.py
./.venv/bin/python -m unittest discover -s tests -v
```
