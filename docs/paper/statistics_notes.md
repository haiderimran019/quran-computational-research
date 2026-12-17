# Statistics notes: how to explain and defend each test

Plain-language notes for the author of `paper/main.tex`. Each section says what the test does,
why we chose it, how to read our number, and how to answer the questions a reviewer is likely
to ask. Numbers are from the single pre-registered run (`results/confirmatory/natural_world_period/`).

---

## 1. The length problem (why everything is "within length deciles")

**What it is.** Madani verses are much longer than Makki verses. Length alone predicts the
label very well (AUC 0.89; 1.0 would be perfect, 0.5 a coin toss). A long verse contains more
words of every kind, so it is more likely to contain a nature word, a command or a question just
because it is long.

**What we do.** We sort all 6,236 verses into 10 groups (deciles) by word count, compare Makki
and Madani **only inside each group**, then combine the ten comparisons.

**How to say it:** "We only ever compare a Makki verse with Madani verses of about the same length."

**Reviewer question:** *Why deciles and not exact length?* Deciles were fixed in advance. Check
(b) uses exact word count instead, and every result is about the same (C1 0.75, C2 1.82, C3 0.52).

---

## 2. The odds ratio and Cochran–Mantel–Haenszel (CMH)

**Odds** are "how many have it for each one that doesn't." If 20 of 100 verses have a feature,
the odds are 20:80 = 0.25.

**Odds ratio (OR)** = odds in Madani ÷ odds in Makki.
* OR = 1: no difference.
* OR = 2: the odds are twice as high in Madani verses.
* OR = 0.5: half as high in Madani verses (twice as high in Makki).

**CMH** is the standard way (since 1959) to combine one odds ratio per group into one overall
odds ratio, giving more weight to groups with more data. It answers: "averaged over verses of
the same length, how different are the odds?"

**Our numbers:** C3 OR 0.52 = among nature verses of the same length, the odds of an appeal to
observation are about half as high in Madani verses. C2 OR 1.98 = the odds of a ruling frame are
about twice as high.

**Reviewer question:** *Why not logistic regression?* It would give almost the same number.
CMH was chosen because it is simple, makes no assumption about how length affects the outcome
(each decile has its own baseline), and is easy to explain and recompute by hand. A test in the
repository recomputes C1 with plain loops.

**Watch out:** an odds ratio is not a ratio of percentages. "Twice the odds" is not exactly
"twice as often", though for rare outcomes they are close. In the paper, "about twice as often"
is a rounded plain-language reading; if pressed, say "twice the odds".

---

## 3. The permutation test (where the p value comes from)

**The problem it solves.** Makki/Madani is a label on whole **surahs**, not on single verses.
Verses in the same surah are alike (same style, same topic). If we treated the 6,236 verses as
independent, the evidence would look much stronger than it is, like counting the same witness
many times.

**What we do.** Keep the data fixed and shuffle the labels between surahs: pick 28 surahs at
random and call them "Madani", recompute the odds ratio, repeat 10,000 times. This gives the range
of odds ratios that **chance alone** produces when labels mean nothing. The p value is the share
of shuffles that give a result at least as far from 1 as the real one (two-sided).

**How to say it:** "If the Makki/Madani labels were random, a difference this large would appear
in about 3 of 1,000 shuffles" (C3, unadjusted p = 0.003).

**Reviewer question:** *Why not a standard chi-square test?* It assumes independent verses, which
is false here. The permutation test makes no such assumption, and it uses the surah as the unit,
which is the unit the label applies to.

**Detail:** p = (hits + 1) / (10,000 + 1), so p can never be exactly 0. This is the usual,
slightly conservative convention.

---

## 4. The bootstrap confidence interval

**What it is.** A range that shows how much the odds ratio could move if we had a slightly
different set of surahs.

**What we do.** Draw surahs at random **with replacement** (some twice, some not at all), keeping
86 Makki and 28 Madani each time, and recompute the odds ratio. Repeat 2,000 times. The middle 95%
of those values is the 95% confidence interval.

**How to read ours:** C3 0.34–0.76: the whole range is below 1, so the direction is clear. C1
0.63–0.97: also below 1, but close to it, consistent with C1 being the weakest result.

**Reviewer question:** *Why resample surahs, not verses?* Same reason as the permutation test:
the surah is the unit of the label.

---

## 5. Holm correction (three tests, one error budget)

**The problem.** With three tests at the 5% level, the chance that at least one passes by luck is
higher than 5%.

**What Holm does.** Sort the p values from smallest to largest. Multiply the smallest by 3, the
next by 2, the last by 1, and never let a later one be smaller than an earlier one. A test passes
if its adjusted p is below 0.05. This keeps the overall chance of any false confirmation at or
below 5%.

**Ours:** raw p 0.0028, 0.0152, 0.0264 → adjusted 0.0084, 0.0304, 0.0304. All below 0.05.

**Reviewer question:** *Why not Bonferroni?* Holm gives the same guarantee and is never less
powerful. Bonferroni (multiply all by 3) would give 0.008, 0.046, 0.079, so C1 would fail. Say
this openly if asked: C1 passes under the pre-registered Holm rule, but it is the most fragile
result, which the paper already says.

---

## 6. "Negligible band" 0.9–1.1

Fixed in advance: an odds ratio between 0.9 and 1.1 would be called too small to matter, even if
significant. None of ours is in it (closest: C1 0.78). This guards against "significant but tiny".

---

## 7. The sensitivity checks (a)–(f)

These ask "does the result survive if we change a reasonable choice?" They were fixed in advance
and cannot change the verdicts.

| Check | Question it answers |
|---|---|
| (a) exceptions moved | Some verses inside a surah are traditionally said to come from the other period. Does moving them change anything? No. |
| (b) exact length | Are deciles too coarse? No. |
| (c) no narrative verses | Is it just stories (e.g. prophets' stories) behaving differently? No; C2 and C3 get stronger. |
| (d) leave one surah out | Is one surah (e.g. al-Baqara, 286 verses) carrying the result? No: the ranges stay on the same side of 1. |
| (e) not sky/earth only | Is it just the very common pair "the heavens and the earth"? C2 and C3 hold; C1 does not (p 0.08). |
| (f) surahs as units | Does it hold if each surah counts once? C3 yes; C1 and C2 no. |

### (f) the stratified AUC, in plain words
For each surah, compute the share of its verses with the outcome. Then ask: if I pick one Madani
surah and one Makki surah of similar average verse length (same third of the length range),
how often does the Madani one have the higher share? That probability is the AUC.
* 0.5: no difference.
* Above 0.5: Madani higher. Below 0.5: Makki higher.
* C3 AUC 0.29: the Madani surah has the higher appeal share only 29% of the time.

This is the strictest check because there are only 28 Madani surahs. Failing it (C1, C2) means
"not shown at surah level", not "shown to be false". Say so if asked.

---

## 8. The exploratory second classification (Nöldeke)

Same code and settings; only the labels change (24 Madani surahs). It was decided **after** the
real run, so it is exploratory and cannot change any verdict. All three effects keep their
direction and get a bit stronger. The point: the four surahs the two traditions disagree on
(13, 55, 76, 99) are not what drives the results.

**Reviewer question:** *Isn't running a second classification after seeing the results
"p-hacking"?* No: it was not used to rescue anything (all three were already confirmed), it uses
no new choices, and it is labelled exploratory. Had it disagreed, we would have reported that.

---

## 9. Secondary tests

* **S1, Spearman correlation (ρ).** A rank correlation: do surahs later in the traditional order
  have higher or lower (length-adjusted) nature shares? ρ runs from −1 to +1; ours +0.28 means
  a mild **rise**, the opposite of the prediction, so it is reported as "reversed". With
  Nöldeke's order it is +0.10 and not significant. Say: "a lead, not a finding, because surah
  order is contested."
* **S2, difference in shares.** Too few Madani oaths (12) for a clear test.
* **S3, difference of log odds ratios.** Compares one odds ratio between periods. No difference.
* **S4, equivalence test.** Normal tests ask "is there a difference?"; an equivalence test asks
  "is the difference small enough to call them the same?". We fixed "small enough" as ±0.10
  (10 percentage points) in advance. The 90% interval for the difference (−0.05 to +0.05) lies
  inside ±0.10, so the periods are "the same" for this purpose. A 90% interval is the convention
  for equivalence tests (it matches two one-sided 5% tests).

---

## 10. Questions about the pre-registration itself

* *Was it really frozen before the run?* It was frozen in a git commit (f6897f8, 18:12), the code
  was tested on scrambled labels (621c017, 18:37), and the real run was committed unchanged
  (d06c996, 18:53), all on 2026-12-16. Say plainly: git timestamps are recorded by our own tools
  and are not independent proof; it was not on OSF. The full commit history will be released.
* *Were the hypotheses influenced by the period data?* The exploratory tests that suggested C2 and
  C3 used no period labels (a project rule, checked by a test that fails if the confirmatory code
  reads the revelation files outside the one allowed function).
* *Why only three primary tests?* Fewer tests keep the correction mild and the claims focused.
