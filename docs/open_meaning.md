# D10: Meaning as a spread of readings (tafsir layer)

**Outcome: no supported result, and two planned tests withdrawn as biased.** See *Results*. The
question was then asked in a better way in [citation_network.md](citation_network.md) (D11).

**Status:** exploratory. The specification below was written before any code for it was run. Only
the wording and coverage of the sources had been inspected (how often phrases such as "it is also
said" occur), not their relation to any predictor. It was not committed to git before the run, so
unlike D8 and D9 the order cannot be proven from the history; treat it as planned, not registered.

## The idea

Earlier steps asked what the text says. This one asks **how many ways it has been heard**. A verse
is not given one meaning here. It gets a spread: the alternatives a commentary itself records, and
the distance between independent translators. Then two questions:

1. What kind of verse is *open* (many readings) or *closed* (one reading)?
2. The classical principle *tafsīr al-Qurʾān bi-l-Qurʾān* says the Qur'an explains itself. Can that
   be measured? When commentators add words that are not in a verse, are those words found in the
   verse's closest parallel elsewhere in the Qur'an?

## Sources

| Layer | Source | Use |
|---|---|---|
| Arabic roots | QAC v0.4 word table | finding parallels, rarity |
| Translations | Yusuf Ali, Pickthall, Arberry, Tahir-ul-Qadri, "quran_dataset" | spread of renderings |
| Tanwīr al-Miqbās (attributed to Ibn ʿAbbās; attribution judged weak) | English, per ayah | recorded alternatives; added words |
| Tafsīr al-Jalālayn | English, per ayah | second commentary, for replication |
| al-Qushayrī, al-Kāshānī (Sufi) | English, partial | reading notes only, no test |

No revelation period or order is read.

## Measures (fixed)

* **Recorded alternative (O1):** the Tanwīr entry contains "it is said" or "it is also said", not
  followed by "to", "unto" or "about" (those report speech, not a reading).
* **Translation spread (O2):** 1 minus the mean pairwise TF-IDF cosine of the five translations,
  brackets removed, English stop words and archaic pronouns dropped, words stemmed.
* **Rare root:** the ayah has a root found in at most 5 ayahs.
* **Parallel:** the ayah in *another surah* with the highest cosine over IDF-weighted roots; at
  least 2 shared roots and cosine at least 0.30; both ayahs have at least 3 roots.
* **Added words:** stemmed content words in the commentary entry found in none of the five
  translations of that ayah.
* **Supply score:** the IDF-weighted share of the added words found in a given ayah's Pickthall or
  Arberry translation (the two most literal, with fewest inserted glosses).
* **Control:** the mean supply score of up to 20 random ayahs from the parallel's own surah and
  length decile.
* **Strict version (primary):** a commentator may only swap in a synonym for a root both verses
  share. So every added word associated with a shared root (lift at least 2 in the translations of
  ayahs holding that root, at least 2 ayahs) is removed first.

## Planned tests

| ID | Prediction | Test |
|---|---|---|
| H16 | Where the commentary records alternatives, translators also differ more | stratified mean difference in O2, surah x length decile, labels shuffled within stratum, two-sided |
| H17 | Verses with a rare root more often have a recorded alternative | CMH odds ratio, same strata and shuffle |
| H18 | Nature verses differ in openness (no direction predicted) | CMH odds ratio, O1 on strict nature mention |
| H19 | The parallel supplies the added words better than its control (strict) | mean difference, sign flip by surah, surah bootstrap CI |
| H20 | The parallel helps more for open verses (O1) than closed ones | difference in strict gain, surah x length strata, shuffle |

Benjamini-Hochberg over the five. **Replication:** H19 repeated with al-Jalālayn. **Sensitivity:**
H16-H18 with exact-length strata; H18 without sky/earth-only ayahs; H19 without near-duplicate
parallels (cosine at least 0.8).

## What it could not mean

* Openness is a property of *these readers*, not of God's intent or of the truth of a reading.
* Commentators knew the whole Qur'an by heart and used it on purpose. A positive H19 shows that the
  method is visible and measurable, not that a reading is right.
* This does not issue new religious interpretations. The reading notes set existing readings side
  by side.

## Amendment 1 (written after the first run, before the corrected test was run)

The first run gave H19 *reversed* (gain -0.0064). Suspected cause: the synonym filter learns which
English words go with a shared root from ayahs that include the parallel itself, so it deletes the
parallel's words preferentially. If so, the planned H19 and H20 cannot be interpreted. The check
and the replacement below are **post hoc**, and are labelled so.

* **Placebo:** rerun the score with each ayah's commentary replaced by that of random ayahs from
  other surahs in the same length decile. An unbiased score gives a placebo gain near zero.
* **Corrected score (per-word hit rate):** each word of a candidate ayah's literal translation is
  attributed to the root of that ayah it is most associated with. Words attributed to a root shared
  with the verse, and words already in the verse's own translations, are dropped. The score is the
  IDF-weighted share of the *remaining words of the candidate* that the commentary added. Parallel
  and control go through the same steps and the score is per word, so neither is favoured for size.
* **H19c:** gain (parallel minus control) with the real commentary minus the same gain with the
  placebo commentary. **H19n (stricter):** the same, with the placebo drawn from the verse's own
  neighbours (1 to 5 ayahs away): does the parallel explain *this* verse, or only its passage?
* **H20c:** is the H19c gain larger for open verses?
* Each is repeated with al-Jalālayn, and without near-duplicates. Holm correction over the three.
* **Reliability of the openness measures:** the correlation of translation spread between disjoint
  translator pairs, and the agreement of alternatives recorded in the Tanwīr and al-Jalālayn. A null
  H16 means little if the measures are unreliable.

## Results

Builder `src/exploratory/open_meaning.py`; outputs in `results/exploratory/open_meaning/`.

| Test | Estimate (95 % CI) | p (adjusted) | Verdict |
|---|---|---|---|
| H16 alternatives vs translator spread | +0.006 (-0.004 to 0.016) | 0.29 | not supported |
| H17 rare root | OR 1.14 (0.97-1.35) | 0.19 | not supported |
| H18 nature | OR 1.16 (0.98-1.36) | 0.17 | not supported |
| H19 parallel supplies added words | -0.0064 | 0.0005 | **withdrawn: biased score** |
| H20 more so for open verses | +0.002 | 0.29 | **withdrawn: same score** |
| H19c corrected, vs other surahs' commentary | +0.0025 (-0.002 to 0.007) | 0.56 | not supported |
| H19n corrected, vs neighbours' commentary | +0.0001 (-0.003 to 0.003) | 0.96 | not supported |
| H20c corrected | +0.009 (-0.005 to 0.023) | 0.45 | not supported |

**Why H19 was withdrawn.** With unrelated commentary the planned score is just as negative
(-0.0090). The sign comes from the synonym filter, not from the text.

**The corrected score is not neutral either.** Its placebo gain is +0.017, not zero as hoped, which
is why the test is the difference from the placebo. al-Jalalayn gives no support (H19c -0.002,
H19n -0.005).

**How far to trust the nulls.** Translator spread is only weakly repeatable (rank correlation
0.26-0.30 between disjoint translator pairs), so H16 is a weak test. Verses where al-Jalalayn
records an alternative are more often open in the Tanwir too (OR 1.68, p = 0.03, uncorrected), so
"openness" has some shared reality. Word overlap may simply be too blunt an instrument.
