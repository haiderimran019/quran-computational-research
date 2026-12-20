# Research questions

**Status:** anchor document, written 2026-11-28. All further work in Phase 2 should name the
question(s) below that it serves. Nothing here is a result.

## Main question

**How does the Qur'an use the natural world, and does that use change across revelation?**

The question has two parts, and they are handled differently:

| Part | Kind | Rule |
|---|---|---|
| *How* the Qur'an uses the natural world | Descriptive | May be explored now. Results are exploratory. |
| *Whether* that use changes across revelation (period, order) | Confirmatory | Only after a pre-registration (`docs/natural_world_preregistration.md`, Step 12) is written and committed. Until then, **no nature or rhetorical variable is compared against period or order**, and period/order stay hidden during annotation. |

The project makes no claim of divine origin, "scientific miracles" or numerical significance.
Frequencies are reported descriptively.

## Shared foundation (exists)

| Data | Where | Note |
|---|---|---|
| Canonical text, word and letter tables | `data/processed/master_*_dataset.csv` | Tanzil Uthmani; counts fixed in `docs/word_count_conventions.md` |
| Morphology per word (root, lemma, POS, aspect, person-gender-number, prefixes, suffixes) | `data/processed/morphology_word_dataset.csv` | QAC v0.4. No syntax (no subject/object relations). |
| Nature lexicon v1 | `data/reference/nature_science_lexicon_v1.csv` | 162 concepts in 11 domains. 15 entries depend on unlicensed glosses and await the blind human review (`docs/review/`). |
| Revelation period and order | `data/validated/surah_revelation.csv` (+ exceptions) | Hidden from all exploratory work; see `docs/revelation_sources.md` |
| ML scout, Task 1: lexicon gap candidates | `results/exploratory/ml_scout/lexicon_gap_*.csv`, `embedding_validity.csv` | 150 candidate roots for Step 8. Hold-out recall 0.625 at 150; 809 of 1,642 roots too rare to embed. |
| ML scout, Task 2: framing clusters | `results/exploratory/ml_scout/category_*.csv` | 1,733 strict nature ayahs. Clusters follow voice/addressee more than rhetorical function (NMI with cue proxies 0.07–0.08). |
| Hadith quotation layer | `data/processed/world/ayah_hadith_quotation_counts.csv`, `hadith_quran_quotations.csv` | Pointers only; per-report grades not available |
| Earlier nature exploration | `results/exploratory/nature_engine/` (`n1`–`n5`) | Built on `nature_word_matches.csv`, which uses the gloss rules; to be rebuilt once the gloss review replaces them |

Terms used below: a **nature mention** is one word matched by the lexicon (Step 9 lists them; a
provisional strict-only table is in `data/processed/natural_world_mentions.csv`, see
`docs/natural_world_mentions.md`, and moves to `data/validated/` after Step 8); a **nature ayah** contains at least one.

## Sub-questions

Status scale: **not started** · **data partly exists** · **ready to build**.

### 1. Verse-ending cognition

Does the phenomenon in a nature verse predict its closing formula (*yatafakkarūn*, *yaʿqilūn*,
*yasmaʿūn*, *yuʾminūn*, *yadhdhakkarūn*, *yashkurūn*, *yūqinūn*, *yaʿlamūn* …)?

* **Status:** data partly exists.
* **Data needed:** per ayah, the closing formula (lemma of the final verb plus its frame, e.g.
  *inna fī dhālika la-āyātin li-qawmin* + verb); per nature mention, its phenomenon/category.
* **Exists:** word positions and lemmas (QAC); lexicon concepts; Task 2 shows the cognition verb
  *yatafakkaru* and *ʿaqala* sit in the sign cue list.
* **Now also exists (scout-builds, exploratory):** `results/exploratory/closing_formulas/` (A1, `docs/closing_formulas.md`): 473 closing-formula occurrences in 21 rule families, each with verb lemma/root/person and a heuristic range of the ayahs it closes; precision and recall are LLM-judged estimates awaiting your check. `results/exploratory/segmentation/passages.csv` (A3, baseline) gives passages for linking passage-closing formulas.
* **Now also exists (nature discovery, exploratory):** D4 in `docs/nature_discovery.md`: across 184 core formulas, nature content does not predict the closing verb root beyond the frame type (surah-grouped CV, null p = 0.15). Leads for the pre-registration: *aḥyā* the earth → *yaʿqilūn*, plants/fruit → *yatafakkarūn* (lowest q = 0.11).
* **Missing:** a closing-formula extractor (final 1–6 words, with the frame); a rule for formulas
  that close a *passage* rather than the ayah holding the nature word (link a formula back to the
  nature ayahs it closes).
* **Manual labels:** no for extraction; a validation sample of the extractor (e.g. 100 ayahs).

### 2. Verb aspect

Is creation of nature told in the perfect and its sustaining in the imperfect?

* **Status:** data partly exists.
* **Data needed:** for each nature mention, the verb(s) acting on it, their aspect, and a verb
  class (creating vs sustaining vs destroying).
* **Exists:** aspect (PERF/IMPF/IMPV) for every verb in QAC; Task 2 cluster 3 (secondary
  solution) is built around perfect verbs of divine action (*jaʿala*, *anzala*, *arsala*).
* **Now also exists (scout-builds, exploratory):** `results/exploratory/verb_classes/verb_class_candidates.csv` (A4, `docs/verb_class_candidates.md`): 176 verb lemmas near strict nature words (±5-word window) with aspect counts and LLM-proposed classes (create, send_down, bring_forth, sustain_provide, subjugate, destroy_punish, praise_prostrate, revive_give_life, move_flow, other). Candidates only; awaiting your approval.
* **Now also exists (D8, exploratory, planned):** within the same verb, the imperfect is more likely near nature words (OR 1.18, p = 0.0016); descriptively, bring-forth / send-down verbs shift to the imperfect and create verbs to the perfect near nature (`docs/nature_discovery.md`, D8; `docs/FINDINGS.md`, Finding 10). B1 grammar columns: `docs/natural_world_mention_grammar.md`.
* **Missing:** the link from a nature word to its governing verb (needs syntax or a validated
  window heuristic); a small verb-class list (creating/sustaining/destroying), reviewed by hand.
* **Manual labels:** yes, the verb-class list (short) and a validation sample of verb–noun links.

### 3. Divine voice (iltifāt)

Which phenomena go with "We" vs "He"?

* **Status:** data partly exists.
* **Data needed:** per nature mention, the speaker/agent person of the governing verb (1P "We",
  3MS "He", 1S "I"); per ayah pair, shifts in divine person (iltifāt).
* **Exists:** person-gender-number on every verb and pronoun suffix (QAC). Task 2 found voice and
  addressee to be the main axis of variation among nature ayahs (cluster 3 = 1P divine action).
* **Now also exists (scout-builds, exploratory):** Closing formulas carry the verb person (2MP vs 3MP), a cue for address shifts (A1). Passage segmentation (A3, baseline) gives units within which person shifts can be compared.
* **Now also exists (nature discovery, exploratory):** D2: lemma-level 1P/3MS profile of action verbs (`voice_lemma_profile.csv`); within-ayah switches (`voice_switches.csv`). The switch to "We" at vegetation is not a general pattern; "We" leans to interventions in history, "He" to cosmic acts. 3MS referents not yet resolved.
* **Missing:** a speaker column per mention; a rule for when a 1P/3MS verb refers to God (prophets
  and people also say "we"); an iltifāt detector across consecutive ayahs.
* **Manual labels:** yes, a validation sample for divine vs non-divine referent.

### 4. Nature as actor

When is nature the grammatical subject, and what does it do (praise, prostrate, obey, refuse)?

* **Status:** not started.
* **Data needed:** grammatical subject of each verb; the predicate verb class (praise *sbḥ*,
  prostrate *sjd*, obey *ṭwʿ*, refuse *ʾbā*, speak, bear witness …).
* **Exists:** verb agreement features (QAC), which give a weak cue (e.g. 3FS verbs near
  *samāʾ* or *arḍ*). Task 2 cluster 0 (secondary) includes the prostration/praise ayahs (22:18,
  13:15).
* **Now also exists (scout-builds, exploratory):** The A4 candidate list includes a praise_prostrate class (e.g. *sabbaḥa*, *sajada*); still no syntax.
* **Missing:** syntax. No Quranic dependency treebank is in the repository. The QAC syntactic
  treebank is a separate resource with partial coverage; its terms and coverage must be checked
  before use. Fallback: an agreement-based heuristic plus manual checks.
* **Manual labels:** yes (subject attribution is the hard part).

### 5. Nature in argument

Rhetorical questions and polemic that use nature.

* **Status:** data partly exists.
* **Data needed:** question markers per ayah; whether a question is rhetorical; whether the
  passage argues against an opponent.
* **Exists:** interrogative prefix *a-* (`A:INTG`) and interrogative particles (POS `INTG`) in
  QAC. Task 2: `A:INTG` is among the top tokens of cluster 3, and cluster 1 (secondary) is the
  polemic cluster (3rd-person plural, *kafara*, negation).
* **Now also exists (scout-builds, exploratory):** A1 detects polemic closings (*akthar … lā*, *bal … lā*, *afalā*, *qawm* + predicate) as context; A3 passages give argument-sized units.
* **Now also exists (D9, exploratory, planned):** within surah and length, nature ayahs are not questions more often (OR 1.16, q = 0.10), but among questions the negated "have you not …?" form leans to nature (OR 1.76, q = 0.006; fragile to length), and verbs of seeing lean to nature (OR 1.55, q = 0.002) (`docs/nature_discovery.md`, D9; `docs/FINDINGS.md`, Finding 11).
* **Missing:** the rhetorical-function annotation (Step 10), whose category list should add
  "polemic/refutation" (Task 2 suggestion); a rhetorical-vs-genuine question flag.
* **Manual labels:** yes (rhetorical function; question type).

### 6. Near-synonym tone

*rīḥ* vs *riyāḥ*, *maṭar* vs *ghayth*.

* **Status:** data partly exists.
* **Data needed:** occurrences of each form; the tone or function of each context (mercy vs
  punishment).
* **Exists:** QAC lemmas. QAC uses **one lemma (`riyH`) for both *rīḥ* and *riyāḥ***, so the
  singular/plural split needs the surface form or the number feature. *maṭar* (`m~aTar`) and
  *ghayth* (`gayov`) are separate lemmas.
* **Now also exists (nature discovery, exploratory):** D3: all 29 *riyH* tokens with number and cue flags (`wind_cases.csv`); plural 0/10 with a punishment cue vs singular 5/19 (planned cues, p = 0.13).
* **Missing:** a number column per mention; tone labels (from the rhetorical-function annotation).
* **Manual labels:** yes (tone). Counts are small (single digits for *ghayth*), so results will be
  descriptive case lists, not statistics.

### 7. Oaths by natural phenomena

* **Status:** data partly exists, with a known defect.
* **Data needed:** every oath, its sworn-by object(s), and the oath series it belongs to.
* **Exists:** QAC oath tag `w:P` and the verb *uqsimu* (lemma `>aqosamu`).
* **Now also exists (scout-builds, exploratory):** `results/exploratory/oaths/` (A2, `docs/oath_detector.md`): 77 oath series and 121 sworn-by objects, with type, heuristic speaker (divine / human / unclear) and series id; 61 disagreements with QAC's own tags listed in `oath_qac_disagreements.csv` for your judgement.
* **Missing:** a corrected oath detector. **QAC tags only the first oath *wāw* of a series**: at
  91:1 *wa-sh-shams* is `w:P`, but 91:2 *wa-l-qamar* is tagged `w:CONJ`, and 51:1
  *wa-dh-dhāriyāt* is not tagged as an oath at all. *lā uqsimu* and human oaths (*aqsamū
  bi-llāh*) must be separated.
* **Manual labels:** yes, but small: oath series are few enough to check every one by hand.

### 8. Paired phenomena and recurring sequences

* **Status:** data partly exists.
* **Data needed:** co-occurrence of phenomena within an ayah/passage, *ordered* sequences (A
  before B), and a null model that keeps surah structure.
* **Exists:** Task 1 co-occurrence embeddings (`embedding_map_points.csv`); `nature_engine`
  `n1_concept_association.csv` and `n2_motifs.csv` (strongest edge earth~sky), which use the
  gloss rules.
* **Now also exists (scout-builds, exploratory):** Oath series (A2) give ordered sequences of sworn-by objects. A3 passage segmentation (baseline; rhyme + rukūʿ + formula + oath boundaries) gives units for sequence counting.
* **Now also exists (nature discovery, exploratory):** D1 on the strict lexicon: `pair_order.csv` (15 pairs at q < 0.05, all confirmed by a surah-level sign test), a within-ayah shuffle null for overall linearity (p < 0.001) and a Bradley–Terry ranking.
* **Now also exists (nature discovery, exploratory):** D5, a test fixed in advance: "X wa-Y" noun pairs (1,068 tokens, 572 types) are almost always in one order (92 % of repeated types), but not by length, frequency, gender or number (all q > 0.38). D6, also fixed in advance, tested the semantic candidates (animate-, concrete-, positive-first) with blind lemma coding: none holds (q ≥ 0.08). Pair order appears frozen pair by pair. D7 (fixed in advance, blind pair coding) then found one pair-level relation: the earlier member comes first (27/33, q = 0.001; clean recheck 20/26, p = 0.009), cause first passes weakly (q = 0.04), greater first does not. Only ~6 % of pairs are decided, and LLM coders know the Quranic order, so a human-coded replication is the next step.
* **Missing:** passage segmentation; ordered-sequence extraction; rebuild on the strict lexicon.
* **Manual labels:** no (but the null model must be designed before testing).

### 9. Which nature verses the hadith quotes

* **Status:** first pass done (D10, exploratory, 2026-12-20): no excess or deficit for nature
  verses; quoted ones are law/worship/eschatology. See [hadith_nature.md](hadith_nature.md).
* **Data needed:** hadith quotations per ayah, joined to nature ayahs.
* **Exists:** `ayah_hadith_quotation_counts.csv` (6,236 rows) and `hadith_quran_quotations.csv`:
  5-gram span matching, ambiguity and formula flags, explicit-citation markers; Sunni and Shia
  collections. Per-report grades are not available.
* **Now also exists (scout-builds, exploratory):** A3 passages can group quotations that span several ayahs.
* **Missing:** the join to strict nature ayahs; a check of formulaic or repeated phrases; a note
  on collection coverage (collections differ in size, so raw counts are biased).
* **Manual labels:** a spot-check sample of matches only.

## Predictions to pre-register (NOT to be checked now)

These are written down now so they cannot be invented after seeing the data. **A full draft now exists:** `docs/natural_world_preregistration.md` (FROZEN 2026-12-16; C1–C3 primary, P1 becomes C2). Each will be
operationalised in `docs/natural_world_preregistration.md` (Step 12) before any period or order
data is joined.

| ID | Prediction | Source of the idea | Status |
|---|---|---|---|
| P1 | Nature ayahs framed as **legal or ritual rulings** (Task 2, secondary solution, cluster 2: 2nd-person plural address, imperatives; e.g. 5:96, 2:267, 6:142, 8:60) are **expected to be more frequent in Medinan surahs**. | Task 2 cluster inspection (no period data used) | **Pre-registered as C2 and confirmed** (OR 1.98, Holm p = 0.03; `docs/natural_world_preregistration.md`). |

Rule: `results/exploratory/ml_scout/category_cluster_assignments.csv` carries surah numbers. It
must not be joined to `data/validated/surah_revelation.csv` (or any period/order source) until P1
is pre-registered.

## Cross-cutting builds (preview)

Several questions share the same missing pieces. They are ranked in `docs/data_gap_report.md`
(Task 4): closing-formula extraction (Q1), speaker/addressee/aspect columns per nature mention
(Q2, Q3, Q5), an oath detector that fixes the first-*wāw* tagging (Q7), grammatical subject of
nature words (Q4, Q2, Q3), passage segmentation (Q1, Q8, Q5), and the rhetorical-function
annotation (Q5, Q6, Q4).
