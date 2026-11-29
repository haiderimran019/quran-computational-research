# AI gloss labels for the blind review sheet

> **Do not open this file, or `gloss_ai_labels.csv`, until you have finished labelling
> `gloss_disambiguation_review.csv` and `human_check_sample.csv`.** The tables below show the AI
> labels per lemma group. Seeing them first would anchor your own labels.

**Status:** EXPLORATORY (not pre-registered). AI annotation, not a human or lexicographic judgement.

## What it serves

The gloss review unblocks Step 8 (the revised lexicon) and Step 9 (the strict mention table).
These are the foundation for all nine questions, Q1 to Q9, in `docs/research_questions.md`.
Most directly, it serves:

* **Q8** (paired phenomena): build B9 rebuilds the gloss-based nature outputs once the gloss
  rules are replaced.
* **Q5** (nature in argument): the *ẓulumāt* split into physical and figurative darkness.

The AI labels do not replace the human labels. They give a second annotator. After you finish,
agreement is measured: human vs AI, and human vs the blind key.

## Files

| File | What it is | Builder |
|---|---|---|
| `docs/review/gloss_ai_labels.csv` | One AI label per row of the review sheet (281 rows) | `src/review/assemble_ai_gloss_labels.py` |
| `docs/review/human_check_sample.csv` | Blind subset for a human to label (98 rows) | `src/review/build_human_check_sample.py` |
| `*.manifest.json` | Inputs, hashes, column descriptions, parameters | same |

Columns of `gloss_ai_labels.csv`: `review_id`, `ai_label` (an option letter or `ambiguous`),
`ai_confidence` (high, medium or low), `ai_rationale` (a short reason in the model's own words),
`annotation_source` (always `llm:claude-opus-5-5`).

## Method

* **Model:** `claude-opus-5-5`, run as three separate annotator agents.
* **Split:** each agent got whole lemma groups. Part 1: *zawj*, *mūsiʿ*, *ḥājiz* (79 rows).
  Part 2: *ʿayn*, *lisān*, *ḥusbān*, *waraq* (88 rows). Part 3: *ẓulumāt*, *ẓill*, *ṭayr*,
  *ʿaẓm/ʿaẓīm*, *ḥabb*, *wādī*, *sabḥ* (114 rows).
* **Prompt, in short:** read the Arabic ayah and the context window. Pick one letter from that
  row's `options`, or `ambiguous` if the text supports more than one option. Give a confidence
  and a one-line reason. Do not quote any third-party text.
* **Inputs the agents could use:** only the public columns of `gloss_disambiguation_review.csv`
  (`review_id`, `lemma_group`, location, `surface_form`, `root`, `lemma`, `part_of_speech`,
  `options`, `context`, `ayah_arabic`).
* **Forbidden sources:** the reviewer's `my_label` and `notes` columns; the blind key and
  anything under `data/restricted/`; the English word-by-word glosses and the files that hold
  them (`nature_word_matches.csv`, `word_semantic_domains.csv`); revelation period and order.
* **Tafsir:** parts 1 and 3 checked some hard cases against Tafsir al-Jalalayn. It is cited only
  by reference ("cf. Jalalayn ad loc."), never quoted. 12 of 281 rationales carry such a
  reference. Part 2 used no tafsir.
* **Assembly:** the three part files were merged once and sorted by `review_id`. Their content was
  kept exactly; only `annotation_source` was added. A check confirmed that every `review_id` of
  the sheet appears exactly once and every label is one of that row's option letters or
  `ambiguous`. The part files' SHA-256 hashes are in the manifest. The assembler refuses to
  overwrite `gloss_ai_labels.csv` unless `--force` is given.

## Label distribution (all 281 rows)

Totals: A = 152, B = 109, C = 17, ambiguous = 3.

| lemma_group | Rows | A | B | C | ambiguous | high | medium |
|---|---|---|---|---|---|---|---|
| `EZm EaZom\|EaZiym` (bone / great) | 18 | 15 | 3 | 0 | 0 | 18 | 0 |
| `Eyn Eayon` (spring / eye / other) | 57 | 21 | 22 | 14 | 0 | 45 | 12 |
| `Hbb Hab~\|Hab~ap` (grain) | 12 | 12 | 0 | 0 | 0 | 10 | 2 |
| `Hjz HaAjiz` (barrier) | 1 | 1 | 0 | 0 | 0 | 1 | 0 |
| `Hsb HusobaAn` (reckoning / calamity) | 3 | 2 | 1 | 0 | 0 | 3 | 0 |
| `Tyr Tayor\|yaTiyru` (bird) | 20 | 20 | 0 | 0 | 0 | 20 | 0 |
| `Zll ...` (shade / canopy / other) | 24 | 17 | 6 | 1 | 0 | 17 | 7 |
| `Zlm ...` (darkness physical / figurative) | 26 | 13 | 12 | 0 | 1 | 19 | 7 |
| `lsn lisaAn` (tongue / language / other) | 25 | 13 | 10 | 2 | 0 | 12 | 13 |
| `sbH yasobaHu\|saboH` (swimming / other) | 4 | 3 | 1 | 0 | 0 | 3 | 1 |
| `wdy ...` (valley / other) | 10 | 9 | 1 | 0 | 0 | 9 | 1 |
| `wrq waraq\|waraqap` (leaf) | 3 | 3 | 0 | 0 | 0 | 3 | 0 |
| `wsE muwsiE` (expander / wealthy / other) | 2 | 0 | 1 | 0 | 1 | 1 | 1 |
| `zwj zawoj` (pair-kind / spouse / other) | 76 | 23 | 52 | 0 | 1 | 68 | 8 |

Confidence: high = 229, medium = 52, low = 0. All 3 `ambiguous` rows are medium confidence.

## The human check sample

`human_check_sample.csv` has 98 rows. The rule:

1. every row with confidence low or medium (52 rows; this includes the 3 ambiguous rows);
2. every `ambiguous` row (already inside rule 1 here);
3. 20% of the other 229 rows (high confidence, not ambiguous), rounded half up: 45.8 → 46 rows.
   The draw ranks those rows by SHA-256 of `"20261128:<review_id>"` and takes the first 46. This
   is fixed and needs no random-number library. (For a whole number of rows, 20% never ends in
   exactly .5, so the half-up rule never decides a tie here.)

Sample by group (always included + drawn from high): *ʿayn* 12 + 8, *zawj* 8 + 17, *lisān*
13 + 2, *ẓill* 7 + 2, *ẓulumāt* 7 + 4, *ṭayr* 0 + 7, *ʿaẓm* 0 + 3, *ḥabb* 2 + 2, *wādī* 1 + 1,
*sabḥ* 1 + 0, *mūsiʿ* 1 + 0. *ḥājiz*, *ḥusbān* and *waraq* have no rows in the sample. By AI label,
the sample holds A = 53, B = 38, C = 4, ambiguous = 3.

The sample is blind. It has the same public columns as the main sheet (minus `root`, `lemma` and
`part_of_speech`) and blank `my_label` and `notes`. It has no AI label, confidence, rationale or
selection reason. Rows are sorted by `review_id`. The selection can be rebuilt from
`gloss_ai_labels.csv` and the seed. The builder refuses to overwrite a sample that has any filled
`my_label` or `notes` cell unless `--force` is given.

Limitation: the columns are blind, but membership is not fully blind. A main-sheet row that is
not in the sample was labelled high confidence (and not ambiguous) by the AI, and 52 of the 98
sample rows are AI medium-confidence or ambiguous. The selection rule was set in the task brief.
For this reason the rule is described here and not in the reviewer-facing `README.md`. When
agreement is measured, report it separately for the always-included rows and for the random
draw; only the random draw estimates agreement on high-confidence rows without selection bias.

Rebuild:

```
./.venv/bin/python -m src.review.build_human_check_sample
```

Tests: `./.venv/bin/python -m unittest tests.test_ai_gloss_labels -v`. They re-derive the sample
with a separate implementation of the rule and check coverage, label validity, blindness and
the overwrite guards.

## Limitations

* The annotator is a language model, not a lexicographer or a scholar of tafsir. Its confidence
  is self-reported and not calibrated.
* The three agents labelled different groups. So no row has two AI labels, and AI-vs-AI
  agreement cannot be measured.
* The options were written from the lexicon design. Some rows fit none of them well. Option A of
  *zawj* means "pair / kind" in general, so "kinds" of people or of punishment were put in A.
* Being in the sample is a weak hint that the AI found a row hard: 52 of 98 sample rows are
  medium confidence. The sample does not say which rows those are.
* The rationales gloss the Arabic in English in the model's own words. They were not checked
  line by line against any licensed translation.

## Needs human review

* Option boundary for *zawj*: should "kinds" of people (GD270, GD242, GD281) and of punishment
  (GD262) count as A (the nature sense) or C? Decide before Step 8 uses option A as "nature".
* Option boundary for *ẓill*: hell's "shade" of smoke (GD131, GD124) and figurative shade
  (GD126). Should these count as the nature sense?
* Non-nature uses inside nature options: *ʿayn al-qiṭr* (GD031, a fount of molten metal) and the
  gliding ones (GD187), whose subject is disputed. Also confirm the poets' valleys (GD194), which
  the AI labelled B (other).
* Rows the AI marked `ambiguous`: GD147, GD204, GD260.
* All of these rows are in the human check sample.
