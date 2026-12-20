# Findings so far (plain-language summary)

**Last updated:** 2026-12-16. **Three findings are now confirmed** by a pre-registered test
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

## New (2026-12-20): which nature verses the hadith quotes (D10, exploratory)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 12 | **The hadith quotes nature verses at the normal rate for their surah and length.** What it quotes from them is law, worship and the Last Day (dawn in the fasting verse, Hajj, the "atom's weight", the smoke), not the "look at the sky" sign verses. | Strict level (unambiguous match + citation marker); within surah × length; OR 1.01 (0.86–1.17); Sunni and Shia agree; top 20 read by hand | Moderate for the null; lead for "appeal verses are quoted less" (Sunni p = 0.06 strict, 0.02 loose) |

Data issue: the hadith `formulaic` flag misses the dhikr ending *lahu l-mulku wa lahu l-ḥamd …*
(all 90 "quotes" of 64:1) and *iqām aṣ-ṣalāh wa ītāʾ az-zakāh* (24:37). Use the strict level until
the builder is fixed. Details: [hadith_nature.md](hadith_nature.md).

## New (2026-12-20): do oaths echo in their surah? (D11, exploratory)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 13 | **What the Qur'an swears by is not repeated later in the surah.** Sworn-by roots come back no more than roots sworn by in other surahs (ratio 1.04, p = 0.43); the answer ayah never repeats the oath word. A meaning-level (LSA) link leans positive (ratio 1.20, p = 0.11). | Swap permutation among the 25 oath surahs (controls style and length) | Moderate negative for word echo; weak lead for a meaning link. Details: [oath_echo.md](oath_echo.md) |

## New (2026-12-20): translations of nature verses drift toward science (D12, exploratory)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 14 | **English translations render contested nature words with modern-science readings far more after 1975.** "We are expanding it" (51:47): 0 of 9 translators before 1975, 7 of 18 after; *ʿalaqa* "clot" becomes "clinging thing". The drift is selective ("pegs", "regions", "spread out" stay classical). In Urdu, one translator (Ṭāhir al-Qādirī) carries it almost alone. | 27 English translations 1734–2016, rule-coded and spot-read; ρ = 0.61 with year, p = 0.0007 | Moderate. It is about reception, not the text. Details: [translation_science_drift.md](translation_science_drift.md) |

## New (2026-12-20): a difficulty map from 24 translations (D13, exploratory)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 15 | **Nature verses are the most translatable part of the Qur'an.** Translators agree on them more than on other verses of the same surah and length (−0.054 disagreement, p < 10⁻¹⁵, every domain). The moon is the most agreed-on concept; *nuṭfa* (sperm-drop) is the least. | Disagreement score validated: the top of the list is the classically hard words (*īlāf*, *dhū mirra*, *man rāq*) | High for direction; method is new. Details: [translation_disagreement.md](translation_disagreement.md) |

## New (2026-12-20): 51:47 in 30 languages (D14, exploratory)

| # | Finding | Why it is believable | Confidence |
|---|---|---|---|
| 16 | **"We are expanding it" (51:47) is a late-20th-century reading that spread across languages.** Among dated translations: 5 % before 1975, 21 % in 1975–99, 56 % from 2000. All French translations read it; Indonesia's ministry switched from "powerful" to "expanding"; Asad's reading travels into Spanish, Turkish and Swedish. Classical (Jalālayn) and Saudi (*Muyassar*) tafsirs do not say it. | 146 translations, 31 languages, each read and coded with the deciding words quoted | Moderate. Codes need a human check. Details: [musiun_world.md](musiun_world.md) |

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
