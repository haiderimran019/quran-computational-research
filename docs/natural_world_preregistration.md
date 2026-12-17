# Pre-registration: does the Qur'an's use of nature change across revelation?

**Status: FROZEN** on 2026-12-16, after the owner accepted the recommended answers to the open
decisions (section 9). Drafted 2026-12-16 by the assistant; no test had been run.

**How it gets frozen.** The owner reviews it, answers the open decisions at the end, and changes
the status line above to `FROZEN`. The **freeze commit** is the first commit in which this file
says `FROZEN`. From then on, any change to the design goes in the "Deviations" section with its
date and reason, and does not replace the original text.

**Blindness at the time of writing.** No revelation period, revelation order or exception data
has been joined to any nature data, by anyone, in this project. To write this file, the
assistant read only the **column names** of `data/validated/surah_revelation.csv` and computed
file hashes. All predictions below come from exploratory findings that did not use period or
order (`docs/FINDINGS.md`) or from classical scholarship, as stated per test.

## 1. Question

The main question has two halves:
> How does the Qur'an use the natural world, **and does that use change across revelation?**

The first half has been explored (tests D1–D9, findings 1–11). This document fixes, in advance,
how the second half will be tested.

**What a result would and would not show.**
* It would show how the *text* differs between surahs classified as Makki and Madani, or along
  one traditional revelation order.
* It would not date any ayah, and it would not support any claim about the text's origin (rule 2).
* Makki/Madani is a traditional, surah-level classification. Revelation order is one traditional
  ordering (al-Zanjānī, via Tanzil) and is contested. Both are proxies for time, not
  measurements of it.

## 2. Data (to be frozen)

| Input | Role | SHA-256 (checked at freeze) |
|---|---|---|
| `data/processed/natural_world_mentions.csv` | Nature mentions, strict lexicon (147 concepts, 3,099 mentions, 1,735 ayahs) | `ac06fd7c27ccda69f36b125e94479e9ab8ba2f312b35cdbfbe708c31183fc8c7` |
| `data/processed/morphology_word_dataset.csv` | QAC v0.4 morphology (questions, verbs, person, aspect) | `e59c95f78ec771532c480f601fdd6a2fc02376838175e27cdc54cbdc50324a96` |
| `data/processed/master_word_dataset.csv` | Ayah word counts (length control) | `2594ad1b3add9b2ddd04ca2bff5abe670fe7280bed1f2c3477fc3645d6e6d112` |
| `data/validated/surah_revelation.csv` | `period` (Makki/Madani) and `revelation_order` per surah | `db296e9ea2628e975d220e1fba921bf915538885112e7fd310aab9c5d3f0eddf` |
| `data/validated/surah_revelation_exceptions.csv` | Ayah-level exception claims (sensitivity (a) only) | `8ea80b65e6655efc071c0801cf5c6ce3f4a14dc1cd9426bfee54e573a2a1af2a` |
| `data/processed/revelation/noldeke_order_interim.csv` | Nöldeke order (sensitivity only; unverified) | `0ee7891675d3064e20518229013ae855e0e8beeb32f0e4b4b39615734a43f846` |
| `results/exploratory/oaths/oath_objects.csv` | Oath objects (secondary S2 only) | `c23d7d4f90644c926c71a5a0bc0fff5f0ba4f8acd9a821aec6e10ccc01d023b0` |

If any input changes before the freeze, the
new hash is recorded here and the reason is stated.

**Lexicon.** The primary analyses use the **strict lexicon only** (`match_basis =
strict_lexicon`). They do **not** depend on the pending gloss review. If the gloss review is
complete before the freeze, the full lexicon is added as sensitivity (g); it never replaces the
primary analysis.

**Units.** All 6,236 ayahs. Basmala lines without morphology are excluded, as in D1–D9.

## 3. Variables (defined before any period data is seen)

* **Period** (exposure): surah-level `period` from `surah_revelation.csv`; Madani = 1, Makki = 0.
  Ayah-level exception claims are ignored in the primary analysis.
* **Order** (secondary): `revelation_order` (1–114).
* **Length band** (control): deciles of the ayah word count over all 6,236 ayahs (as in D9).
* **Nature ayah:** the ayah contains at least one strict nature mention.
* **Ruling frame** (prediction P1): the ayah contains **either** a verb with aspect `IMPV` and
  PGN `2MP` (a command to "you all") **or** the address *yā ayyuhā lladhīna āmanū* (a word with
  lemma `>ay~uhaA`, followed by lemma `{l~a*iY`, followed by a verb with lemma `'aAmana`).
* **Appeal to observation** (from Finding 11): the ayah contains a negated question (`A:INTG+` on
  a `NEG` stem or on *laysa*) **or** a verb of seeing (lemma `ra'aA`, `n~aZara` or `>aboSara`).
  The same code as D9 (`src/exploratory/nature_questions.py`, `word_features`).
* **Narrative** (control in sensitivity): the Task 2 cue, as in D2b, D8 and D9.

## 4. Primary hypotheses (the confirmatory family)

| ID | Prediction | Units | Outcome | Direction | Source of the idea |
|---|---|---|---|---|---|
| **C1** | Nature is talked about more in Makki surahs | all ayahs | nature ayah | OR < 1 (Madani vs Makki) | Classical scholarship: Makki surahs dwell on the signs in creation |
| **C2** | Nature ayahs are framed as rulings more often in Madani surahs | nature ayahs | ruling frame | OR > 1 | P1 in `docs/research_questions.md` (Task 2 cluster 2, written 2026-11-28 without period data) |
| **C3** | Nature ayahs appeal to observation more often in Makki surahs | nature ayahs | appeal to observation | OR < 1 | Finding 11 (D9) plus the classical view that Makki surahs argue from nature |

**Statistic.** CMH common odds ratio of the outcome, Madani vs Makki, within length bands.
(Strata cannot include surah, because period is a surah-level label.)

**p value.** The period labels are shuffled **across surahs**, keeping 28 Madani and 86 Makki,
because ayahs of one surah share their label. The CMH OR is recomputed each time; 10,000
permutations, seed 20261218, **two-sided** (|log OR| at least as large as
observed).

**Confidence interval.** 2,000 bootstrap resamples of surahs, drawn separately within Makki and
within Madani surahs.

**Decision rule.** Holm correction over C1–C3 at α = 0.05.
* **Confirmed:** Holm-adjusted p < 0.05 **and** the OR is in the predicted direction.
* **Reversed:** Holm-adjusted p < 0.05 and the OR is in the other direction. Reported as such,
  never re-worded as a success.
* **Not confirmed:** otherwise.

A confirmed result is reported with its effect size. With 6,236 ayahs a small OR can be
significant, so an OR between 0.9 and 1.1 is described as "negligible" whatever the p value.

## 5. Sensitivity analyses (all reported, none decisive)

For each of C1–C3:
* (a) ayah-level exceptions applied: ayahs with a parsed exception claim take the claimed period;
* (b) strata = exact ayah word count instead of deciles;
* (c) non-narrative ayahs only;
* (d) leave one surah out: the minimum and maximum OR (al-Baqara alone has 286 ayahs);
* (e) ayahs whose only mentions are sky / earth removed (*arḍ* is often "land" in stories);
* (f) surah-level version: one value per surah (share of ayahs with the outcome), compared with a
  Mann–Whitney test, length entered by stratifying surahs into length tertiles;
* (g) full lexicon: **not run** (decision 2, section 9).

## 6. Secondary hypotheses (reported, Holm within this family, not the main claim)

| ID | Prediction | Test |
|---|---|---|
| S1 | Within Makki surahs, the share of nature ayahs **falls** along the revelation order | Spearman correlation, surah level, of the length-adjusted nature share (residual from a logistic model on length bands) with `revelation_order`; Nöldeke order as sensitivity |
| S2 | Oaths by nature objects are more frequent in Makki surahs | Share of oath objects with `object_in_strict_nature_lexicon` and a divine speaker, Makki vs Madani; surah-label permutation |
| S3 | The D8 effect (the same verb leans imperfect near nature) is **stronger** in Makki surahs | Within-lemma CMH OR computed separately by period; the difference in log OR is tested by surah-label permutation |
| S4 | The fixed order of nature pairs (Finding 1) is **the same** in both periods | Share of ordered pairs that follow their pair's whole-text majority direction, Makki vs Madani. Equivalence: confirmed as "same" if the 90 % surah-bootstrap CI of the difference lies within ±0.10 |

## 7. Procedure (how blindness is kept)

1. This document is frozen as described above.
2. The analysis code (`src/confirmatory/natural_world_period.py`) is written and tested with a
   **scrambled** period column: 28 of 114 surahs drawn at random. The code must not open
   `surah_revelation.csv` unless it is run with an explicit `--real` flag.
3. The code and its tests are committed. That commit is recorded in the Deviations section.
4. The code is run **once** with `--real`. The outputs are committed unchanged, together with the
   input hashes, whatever they show.
5. Any later analysis of the period data is labelled exploratory.

## 8. What is not tested here

* Rhetorical function (warning, promise, argument) beyond the form-based measures above: that
  needs the Step 10 annotation.
* Nature as actor (Q4): no syntax data yet.
* "We" vs "He" by period: the 3MS referent sheet must be labelled first. It can be added by a
  deviation before step 2 of the procedure, not after.
* Individual concepts (rain, wind, stars) by period: too many tests; descriptive only.

## 9. Decisions taken before the freeze

The owner accepted the recommended answer to each open question (2026-12-16):

1. **Directions:** C1–C3 as written in section 4 (C1 OR < 1, C2 OR > 1, C3 OR < 1).
2. **Lexicon:** frozen now with the strict lexicon. The gloss review does not block the
   confirmatory run, so sensitivity (g) does not run.
3. **Ruling frame:** as defined in section 3 (2MP imperative, or *yā ayyuhā lladhīna āmanū*).
   Prohibitions and *kutiba ʿalaykum* are not added.
4. **α and correction:** α = 0.05, Holm over C1–C3; Holm within S1–S4.
5. **Secondary family:** S1–S4 all kept.

## Deviations

**2026-12-16, implementation clarifications (written with the code, before any real run).**
These fill details the frozen text leaves open; none changes a hypothesis, a direction, a
statistic or a decision rule.
* **S4 and Holm.** S4 is an equivalence test decided by its 90 % CI; it has no single p value,
  so "Holm within S1–S4" is applied over S1–S3, and S4 keeps its own rule.
* **S1 p value.** The Spearman test's own two-sided p is used. The length-adjusted share is the
  surah's observed nature share minus the mean expected share of its ayahs, the expected share
  being the whole-text nature rate of each ayah's length decile (the saturated logistic model on
  length bands).
* **S2 outcome.** Per oath object: the object is in the strict nature lexicon **and** the final
  speaker is divine. The statistic is the difference in that share, Madani minus Makki; if one
  period has no oath objects, S2 is reported as "not testable".
* **S3.** D8's units and window (PERF/IMPF verb tokens, ±5 words, lemma strata), the within-lemma
  OR computed separately for Makki and Madani tokens; the statistic is log OR (Makki) minus log
  OR (Madani).
* **S4.** D1's ordered pair instances (first position of each concept in an ayah); pairs with at
  least 3 instances and a strict whole-text majority; the share of instances in the majority
  order, Madani minus Makki.
* **Sensitivity (a).** Only claims with an ayah range and a place class of Medina or Mecca
  override the surah label; "other_or_journey" claims are left at the surah label.
* **Sensitivity (f).** Van Elteren-type stratified AUC (Madani > Makki) over surah mean-ayah-length
  tertiles, p from 10,000 label permutations within tertiles. Surahs without nature ayahs drop
  out of C2/C3.
* **Ruling frame, vocative.** The three words *ayyuhā*, *alladhīna*, *āmanū* must be consecutive
  word positions in the ayah.
* **Development labels.** 28 of 114 surahs drawn with seed 777, a random order and no exception
  claims. The development outputs are kept in `results/confirmatory/natural_world_period_scrambled/`
  and are not results.

**2026-12-16, procedure step 3.** The analysis code and its tests were committed in **621c017**
(`src/confirmatory/natural_world_period.py`, `tests/test_natural_world_period.py`), after
development on scrambled labels only. The real labels had not been read. The next step is the
single `--real` run (step 4).

**2026-12-16, procedure step 4.** The code of 621c017 was run once with `--real`; all inputs
matched the frozen hashes. The outputs (`results/confirmatory/natural_world_period/`) were
committed unchanged in **d06c996**, before this write-up.

## Results (real run, d06c996)

Everything in this section was written after the run. The verdicts follow the frozen decision
rules; the interpretations are new and are marked as such.

### Primary family (Holm over C1–C3)

| Test | Units (Madani) | Share Madani / Makki (pooled) | CMH OR, within length deciles (95 % CI) | p | Holm p | Verdict |
|---|---|---|---|---|---|---|
| **C1** nature ayah | 6,236 (1,623) | 0.33 / 0.26 | **0.78** (0.63–0.97) | 0.026 | 0.030 | **confirmed** |
| **C2** ruling frame, nature ayahs | 1,735 (529) | 0.20 / 0.07 | **1.98** (1.38–2.97) | 0.015 | 0.030 | **confirmed** |
| **C3** appeal to observation, nature ayahs | 1,735 (529) | 0.09 / 0.12 | **0.52** (0.34–0.76) | 0.003 | 0.008 | **confirmed** |

None of the three ORs is in the "negligible" band (0.9–1.1).

### Sensitivity (not decisive)

| Variant | C1 OR (p) | C2 OR (p) | C3 OR (p) |
|---|---|---|---|
| (a) exceptions applied | 0.78 (0.013) | 2.02 (0.004) | 0.51 (0.002) |
| (b) exact length | 0.75 (0.012) | 1.82 (0.022) | 0.52 (0.003) |
| (c) non-narrative only | 0.75 (0.011) | 2.40 (0.002) | 0.44 (0.001) |
| (d) leave one surah out, min–max | 0.75–0.84 | 1.89–2.26 | 0.47–0.55 |
| (e) without sky/earth-only | 0.82 (0.08) | 2.05 (0.011) | 0.46 (0.004) |
| (f) surah level, stratified AUC (0.5 = no difference) | 0.52 (0.74) | 0.60 (0.16) | **0.29 (0.007)** |
| (g) full lexicon | not run | not run | not run |

### Secondary family (Holm over S1–S3; S4 by its equivalence rule)

| Test | Estimate | p | Holm p | Verdict |
|---|---|---|---|---|
| **S1** nature share along the order, Makki surahs | Spearman ρ = **+0.28** (86 surahs) | 0.010 | 0.030 | **reversed** |
| S1 with Nöldeke order (sensitivity) | ρ = +0.10 | 0.37 | | |
| S2 nature oaths by a divine speaker | 0 of 12 Madani oath objects vs 0.27 of 109 Makki | 0.044 | 0.088 | not confirmed |
| S3 D8 aspect effect, Makki minus Madani (log OR) | −0.04 (OR 1.17 Makki, 1.21 Madani) | 0.80 | 0.80 | not confirmed |
| **S4** pair order follows the whole-text majority | 0.840 Madani vs 0.836 Makki, difference 0.004 (90 % CI −0.05 to 0.05) | | | **same (equivalent)** |

### What the results say (interpretation, written after the run)

* **C3, the clearest result.** In Madani surahs, nature ayahs appeal to observation ("have you not
  seen …?", "look at …") about half as often, at equal ayah length. It holds in every
  sensitivity check, including the surah-level one. The argument *from* nature is mainly a Makki
  form.
* **C2.** In Madani surahs, nature ayahs are framed as rulings about twice as often ("O you who
  believe …", commands to "you all"). It holds at ayah level in every check, but not at surah
  level (f), where 28 Madani surahs give little power. This confirms P1, written before any
  period data was seen.
* **C1, confirmed but the weakest.** The raw shares point the *other* way: 33 % of Madani ayahs
  mention nature against 26 % of Makki ayahs, because Madani ayahs are much longer and hold more
  of everything. Compared at the same length, Makki ayahs mention nature more (OR 0.78). It does
  not hold at surah level (f), and it weakens without the sky/earth-only ayahs (e). Read it as "at
  equal length", not as "Makki surahs are about nature".
* **S1, reversed.** Within Makki surahs, the length-adjusted nature share **rises** along the
  Tanzil order, against the prediction that early surahs are richest in nature. With Nöldeke's
  order the trend is weak and not significant, so this depends on which traditional order is
  used. It is a reversed secondary result, not a finding about chronology.
* **S4.** The fixed order of nature pairs (Finding 1) is the same in both periods: it is a stable
  property of the text, not of one period.
* **S2, S3.** No confirmed difference. The Madani surahs have no nature oaths at all among their 12
  oath objects, but with so few oaths the test is weak. The D8 aspect lean is the same in both
  periods.

**Limits.** Makki/Madani is a traditional surah-level label; the CMH compares ayahs, while the
permutation respects the surah as the unit. Questions and rulings are found by form. These are
statements about the text, not about its origin (rule 2). Any further analysis of the period
data is exploratory (procedure step 5).
