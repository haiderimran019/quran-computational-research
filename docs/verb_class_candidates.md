# Verb-class candidates (A4)

**Status: EXPLORATORY (not pre-registered).** This is a candidate list for a human to approve.
Nothing in it is final. The lexicon (`docs/natural_world_lexicon.csv`) is not edited.
The project makes no claim of divine origin, "scientific miracles" or numerical significance.

## Questions served

* **Q2 (verb aspect):** it gives a verb-class list and aspect counts per verb, so creating,
  sustaining and destroying can later be compared by aspect.
* **Q4:** it gives verb lemmas that sit near nature words, as input for Step 8's separate
  "natural processes / divine action" category (process verbs such as *sakhkhara*, *kharaja*,
  *madda*, *walaja*).

## Inputs

* `data/processed/morphology_word_dataset.csv` (QAC v0.4): lemma, root, POS, aspect, person.
* `data/reference/nature_science_lexicon_v1.csv`: strict entries only (the 15 gloss-dependent
  entries are excluded). Matching uses `lexicon_token_mask` from `src/exploratory/ml_scout_lexicon_gaps.py`.
* `data/raw/quran-uthmani.txt` (Tanzil Uthmani): example ayah text.
* `results/exploratory/ml_scout/lexicon_gap_candidates.csv` (Task 1): overlap check only.

No ordering or dating of surahs, no protected data, no review labels and no gloss text were read.

## Method

1. Keep QAC tokens that have morphology (the basmala rows have none and are dropped).
2. A **nature word** is a token matched by a strict lexicon entry whose POS is not V. Verbs are
   not used as anchors, so that "create" does not count as being near itself. Result: 2,806 nature
   words in 1,654 ayahs.
3. A **verb** is a token with POS V: 19,352 tokens, 1,475 lemmas.
4. Per lemma:
   * `n_total`: all tokens.
   * `n_in_nature_ayahs`: tokens in ayahs with at least one nature word.
   * `n_in_window`: tokens within **k = 5 words** of a nature word in the same ayah (by word
     position in the ayah).
   * `perf`, `impf`, `impv`: aspect from the verb's stem segment.
   * `share_1P`, `share_3MS`: share of `n_total` with that person in the stem segment.
5. **Threshold:** keep lemmas with `n_in_window >= 5`. This keeps 176 lemmas (156 roots, 13,470
   tokens) out of 776 lemmas that have at least one window token. The cut is a convenience
   threshold, not a tuned value.
6. Proposals (`proposed_class`, `proposed_class_basis`, `confidence`, `proposed_gloss_en`) were
   written by an LLM (Claude Sonnet 5.5) from the Arabic meaning of the lemma. They are in the
   `VERB_PROPOSALS` table in the script. They are proposals, not results.
7. Two example ayahs per verb: the first two distinct ayahs (by surah, then ayah) where the verb is
   in a nature-word window. The ref and the Tanzil text are given.

## Classes

Requested: create, send_down, bring_forth, sustain_provide, subjugate, destroy_punish,
praise_prostrate, other. **Two classes were added because they were clearly needed:**

* `revive_give_life` (give life, cause death, raise). *Ahya*, *mata*, *amata* and *baʿatha* are
  frequent near nature words and fit none of the requested classes.
* `move_flow` (flow, run, travel, cause to enter, make go through). *Jara*, *saara*, *yuuliju*,
  *salaka* are the process verbs of the Step 8 category and fit none of the requested classes.

If the reviewer prefers the original eight, fold these two into `other` or into the Step 8
process category.

## Glosses

`gloss_qac` is **empty on purpose**: QAC v0.4 has no English glosses, and gloss sources that are not
cleared for this project are not used. `proposed_gloss_en` is the proposer's own brief gloss.
`gloss_source` is `llm:claude-sonnet-5-5 (own gloss; QAC v0.4 has no glosses)`. No third-party
text is quoted.

## Results (all computed by the script)

Outputs are in `results/exploratory/verb_classes/`:

* `verb_class_candidates.csv`: 176 rows. Sorted by `n_in_window` descending, then lemma.
* `verb_class_summary.csv`: one row per class.
* `verb_class_gap_overlap.csv`: kept lemmas whose root is among the 150 Task 1 candidate roots.

Counts: 6,414 verb tokens are in nature ayahs and 3,774 are in a window. Of the 3,774, the kept
lemmas hold 2,783. The window counts range from 5 to 229 per lemma. Confidence: 106 high, 57
medium, 13 low.

| Class | Lemmas | Tokens | In window | Perfect | Imperfect | Imperative | 1P | 3MS |
|---|---|---|---|---|---|---|---|---|
| create | 12 | 680 | 310 | 485 | 168 | 27 | 0.310 | 0.496 |
| send_down | 4 | 447 | 102 | 357 | 79 | 11 | 0.412 | 0.494 |
| bring_forth | 4 | 173 | 89 | 66 | 91 | 16 | 0.179 | 0.341 |
| sustain_provide | 11 | 465 | 102 | 297 | 120 | 48 | 0.346 | 0.288 |
| subjugate | 1 | 22 | 19 | 22 | 0 | 0 | 0.182 | 0.818 |
| destroy_punish | 8 | 221 | 57 | 110 | 110 | 1 | 0.348 | 0.443 |
| praise_prostrate | 6 | 274 | 58 | 46 | 154 | 74 | 0.047 | 0.197 |
| revive_give_life | 5 | 187 | 64 | 63 | 115 | 9 | 0.182 | 0.508 |
| move_flow | 6 | 121 | 102 | 10 | 98 | 13 | 0.025 | 0.215 |
| other | 119 | 10,880 | 1,880 | 5,254 | 4,473 | 1,153 | 0.061 | 0.333 |

(1P and 3MS are token-weighted shares of all tokens of the class.)

Descriptive reading, not a finding: in these counts, create and send_down verbs are mostly perfect
(0.71 and 0.80 of aspect-marked tokens); move_flow verbs are mostly imperfect (0.81);
bring_forth is mixed (0.38 perfect, 0.53 imperfect). The `other` class (119 lemmas) holds copulas,
speech, perception, cognition, belief and human acts; they co-occur with nature words only because
they are frequent. Only 57 of 176 lemmas are in a non-`other` class.

Examples: *sakhkhara* (22 tokens, 19 in window, all perfect, 0.82 3MS); *yuwliju* (10 tokens, all
in window, all imperfect); *jara* (57 tokens, 55 in window, 56 imperfect).

### Overlap with Task 1

57 kept lemmas share a root with 47 of the 150 Task 1 candidate roots (27 lemmas on 21 roots are
in a non-`other` class). All four process-verb roots named for Step 8 are in both lists:
*sxr* (Task 1 rank 7, *sakhkhara*), *wlj* (rank 9, *yuwliju*), *xrj* (rank 14, *akhraja*,
*kharaja*) and *mdd* (rank 33, *madda*). Other overlaps in a non-`other` class include *nzl*
(rank 11), *jEl* (rank 20), *brk* (rank 5), *rzq* (73), *n$A* (77), *sqy* (89) and *jry* (116).
Full list in `verb_class_gap_overlap.csv`.

## Limitations

* **No syntax in QAC.** The window (k = 5) only approximates "the verb governs this noun". A verb
  may belong to another clause, and a governing verb may lie further than 5 words away. k is a
  fixed choice and no sensitivity run over k was done.
* A window token can sit near a nature word that the verb has nothing to do with (for example,
  *qala* near a noun inside the speech).
* The classes are one LLM's reading of Arabic meaning. Lemmas with several senses (*jaʿala*,
  *waDaʿa*, *madda*, *qadara*, *baghā*, *walla*) are marked with lower confidence.
* `lexicon_verb_entry` is True for 5 lemmas (*khalaqa*, *aḥyā*, *anbata*, *umṭirat*, *awqada*)
  whose own tokens are matched by the lexicon, so "near a nature word" is partly self-referring for them.
  Anchors exclude verbs, so this only affects the lemma flag.
* The shared helper matches on root, so the one rootless lexicon entry (*barzakh*) never matches.
  This is the same behaviour as in Tasks 1 and 2 and is not changed here.
* Person shares are of the verb form, not of the referent: a 1P verb may be a prophet or a people
  speaking, not God. The divine-referent rule is a separate build (B6).
* The pooled lemma mixes forms that share a lemma, such as active and passive tokens.
* Lemmas below the threshold (600 of 776 with a window token) are not in the list. Rare verbs
  may be important for Step 8.

## Needs human review

* Every `proposed_class` and `confidence`, above all the 13 low and 57 medium rows. `>a*ohaba` (*adhhaba*) is low: 7 of its 11 uses are
  benign removal (8:11, 9:15, 11:114, 22:15, 33:33, 35:34, 46:20) and 4 are threats of replacing
  people (4:133, 6:133, 14:19, 35:16).
* Whether `revive_give_life` and `move_flow` stay as classes or move to the Step 8 process category.
* Whether `jaʿala`, `waDaʿa`, `madda`, `qadara` belong in `create`.
* Whether `other` verbs of interest (*istawā*, *alqā*, *ghashiya*, *inshaqqa*, *fujjirat*) are
  natural processes.
* Whether the threshold of 5 window tokens is acceptable.
* Fill `review_class` and `review_notes` (blank in the file).

## How to run

```
.venv/bin/python -W ignore -m src.exploratory.verb_class_candidates
.venv/bin/python -m unittest tests.test_verb_class_candidates -v
```

Two runs give byte-identical CSVs (sha256 compared). Manifests carry `built_at_utc`; compare
`output_sha256` instead.
