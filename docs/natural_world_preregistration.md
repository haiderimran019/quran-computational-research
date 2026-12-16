# Pre-registration: does the Qur'an's use of nature change across revelation?

**Status: DRAFT, not frozen.** Written 2026-12-16 by the assistant for the owner's review.
Nothing in this file may be tested until it is frozen.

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

| Input | Role | SHA-256 at drafting (re-checked at freeze) |
|---|---|---|
| `data/processed/natural_world_mentions.csv` | Nature mentions, strict lexicon (147 concepts, 3,099 mentions, 1,735 ayahs) | `ac06fd7c27ccda69f36b125e94479e9ab8ba2f312b35cdbfbe708c31183fc8c7` |
| `data/processed/morphology_word_dataset.csv` | QAC v0.4 morphology (questions, verbs, person, aspect) | `e59c95f78ec771532c480f601fdd6a2fc02376838175e27cdc54cbdc50324a96` |
| `data/processed/master_word_dataset.csv` | Ayah word counts (length control) | `2594ad1b3add9b2ddd04ca2bff5abe670fe7280bed1f2c3477fc3645d6e6d112` |
| `data/validated/surah_revelation.csv` | `period` (Makki/Madani) and `revelation_order` per surah | `db296e9ea2628e975d220e1fba921bf915538885112e7fd310aab9c5d3f0eddf` |
| `data/validated/surah_revelation_exceptions.csv` | Ayah-level exception claims (sensitivity (a) only) | `8ea80b65e6655efc071c0801cf5c6ce3f4a14dc1cd9426bfee54e573a2a1af2a` |
| `data/processed/revelation/noldeke_order_interim.csv` | Nöldeke order (sensitivity only; unverified) | `0ee7891675d3064e20518229013ae855e0e8beeb32f0e4b4b39615734a43f846` |
| `results/exploratory/oaths/oath_objects.csv` | Oath objects (secondary S2 only) | at freeze |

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
permutations, seed to be fixed at the freeze, **two-sided** (|log OR| at least as large as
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
* (g) full lexicon, only if the gloss review is complete before the freeze.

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

## 9. Open decisions for the owner (answer these before freezing)

1. **Directions.** Do you agree with the predicted directions of C1–C3? Change any you think is
   wrong *now*; after the freeze it cannot be changed.
2. **Gloss review.** Freeze now with the strict lexicon (recommended; it is unaffected by the
   review), or wait for the review so that sensitivity (g) can run?
3. **Ruling frame.** Is "2nd-person plural imperative, or *yā ayyuhā lladhīna āmanū*" a fair
   definition of a ruling? Possible additions: prohibitions (*lā* + jussive, 2MP), and
   *kutiba ʿalaykum* ("it is prescribed for you").
4. **α and correction.** α = 0.05 with Holm over three tests (recommended), or a stricter 0.01?
5. **Secondary family.** Keep S1–S4, or drop any?

## Deviations

None yet.
