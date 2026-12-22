# Phase 6: the five studies, run once each

Plans were committed first (83de009), then the code, then the results. Planned changes are dated inside each plan.
**Score: four predictions not supported, one supported in a limited sense.** No study found something new about the
Qur'an itself.

| Study | Main result | Raw p | Holm p | Verdict |
|---|---|---|---|---|
| S1 Did science replace early authorities? | difference -0.03 (95 % interval -0.12 to 0.07) | 0.66 | 1.00 | **Not supported** |
| S2 Do rulings use less ambiguous roots? | -0.024 (-0.045 to -0.006) | 0.037 | 0.15 | **Not robust** |
| S3 Does "scientific matching" work on poetry too? | ratio 1.08, inside the planned +-25 % | 0.0003 (equivalence) | 0.001 | **Supported, weaker than it looks** |
| S4 Is nature common ground for Sunni and Shii tafsir? | -0.0004 (-0.0015 to 0.0007) | 0.45 | 1.00 | **Not supported** |
| S5 Are disputed words kept in Arabic by Urdu translators? | rho 0.11 (-0.07 to 0.28) | 0.22 | 0.66 | **Not supported** |

## S1: science was added, not swapped in (as far as we can see)

![S1](../results/kg/S1/figure.png)

Modern tafsirs name early authorities at nature verses about as much as older ones do, relative to the rest of the same
book. All four robustness checks agree. A drop bigger than about 11 % is unlikely.

**The weak point is the premise.** We searched for 16 modern science terms. Only 3 modern works use them 20 times or more, and al-Sharawi alone
gives 446 of the 535 hits. So most modern works here barely use such words, or use words we did not list. Only 10
modern works were usable. al-Manar was left out because it covers too few verses.
The name عطاء also means "gift", so a few hits are false (see the check sheet).

## S2: it depends which scholar counts

![S2](../results/kg/S2/figure.png)

With Ibn Faris' counts, ruling verses use slightly fewer many-meaning roots, as predicted. With Ibn al-Jawzi's list
the direction flips, and it also flips for al-Sabuni's legal verses (only 39 usable, too few to judge). After
correcting for five tests the main result is not significant. **Do not cite it.** This is the "one lucky source" trap the
plan was meant to catch.

## S3: flexible matching cannot tell real facts from nonsense

![S3](../results/kg/S3/figure.png)

If you may pick any meaning a dictionary mentions, about 47 % of 10-word stretches of the Qur'an "contain" one of 24
science facts. So do 45 % of stretches of pre-Islamic poetry. **Scrambled facts such as cloud + blood match just as often** (45 % and 46 %).

What this supports: *a method this loose finds "facts" everywhere, so its hits are not evidence.*
What it does **not** support: "the Qur'an and poetry are the same", or anything about revelation.

Checks made **after** seeing the result (`results/kg/S3/posthoc.json`):
* With scholars' root annotation instead of our root finder, the Qur'an gives 40 % for real and 40 % for scrambled facts.
  So root errors are not the cause.
* **The Qur'an-poetry comparison is insensitive.** We planted extra true facts in 10 % of Qur'an units and the test still said
  "equivalent". The +-25 % margin was too wide. Treat "equivalent" as weak.
* With a stricter matcher (first 12 words of the dictionary article) hits almost vanish (0.3 % and 0.8 %) and the
  comparison is inconclusive.
* The 95 % interval of the main ratio (1.04 to 1.11) leaves out "exactly equal". With al-Khalil's dictionary the sign flips (0.93).
* Our matcher is cruder than a human writer, who reads the whole verse. The assistant wrote the fact list.

## S4: no special common ground

![S4](../results/kg/S4/figure.png)

59 Sunni and 8 Shii works. The usual extra distance between the schools is 0.0074. At nature verses it changes by
-0.0004, about 5 % of that, and the interval includes zero. The ruling-verse control shows nothing either.
This measures shared wording in the first 300 words of each comment, not shared belief. Eight Shii works is a small number.

## S5: keeping the Arabic word is not about ambiguity

![S5](../results/kg/S5/figure.png)

Urdu translators keep the Arabic root in the verse about 23 points more often than chance, but not more for roots with many listed
meanings. No single translator shows it; Persian does not either. The detector was right in 50 of 50 cases read by the
assistant and found nothing in Hindi script, as it should. Only 119 roots qualified, so a small effect could be missed.

## For people to check

Sheets are in [docs/review/kg](../docs/review/kg/): 60 authority names (S1), 60 ruling/nature verses (S2), 80 flexible
matches with a separate key (S3), 84 school and method tags (S4), 60 Urdu words (S5).

**First reading** (done inside the project, not independent; `src/kg/studies/sheet_scores.py`):

| Sheet | Result |
|---|---|
| S1 names | 57 of 60 right. Three wrong: Ata b. al-Saib, the Sufi Ibn Ata, and a man called al-Dahhak in a story |
| S2 ruling label | Only **10 of 30** verses the program calls "ruling" give a specific ruling; 3 of 30 others do too |
| S2 nature label | Only **14 of 30** verses the program calls "nature" are about nature; 0 of 30 others |
| S3 matches | Both roots right in 38 of 80. The text really says the claimed fact in **1 of 80** |
| S4 tags | School: 83 right, 1 unsure. Method: 77 right, 7 unsure. Needs a scholar |
| S5 Urdu words | 59 of 60 right |

**What this changes.** The ruling label marks any plural command or "O you who believe"; the nature label marks any
nature word. Both are broad stand-ins. They blur S2, and the nature label also blurs S1 and S4, so a real effect
could be hidden. Those "not supported" results are therefore weaker evidence of "no effect" than they look. The results
themselves are unchanged: we did not rerun anything with new labels, because the results were already known.

## L1: how far off are the old labels?

300 verses were graded with the written rules in [prereg/L1_labels.md](../prereg/L1_labels.md), and the grades were saved before the old
labels were opened. **Provisional:** one reading by the project itself, because no independent readers were available.

| Old label | Verses with it that deserve it (grade 2) | Deserving verses it finds |
|---|---|---|
| Ruling | 28 % (95 % interval 21-36 %) | 49 % (33-76 %) |
| Nature | 13 % (6-20 %) | 66 % (38-100 %) |

Most verses with the nature label only mention a natural thing in passing, or speak of the hereafter. The intervals cover
sampling only, not mistakes in the reading. Nature looks worse than in the first reading (14 of 30) partly because the rule is now stricter.
**So S1, S2 and S4 did not really test "nature verses" or "ruling verses"; they tested verses with certain words or verb forms.**
Describe them that way. Figures: `results/kg/L1/old_labels.json`.

## Could misrepresent the Qur'an, tafsir or hadith

* **S3** is the sensitive one. Never quote it without the "does not support" line.
* **S4** must not be read as ranking schools. Tags were typed by the assistant.
* **S1** counts names. It does not say modern scholars left tradition.
* Hadith links were not used in any test.
