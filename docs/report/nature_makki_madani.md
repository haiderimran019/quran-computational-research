# From argument to instruction: how the Qur'an's use of nature differs between Makki and Madani surahs

**A pre-registered computational study.** Haider Imran, BS Data Science, Air University.
December 2026. Repository: `quran-computational-research` (private).

---

## Summary

We asked whether the Qur'an uses the natural world differently in surahs traditionally
classified as **Makki** (Meccan) and **Madani** (Medinan). Three predictions were written down
and frozen **before** the Makki/Madani labels were ever joined to the nature data, and the test
was run once. All three were confirmed:

* **Arguing from nature is mainly Makki.** In Madani surahs, verses about nature say "have you
  not seen …?" or "look at …" about **half as often** as Makki verses of the same length
  (odds ratio 0.52, Holm-adjusted p = 0.008). This is the strongest result: it holds in every
  robustness check, including a surah-by-surah comparison.
* **Madani surahs put nature inside instruction.** Madani nature verses are framed as rulings
  ("O you who believe …", commands to "you all") about **twice as often** (OR 1.98, p = 0.03).
* **At equal verse length, Makki verses mention nature more often** (OR 0.78, p = 0.03). This is
  the weakest result, and the raw numbers point the other way, because Madani verses are longer.

Put simply: in the Makki surahs, nature is mostly **evidence to look at**; in the Madani surahs,
it appears more often **inside instructions to a community**. Two further results: the
near-fixed order of nature pairs (sky before earth, night before day) is the **same** in both
periods, and one secondary prediction, that nature talk fades over the Makki period, came out
**reversed** under the traditional order.

![Confirmed results](figures/fig1_confirmed_results.png)

*Figure 1. The three pre-registered tests. Each dot is the odds ratio comparing Madani with Makki
verses of the same length; the line is its 95 % confidence interval. Left of 1 = more common in
Makki surahs.*

---

## 1. The question

The project's main question is: *How does the Qur'an use the natural world, and does that use
change across revelation?* The first half was explored in nine exploratory tests (D1–D9), which
used no revelation data at all. They found, for example, that nature words come in a near-fixed
order, and that nature verses lean toward "have you not …?" questions and verbs of seeing.

This report covers the second half. The traditional Makki/Madani classification is used as a
proxy for time: Makki surahs are associated with the period before the Hijra, Madani surahs with
the period after it. The study asks how the **text** differs between the two groups. It makes
no claim about the text's origin, and it does not date individual verses.

## 2. Data

| What | Source | Size |
|---|---|---|
| Qur'an text | Tanzil, Uthmani script (CC BY 3.0) | 6,236 verses, 77,881 words |
| Grammar of every word | Quranic Arabic Corpus, morphology v0.4 | one analysis per word |
| Nature words | Project lexicon, strict version: 147 concepts matched on root + lemma + part of speech | 3,099 mentions in 1,735 verses |
| Makki/Madani | Tanzil's table, citing al-Zanjānī | 86 Makki and 28 Madani surahs |

The nature lexicon covers astronomy (sky, sun, stars), earth science (earth, mountains, seas,
water), weather (rain, wind, clouds), plants, animals, the human body and the cycle of life and
death. Only the "strict" entries were used, which are decided from the Arabic morphology alone.
They do not depend on English glosses or on the pending human review.

## 3. Method: how we tried not to fool ourselves

Text data is easy to over-read. Given enough ways to slice it, some pattern always appears. The
study was designed to make that impossible here.

1. **Blind until the end.** No revelation period or order was joined to any nature data during
   the exploratory phase. The project rules forbid it, and the code checks it.
2. **Predictions frozen first.** The predictions, the exact definitions of every variable, the
   statistic, the correction for multiple tests and the decision rule were written in a
   pre-registration and committed (git commit `f6897f8`) before any analysis of the period data.
3. **Code tested on fake labels.** The analysis code was written and tested with 28 surahs
   chosen at random as "Madani". It could not open the real labels without an explicit switch.
   On fake labels it found nothing, as it should. On a planted fake effect it found that effect.
   The code was committed (`621c017`) before the real run.
4. **One run, committed unchanged.** The real analysis ran once. Its outputs were committed
   (`d06c996`) before any interpretation was written.

**The length trap.** Madani verses are much longer than Makki verses. Verse length alone
separates the two groups with an AUC of 0.89. A longer verse contains more of everything:
more nature words, more commands, more questions. So every comparison here is made **within
bands of equal verse length** (ten deciles), using the Cochran–Mantel–Haenszel common odds
ratio.

**The surah is the unit.** Makki/Madani is a label on whole surahs, not on verses. The p values
therefore come from shuffling the labels across the 114 surahs (keeping 28 Madani), 10,000 times.
The confidence intervals come from resampling whole surahs. Treating 6,236 verses as independent
would make the evidence look stronger than it is.

**The three predictions (directions fixed in advance):**

| | Prediction | Where the idea came from |
|---|---|---|
| C1 | Nature is mentioned more in Makki verses | Classical scholarship on Makki surahs |
| C2 | Nature verses are framed as rulings more often in Madani surahs | An exploratory clustering of nature verses, made without period data |
| C3 | Nature verses appeal to observation more often in Makki surahs | Exploratory test D9 (Finding 11), made without period data |

A **ruling frame** is a 2nd-person plural imperative ("you all, do …") or the address
*yā ayyuhā lladhīna āmanū* ("O you who believe"). An **appeal to observation** is a negated
question (*a-lam*, *a-fa-lā*, *a-laysa*: "have you not …?") or a verb of seeing or looking
(*raʾā*, *naẓara*, *abṣara*). Both are found from the grammar alone, with no reading of meaning.

## 4. Results

| Test | Verses (Madani) | Odds ratio, same length (95 % CI) | Holm-adjusted p | Verdict |
|---|---|---|---|---|
| C3 appeal to observation, nature verses | 1,735 (529) | **0.52** (0.34–0.76) | 0.008 | **Confirmed** |
| C2 ruling frame, nature verses | 1,735 (529) | **1.98** (1.38–2.97) | 0.030 | **Confirmed** |
| C1 verse mentions nature, all verses | 6,236 (1,623) | **0.78** (0.63–0.97) | 0.030 | **Confirmed** |

None of the three effects is in the "negligible" band (0.9–1.1) set in advance.

**C3: the argument from nature is a Makki form.** In the Makki surahs, the reader is pointed at
the world and asked to draw a conclusion. A typical Makki example (88:17) asks, in effect, "do
they not look at the camels, how they were created?", and goes on to the sky, the mountains and
the earth. In Madani surahs this form is half as common at the same verse length.

**C2: in Madani surahs, nature appears inside instruction.** Nature shows up as the material of
a ruling: what may be eaten, what to spend from, what is permitted on a journey. In 2:267 the
believers are told to spend from what they have earned and from what has been brought forth from
the earth. This prediction (P1 in the project's question list) had been written down weeks
before any period data was used.

**C1: more nature in Makki verses, but only at equal length.** See section 6.

## 5. Robustness

Every robustness check was also fixed in advance. None of them could overturn a verdict, but
they show how much the results depend on choices.

![Robustness](figures/fig2_robustness.png)

*Figure 2. The odds ratio under each pre-registered robustness check. The bar at the bottom is the
range when each surah in turn is left out (al-Baqara alone has 286 verses).*

* **C3 holds in every check**, including the strictest: comparing surahs rather than verses
  (stratified AUC 0.29, p = 0.007).
* **C2 holds in every verse-level check** (OR 1.8–2.4). At surah level it points the same way
  but is not significant (AUC 0.60, p = 0.16). With only 28 Madani surahs, that comparison has
  little power.
* **C1 is the most fragile.** It holds in the verse-level checks, but it is not significant
  without the verses whose only nature words are "sky" and "earth" (OR 0.82, p = 0.08), and not
  at surah level (AUC 0.52, p = 0.74).

## 6. Why the raw numbers can mislead

![Raw shares](figures/fig3_raw_shares.png)

*Figure 3. Raw shares, not matched for verse length.*

Counted naively, **33 % of Madani verses mention nature against 26 % of Makki verses**: the
opposite of C1. The reason is length. Madani verses are long and contain more of everything.
Compared at the same length, Makki verses are the ones more likely to mention nature. The same
effect hides C3: the raw gap (12 % vs 9 %) is small, but at equal length the odds are halved.
This is why the length control was written into the pre-registration rather than chosen later.

## 7. Secondary results

These were also pre-registered, with their own correction for multiple tests.

| Test | Result | Verdict |
|---|---|---|
| S1: within Makki surahs, nature fades along the traditional revelation order | The opposite: it **rises** (Spearman ρ = +0.28, p = 0.03 after correction). With Nöldeke's order: ρ = +0.10, not significant | **Reversed** |
| S2: oaths by nature ("by the sun …") are more frequent in Makki surahs | Makki 27 % of 109 oath objects; Madani **none** of 12. Too few for the test (p = 0.09 after correction) | Not confirmed |
| S3: the lean toward the imperfect near nature words is stronger in Makki surahs | The same in both (OR 1.17 vs 1.21) | Not confirmed |
| S4: the fixed order of nature pairs is the same in both periods | 83.6 % vs 84.0 % of pairs in their usual order; difference within ±0.05 | **Same (equivalent)** |

S1 is reported as reversed, not reworded as a success. It depends on which traditional order is
used, and the revelation order of individual surahs is contested, so it is a lead for further
work, not a finding about chronology. S4 matters for the earlier exploratory work: the fixed
order of nature words (sky before earth in 201 of 222 verses) is a property of the whole text,
not of one period.

## 8. What this does and does not show

**It shows** that the way the text uses nature differs systematically between the two
traditional groups of surahs, in a direction predicted in advance. Nature works as **evidence
to be looked at** in the Makki surahs, and as **part of the instruction of a community** in the
Madani surahs.

**It does not show:**
* when any verse was revealed. Makki/Madani is a traditional, surah-level label, and some
  verses inside a surah are traditionally said to come from the other period (a robustness
  check moved those verses; nothing changed);
* anything about the text's origin, or any "scientific" content of the verses. The project
  rules exclude such claims;
* the meaning of individual verses. Questions and rulings are found by grammatical form, not by
  reading. A form-based "question" may be rhetorical or genuine.

## 9. Limits

* **Surah-level power.** There are only 28 Madani surahs. C2 and C1 are verse-level results that
  the surah-level checks do not confirm.
* **Forms, not functions.** The measures are grammatical. A study of rhetorical function
  (warning, promise, argument, law), annotated by people, would test the same ideas more
  directly.
* **The lexicon.** Only the strict nature lexicon was used. Fifteen entries that need sense
  disambiguation (for example *ʿayn*: eye or spring) wait on a human review.
* **One classification.** Makki/Madani follows one traditional table (Tanzil, citing
  al-Zanjānī). Other tables differ for some surahs.

## 10. How to check this

Everything can be rerun from the repository; outputs are byte-identical on rerun.

```sh
./.venv/bin/python -m unittest discover -s tests            # 275 tests
./.venv/bin/python -m src.confirmatory.natural_world_period  # scrambled labels (safe default)
./.venv/bin/python -m src.report.period_report_figures       # the figures in this report
```

| Document | Contents |
|---|---|
| `docs/natural_world_preregistration.md` | The frozen pre-registration, deviations and full results |
| `results/confirmatory/natural_world_period/` | The committed outputs of the single real run |
| `docs/FINDINGS.md` | All findings, exploratory and confirmed, in plain language |
| `docs/nature_discovery.md` | The exploratory tests D1–D9 that motivated the predictions |

*All verse paraphrases are the author's own. Text: Tanzil (tanzil.net), CC BY 3.0. Morphology:
Quranic Arabic Corpus v0.4 (Kais Dukes).*
