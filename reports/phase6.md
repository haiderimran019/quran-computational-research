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
matches with a separate key (S3), 84 school and method tags (S4), 60 Urdu words (S5). Nobody has filled them in yet.

## Could misrepresent the Qur'an, tafsir or hadith

* **S3** is the sensitive one. Never quote it without the "does not support" line.
* **S4** must not be read as ranking schools. Tags were typed by the assistant.
* **S1** counts names. It does not say modern scholars left tradition.
* Hadith links were not used in any test.
