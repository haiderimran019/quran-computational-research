# Preregistration — Atmosphere pilot, test AP-1

**Written:** 2026-11-26, before any code for this test was written or run.
**Frozen by:** the git commit that first contains this file. Any later change to the
design must be recorded in the "Deviations" section of the pilot dossier.

## Research question
Q1. Do Quranic passages about atmospheric water present the stages of the rain cycle in a
consistent order — **wind → cloud → precipitation → terrestrial response** — more often
than expected if the order of stage mentions were random?

This is a question about a **textual property** (narrative/process ordering). It is not a
test of scientific foreknowledge: every stage is observable without instruments and was
described by pre-modern observers (e.g. Aristotle, *Meteorologica* I). A positive result
would show a coherent, consistently ordered process schema; it would not show anticipation
of modern meteorology.

## Data (frozen)
* `data/processed/world/nature_word_matches.csv` (lexicon v1 matches; QAC lemmas/roots)
* `data/processed/morphology_word_dataset.csv` (roots for the `nzl` rule; word positions)
* Text: Tanzil Uthmani (project master), Kufi ayah boundaries.

## Operational definitions (frozen)
Stage concepts (from `data/reference/nature_science_lexicon_v1.csv`):
* **S1 wind:** `wind`, `whirlwind`
* **S2 cloud:** `cloud_sahab`, `cloud_ghamam`, `cloud_muzn`, `cloud_mu'sirat`
* **S3 precipitation:** `rain_mataar`, `rain_ghayth`, `rain_wadq`, `hail`, `drizzle`;
  plus `water` **only if** the same ayah contains a word with root `nzl` (sending down).
* **S4 terrestrial response:** `plant_growth`, `crop`, `fruit`, `green`, `grain_seed`;
  plus `give_life` **only if** the same ayah contains the concept `earth`.

Passage: maximal run of ayahs in one surah, each containing ≥ 1 stage mention, with gaps
of at most 1 ayah. **Eligible** if it contains ≥ 2 distinct stages **and** at least one
S2 or S3 mention (atmospheric anchor).

Position: word order within the passage (ayah order, then word position). For each stage
present, its **first** mention position is used.

## Statistic
For each eligible passage with k stages, count concordant (C) and discordant (D) stage
pairs between stage rank (S1<S2<S3<S4) and first-mention order.
**T = Σ(C − D)** over passages; **τ̄ = T / Σ k(k−1)/2** (mean Kendall-type agreement, −1..1).

## Null model
N0: within each passage, the first-mention order of its k stages is a uniformly random
permutation, independent across passages. p-value = one-sided, Monte Carlo with 200,000
draws (seed 20261126), plus-one correction.

## Decision criteria (frozen)
* **Supported:** p < 0.01 **and** τ̄ ≥ 0.5.
* **Inconclusive:** p < 0.05 but criteria above not met.
* **Not supported:** p ≥ 0.05.

## Pre-declared sensitivity analyses (all reported regardless of outcome)
* SA1 exclude the passages containing 24:43 and 30:48 (the hypothesis-generating passages)
* SA2 single-ayah units only (no multi-ayah passages)
* SA3 atmospheric order only: drop S4 (S1 < S2 < S3)
* SA4 leave-one-surah-out: min and max τ̄
* SA5 one passage per surah (the first eligible), to reduce dependence from formulaic repetition

## Calibration (interpretive, not a hypothesis test)
Apply the same statistic to the formulaic pair *samāʾ* (sky) before *arḍ* (earth) and
*layl* (night) before *nahār* (day), to show how strong ordering consistency can be for
rhetorical conventions with no process content.

## Independent verification (pre-declared)
A second implementation that does **not** read `nature_word_matches.csv`: stage words are
re-identified from `morphology_word_dataset.csv` using root + lemma sets typed separately,
passages re-derived, and the null computed by **exact enumeration** of permutations
(Poisson-binomial/convolution of per-passage exact distributions) instead of Monte Carlo.
The two implementations must agree on the eligible passage set and on T.

## Disclosures and limitations known before running
* Prior exploratory run N3 (`results/exploratory/nature_engine/n3_order.csv`) already
  observed, on the same corpus, *sky* before *water* (24 vs 3) and *water* before
  *plant growth* (8 vs 0). This test is **pre-specified but not independent** of that
  exploration. The wind → cloud → precipitation ordering and the 4-stage statistic were not
  previously examined.
* The hypothesis was formed after reading 24:43 and 30:48 (hence SA1).
* Arabic syntax (verb-initial clauses, fixed collocations) may favour some orders; the
  uniform-permutation null does not model syntax. The calibration pairs indicate how much
  ordering can arise from convention alone.
* Lexicon v1 is pending Arabic scholarly review.
* Untestable here: Q2 (hail–lightning, *barad* is a hapax: n = 1), Q3 (convective vs
  stratiform reading of 24:43 / 30:48: interpretive), Q4 (anticipation: not empirical).
