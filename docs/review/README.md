# Manual review sheets

## Gloss-disambiguation review (`gloss_disambiguation_review.csv`)

**Why:** 15 entries of the nature lexicon (`data/reference/nature_science_lexicon_v1.csv`) decide a
word's sense by matching its word-by-word English gloss. Those glosses come from a source with
no license, so the senses must be decided by a human instead. Your labels will replace the
gloss rules.

**What is in the sheet:** 281 rows, one per word occurrence. That is **every** occurrence of the
15 entries' root + lemma + part of speech, not only the 217 the current rule accepts, so you can
catch both wrong acceptances and wrong rejections. Rows are grouped by `lemma_group` (the same
options apply within a group) and shuffled within each group.

| Column | Meaning |
|---|---|
| `review_id` | Row id (GD001…GD281); use it to refer to a row |
| `lemma_group` | QAC root and lemma(s) shared by the rows that follow |
| `surah`, `ayah`, `word_position_in_ayah` | Location (word position counts the surah-initial basmala as words 1–4) |
| `surface_form` | The word as written in the Tanzil Uthmani text |
| `root`, `lemma`, `part_of_speech` | QAC morphology |
| `options` | The senses to choose from, as letters |
| `context` | Three words either side, with the word marked ⟨…⟩ |
| `ayah_arabic` | The full ayah |
| **`my_label`** | **Your label** (fill in) |
| **`notes`** | Optional free text (fill in) |

There is deliberately no revelation period, revelation order, English gloss or current guess
in this file.

### How to label

1. For each row, read `ayah_arabic` (and `context`), then write **one option letter** from
   `options` into `my_label` (e.g. `A`), or **`ambiguous`** if the text supports more than one
   option or you cannot decide.
2. Use `notes` for anything worth keeping: why it is ambiguous, a better option wording, a
   reference you relied on (e.g. a lexicon or tafsir).
3. Label from the Arabic text. Do not consult the current guess (below) until all rows are done.
4. Keep the file as CSV (UTF-8). Do not reorder, delete or add rows; leave the other columns
   unchanged.

Option notes:
* *ʿayn* (57 rows): A = spring/fountain, B = eye, C = other (e.g. idioms such as "before Our
  eyes" or "comfort of the eye").
* *ẓulumāt* (26 rows): A and B split physical from figurative darkness. That is finer than the
  current rule (which accepts all 26) and will be useful for the rhetorical-function work.
* *zawj* (76 rows): A = pair/kind (creatures, plants, things), B = spouse/mate.

### The blind key (open only after labelling)

`data/restricted/review_blind_key/gloss_disambiguation_current_guess.csv` (git-ignored, so it is
not committed and not next to this sheet) gives, per `review_id`, what the current
gloss-based rule decided (`current_guess_option`: a letter, or `rejected_by_rule`). It holds only
the project's own labels, never the uncleared English gloss text.

### What happens next

1. Your labels are compared with the key (agreement, plus the words the rule wrongly accepted or
   rejected).
2. The labelled locations become an explicit, reviewed rule in the lexicon (`match_rule =
   manual_location_review`), and the 15 gloss rules are retired.
3. Optional: a second person labels the same sheet so inter-annotator agreement (Cohen's kappa)
   can be reported.

Rebuild: `./.venv/bin/python -m src.review.build_gloss_review_sheet`. If any `my_label` or `notes`
cell is filled in, the script refuses and changes nothing. To rebuild anyway, copy your labelled
file elsewhere first, then add `--force` (this blanks `my_label` and `notes`).

## AI labels and the human check sample

**Do not open `gloss_ai_labels.csv` or `ai_gloss_labelling.md` until you have finished labelling
both `gloss_disambiguation_review.csv` and `human_check_sample.csv`.** They show an AI's label for
every row, and seeing them first would anchor your labels.

* `gloss_ai_labels.csv`: one label per row of the main sheet (all 281 rows), written by an LLM
  (`annotation_source = llm:claude-opus-5-5`) from the Arabic text only. It was made without
  `my_label`, `notes`, the blind key, English glosses or revelation period/order. It is an
  EXPLORATORY second annotator, not a replacement for your labels. Method and distributions:
  `ai_gloss_labelling.md`.
* `human_check_sample.csv`: a blind subset of the main sheet, laid out the same way (same
  `review_id`s, blank `my_label` and `notes`, no AI columns). How its rows were chosen is
  described in `ai_gloss_labelling.md`, which you should read only after labelling, because the
  selection rule itself says something about the AI's labels. Label it the same way as the main
  sheet. If time is short, label the sample first.
  Rebuild: `./.venv/bin/python -m src.review.build_human_check_sample` (it refuses to overwrite
  a sample with any filled `my_label`/`notes` cell unless `--force`).

Afterwards, agreement is measured on the sample (and on the full sheet, if labelled): human vs
AI, and human vs the blind key.

## Divine-voice referent sample (`voice_referent_sample.csv`)

Serves Q3 (Finding 4 in `docs/nature_discovery.md`) and is the validation sample for the B6
divine-referent rule. 86 rows: up to 8 active 3MS ("He") tokens for each of 12 action verbs (*aḥyā*,
*amāta*, *sakhkhara*, *qadara*, *ʿadhdhaba*, *badaʾa*, *arsala*, *ahlaka*, *awḥā*, *ātā*,
*aghraqa*, *anjā*), drawn with a fixed seed. For each row, read the ayah and fill in:

* `referent_is_god`: `yes`, `no` or `unclear`. Is the grammatical subject of the verb at `word`
  God?
* `referent_if_not`: who or what it is otherwise (e.g. Pharaoh, the wind, a prophet).
* `notes`: anything else.

The sheet is frozen: the builder (`src/exploratory/nature_discovery.py`) keeps your cells on
rerun and stops if the sampled rows ever change. Revelation period and order are not shown and
must not be consulted.
