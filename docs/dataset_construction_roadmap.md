# Dataset Construction Roadmap

## Dataset layers

| Layer | Purpose | Rule |
| --- | --- | --- |
| `data/raw/` | Immutable source material and checksums | Never edit. |
| `data/processed/` | Source-specific parsing and legacy derived tables | Preserve source fields and alignment status. |
| `data/validated/` | Deterministic, audited research-ready feature tables | Every table needs a manifest, independent audit, and tests. |
| `results/` | Exploratory and inferential outputs | Never treat as validated input or evidence by default. |

## Priority order

1. **Complete ayah morphology integration** — completed in `a50983d`.
   Adds source-backed coverage, segment, root/lemma/POS, and alignment-status
   aggregates for every ayah without imputing the 456 non-one-to-one cases.
2. **Validated surah morphology aggregates** — completed in `17b6cc7`;
   coverage-aware summaries are audited against the word-level table.
3. **Ayah morphology composition** — completed in `3679aad`; adds
   source-backed POS, grammar, root/lemma, and segment composition with an
   independent audit.
4. **Cross-scale integration and catalog** — current work documents canonical
   joins, labels raw versus letter-bearing token counts and positions, and
   provides `src/audit/audit_feature_integration.py`,
   `src/build_feature_catalog.py`, and `src/build_research_features.py`.
5. **Research-readiness safeguards** — see
   `docs/statistical_readiness_assessment.md`; no statistical result is
   promoted to confirmatory status by this infrastructure.
6. **Cross-source expansion** — add any new linguistic or translation source
   only through a raw-source import, checksum, alignment audit, and explicit
   source license record.

## Mandatory gate for each family

1. Define the row unit, primary key, source fields, derived fields, and known
   missingness before writing a builder.
2. Write a deterministic builder that reads only named inputs and produces a
   manifest with source checksums and a data dictionary.
3. Write an independent audit that recomputes critical totals from an upstream
   source rather than trusting the builder's output.
4. Add unit tests for cardinality, keys, known exception cases, and lossless
   handling of source annotations.
5. Run the family audit plus the regression suite, inspect Git changes, then
   commit only the completed family.

## Non-negotiable safeguards

- Retain the 448 morphology-source basmalah omissions, 8 master-token
  tokenization differences, 4 unmatched source tokens, and 208 zero-surface
  `PRON` suffix annotations as observed provenance facts.
- Do not use zeros in derived morphology fields to imply linguistic absence
  where source alignment is not one-to-one; retain coverage fields alongside
  any aggregate.
- Do not train ML models until a versioned validated release, a held-out design,
  leakage review, and an analysis plan exist.
- For exploratory numeric claims, report the tested family, all tests run,
  correction method, effect size, and null model. Exploratory output belongs in
  `results/`, not `data/validated/`.
