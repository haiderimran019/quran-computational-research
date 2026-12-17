# Nature discovery pack (D1–D9)

**Status:** exploratory, not pre-registered. Written 2026-12-06.
**Builder:** `src/exploratory/nature_discovery.py`. **Tests:** `tests/test_nature_discovery.py`.
**Outputs:** `results/exploratory/nature_discovery/` (28 CSVs, each with a manifest).
**Serves:** Q8 (D1, D5, D6, D7), Q3 (D2), Q6 (D3), Q1 (D4), Q2 (D8), Q5 (D9) in `docs/research_questions.md`.

All four analyses use the **strict lexicon**: lexicon v1 minus the 15 gloss-dependent entries,
matched on QAC root + lemma + POS. That gives 1,733 nature ayahs, 642 of them with two or more
concepts. No revelation period or order, no `data/restricted/`, no glosses or tafsir text is
read; the tests check that no manifest lists such an input. The patterns are observations about
the text, not evidence about its origin. Reruns produce byte-identical outputs (seed 20261206).

## What was seen before each test was written

This matters for how much weight each p-value can carry.

| Test | Seen before writing it | Status |
|---|---|---|
| D1 pair order, linearity null | Ordered pair counts for the top 30 pairs (sky/earth, night/day, sun/moon, hearing/sight) | The binomial tests describe what was seen. The linearity score and its null were written afterwards; they are not tuned to any pair. |
| D1 earth-first reversals vs "for you" (*lakum*) | The text of the 21 earth-first ayahs | **Post hoc.** The idea came from reading them (*jaʿala lakumu l-arḍa …*). |
| D1 heavens before terrestrial | sky > earth and sky > water | **Partly post hoc.** |
| D2 switches at water/vegetation verbs | The list of 22 He→We switches among action verbs (6:99, 20:53, 27:60, 35:27 …) | Direction from the classical reading of 6:99 / 27:60, chosen after seeing the list. |
| D2 lemma scan | Nothing about lemmas | Planned before the lemma counts were computed. The relative-clause check was added after seeing *khalaqa*. |
| D3 Task 2 cue lists | Nothing (the lists were fixed on 2026-11-28 for Task 2 and are used unchanged) | Planned. |
| D3 extended cue lists | Written knowing the classical claim about *rīḥ* / *riyāḥ*, before the wind table was printed | **Not independent.** Its punishment words (*ṣarṣar*, *ʿaqīm*, *ʿāṣif*) are words of the punishment-wind ayahs themselves. |
| D4 closing model | Closing-verb counts per formula type | Planned (frame-only vs frame + content, with a null that keeps the frame). |
| D5 ordering tendencies | The D1 concept-level pair table; the number of candidate pairs only | **Planned.** The spec was committed (3374891) before the word-level features or the order direction were computed. |
| D6 semantic ordering | D5 outputs, including the frequent pairs; lemma `lexname` counts only | **Planned.** Spec (7b7c5e0) and blind valence coding (7a1e096) were committed before the run. The blind class re-check was added afterwards. |
| D7 pair-level relations | D5/D6 outputs, including the order of the frequent pairs | **Planned.** Spec, prompts and coding input (8f6c52a) committed before coding; coder outputs (dbde1b8) committed before the run. The v2 head-gloss recheck (62fa2cc, af0ba2f) was added after the run. |
| D8 verb aspect near nature | Whole-text aspect counts per A4 verb class (`docs/verb_class_candidates.md`, committed 2026-11-28); B1's overall nearest-verb aspect counts. **Not seen:** any within-lemma comparison of aspect near vs far from nature words | **Planned** for H12. The class-level Q2 table is **descriptive only**, because its whole-text version was already public. |
| D9 nature in questions | Task 2: `A:INTG` among the top tokens of the nature cluster; B1: 289 of 1,735 nature ayahs have an interrogative; while writing this spec, the whole-text count of ayahs with an interrogative (830 of 6,236) and the list of stems that carry the prefix *a-* (*lam*, *lā*, *raʾā* …). From the first two counts the **raw** contrast follows (about 17 % vs 12 %). **Not seen:** any within-surah or length-matched comparison, the negated-question share by nature, perception-verb counts by nature | **Planned.** The raw contrast was derivable, so only the stratified tests are new; H13's direction is not a prediction from blindness. |

## D1. Pair order (Q8)

For each nature ayah the concepts are listed in order of first mention; every pair of concepts
in the same ayah is one ordered instance.

**Finding 1: the order of nature concepts is close to fixed.**

* Sky comes before earth in **201 of 222** ayahs. The reversed order is in the majority in only
  1 surah, against 59 surahs where sky comes first. Surah-level sign test q = 4 × 10⁻¹⁵.
* Night comes before day in 40 of 42 ayahs. Sun before moon: 17 of 18. Hearing before sight:
  13 of 14. Creation before sky: 52 of 60, and before earth: 52 of 62. "Gives life" before
  death: 19 of 25. Water before plant growth: 8 of 8.
* 15 pairs have BH q < 0.05 (`pair_order.csv`). Every one also passes a surah-level sign test,
  which counts each surah once, so a stock phrase repeated inside one surah cannot drive it.
* **Linearity.** Over all pairs with ≥ 3 co-occurrences (1,334 ordered instances), 82.6 % follow
  their pair's majority direction. A null that keeps each ayah's set of concepts but shuffles their
  order gives 62.4 % (99th percentile 64.5 %; p < 0.001 over 1,000 shuffles). The majority
  "who-comes-first" tournament has **13 intransitive triads**, against 27.9 expected under the
  null (p = 0.011). The order is not only fixed pair by pair: the pairs also tend to fit one
  consistent overall order.
* `order_ranking.csv` turns the pair counts into a Bradley–Terry ranking. Among the
  well-supported concepts (≥ 20 instances, ≥ 3 partners), creation, sky and night lead; earth sits
  in the middle; moon, plant growth, fruit and sight come late.

**No general "above before below" rule.** Of 11 pairs of a heavens concept with a terrestrial
concept, 8 put the heavens concept first, but the sign test over pairs is not significant
(p = 0.23). Without *samāʾ* (sky) the rule reverses: sun, moon and "worlds" come *after* earth in
all 3 such pairs. The top-down order belongs to the word *samāʾ*, mostly in the stock pair
*al-samāwāt wa-l-arḍ*. It is not a principle that covers the heavens in general.

**Finding 2 (post hoc): when earth comes first, the ayah is about "you".** The 21 earth-first
ayahs contain *lakum* ("for you") in 7 cases (33 %). The 201 sky-first ayahs contain it in 13
(6.5 %): odds ratio 7.2, Fisher p = 0.0009. Any 2nd-person form gives a weaker version (71 % vs
49 %, p = 0.07). Examples: 2:22, 20:53 and 40:64 (*jaʿala lakumu l-arḍa …*). Other earth-first
ayahs are about the reach of God's knowledge (3:5, 10:61, 14:38, 34:2: "nothing in the earth nor
in the sky"), challenges to idols (35:40, 46:4) and eschatology (14:48, 39:67). The hypothesis
was formed after reading these ayahs, so it is a lead, not a result. It matches a line of
argument in the classical *mutashābih al-lafẓī* literature. That literature is context only and
does not validate the pattern (research rule 8).

## D2. Divine voice (Q3)

Unit: active verbs in 1P ("We") or 3MS ("He") whose lemma has an A4 action class (create,
send_down, bring_forth, sustain_provide, subjugate, destroy_punish, revive_give_life,
natural_process). A 3MS verb may have a subject other than God; the referent rule (B6) does not
exist yet, so treat every 3MS count as an upper bound for "He = God".

**Finding 3 (negative): the famous switch to "We" at vegetation is not a general pattern.**
6:99 (*anzala … fa-akhrajnā*), 20:53, 27:60 and 35:27 are real He→We switches at a water or
vegetation verb. But:

* Person switches are no more frequent in nature ayahs than elsewhere (9.0 % vs 12.2 % of
  consecutive action-verb pairs; p = 0.43).
* In ayahs that mix We and He, the water/vegetation verbs are 1P no more often than a
  within-ayah shuffle of person labels gives (21 vs 20.0 expected; p = 0.40; nature ayahs only:
  p = 0.29).
* Across the whole text, water/vegetation verbs are 1P 46 % of the time, against 44 % for other
  action verbs (p = 0.45). *akhraja* ("bring forth") is mostly "He" (20 We / 37 He). *anbata*
  ("cause to grow") leans "We" (8 / 3), but there are too few tokens to test (q = 0.22).

**Finding 4: "We" is the voice of intervention in history, "He" the voice of cosmic acts.**
The lemma scan (`voice_lemma_profile.csv`, 31 lemmas with ≥ 10 tokens, binomial against the
overall 1P share of 0.45, BH-adjusted):

| Leans "We" (q < 0.05) | 1P share | Leans "He" (q < 0.05) | 1P share |
|---|---|---|---|
| *aghraqa* (drown) | 0.93 | *aḥyā* (give life) | 0.19 |
| *makkana* (establish) | 0.85 | *amāta* (cause to die) | 0.11 |
| *ahlaka* (destroy) | 0.80 | *sakhkhara* (subjugate) | 0.18 |
| *arsala* (send) | 0.79 | *qadara* (have power, determine) | 0.13 |
| *anjā* (save) | 0.76 | *ʿadhdhaba* (punish) | 0.15 |
| *adhāqa* (cause to taste) | 0.73 | *badaʾa* (originate) | 0.09 |
| *awḥā* (reveal, inspire) | 0.70 | | |
| *ātā* (give) | 0.60 | | |

Sending messengers, revealing, drowning and destroying peoples, saving the believers: the acts
of the prophetic narratives are told mainly in "We". Giving life and death, subjugating nature,
originating creation: these are told mainly in "He".

**Confound found and reported.** 62 of the 151 *khalaqa* ("create") tokens come straight after
a relative pronoun (*huwa lladhī khalaqa* …), where the grammar forces the 3rd person. With those
tokens dropped, *khalaqa* falls to 0.43 "We", no longer different from the average (q = 0.27).
*khalaqa* should therefore **not** be listed as a "He" verb. The other lemmas in the table keep
their direction under the same check (`share_1P_not_after_relative`). *anjā* and *adhāqa* slip
to q = 0.05 and 0.07, and *mattaʿa* (grant enjoyment; 0.90 "We", q = 0.016) to q = 0.13. Two
more lemmas are left out of the table: *aṣāba* (strike) is 95 % 3MS, but most of its subjects
are not God (calamity, evil); *kharaja* (go out) is intransitive, so its subject is never God.

## D3. Number and tone (Q6)

**Finding 5: plural *riyāḥ* never comes with punishment; most punishment winds are singular
*rīḥ*.** QAC's number feature splits the lemma *riyH* into 19 singular and 10 plural tokens
(`wind_cases.csv` lists all 29 with text).

* Planned Task 2 cue lists, same ayah: singular 5/19 with a punishment cue, plural 0/10
  (Fisher p = 0.13). With a ±1-ayah window: 8/19 vs 2/10 (p = 0.41). Not significant with the
  planned lists.
* Extended lists (not independent, see above): 10/19 vs 0/10 (p = 0.005). Plural with a
  mercy/good-news cue: 5/10 (*bushran bayna yaday raḥmatihi*, 7:57, 25:48, 27:63; 30:46).
* Reading the 19 singular tokens: the punishment winds of ʿĀd and others (41:16, 46:24, 51:41,
  54:19, 69:6) and the destroying winds of the parables (3:117, 14:18, 17:69) are all singular.
  The non-punishment singulars are Solomon's subjected wind (21:81, 34:12, 38:36), the scent of
  Joseph (12:94), "your strength" (8:46), the good wind of 10:22 that turns into a storm, 42:33,
  22:31, 30:51 and 33:9.
* Caveat: the readings (qirāʾāt) differ on *rīḥ*/*riyāḥ* in several of these places. QAC follows
  Ḥafṣ, so the split is a property of that reading.

No other noun shows a number–tone link after BH correction (`number_tone.csv`; the next lowest is
*samāʾ*, where singular has more blessing cues: 12/120 vs 5/190, p = 0.009, q = 0.17).

## D4. Closing formula (Q1)

184 core closing formulas close at least one ayah that holds a strict nature concept. Label: the
closing verb's root (*ʿlm*, *shkr*, *ʿql*, *dhkr*, *ʾmn*, *fkr*, other). Model: logistic
regression, 5-fold cross-validation grouped by surah.

**Finding 6 (negative at this size): the nature content does not predict the closing verb once
the formula's frame is known.** Frame type alone: log-loss 1.57, accuracy 46 %. Frame + content:
1.71 and 40 %. The model gets worse because there are few units and many features. Against a
null that shuffles content within frame type, the gain is not significant (p = 0.15). No single
concept × verb cell survives BH (lowest q = 0.11).

Strongest leads, for the pre-registration and not to be read as results:

* "Gives life" (*aḥyā* the earth by rain) → *yaʿqilūn* ("who reason"): 7 of 15, lift 3.9.
* Plants and fruit → *yatafakkarūn* ("who reflect"): botany 5/18, lift 4.6; fruit 4/11, lift 6.1.
* Cosmology content is rarely closed with *shakara* ("give thanks"): 1/57, lift 0.13.

## How the findings stand

| # | Finding | Evidence | Confidence |
|---|---|---|---|
| 1 | Nature concepts follow a near-fixed, mostly transitive order | Linearity null p < 0.001; 15 pairs at q < 0.05, each confirmed at surah level | High (descriptive) |
| 2 | Earth-first reversals go with "for you" | p = 0.0009, post hoc; **failed the planned replication on 29 other pairs (D1c, p = 0.97)** | Weak (specific to sky/earth at most) |
| 3 | No general He→We switch at vegetation | Three null tests, plus base rates | Moderate (3MS referent noise) |
| 4 | "We" for interventions in history, "He" for cosmic acts | 18 lemmas at q < 0.05; 14 in the table after removing confounded ones; 12 of those keep q < 0.05 under the relative-clause check; **planned within-verb test D2b supported (OR 1.91, p = 0.0001)** | Moderate–high (1P/3MS referent noise) |
| 5 | Plural wind never punishes | 0/10 vs 5–10/19; planned test n.s. | Lead (small n; reading-dependent) |
| 6 | Content does not predict the closing verb beyond the frame | CV + null p = 0.15 | Moderate (n = 184) |
| 7 | Noun pairs ("X wa-Y") are fixed in order (92 % of repeated pairs always in one order), but not by length, frequency, gender or number | D5, planned: all four q > 0.38; ML AUC 0.40 (p = 0.87) | Moderate–high for the negative (n = 107–519 types); syllable measure imperfect |
| 8 | Nor does meaning, along lemma-level lines: animate-first, concrete-first and positive-first do not explain the order; pairs are frozen one by one | D6, planned: q = 0.08–0.76; blind class re-check 0.47–0.49; ML AUC 0.38 | Moderate for the negative (n = 81–133 types); one LLM coder per attribute; pair-level relations untested |
| 9 | But a pair-level relation does: the **earlier** member comes first (parents→children, morning→evening, this world→hereafter, 3→4); cause first also passes; greater first does not | D7, planned: earlier 27/33 (q = 0.001), cause 19/26 (q = 0.04), greater 30/48 (q = 0.11); κ = 0.69–0.82; clean recheck: earlier 20/26 (p = 0.009), cause 13/18 (p = 0.10) | Lead–moderate: few decided pairs (26–33); LLM coders know the Quranic order (guesser 96 % right), so memorisation cannot be excluded; earlier and cause overlap (kinship) |
| 10 | The same verb leans toward the imperfect near nature words (within lemma); descriptively, bring-forth / send-down verbs shift to the imperfect and create verbs to the perfect | D8, planned: OR 1.18, p = 0.0016, surah-bootstrap CI 1.04–1.32; survives narrative control and indicative-only; fades at ±2 words (p = 0.33). Class contrasts descriptive (OR 3.9, 3.1 vs 0.69), uncorrected | Moderate for H12 (modest effect); lead for the class contrast; aspect ≠ tense (conditional perfects) |
| 11 | Nature ayahs are not questions more often (within surah and length), but their questions are the negated "have you not …?" kind, and they carry verbs of seeing | D9, planned: H13 OR 1.16, q = 0.10 (not supported); H14 OR 1.76, q = 0.006; H15 OR 1.55, q = 0.002, survives narrative control (1.58) | Moderate for H15; lead for H14 (OR 1.30, p = 0.34 once length is added); moderate for the H13 negative |

## Needs human review

* **Finding 4:** label `docs/review/voice_referent_sample.csv` (86 sampled 3MS tokens of 12 verbs;
  instructions in `docs/review/README.md`). This tells how far "He" really means God for each verb,
  and doubles as the B6 rule's validation sample.
* **Finding 2:** the planned replication (D1c) failed, so do not cite it as a pattern. Keep it only
  as a sky/earth case list.
* **Finding 5:** check the qirāʾāt differences for the 29 wind tokens before citing the split.
* The verb classes come from the A4 candidate list (LLM-proposed, partly reviewed). If they
  change, rerun D2.

## D1c. Replication of Finding 2 on other pairs (specified before running)

**Written and committed before any code for it was run (2026-12-06).** It checks whether the
post hoc earth/sky lead holds as a general rule, using pairs whose reversed instances have not
been read.

* **Hypothesis (one-sided):** when a pair of nature concepts appears in its *less usual* order,
  the ayah is more likely to carry *lakum* (l(i)- + 2MP pronoun) than when the same pair appears
  in its usual order.
* **Units:** ordered pair instances (ayah × pair) for every pair in `pair_order.csv` (≥ 8
  co-occurrences) **except sky/earth**, and only pairs with at least one reversed instance.
* **Statistic:** Cochran–Mantel–Haenszel common odds ratio, stratified by pair, over the 2 × 2
  table (reversed vs usual) × (*lakum* present vs absent).
* **p value:** a permutation test that shuffles the reversed/usual labels within each pair,
  10,000 shuffles, one-sided (odds ratio at least as large as observed). Secondary feature, same
  test: any 2nd-person form.
* **Decision rule:** the lead counts as replicated if p < 0.05 for *lakum*. Otherwise Finding 2
  stays specific to sky/earth.
* **Dependence:** one ayah can supply several pairs. This is reported, not modelled.

**Result (run after the spec above was committed in 5d5783a): not replicated.** 29 pairs, 521
ordered instances from 253 ayahs (`earth_sky_replication.csv`).

* *lakum*: reversed instances 9/112 (8.0 %), usual instances 55/409 (13.4 %). CMH odds ratio
  0.49; the within-pair shuffle null has median 0.98; one-sided p = 0.97. The difference runs the
  *wrong* way.
* Any 2nd-person form: 58/112 vs 241/409, odds ratio 0.75, p = 0.90.

By the decision rule, Finding 2 stays specific to sky/earth. It is not a general rule of nature
word order, and with this result it is best treated as a possible chance pattern in one pair.

## D2b. Within-verb test of the "history" reading (specified before running)

**Written and committed before any code for it was run (2026-12-06).** Finding 4 compares
lemmas. If "We" really is the voice of intervention in history, then *within one verb* the 1P
form should be more frequent in narrative ayahs than in non-narrative ones. That relation has not
been looked at.

* **Units:** active 1P/3MS tokens of the D2 action verbs. Strata: lemmas that have both persons
  and both narrative states.
* **Narrative cue:** the Task 2 cue, unchanged (fixed 2026-11-28): the ayah has a proper noun
  other than *Allāh*, or the particle *idh* (lemma `<i*`).
* **Hypothesis (one-sided):** P(1P | narrative) > P(1P | not narrative), within lemma.
* **Statistic:** CMH common odds ratio stratified by lemma. **p value:** shuffle the narrative
  labels within each lemma, 10,000 times, one-sided.
* **Sensitivity:** the same with after-relative tokens dropped.
* **Decision rule:** the reading is supported if p < 0.05 in the main test.
* The interpretation itself is post hoc (from the lemma table). This test is the planned check
  of it.

**Result (run after the spec above was committed in c47e2ff): supported.**
(`voice_narrative_test.csv`)

* All tokens: 36 lemmas, 1,461 tokens. 1P share 63.1 % in narrative ayahs vs 41.9 % elsewhere.
  CMH odds ratio 1.91 (null median 0.99); one-sided p = 0.0001.
* After-relative tokens dropped: 35 lemmas, 1,179 tokens; 66.4 % vs 47.2 %; odds ratio 1.79;
  p = 0.0002.

The same verb is told in "We" more often when the ayah is narrative. This is the planned check of
the post hoc reading in Finding 4, and it passed.

**Caveat:** inside narratives, people also say "we" (a prophet and his followers, or a people
answering). Some 1P tokens in narrative ayahs may therefore not be divine. Those would inflate the
narrative 1P share. The referent sheet covers 3MS only, so a 1P referent check is still needed
before this is cited.

## D5. Why this order? Cross-linguistic ordering constraints on "X wa-Y" pairs (specified before running)

Written 2026-12-07, before any D5 code was run. Q8 / Finding 1 shows that nature pairs have a
near-fixed order. Here the question is what explains the order. Studies of "X and Y" pairs
(binomials) in many languages (Cooper & Ross 1975; Benor & Levy 2006; Mollin 2014) report four
recurring tendencies:

* the shorter word comes first (fewer syllables);
* the more frequent word comes first;
* the masculine word comes first;
* the singular comes first.

Whether Quranic binomials follow these tendencies has not been looked at in this repo.

**What was already seen:** the D1 concept-level pair table (e.g. sky before earth 201/222, night
before day, sun before moon). The word-level features below (syllables, frequency, gender,
number) have not been computed or looked at for any pair. Only the number of candidate pairs was
counted, to check feasibility: 1,068 tokens in 572 types. The order direction was not looked at.

* **Units, all nouns:** word *i* and word *i*+1 in the same ayah, where:
  * both have stem POS exactly `N` (proper nouns and adjectives excluded);
  * word *i*+1 carries the prefix `w:CONJ`;
  * the two words have the same case (NOM, ACC or GEN), as a check that they are really
    coordinated;
  * the two lemmas differ.

  A **type** is the unordered lemma pair. A token is one occurrence in one order.
* **Features:**
  * **Syllables** (primary length measure): the number of `a`, `i`, `u` and `` ` `` (dagger alif)
    in the Buckwalter lemma. For example, `samaA^'` gives 2 and `>aroD` gives 1.
  * **Letters** (sensitivity check only): the lemma's length after the characters
    ``a i u o ~ F N K ` ^ # _ 2 [ @ . ,`` are removed.
  * **Frequency:** the number of tokens with that lemma in the whole corpus.
  * **Gender:** the most common `M`/`F` tag on the lemma's tokens.
  * **Number:** taken from each token: singular (no number tag, or `MS`/`FS`) vs plural
    (`MP`/`FP`/`P`). Duals are excluded from H4.
* **Primary tests (H1–H4, two-sided):**
  * Each type counts once, in its majority order. Ties are dropped.
  * For each constraint, only types where it tells the two words apart are used. The statistic is
    the share of those types whose majority order agrees with the constraint, tested against 0.5
    with an exact binomial test.
  * The four tests are BH-corrected together. H1 is short first, H2 frequent first, H3 masculine
    first, and H4 singular first. For H4, a type's number is the majority number of each member in
    its majority-order tokens.
* **Sensitivity checks:**
  * H1 using letters instead of syllables;
  * H1–H4 on types with at least 2 tokens;
  * a token-level count, with 95 % CIs from a bootstrap that resamples types (2,000 draws).
* **Secondary, nature subset:** types where both lemmas are in the strict lexicon. H1–H4 are
  computed the same way and reported as descriptive (low power).
* **Secondary, ML:** one row per token, with a fixed random orientation (seed). The label is
  "the member shown as A comes first". The features are the A−B differences in syllables, log
  frequency, masculine (0/1) and singular (0/1).
  * Model: logistic regression with 5-fold GroupKFold by type.
  * Reported: the mean held-out AUC, and a p value from shuffling labels by type 1,000 times. The
    coefficients are also reported, from a fit on all tokens.
* **Decision rule:** a constraint is "followed" if q < 0.05 with a share above 0.5, and "reversed"
  if q < 0.05 with a share below 0.5. Otherwise there is no evidence either way.
* **Expectations, from the literature only:** short first and frequent first.

**Result (run after the spec above was committed in 3374891): none of the four tendencies is
followed.** (`binomial_tokens.csv`, `binomial_types.csv`, `binomial_tests.csv`, `binomial_ml.csv`)

Found: 1,068 tokens in 572 types; 564 types have a majority order.

| Constraint (primary, one count per type) | Types told apart | Agree | Share (95 % CI) | q | Decision |
|---|---|---|---|---|---|
| H1 short first (syllables) | 356 | 187 | 0.53 (0.47–0.58) | 0.49 | no evidence either way |
| H2 frequent first | 519 | 279 | 0.54 (0.49–0.58) | 0.38 | no evidence either way |
| H3 masculine first | 193 | 87 | 0.45 (0.38–0.52) | 0.39 | no evidence either way |
| H4 singular first | 107 | 54 | 0.50 (0.41–0.60) | 1.00 | no evidence either way |

* **Sensitivity checks:**
  * Types with at least 2 tokens show the same picture (shares 0.44–0.57; all p > 0.15).
  * Counting tokens instead of types, the shares drop: 0.45, 0.47, 0.49 and **0.32 for singular
    first**. This happens because the most common pairs go against the tendencies. In
    *as-samāwāt wa-l-arḍ* the plural, rarer and longer word comes first. The bootstrap CIs over
    types are wide (for example 0.16–0.64 for H4).
  * H1 counted in letters instead of syllables: 0.57 (p = 0.011, uncorrected). This is the only
    nominal hit, and only in a sensitivity check.
  * **Weakness of the syllable count:** it misses long vowels written without a short vowel before
    them. For example, `A^xir` (*ākhira*) counts as 1. The letters count does not have this
    problem, so H1 should be read as unclear rather than refuted.
* **Nature pairs (descriptive):** 15–42 types per test, shares 0.47–0.67, all p > 0.3.
* **ML:** a grouped CV logistic model on the four feature differences does not predict order.
  Held-out AUC is 0.40, against a null mean of 0.50 (p = 0.87).
* **Not in the spec, descriptive:** the pairs are very fixed. Of the 133 types with at least 2
  tokens, 123 (92 %) always appear in the same order. Examples: sky→earth 126/127, night→day
  21/21, sun→moon 15/15, this world→the hereafter 14/14, hearing→sight 11/11, book→wisdom 10/10,
  the unseen→the witnessed 10/10.

**Reading:** Quranic noun pairs are fixed in order, but the order does not follow the length,
frequency, gender or number tendencies reported for other languages. With 356–519 types, a share
of 0.60 or more for short first or frequent first is ruled out (upper CI 0.58). The data are
therefore consistent with an order set by meaning, as Finding 1 suggests: heaven before earth,
the unseen before the witnessed. That reading has **not** been tested here, because a semantic
ranking would need its own coding fixed in advance. This is a negative result about form, and it
says nothing about origin.

## D6. Does meaning set the order? Semantic constraints on "X wa-Y" pairs (specified before running)

Written 2026-12-07, before any D6 code was run. D5 found that Quranic noun pairs keep a fixed
order, but not by length, frequency, gender or number. The studies that report those formal
tendencies also report semantic ones (Cooper & Ross 1975 "Me First"; Bock & Warren 1985
"conceptual accessibility"; Benor & Levy 2006). Three of them can be coded from data already
in the repo, or with a blind lemma-level coding:

* **animate before inanimate** (people and animals before things);
* **concrete before abstract** (Bock & Warren: more imageable first);
* **positive before negative** (Cooper & Ross; Benor & Levy).

**What was already seen:** the D5 outputs, including the most frequent pair types and their order
(sky→earth, night→day, sun→moon, dunyā→ākhira, hearing→sight, book→wisdom, unseen→witnessed). The
semantic labels below have not been joined to the pairs. As a feasibility check only, the WordNet
lexicographer class (`lexname`) of the 615 pair lemmas was counted; nothing was split by order.

* **Units:** the D5 types and tokens, unchanged (`binomial_tokens.csv`, `binomial_types.csv`).
* **Semantic class of a lemma:** the most common non-empty `lexname` over all of the lemma's tokens
  in `data/processed/world/word_semantic_domains.csv` (an automatic Arabic WordNet / gloss
  mapping built earlier, independent of word order). Ties go to the alphabetically first class.
  * animate: `noun.person`, `noun.animal`
  * concrete inanimate: `noun.artifact`, `noun.body`, `noun.food`, `noun.object`,
    `noun.location`, `noun.plant`, `noun.substance`, `noun.phenomenon`
  * abstract: `noun.act`, `noun.attribute`, `noun.communication`, `noun.state`,
    `noun.cognition`, `noun.event`, `noun.feeling`, `noun.quantity`, `noun.possession`,
    `noun.process`, `noun.relation`, `noun.time`, `noun.motive`, `noun.shape`
  * unclassified (dropped from H5–H6): anything else (`noun.group`, `noun.Tops`, adjectives, empty).
* **Valence of a lemma:** coded +1 / 0 / −1 by an independent agent that sees only a shuffled list of
  single lemmas with their most common English gloss and root. It never sees pairs, order, or any
  result file. The coding file and its prompt are saved in
  `data/reference/binomial_lemma_semantics_v1.csv` and committed before the run. The same pass
  also codes vertical position (high / low / none), used only as a secondary test.
* **Primary tests (two-sided, one count per type in its majority order, ties dropped):**
  * **H5 animate first:** types with one animate and one inanimate (concrete or abstract) member.
  * **H6 concrete first:** types with one concrete inanimate and one abstract member.
  * **H7 positive first:** types whose members have different valence; "agree" means the
    higher-valence member comes first.
  * Exact binomial test against 0.5; BH over the three tests. Decision rule as in D5.
* **Sensitivity checks:**
  * H5–H7 after dropping every type with 5 or more tokens (this removes the frequent pairs that
    were already seen in D5);
  * token-level shares with a 2,000-draw type bootstrap, as in D5.
* **Secondary:**
  * **H8 high before low** (vertical position, blind-coded), descriptive;
  * **ML:** the D5 grouped CV logistic model with three semantic differences added (animacy
    level 3/2/1 for animate/concrete/abstract with unclassified as missing → 0 difference,
    valence, vertical), 5-fold GroupKFold by type, AUC and a 1,000-shuffle by-type null, compared
    with D5's form-only AUC of 0.40.
* **Expectations, from the literature only:** animate first and positive first; concrete first is
  weaker in the literature.
* **Known weakness:** the WordNet mapping is automatic (many tokens use a first-sense guess), so
  class errors add noise and bias the tests toward 0.5, not away from it.

**Result (run after the spec above was committed in 7b7c5e0 and the blind coding in 7a1e096):
meaning does not explain the order either, at least not along these three lines.**
(`binomial_lemma_semantics.csv`, `binomial_semantic_tests.csv`, `binomial_semantic_ml.csv`)

| Constraint (primary, one count per type) | Types told apart | Agree | Share | p | q | Decision |
|---|---|---|---|---|---|---|
| H5 animate first (WordNet class) | 106 | 42 | 0.40 | 0.041 | 0.084 | no evidence either way |
| H6 concrete first (WordNet class) | 98 | 47 | 0.48 | 0.76 | 0.76 | no evidence either way |
| H7 positive first (blind valence) | 133 | 78 | 0.59 | 0.056 | 0.084 | no evidence either way |

* **Sensitivity checks:** dropping types with 5 or more tokens gives the same shares (0.39, 0.48,
  0.58). Token-level shares: 0.39 (95 % CI 0.29–0.50), 0.49 (0.37–0.62), 0.59 (0.49–0.68).
* **Secondary:**
  * **H8 high first:** only 3 types pair a "high" with a "low" member (2 agree). At token level
    this is 127/131, but that is almost all *as-samāwāt wa-l-arḍ*, which was already known from
    D1. With the ordinal version (high > none > low), 27/52 types agree (0.52).
  * **ML:** adding the three semantic differences to the D5 form model does not help. Held-out
    AUC is 0.38 (null mean 0.50, p = 0.92). Semantic features alone, not in the spec, give 0.43
    (p = 0.61).
* **Not in the spec: the WordNet classes are too noisy for H5–H6.** Reading the types behind H5
  showed many wrong classes. For example, "mother" is filed under `noun.cognition`, "angels"
  under `noun.artifact`, "evening" under `noun.animal`, and "cattle" under
  `noun.communication`. So a second independent agent coded animate / concrete / abstract
  blind, from the same shuffled lemma list (`data/reference/binomial_lemma_animacy_v1.csv`,
  committed before this check was run).
  * The WordNet class and the blind class agree on 76 % of the 550 classified lemmas
    (Cohen's κ = 0.62).
  * With the blind classes, H5 animate first is 42/85 = 0.49 (p = 1.0) and H6 concrete first is
    38/81 = 0.47 (p = 0.66). The nominal "inanimate first" lean of the WordNet H5 is therefore an
    artefact of class errors.
  * This check was added after the run, so it is labelled `exploratory_recoded`. It points the
    same way as the primary tests: no evidence either way.
* **Valence, descriptive:** most of the positive-first lean comes from a positive word before a
  neutral one, for example paradise→springs 7/7 and bearers of good news→warner. Among clear
  opposites (+1 vs −1) the order splits 7 positive-first to 10 negative-first, for example
  fear→hope 4/4 and darkness→light.
* **Coverage gap:** two lemmas (`>abokam`, `s~ar~aA^'`) occur only in types whose two orders are
  tied. They were not in the coding list. They count as neutral / unclassified in the token-level
  checks and do not enter any type-level test.

**Reading:** across D5 and D6, seven candidate explanations from the binomial literature were
tested on the same 564 types: four formal (length, frequency, gender, number) and three
semantic (animacy, concreteness, valence). None explains the order. Yet 92 % of repeated pairs
never reverse. Within this repo, the order of Quranic noun pairs is therefore **frozen per
pair, not driven by any general constraint we can measure**. Each pair seems to have its own
fixed order: sky→earth, but fear→hope, night→day, wealth→children. What remains open is
whether a pair-specific semantic relation explains it, such as cause before effect, the
earlier-in-time item first, or the greater item first. Testing that would need pair-level
coding fixed in advance, not lemma-level. Limitations: one coder per attribute (two for class),
an LLM coder, and automatic glosses. This is a result about the text's style, and it says
nothing about origin.

## D7. Pair-level relations: earlier, cause, greater first? (specified before any coding or running)

Written 2026-12-07. D5 and D6 tested seven general constraints on the order of noun pairs, and
none holds, yet 92 % of repeated pairs never reverse. The remaining candidate is a relation
**between the two members of each pair**. This cannot be read off either word alone. The
binomial literature names three such relations:

* iconic sequence, with the earlier item first (Cooper & Ross 1975; Benor & Levy 2006);
* cause or source first;
* power or rank, with the greater item first (Benor & Levy's "power").

**What was already seen:** the D5 and D6 outputs, including the order of the frequent pairs
(sky→earth, night→day, fear→hope, wealth→children). No pair-level relation has been coded.

* **Units:** the 564 D5 majority-order types, one count each (`binomial_types.csv`).
* **Coding:** blind and pair-level. The input is `data/reference/binomial_pair_relations_v1_input.csv`:
  each pair is shown as A / B in a random order, by English gloss only, with no Arabic context.
  The prompts are fixed in `data/reference/binomial_pair_relations_v1.README.md` and committed
  with this spec. Two independent coders (A and B) code `earlier`, `cause` and `greater`. Each
  answer is A, B or neither.
* **Relation of a type:** the **consensus** of the two coders. A relation holds for a member only
  if both coders name that member. Any disagreement or "neither" means the relation is undecided.
* **Primary tests (two-sided, exact binomial vs 0.5, BH over the three):**
  * **H9 earlier first**
  * **H10 cause first**
  * **H11 greater first**

  Each is the share of decided types whose majority order puts the named member first. Decision
  rule as in D5.
* **Reliability:** Cohen's κ between coders A and B for each relation (three classes), reported
  with the results. If κ < 0.4 for a relation, that relation's result is labelled unreliable
  whatever its p.
* **Leakage control:** an LLM coder may know famous Quranic phrases and code relations that fit
  the order it remembers. Two controls:
  * a third coder (G) guesses the Quranic order of each pair, or answers unknown. Its accuracy
    on the pairs it answers is reported, overall and for single-token types;
  * **sensitivity checks:** H9–H11 on (a) types with exactly 1 token (431 types, rarely
    quoted), and (b) types where G answered unknown.
* **Further sensitivity checks:** H9–H11 with coder A alone and coder B alone; a token-level share
  with a 2,000-draw type bootstrap, as in D5.
* **Secondary, descriptive:** the share of all 564 types where at least one relation is decided;
  and an "any relation" score: among types with at least one decided relation and no conflict
  between relations, the share whose order fits them.
* **Expectations, from the literature only:** earlier first (strongest), then greater first;
  cause first is untested in this form.
* **Known weaknesses:** LLM coders, English glosses without context (polysemy), and the fact that
  relations such as "greater" are culturally loaded. The single-token sensitivity is the
  cleanest check against memorisation.

### D7 result (run 2026-12-07)

Coder outputs were committed (dbde1b8) before anything was computed. Outputs:
`binomial_pair_relations.csv`, `binomial_relation_tests.csv`, `binomial_relation_metrics.csv`.

| Test (consensus of coders A and B) | Share | n decided | p | q | κ | Decision |
|---|---|---|---|---|---|---|
| **H9 earlier first** | 27/33 = 0.82 | 33 | 0.0003 | **0.001** | 0.82 | **followed** |
| **H10 cause first** | 19/26 = 0.73 | 26 | 0.029 | **0.043** | 0.79 | **followed** |
| H11 greater first | 30/48 = 0.63 | 48 | 0.11 | 0.11 | 0.69 | no evidence either way |

* **Few pairs are decided.** Both coders were conservative, as instructed: only 83 of 564 types
  have any relation both coders agree on. The tests rest on 26–48 types.
* **What drives H9:** older before younger generation (forefathers→offspring, spouses→offspring,
  mother→daughters, children→grandsons), morning→evening, this world→hereafter (14 tokens),
  jinn→mankind, 3→4 and 7→8, wind→clouds, water→pasture. **Against:** evening→morning,
  evening→sunrise, death→life, punishment→error, thunder→lightning, prostrating→standing.
* **H9 and H10 are not independent:** the kinship pairs count as both earlier and cause.
* **Sensitivity checks:** coder A alone and coder B alone give the same picture (earlier
  0.81 / 0.82, cause 0.73 / 0.74, greater 0.57 / 0.62). On single-token types: earlier
  19/24 (p = 0.007), cause 15/20 (p = 0.04), greater 23/35 (p = 0.09). Token level: earlier
  0.82 (95 % CI 0.68–0.93), cause 0.79 (0.53–0.95). Secondary "any relation" score: 55/79 = 0.70
  (p = 0.0006). Nature pairs, descriptive: greater first 8/8 (sky→earth, sun→moon,
  earth→mountains); earlier and cause are near zero there.
* **The leakage control failed, and this limits the result.** Coder G, asked to guess the Quranic
  order, was right on 97.5 % of the 483 pairs it answered, and on 98 % of single-token types. G
  also ignored the instruction to answer unknown unless it recalled the phrase. The "G unknown"
  subset therefore has 0 decided `earlier` types and cannot be used.
  * **Not in the spec: a gloss leak.** The v1 glosses carry sample word forms. "and" attaches to
    the second noun, so in 225 pairs only the second gloss shows "and …", against 66 for the
    first. G was just as accurate without that cue (97.9 %), so the leak is not the whole story.
  * **v2 clean recheck (post hoc, `exploratory_recoded`):** head gloss only, no forms, same pairs
    and A/B, three fresh coders (input 62fa2cc, coding af0ba2f, both committed before the
    rerun). Earlier first 20/26 = 0.77 (p = 0.009), cause first 13/18 = 0.72 (p = 0.10), greater
    first 32/52 = 0.62 (p = 0.13); κ = 0.63–0.75. v1 and v2 name the same member in 24 of 33
    earlier pairs. On single-token types the v2 earlier share is 12/17 = 0.71 (p = 0.14).
  * **The memory itself is real.** Guesser G2 on head glosses, told to answer only when it could
    name the verse, was still right on 95.5 % of 447 pairs (96 % of single-token types). No
    semantic rule in D5–D7 comes near that, so this is recall of the text, not inference. The
    coders could in principle have been nudged by it. Two things argue against a strong effect:
    the relations they coded are common sense (parents before children, 3 before 4), and 6 of
    the 33 earlier codes go against the Quranic order.

**Reading:** D5 and D6 found no general constraint. D7 finds a pair-level one: when two nouns
stand in a clear time or generation sequence, the earlier one comes first in about four of five
pairs. This is iconic ordering, the most widely reported binomial constraint across languages
(Cooper & Ross 1975; Benor & Levy 2006). It applies to only about 6 % of the pairs (33 of 564).
So it explains a small corner of the frozen order, not the bulk of it. Rank (greater first)
leans the same way but does not reach significance. The weakness that matters is the coders: LLMs
know the Quranic order almost perfectly, so a fully clean test needs **human coders who do not
know the text**, or a coding of time relations from a lexical resource. Until then this is a lead
with moderate support, not a finding. It says nothing about origin.

## D7h. Human replication of D7 (specified before any human coding)

Written 2026-12-07, after the D7 run. D7's weak point is that LLM coders know the Quranic order.
D7h repeats the coding with **people**, preferably people who do not know the Quran well.

* **Sheet:** `docs/review/d7_pair_relations_human.csv`, 190 rows, drawn by the builder (seed
  20261211) and frozen once written:
  * all 95 types with a decided relation in v1 or v2 (`llm_decided`);
  * 95 random undecided types as controls, so coders cannot tell which pairs matter.

  Each row shows head glosses only (no Arabic, no word forms), the A/B order is redrawn, and the
  rows are shuffled. The key (`d7_pair_relations_human_key.csv`) maps each row to the D7 pair
  and is not shown to coders. Instructions are in `docs/review/README.md`.
* **Coders:** at least two, working independently, each on their own copy:
  `d7_pair_relations_human_coder1.csv`, `..._coder2.csv`. Each records their familiarity with
  the Quran (none / some / high) in `docs/review/d7_human_coders.md`.
* **Coding:** the D7 prompt unchanged (earlier, cause, greater: A, B or neither; be
  conservative), plus `recognise` (yes / no): does the pair sound like a phrase from a text you
  know?
* **Primary test (one test, no correction):** **H9 earlier first** on the consensus of the human
  coders, over all 190 rows. A relation holds only where all coders name the same member.
  Mapped through the key to the Quranic majority order: exact two-sided binomial vs 0.5.
  **Supported** if p < 0.05 and share > 0.5; **reversed** if p < 0.05 and share < 0.5;
  otherwise not replicated.
* **Reliability:** Cohen's κ between coders per relation (Fleiss' κ if more than two). If
  κ < 0.4 for earlier, the result is labelled unreliable whatever its p.
* **Secondary, descriptive:** H10 cause first and H11 greater first, the same way. Agreement of
  the human consensus with the LLM v1 consensus.
* **Sensitivity checks:** H9 (a) without rows any coder marks `recognise = yes`, (b) on
  `llm_decided` rows only, (c) on control rows only.
* **What it changes:** if H9 is supported, and still leans the same way without the recognised
  rows, Finding 9 moves from lead to moderate. If not, Finding 9 is downgraded to "LLM coders
  only".
* **Scoring code** is not written yet. It will be added after coding, implementing exactly this.


## D8. Verb aspect near nature, within the same verb (specified before running)

**Written and committed before any code for it was run (2026-12-16).** Serves Q2.

**What is already known, and why it is not tested here.** `docs/verb_class_candidates.md` (A4)
already prints whole-text aspect counts per verb class: create and send_down mostly perfect,
move_flow mostly imperfect, bring_forth mixed. Q2's plain form ("creation in the perfect,
sustaining in the imperfect") depends on which classes count as "creating" and "sustaining", and
that grouping could now be chosen to fit. So D8 reports the class table **descriptively only**
and tests a question nobody has looked at.

**Question (H12).** Does the *same verb* lean toward the imperfect (ongoing, habitual: *yunzilu*,
*yukhriju*) when it stands near a nature word, compared with its own uses elsewhere? Comparing a
verb with itself means verb choice cannot produce the result.

* **Units:** every verb token in the text: the first QAC stem with POS `V` in a word, aspect
  `PERF` or `IMPF`. Imperatives are left out (they are a form of address, reported only
  descriptively). Any person, any voice.
* **Near nature:** another word of the same ayah within ±5 word positions is a strict nature
  mention in `data/processed/natural_world_mentions.csv` (built 2026-12-16). The verb's own word
  does not count. The window is the A4 / B1 window, fixed before this test.
* **Strata:** lemmas with tokens in both aspects and in both near/far states.
* **Statistic:** CMH common odds ratio of imperfect (vs perfect), near vs far, stratified by
  lemma.
* **p value:** near/far labels shuffled within each lemma, 10,000 times, **two-sided**
  (|log OR| at least as large as observed). Seed 20261216.
* **Expected direction, stated in advance:** OR > 1 (more imperfect near nature), from the "signs"
  register that describes recurring processes. The test is two-sided anyway.
* **Decision rule:** **supported** if p < 0.05 and OR > 1; **reversed** if p < 0.05 and OR < 1;
  otherwise not supported.
* **Robustness (reported, not decisive):** a 95 % CI for the OR from 2,000 bootstrap resamples of
  surahs, because near-nature tokens cluster within surahs.
* **Planned confound check:** narrative. The Task 2 cue, unchanged (as in D2b): a proper noun
  other than *Allāh*, or *idh*. The same OR with strata = lemma × narrative state.
* **Planned sensitivity analyses** (reported, no correction, not decisive):
  (a) window ±2; (b) window ±10; (c) ayah level (any other nature mention in the ayah);
  (d) **indicative imperfects only**, because *lam* + jussive (*lam yakun*) means the past and
  subjunctives follow *an*; (e) verbs that are not themselves nature mentions;
  (f) active voice only; (g) 3rd person only.
* **Descriptive only:** the OR for each A4 class (no correction); the class × aspect table for
  near-nature tokens; the lemmas with the largest within-lemma shifts (≥ 10 tokens on each side).
* **What it would mean:** if supported, the imperfect is a register property of nature passages,
  not only a property of the verbs used there. If not, Q2's aspect pattern is lexical: it comes
  from which verbs appear, not from how they are used. Either way it is exploratory, a lead for
  the pre-registration.
* No revelation period or order, no `data/restricted/`, no glosses or tafsir.

**Result (run after the spec above was committed in a741477): supported, modest.**
Builder `src/exploratory/verb_aspect.py`, tests `tests/test_verb_aspect.py`, outputs in
`results/exploratory/verb_aspect/` (`aspect_tests.csv`, `aspect_class_profile.csv`,
`aspect_lemma_shifts.csv`).

| Test | Tokens | Imperfect share near / far | CMH OR | p (two-sided) |
|---|---|---|---|---|
| **H12, within lemma, ±5** | 14,265 | 0.50 / 0.46 | **1.18** (surah bootstrap 95 % CI 1.04–1.32) | **0.0016** |
| Confound check: lemma × narrative | 13,214 | 0.50 / 0.47 | 1.15 (CI 1.02–1.27) | 0.009 |
| (a) window ±2 | 13,004 | 0.48 / 0.46 | 1.07 | 0.33 |
| (b) window ±10 | 14,584 | 0.49 / 0.47 | 1.11 | 0.018 |
| (c) ayah level | 14,685 | 0.49 / 0.46 | 1.13 | 0.005 |
| (d) indicative imperfects only | 11,689 | 0.41 / 0.37 | 1.19 | 0.004 |
| (e) verb is not itself a mention | 14,005 | 0.51 / 0.47 | 1.18 | 0.001 |
| (f) active voice only | 13,256 | 0.50 / 0.46 | 1.19 | 0.001 |
| (g) 3rd person only | 9,369 | 0.51 / 0.42 | 1.27 | 0.0005 |

**Finding 10: the same verb leans toward the imperfect near nature words.** The effect is
modest (OR 1.18) but survives the narrative control, the jussive check (d) and the surah
bootstrap. It does **not** come from the words right next to the noun: with a ±2 window it fades
(1.07, p = 0.33). The shift belongs to the surrounding passage, not to the verb–noun phrase,
which fits the ayah-level result (c).

**Descriptive only: classes pull in opposite directions** (`aspect_class_profile.csv`; A4 classes
are unreviewed LLM proposals, no correction for 11 classes):

| A4 class | Imperfect share near / far | Within-lemma OR | p |
|---|---|---|---|
| bring_forth (*akhraja*, *anbata*, *kharaja*, *baththa*) | 0.64 / 0.50 | 3.85 | < 0.001 |
| send_down (*anzala*, *nazzala*, *arsala*, *awḥā*) | 0.28 / 0.15 | 3.06 | 0.003 |
| create (*jaʿala*, *khalaqa*, *ansha'a* …) | 0.20 / 0.31 | 0.69 | 0.06 |
| sustain_provide, destroy_punish, revive_give_life, natural_process | — | 0.62–1.14 | ≥ 0.4 |

This is Q2's classic contrast, but **inside** the same verbs. Near nature, the verbs of bringing
forth and sending down move toward the imperfect (*yukhriju*, *yunazzilu*: a recurring process).
The verbs of making and creating move toward the perfect (*jaʿala lakumu l-arḍa*: a done act).
The whole-text class aspect was public before D8, but these within-lemma, near-vs-far contrasts
were not. Still, the class grouping is an unreviewed proposal and 11 classes were scanned, so
this is a lead for the pre-registration, not a result.

**Limits.**
* **Aspect is not tense.** A perfect after *in* / *la-in* ("if") points to the future. That is
  why *saʾala* leans perfect near nature: *wa-la-in saʾaltahum man khalaqa l-samāwāti*, "if you
  ask them who created the heavens" (`aspect_lemma_shifts.csv`: 0.43 imperfect near vs 0.83
  far). Conditional and other non-past perfects are not separated here.
* "Near" means proximity, not syntax: the verb need not act on the nature word (see B1).
* Labels are shuffled within lemma, as in D2b, so the p value ignores clustering by ayah. The
  surah bootstrap is the check on that, and it agrees for the primary test.

## D9. Nature in argument: questions and the appeal to sight (specified before running)

**Written and committed before any code for it was run (2026-12-16).** Serves Q5.

**What is already known.** The Task 2 nature cluster has the interrogative prefix `A:INTG` among
its top tokens, and B1 counts 289 of 1,735 nature ayahs with an interrogative. With the
whole-text count (830 of 6,236 ayahs, seen while writing this spec), the **raw** contrast follows:
about 17 % of nature ayahs contain a question against about 12 % of the others. That contrast is
not tested here. It may come from surah and length alone: long ayahs contain more of everything,
and both questions and nature cluster in some surahs. (Ayah length alone separates Makki from
Madani with AUC 0.89.) D9 asks whether anything remains **within the same surah, at the same
length**.

**Units:** all 6,236 ayahs. **Exposure:** the ayah contains at least one strict nature mention
(`data/processed/natural_world_mentions.csv`; 1,735 ayahs).

**Strata:** surah × length band. The length bands are the deciles of the ayah word count over all
6,236 ayahs (`ayah_word_count`, as in B1; `pd.qcut`, duplicate edges merged). Strata without
both outcomes and both exposure states drop out of the CMH.

**Three planned tests:**

* **H13 (primary): questions.** The ayah contains a question: a word with the interrogative
  prefix `A:INTG+`, or a stem with POS `INTG` (*hal*, *kayfa*, *man*, *ayna* …). This is B1's
  `ayah_has_interrogative`, unchanged.
* **H14 (secondary): the negated, "have you not?" question.** Among the ayahs that contain a
  question (H13's outcome), the question is negated: a word with `A:INTG+` whose stem has POS
  `NEG` (*a-lam*, *a-lā*, *a-fa-lā*, *a-wa-lam*) or lemma *laysa* (*a-laysa*). This is the classic
  form of the argument from nature (*a-lam tara anna llāha anzala mina l-samāʾi māʾan*). Strata:
  surah only, because the question ayahs are too few for surah × length (sensitivity (f) adds
  the length bands).
* **H15 (secondary): the appeal to sight.** The ayah contains a verb of seeing or looking: lemma
  *raʾā* (`ra'aA`), *naẓara* (`n~aZara`) or *abṣara* (`>aboSara`), any aspect, imperatives
  included (*unẓurū*). Not *arā* (`>arayo`, "to show"), which has God as subject. Strata as H13.

**Statistic:** CMH common odds ratio of the outcome, nature vs other ayahs, within stratum.
**p value:** nature labels shuffled within stratum, 10,000 times, **two-sided** (|log OR| at
least as large as observed). Seed 20261217.
**Robustness:** 95 % CI for the OR from 2,000 bootstrap resamples of surahs (all three tests).

**Expected direction, stated in advance:** OR > 1 for all three, from the classical reading that
nature is used as evidence in argument (*a-fa-lā yanẓurūna ilā l-ibili kayfa khuliqat*, 88:17).
The tests are two-sided anyway.

**Decision rule:** Benjamini–Hochberg over the three planned p values. A test is **supported** if
q < 0.05 and OR > 1, **reversed** if q < 0.05 and OR < 1, otherwise not supported.

**Planned confound check:** narrative, the Task 2 cue unchanged (a proper noun other than
*Allāh*, or *idh*): stories carry dialogue questions (Pharaoh, Abraham's people). The same OR
with strata = surah × length band × narrative state, for H13 and H15.

**Planned sensitivity analyses for H13** (reported, no correction, not decisive):
(a) strata = surah × exact word count; (b) without sky and earth: ayahs whose only mentions are
*samāʾ* / *arḍ* are dropped (*arḍ* is often "land" in stories); (c) without the human-biology
domain, the same way; (d) a question only by the prefix `A:INTG+` (not the particles);
(e) non-narrative ayahs only. And for H14: (f) strata = surah × length band.

**Descriptive only:**
* the H13 OR for each of the 11 lexicon domains (ayahs with a mention of that domain against
  ayahs with no nature mention; 2,000 permutations; no correction);
* the question forms (the lemma of the stem that carries `A:INTG+`, or of the `INTG` particle) in
  nature and other question ayahs;
* in nature question ayahs, the share where the first question marker comes before the first
  nature mention (does the question introduce the nature word?).

**What it would mean:** if H13 holds, nature talk is put in question form more often than other
talk in the same surah at the same length: argument, not only statement. If not, the cluster's
interrogative profile came from surah and length. H14 and H15 test the two classical forms of
that argument: "have you not …?" and "look at …". All exploratory, leads for the
pre-registration.

* No revelation period or order, no `data/restricted/`, no glosses or tafsir.
* Questions are found by form. Rhetorical vs genuine questions are not separated (that needs the
  Step 10 annotation).

**Result (run after the spec above was committed in 27d0879): H13 not supported; H14 and H15
supported.** Builder `src/exploratory/nature_questions.py`, tests `tests/test_nature_questions.py`,
outputs in `results/exploratory/nature_questions/` (`question_tests.csv`,
`question_domain_profile.csv`, `question_forms.csv`, `question_position.csv`).

One correction before the reported run: the first draft read only the first stem of each word, so
it missed six multi-stem words whose second stem is the `INTG` particle (*fīma*, *amman*,
*ʿamma*: 4:97, 10:31, 67:20, 67:21, 78:1, 79:43). The spec says B1's definition unchanged, so the
code was fixed to match it (830 question ayahs, as B1). The verdicts were the same before and
after.

| Test | Ayahs in strata | Share nature / other | CMH OR (surah bootstrap 95 % CI) | p | BH q | Verdict |
|---|---|---|---|---|---|---|
| **H13 question** (surah × length) | 4,323 | 0.21 / 0.16 | 1.16 (0.98–1.39) | 0.10 | 0.10 | not supported |
| **H14 negated question, among questions** (surah) | 680 | 0.34 / 0.22 | **1.76** (1.23–2.69) | 0.004 | 0.006 | **supported** |
| **H15 verb of seeing** (surah × length) | 3,189 | 0.14 / 0.08 | **1.55** (1.23–1.94) | 0.0008 | 0.002 | **supported** |
| Confound check: H13 × narrative | 3,813 | 0.22 / 0.17 | 1.17 (0.95–1.42) | 0.11 | | |
| Confound check: H15 × narrative | 2,606 | 0.16 / 0.09 | 1.58 (1.23–2.00) | 0.0015 | | |
| (a) H13, surah × exact length | 2,657 | 0.26 / 0.19 | 1.21 | 0.08 | | |
| (b) H13 without sky/earth-only ayahs | 3,917 | 0.20 / 0.16 | 1.08 | 0.44 | | |
| (c) H13 without human-biology-only ayahs | 4,153 | 0.22 / 0.16 | 1.19 | 0.07 | | |
| (d) H13, prefix *a-* only | 3,511 | 0.17 / 0.11 | 1.37 | 0.007 | | |
| (e) H13, non-narrative ayahs only | 3,474 | 0.21 / 0.16 | 1.19 | 0.09 | | |
| (f) H14, surah × length | 276 | 0.38 / 0.31 | 1.30 | 0.34 | | |

**Finding 11: nature is not questioned more often, but it is questioned differently, and it is
looked at.**
* **H13 (not supported).** The raw excess of questions in nature ayahs (17 % vs 12 %) is mostly
  surah and length: within the same surah and length band the OR is 1.16 and the CI includes 1.
  No sensitivity reaches p < 0.05 except (d).
* **The form differs.** Yes/no questions with the prefix *a-* do lean toward nature (d: 1.37,
  p = 0.007), and among questions the negated "have you not …?" form does (H14: 1.76). In the
  forms table, *a-lam* opens 22 % of nature question ayahs against 11 % of the others, while
  *mā* ("what?") is the reverse (6 % vs 12 %). Nature comes with the argumentative, rhetorical
  question, not the information question. In 66 % of nature question ayahs the question comes
  first, a median 5 words before the nature word (*a-lam tara anna llāha anzala …*).
* **H15 (supported, robust).** Ayahs with nature carry a verb of seeing or looking more often in
  the same surah at the same length (14 % vs 8 %, OR 1.55), and the narrative control does not
  change it (1.58).

**Limits.**
* **H14 is fragile to length.** With surah × length strata only 276 question ayahs remain and the
  OR falls to 1.30 (p = 0.34). The spec used surah-only strata for H14 because of this sparsity,
  but longer ayahs may carry both *a-lam* and nature. Read H14 as a lead until it is
  re-tested on a larger unit (passages) or in the pre-registration.
* **(d) was planned but is not decisive**, and it overlaps with H14 (*a-lam* carries the prefix).
* Seeing is partly literal: one sees the sky because it is there. H15 shows that the text joins
  nature and sight; it does not show that the seeing is an argument.
* **Descriptive only** (`question_domain_profile.csv`, 11 domains, no correction): the question
  lean comes from "life, death, creation" (biology_general: OR 1.65, p = 0.003; *man khalaqa …?*)
  and earth science (1.35, p = 0.02). Time, physics and the human body do not lean (OR ≤ 1).
  Without sky/earth-only ayahs H13 shrinks to 1.08 (b).
* Questions are found by form; rhetorical vs genuine questions are not separated.
