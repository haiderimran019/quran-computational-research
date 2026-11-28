# Oath detector (build A2)

**Status: EXPLORATORY (not pre-registered).** These are rule-based counts. They are not findings.
They make no claim about origin, miracles or numerical meaning.

**Serves:** Q7 (oaths by natural phenomena). Also Q8, because an oath series is an ordered
sequence of sworn-by objects. `oath_series.csv` (`surah`, `ayah_start`) tells the passage
segmentation (A3) where a passage may start.

**Builder:** `src/exploratory/oath_detector.py`.
Run: `.venv/bin/python -W ignore -m src.exploratory.oath_detector`.
Tests: `.venv/bin/python -m unittest tests.test_oath_detector -v`.

## Why

QAC v0.4 tags only the first oath *wāw* of a series as `w:P`. At 91:1 *wa-sh-shams* is `w:P`,
but 91:2 *wa-l-qamar* is `w:CONJ`. Some openers (51:1, 52:1) are not tagged at all. So QAC alone
undercounts oath objects.

## Inputs

* `data/processed/morphology_word_dataset.csv`: QAC v0.4 analysis per word, with the Tanzil
  Uthmani word form (`original_word`). The surah-initial basmala (positions 1-4 of ayah 1) has no
  analysis and is skipped. Word positions keep the Tanzil numbering, so the basmala still counts.
* `data/reference/nature_science_lexicon_v1.csv`: only to flag nature objects. Entries that depend
  on glosses are dropped (strict match on root + lemma + POS, via `lexicon_token_mask`).
* No dating data is read. No atlas columns, no access-limited data, no glosses, no tafsir.

## Rules

All rules work on the QAC analysis. Key terms:

* **genitive nominal:** a stem with POS `N`, `PN` or `ADJ` and case `GEN`.
* **joined object:** a word with a *wa-* or *fa-* prefix (not circumstantial `w:CIRC`). After
  that prefix only *al-* is allowed. The stem must be one of: a genitive nominal; the relative
  *mā* (`REL`, lemma `maA`); or a demonstrative followed by a genitive noun (95:3
  *wa-hādhā l-balad*). Definite and indefinite nouns both count (52:2 *wa-kitābin*).
* **answer (jawāb) marker on an ayah's first word:** *inna/innamā* (lemma `<in~`, `<in~amaA`),
  emphatic *la-* (`l:EMPH`), *qad*, or negative *mā* / *in*.

### Openers

| Opener | Rule | `oath_type` |
|---|---|---|
| QAC `w:P` | any word tagged `w:P`. The type depends on the object: *rabb* gives `rabb`, *Allāh* gives `waw_allah`, a word right after *kallā* gives `kalla_waw`, anything else gives `waw_series` | as stated |
| *ta-llāhi* | prefix `ta+` on *Allāh* | `ta_allah` |
| oath by the Lord | *wa-* + *rabb* + a pronoun suffix, either right after an answer or negation particle (*balā*, *ī*, *lā*) or as the ayah-initial *fa-wa-rabbi* | `rabb` |
| *la-ʿamru* | emphatic *la-* on lemma `Eamor` | `amr` |
| *lā uqsimu* | verb `>aqosamu` in 1S, right after *lā* (with or without *wa-/fa-*). The object is the next word if it carries *bi-* | `la_uqsimu` |
| reported oath verbs | the verbs *aqsama*, *qāsama* and *taqāsama* (form IV, III, VI of root qsm), and *ḥalafa*. The object is the first *bi-* + nominal within 3 words. If there is none, the series has 0 objects | `human_aqsama`, `human_halafa` |
| (b) surah-opening oath | the first word of a surah that is not a disconnected letter carries *wa-* and is a genitive nominal. That word is in ayah 1, or in ayah 2 if ayah 1 is only letters. Nothing comes before it to be joined to, so it must be an oath | `waw_series` |
| (c) re-opened oath | an ayah-initial *wa-/fa-* + genitive common noun (`N`/`ADJ`). It must come 1–5 ayahs after the last object of an earlier series in the same surah, the previous ayah must not end in a genitive, and the ayah must have no `w:P` | `waw_series` |

### Continuation across ayahs (types `waw_series`, `kalla_waw`, `la_uqsimu`)

* The next ayah continues the series if its first word is a joined object. For `la_uqsimu`, a
  next ayah that opens with *(wa-)lā uqsimu bi-* also continues it (75:2).
* An ayah with no object is a gap. Up to `MAX_GAP = 2` gaps in a row are allowed, but only if
  the gap ayah does not open with an answer marker. Gaps are descriptions, not objects, for
  example 52:3 *fī raqqin manshūr*, 81:16 *al-jawāri l-kunnas*, 90:2 *wa-anta ḥillun*.
* The series stops at an ayah that opens with an answer marker, or after more than 2 gaps.
* `ayah_end` is the last ayah that holds an object. So 100:4–5 (*fa-* + verb) are not objects,
  and the series 100:1–3 ends at 3.

### Objects inside one ayah (`object_role`)

* `primary`: the first object of an ayah (the opener's object, a continuation, or the *bi-*
  object).
* `attached`: a chain of *wa-* joined objects right after an object in the same ayah. Examples:
  91:1 *wa-ḍuḥāhā*, 91:5 *wa-mā banāhā*, 95:1 *wa-z-zaytūn*. The chain breaks at any word that is
  not a joined object. So 51:23 *wa-l-arḍ* (inside the construct *rabbi s-samāʾi wa-l-arḍ*) is
  not an object, and 92:3 *wa-l-unthā* (accusative) is not one either.
* `object_lemma` / `object_root` come from the head word. A demonstrative passes the head to
  the next noun (`object_head_position`).

### Speaker (heuristic; `speaker_rule` in `oath_series.csv`)

The rules are applied in this order:

1. Reported oath verbs (*aqsama*, *ḥalafa*, …) are always `human`: the verb is in the 2nd or
   3rd person.
2. *wa-rabbī* / *wa-rabbinā* ("my/our Lord") is `human`.
3. If a speech verb (lemma *qāla*, including the command *qul*) comes earlier in the same ayah,
   the speaker is `human`.
4. If the previous ayah has a speech verb: the speaker is `human` when the oath ayah has a
   1st-person verb or suffix (not counting the oath verb itself). Otherwise it is `unclear`.
5. Otherwise the speaker is `divine`.

`human` means a created speaker who is not God. One case, 7:21, is Iblis.

### Answer (jawāb) heuristic

* **Same ayah:**
  * A negation within 2 words after the last object counts as the answer. This check is skipped
    when that object is relative *mā*.
  * Otherwise the first *inna*, emphatic *la-* or *qad* later in the ayah counts.
  * For an oath verb with no object, only the 2 words after the verb are searched.
* **Later ayahs** (cross-ayah types only): the first word of each of the next 3 ayahs is
  checked for an answer marker.

### QAC disagreements

`oath_qac_disagreements.csv` lists every word where the two disagree. That means every detected
object carried by *wa-* or *fa-* that QAC does not tag `w:P`, plus every QAC `w:P` word that the
detector misses. *bi-*, *ta-* and *la-* objects are left out, because `w:P` cannot apply to them.

## Outputs (`results/exploratory/oaths/`, each with a manifest)

| File | Rows | Content |
|---|---|---|
| `oath_objects.csv` | 121 | one row per sworn-by object |
| `oath_series.csv` | 77 | one row per series or oath act |
| `oath_qac_disagreements.csv` | 61 | detector vs QAC `w:P` |
| `oath_counts.csv` | 50 | every count below |
| `oath_series_ai_check.csv` | 77 | hand check of every series (input made by hand; the builder only validates it and writes its manifest) |

## Numbers (from `oath_counts.csv`)

**Totals:** 77 series, 121 objects. Of the objects, 110 are primary and 11 are attached.
12 series (all reported oath verbs) have no object.

| `oath_type` | series | objects |
|---|---|---|
| waw_series | 23 | 68 |
| la_uqsimu | 7 | 16 |
| kalla_waw | 1 | 3 |
| rabb | 9 | 9 |
| ta_allah | 9 | 9 |
| waw_allah | 1 | 1 |
| amr | 1 | 1 |
| human_aqsama | 14 | 8 |
| human_halafa | 12 | 6 |

| speaker (heuristic) | series | objects |
|---|---|---|
| divine | 36 | 90 |
| human | 39 | 27 |
| unclear | 2 (15:72, 74:32) | 4 |

**Nature objects:** 29 objects match the strict nature lexicon. 27 of them are in the divine
voice and 2 are in the unclear 74:32. All 29 are in the cross-ayah types, which hold 87 objects
in total. *Layl* (night) is the most common, with 8.

**QAC:** 28 `w:P` tokens, and every one is detected.

**Disagreements:** 61 in total, all of the kind "detector says oath, QAC not `w:P`".

| reason | n | examples |
|---|---|---|
| series_continuation_waw_tagged_conj | 32 | 91:2–7, 52:2 |
| series_continuation_fa_no_fa_oath_tag | 12 | 37:2–3, 51:2–4, 77:2, 100:2–3 (QAC has no *fa-* oath tag) |
| attached_object_waw_conj | 11 | 91:1 *wa-ḍuḥāhā* |
| rabb_oath_untagged | 3 | 10:53, 34:3, 46:34 |
| surah_opening_oath_untagged | 2 | 51:1, 52:1 |
| reopened_oath_untagged | 1 | 51:7 |
| qac_wP_not_detected | 0 | none |

**Answer marker:** found for 60 of the 77 series.

**Sensitivity:**

* `MAX_GAP` = 1, 2 or 3 gives the same 77 series and 121 objects.
* `MAX_GAP` = 0 gives 78 series and 115 objects. It loses 52:4–6, 81:17 and 90:3, and 81:18
  becomes a separate re-opened series.
* `MAX_GAP` = 4 adds 89:9–10. Those are false objects (*wa-thamūda* begins a narrative list).
* The re-open window finds only 51:7 for any window from 3 to 10.

## Hand check (`oath_series_ai_check.csv`)

An AI reader read the Arabic of all 77 series.

* **`ai_ok`:** True for 75 series, False for 2. The 2 False rows are 5:89 (*idhā ḥalaftum*,
  which mentions swearing inside a ruling) and 24:53 *lā tuqsimū* (which forbids swearing).
  Neither is an oath act.
* **Speaker:** 74 yes, 2 no, 1 uncertain.
  * 7:21: the swearer is Iblis, so the label "human" is wrong.
  * 74:32: the reader takes it as the divine voice, but the rule left it unclear.
  * 15:72: who speaks is read differently, so it is marked uncertain.
* **Answer:** 64 yes, 5 no, 5 uncertain, 1 partly, 2 n/a.
  * 56:75 points to the remark in 56:76. The answer is in 56:77.
  * 12:85: the negation is elided, so there is no marker to find.
  * 14:44 and 16:38: the content starts outside the 2-word window.
  * 9:95: the marker found is not the content.

## Limitations

* Everything rests on QAC's case and POS tags. A wrong tag changes the result. For example,
  QAC gives *rabb* the nominative at 10:53 and 34:3; the rabb rule does not need the case.
* The re-open rule (c) is tuned on few cases and finds one (51:7). Its behaviour on other texts
  is unknown.
* Some oaths are not detected:
  * oaths by *bi-* without a verb (for example 38:82 *fa-bi-ʿizzatika*);
  * the disputed oath reading of 43:88 *wa-qīlihi*;
  * *īlāʾ* verbs (2:226 *yuʾlūna*, 24:22 *yaʾtali*).
* Speaker is a heuristic on verb person and nearby speech verbs. It does not resolve who speaks
  in a quotation that started several ayahs earlier.
* The answer search is a heuristic. Where the answer is unstated or debated (38:1, 50:1, 79:1,
  85:1, 89:1), the output only shows whether a marker was found.
* The nature flag checks only the object head. "Stars" in 56:75 *bi-mawāqiʿi n-nujūm* sits in
  the genitive and is not flagged. *ḍuḥā*, *ṣubḥ* and *ʿaṣr* are not in the strict lexicon.
* QAC's own reading of later wāws as conjunctions is a defensible grammatical analysis. A
  disagreement means the word belongs to the series, not that QAC is wrong.

## Needs human review

1. The 61 disagreements in `oath_qac_disagreements.csv`: accept or reject each one.
2. The speaker of 15:72 and 74:32 (unclear), and of 7:21 (Iblis). Decide whether "human" should
   become "non-divine".
3. Whether mentions of swearing (5:89, 24:53 *lā tuqsimū*) should stay as series.
4. The answer ayah where the AI check says no or uncertain.
5. Whether the stop rule (`MAX_GAP = 2`, answer markers) and the re-open rule are acceptable.
