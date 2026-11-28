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
