# Findings so far (plain-language summary)

**Last updated:** 2026-12-20. **Three findings are now confirmed** by a pre-registered test
(the section right below). Everything else here is exploratory. The patterns are observations about the text,
not evidence of its origin (research rule 2). Numbers, methods and caveats are in
[nature_discovery.md](nature_discovery.md); this page is the short version.

## Confirmed: how nature changes between Makki and Madani surahs (pre-registered)

Predictions written and frozen first ([natural_world_preregistration.md](natural_world_preregistration.md),
f6897f8), code committed before the real labels were read (621c017), run once (d06c996).
Compared at the same ayah length.

| # | Confirmed finding | Evidence | Strength |
|---|---|---|---|
| C3 | **The argument *from* nature is a Makki form.** In Madani surahs, nature verses say "have you not seen …?" or "look at …" about half as often. | OR 0.52 (CI 0.34–0.76), Holm p = 0.008; holds in every check, including surah by surah | Strong |
| C2 | **In Madani surahs, nature comes inside rulings.** Nature verses are framed as "O you who believe …" or as commands to "you all" about twice as often. | OR 1.98 (CI 1.38–2.97), Holm p = 0.03; holds in every ayah-level check, not at surah level | Moderate |
| C1 | **At the same verse length, Makki verses mention nature more.** Raw shares point the other way (Madani verses are longer), so this is only an "equal length" statement. | OR 0.78 (CI 0.63–0.97), Holm p = 0.03; not at surah level | Weak–moderate |

Also from the same run:
* **Reversed:** within Makki surahs, nature does **not** fade along the traditional (Tanzil)
  order; it rises (ρ = +0.28). With Nöldeke's order there is no clear trend, so this depends on
  the order used.
* **Same in both periods:** the fixed order of nature pairs (Finding 1), and the imperfect lean
  near nature (Finding 10).
* **Not confirmed:** nature oaths. The Madani surahs have none among their 12 oath objects, but
  the numbers are too small for the test.

The exploratory findings below were found without any period data.


## Strongest

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 1 | **Nature words come in a near-fixed order.** Sky before earth in 201 of 222 ayahs, night before day 40/42, sun before moon 17/18, hearing before sight 13/14. The pairs also fit one consistent overall ranking: creation, sky and night early; moon, fruit and sight late. | 15 pairs significant, each confirmed surah by surah, so a repeated stock phrase cannot drive it; overall order beats a shuffle null (p < 0.001) | High (descriptive) |
| 4 | **"We" is the voice of history, "He" the voice of the cosmos.** Drowning, destroying and saving peoples, sending messengers and revealing are told mostly as "We". Giving life and death, subjugating nature and originating creation are told mostly as "He". | 12 verbs hold up after removing a grammar confound (*huwa lladhī khalaqa*); a test planned in advance (D2b) supported it: "We" about twice as likely in narrative ayahs for the same verb (p = 0.0001) | Moderate–high. Caveat: "He" is not always God; the 86-row voice-referent sheet settles it |

## New (2026-12-16): verb aspect near nature (D8, planned test)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 10 | **Near nature words, the same verb leans toward the imperfect** (ongoing: *yunzilu*, *yukhriju*) rather than the perfect. The effect is modest: about 50 % vs 46 % imperfect. | Spec committed before any code ran; compares each verb with itself, so verb choice cannot drive it; OR 1.18, p = 0.0016, surah-bootstrap CI 1.04–1.32; survives the narrative control and the *lam* + jussive check | Moderate (small effect; fades within ±2 words, so it is a passage-level register, not a phrase-level one) |

**Lead from the same run (descriptive, uncorrected):** the verb classes pull in opposite
directions. Near nature, **bring-forth and send-down verbs shift to the imperfect** (OR 3.9 and
3.1), while **creation verbs shift to the perfect** (OR 0.69, p = 0.06; e.g. *jaʿala lakumu
l-arḍa*, "He *made* the earth for you"). This is Q2's classic contrast ("creation done, sustaining
ongoing"), but found inside the same verbs. Held back by unreviewed verb classes, 11 classes
scanned, and aspect ≠ tense (a perfect after "if" points to the future).

## New (2026-12-16): nature in questions (D9, planned test)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 11 | **Nature verses are not questions more often than other verses of the same surah and length, but when they ask, they ask "have you not …?", and they ask the reader to look.** The raw excess (17 % vs 12 % of ayahs) is mostly surah and length (OR 1.16, q = 0.10). Among questions, the negated *a-lam / a-fa-lā* form is more frequent with nature (34 % vs 22 %, OR 1.76, q = 0.006), and nature ayahs carry a verb of seeing or looking more often (14 % vs 8 %, OR 1.55, q = 0.002). | Spec committed before any code ran; compared within surah and length band; BH over three tests; surah-bootstrap CIs exclude 1 for H14 and H15; H15 survives the narrative control | Moderate for the seeing result and for the negative on questions; lead for "have you not" (it weakens to OR 1.30, p = 0.34 when length is also controlled) |

## New (2026-12-20): the Qur'an explaining the Qur'an (D11, planned in writing, not pre-registered)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 12 | **The classical links between verses are mostly invisible to word matching.** Of 5,367 cross-surah links made by Ibn Kathir, three text-similarity methods together put only 37 % in their top 100, and 22 % share no Arabic root. Yet the links are not arbitrary: 12.7 % are returned by the other passage (0.2 % by chance), and al-Jalalayn's printed references match his 25 % of the time (0.4 % by chance). | Each citation was checked against the Arabic it quotes; a wrong verse passes that check about 0.5 % of the time | Moderate: one commentator, Urdu edition, no modern language model tried |

**Nature explains nature.** Nature verses are cited more to explain nature passages (OR 1.67) but less
to explain other passages (OR 0.76; split made after the result). Seven links, read in the source, are in
[citation_network.md](citation_network.md).

**Useful negative (D10):** whether a verse has several recorded readings is not predicted by rare words
or nature content, and the planned word-supply test was withdrawn because a placebo exposed a biased
score ([open_meaning.md](open_meaning.md)).

## Promising leads

| # | Lead | What holds it back |
|---|---|---|
| 9 | **The earlier thing comes first** in fixed pairs (parents → children, morning → evening, this world → hereafter): 27 of 33 decided pairs. "Cause first" is weaker; "greater first" fails. | The AI coders know the Qur'an by heart (the order-guesser was 96 % right), so they may have recognised rather than judged. The D7h human coders test this |
| 5 | **Plural *riyāḥ* never comes with punishment;** the punishment winds are singular *rīḥ*. | Small numbers (10 vs 19); significant only with cue lists that were not independent; depends on the Ḥafṣ reading |

## Useful negative results

| # | Result |
|---|---|
| 3 | The well-known switch to "We" at rain and vegetation verbs (6:99, 27:60) is **not** a general pattern: no more frequent than chance or than elsewhere in the text. |
| 6 | Nature content does **not** predict which closing formula ends a verse ("for people who reflect / understand …") beyond the formula's frame (p = 0.15). |
| 7 | The fixed order of noun pairs is **not** explained by length, frequency, gender or number. |
| 8 | Nor by meaning at the word level: animate-first, concrete-first and positive-first all fail. |

## Did not survive

| # | Claim | Why dropped |
|---|---|---|
| 2 | "When earth comes before sky, the ayah is about 'you' (*lakum*)." | Found after reading the ayahs, then **failed its planned replication** on 29 other pairs (p = 0.97). Do not cite it. |

## Data issue found along the way

* The older loaders (Task 2, D1–D7) never matched *barzakh*, because QAC gives it no root. They
  count 1,733 nature ayahs; the correct strict count is 1,735. The effect on the findings is at
  most 3 words of one concept. It will be fixed when B9 rebuilds the older outputs
  ([natural_world_mentions.md](natural_world_mentions.md)).

## What would move these findings

* **Finding 4:** the voice-referent sheet (`docs/review/voice_referent_sample.csv`).
* **Lead 9:** the D7h human coding (`docs/review/d7_pair_relations_human_coder*.csv`).
* **Everything:** the gloss review, which finalises the mention table, then the
  pre-registration, which is the only route from exploratory to confirmatory.
