# Closing formulas (build A1)

**Status: EXPLORATORY. Not pre-registered.** Nothing here is a finding. Counts are descriptive.
No claim of divine origin, "scientific miracles" or numerical significance is made or implied.

* Builder: `src/exploratory/closing_formulas.py`
* Tests: `tests/test_closing_formulas.py`
* Outputs: `results/exploratory/closing_formulas/` (every CSV has a `.manifest.json`)
* Run: `.venv/bin/python -W ignore -m src.exploratory.closing_formulas`
* Test: `.venv/bin/python -m unittest tests.test_closing_formulas -v`

## Research questions served

* **Q1 Verse-ending cognition.** This is the "closing-formula extractor" listed as missing for Q1
  (build B5 in `docs/data_gap_report.md`). It also gives a first, heuristic link from a formula
  back to the ayahs it closes.
* **Q3 Divine voice (context).** `verb_person` separates 2nd-person address (2MP) from
  3rd-person (3MP) closings.
* **Q5 Nature in argument (context).** Polemic closings (`akthar_la`, `qawm_pred`, `bal_la`,
  `afala`) are flagged.

No nature variable is joined here. No dating or sequence-of-descent data is read.

## Inputs

| Input | Columns used |
|---|---|
| `data/processed/morphology_word_dataset.csv` (QAC v0.4, Tanzil words) | surah, ayah, word_position_in_ayah, original_word, raw_morphology_analysis, morphology_alignment_status |
| `data/processed/atlas/ayah_atlas.csv` | only surah, ayah, ruku_global_start, rhy_rhyme_consonant, rhy_rhyme_pre_vowel (explicit `usecols`) |

The surah-initial basmala (word positions 1–4 of ayah 1, no QAC morphology) is dropped before
detection. Word positions in the output are the original `word_position_in_ayah`.

## Detection rules

All rules use QAC tags only: prefixes (`l:P`, `l:EMPH`, `A:INTG`, `f:`, `w:CIRC`, `sa`, `Al`),
the first stem's lemma, POS, aspect (IMPF/PERF), person-gender-number (PGN), and the pronoun
suffix. No list of locations is used. "Verb" below means an imperfect (IMPF) verb whose stem
PGN is 2MP or 3MP, unless stated otherwise.

**Frame.** A frame noun is a noun with lemma *āya* (`'aAyap`), *ʿibra* (`Eiborap`), *dhikrā*
(`*ikoraY\``) or *balāgh* (`bala\`g`). It must stand directly before the *li-* word, or two words
before it with one noun or adjective between. If the three words before the frame noun are
*inna* + *fī* + a demonstrative, the formula starts at *inna*. Otherwise it starts at the frame
noun. Without a frame noun a *li-* formula starts at the *li-* word. The *li-* word must not carry
*wa-* or *fa-*. `frame_has_aya` is True only when the frame noun is *āya*.

| formula_type | Rule | Example |
|---|---|---|
| `li_qawm` | *li-* + *qawm* (indefinite, no suffix) + optional *lā* + verb; or + a masculine plural participle without *al-* | 13:3 *inna fī dhālika la-āyātin li-qawmin yatafakkarūn* |
| `qawm_pred` | *qawm* (indefinite, no suffix, no *li-*) + optional *lā* + verb of a COG root | 59:14 *qawmun lā yaʿqilūn* |
| `li_uli` | *li-* + *ulī* + the next word | 3:190 *li-ulī l-albāb*, 20:54 *li-ulī n-nuhā* |
| `uli_other` | *ulī/ulū* without *li-* + *albāb*, *nuhā* or *abṣār*; the start moves back over a verb directly before it, or over a verb + *illā*, and over a negation before that verb | 2:269 *wa-mā yadhdhakkaru illā ulū l-albāb* |
| `li_group` | frame noun + *li-* + *al-* + masculine plural noun or adjective (not *al-nās*) | 30:22 *li-l-ʿālimīn*, 15:75 *li-l-mutawassimīn* |
| `li_kull` | frame noun + *li-* + *kull* + up to 2 indefinite nouns or adjectives | 14:5 *li-kulli ṣabbārin shakūr* |
| `li_man` | frame noun + *li-* + *man* + the first verb (any person) within 3 words | 79:26 *li-man yakhshā* |
| `aya_frame` | *inna fī* + demonstrative + *la-* + frame noun, with no *li-* formula after it | 26:8 *inna fī dhālika la-āyatan* |
| `afala` | interrogative *a-* + *fa-* + *lā* + verb | 2:44 *afalā taʿqilūn* |
| `a_la` | interrogative *a-* + *lā* without *fa-* + verb | 26:106 *alā tattaqūn* |
| `laalla` | *laʿalla* + 2MP/3MP suffix + the first verb of the same person within 3 words | 2:21 *laʿallakum tattaqūn* |
| `qalilan_ma` | *qalīl* + *mā* + verb | 7:3 *qalīlan mā tadhakkarūn* |
| `akthar_la` | optional *lākinna* + *akthar* (+ 2MP/3MP suffix, or + *al-nās*) + *lā* + verb | 7:187 *wa-lākinna akthara n-nāsi lā yaʿlamūn* |
| `akthar_pcpl` | optional *mā kāna* or *lākinna* + *akthar* (+ suffix or *al-nās*) + masculine plural participle | 26:8 *wa-mā kāna aktharuhum muʾminīn* |
| `kana_cond` | *in/law* + *kāna* (perfect, 2MP/3MP) + optional *lā* + verb of the same person and a COG root | 2:102 *law kānū yaʿlamūn* |
| `wa_antum` | *wa-* tagged circumstantial (`w:CIRC`) + pronoun 2MP/3MP + optional *lā* + verb of the same person and a COG root | 2:22 *wa-antum taʿlamūn* |
| `sawfa` | *sawfa* + verb, or a *sa-* prefixed verb; roots ʿ-l-m and b-ṣ-r only | 16:55 *fa-sawfa taʿlamūn* |
| `lakin_la` | *lākin/lākinna* directly + *lā* + verb of a COG root | 2:12 *wa-lākin lā yashʿurūn* |
| `ma_la` | relative *mā* + *lā* + verb of a COG root | 2:30 *mā lā taʿlamūn* |
| `haythu_la` | *ḥaythu* + *lā* + verb of a COG root | 7:182 *min ḥaythu lā yaʿlamūn* |
| `bal_la` | *bal* + *lā* + verb of a COG root | 23:56 *bal lā yashʿurūn* |

**COG roots** (cognition, perception, response): fkr, Eql, smE, Elm, \*kr, $kr, yqn, bSr, fqh, dbr,
Amn, $Er, nZr, jhl. Families marked with a COG root need one, because without it they match
ordinary clauses. The older families (`li_qawm`, `afala`, `a_la`, `laalla`, `qalilan_ma`,
`akthar_la`) accept any verb, so the verb itself can be studied.

**Tests.** `tests/test_closing_formulas.py` re-implements these families on its own (regexes over
the raw QAC strings, nothing imported from the builder) and compares full row sets with
`closing_formulas.csv`: `laalla`, `afala`, `a_la`, `li_qawm` (verb form), `qalilan_ma`, the
COG-gated `qawm_pred`, `wa_antum`, `kana_cond`, `lakin_la`, `ma_la`, `haythu_la`, `bal_la`, and
`sawfa` in both forms (*sawfa* + verb, *sa-* prefixed verb). Known-answer cases check the Arabic
words against `master_word_dataset.csv`. Mutation check (in a scratch clone): dropping the COG
gate from `qawm_pred`, `wa_antum`, `kana_cond` or the `lakin_la`/`ma_la`/`haythu_la`/`bal_la`
branch, or switching off either `sawfa` branch, makes the tests fail. The other families
(`li_uli`, `uli_other`, `li_group`, `li_kull`, `li_man`, `aya_frame`, `akthar_la`, `akthar_pcpl`)
have known-answer cases only.

`is_ayah_final` is True when the formula's last word is the ayah's last word. 421 ayahs end in a
formula; no ayah has two ayah-final formulas.

## Passage-closing rule (heuristic)

For each ayah that ends in a formula, `closes_ayah_start` is the latest of these candidates:

1. **own_ayah_ruku_start**: if the formula ayah itself starts a rukūʿ, it closes only itself.
2. **previous_formula**: the ayah after the previous ayah-final formula in the same surah.
3. **ruku_start**: the nearest earlier rukūʿ start (atlas `ruku_global_start`, Tanzil metadata).
4. **rhyme_change**: the nearest earlier ayah whose rhyme family differs from the ayah before it.
   Rhyme family = final consonant + long vowel before it, with *-ūn* and *-īn* merged (they rhyme
   together). A change at the formula ayah itself is ignored, because the formula's verb often
   sets its own rhyme.
5. **cap**: at most **N = 5** ayahs, counting the formula ayah.
6. **surah_start**: ayah 1.

`closing_rule` names the candidate that set the start. Ties go to the first in the list above.
Why N = 5: sign catalogues such as 16:10–16 and 30:20–25 repeat a formula every one to three
ayahs, so one formula rarely reaches further back. The cap stops a formula from claiming a whole
long rukūʿ. The choice was made before looking at the span distribution.
`closing_formula_span_sensitivity.csv` shows other caps.

This is a heuristic, not a segmentation. Contract for the passage segmentation (A3): it reads
`surah`, `ayah`, `is_ayah_final` from `closing_formulas.csv` as "a passage may end at this ayah".

## Results (from the output files)

All 473 formula occurrences are in 460 distinct ayahs. 421 occurrences end their ayah; 52 do not.
Ayah-final formulas occur in 56 surahs.

| formula_type | rows | ayah-final | aya frame | verb 2MP | verb 3MP |
|---|---|---|---|---|---|
| laalla | 112 | 110 | 0 | 68 | 44 |
| li_qawm | 50 | 50 | 36 | 0 | 49 |
| afala | 44 | 38 | 0 | 32 | 12 |
| akthar_la | 38 | 37 | 0 | 0 | 38 |
| wa_antum | 33 | 33 | 0 | 14 | 19 |
| kana_cond | 29 | 25 | 0 | 17 | 12 |
| sawfa | 28 | 17 | 0 | 14 | 14 |
| akthar_pcpl | 16 | 16 | 0 | 0 | 0 |
| a_la | 15 | 10 | 0 | 12 | 3 |
| li_group | 15 | 14 | 10 | 0 | 0 |
| qawm_pred | 14 | 12 | 0 | 4 | 10 |
| ma_la | 13 | 12 | 0 | 12 | 1 |
| aya_frame | 12 | 0 | 12 | 0 | 0 |
| uli_other | 12 | 9 | 0 | 2 | 0 |
| qalilan_ma | 10 | 10 | 0 | 9 | 1 |
| li_uli | 9 | 8 | 3 | 0 | 0 |
| li_kull | 6 | 6 | 5 | 0 | 0 |
| lakin_la | 6 | 5 | 0 | 4 | 2 |
| haythu_la | 5 | 5 | 0 | 0 | 5 |
| bal_la | 3 | 3 | 0 | 0 | 3 |
| li_man | 3 | 1 | 1 | 0 | 0 |
| **all** | **473** | **421** | **67** | **188** | **213** |

Among the 421 ayah-final formulas, the verb is 3MP in 193, 2MP in 175, 3MS in 7, and absent in
46. 53 carry the *āya* frame. The most frequent verb roots are ʿ-l-m (97), ʿ-q-l (38),
dh-k-r (37), sh-k-r (27), w-q-y (25), ʾ-m-n (25), sh-ʿ-r (17), f-k-r (13), b-ṣ-r (12).

Closed ranges (N = 5): 133 formulas close 1 ayah, 145 close 2, 50 close 3, 30 close 4 and 63
close 5. Mean 2.39 ayahs, median 2. The start was set by: previous formula 141, rhyme change
110, earlier rukūʿ start 71, own ayah is a rukūʿ start 56, cap 43. With no cap the mean is 2.76
and the maximum 19; with N = 3 the mean is 2.02.

## Validation (LLM-judged, pending the human check)

* **Precision sample.** 50 detected rows, seed 20261128, in
  `closing_formula_validation_sample.csv` (location, formula, full ayah text, closed range, blank
  `my_correct` and `my_notes`). The LLM's judgement is kept apart in
  `closing_formula_validation_ai_judgement.csv`, so the human sample stays blind.
* **Recall sample.** A deliberately broader pool, built without the detector: every ayah whose
  last word is a 2MP/3MP imperfect verb of root fkr, Eql, smE, Elm, \*kr, $kr, yqn, bSr, fqh, dbr or
  Amn, or that contains any *li-* + *qawm*, any *laʿalla*, any interrogative *a-* + *lā*, or any
  *ulī/ulū*. The pool has 489 ayahs. 50 were drawn with seed 20261129 into
  `closing_formula_recall_sample.csv` (blank `my_genuine`, `my_notes`; no detection column). The
  LLM judged whether each ayah **ends** with a stock closing formula
  (`closing_formula_recall_ai_judgement.csv`). Recall = ayahs with an ayah-final detected row /
  ayahs judged genuine.

| Metric | k / n | Estimate | Wilson 95% |
|---|---|---|---|
| Precision | 49 / 50 | 0.98 | 0.895 – 0.996 |
| Recall (within the pool) | 42 / 45 | 0.933 | 0.821 – 0.977 |

Of the 42 pool ayahs with a detected ayah-final formula, the judge called 0 not genuine.

**These are LLM-judged estimates.** The judge is the same model that wrote the rules, so it is
not independent. They stand only until the human fills `my_correct` and `my_genuine`.

Errors found:

* The one precision error is 50:37 (`li_man`). The span stops at *kāna*, but the relative clause
  runs to the end of the ayah, so `is_ayah_final` is wrongly False there.
* The three recall misses:
  * 2:151 *mā lam takūnū taʿlamūn*: not covered by any rule.
  * 30:56 *wa-lākinnakum kuntum lā taʿlamūn*: *kuntum* stands between *lākin* and *lā*.
  * 43:86 *wa-hum yaʿlamūn*: QAC tags this *wa-* as a conjunction (`w:CONJ`), not
    circumstantial (`w:CIRC`).

The rules were not changed after these samples were judged.

**Frozen samples.** Rerunning the builder keeps whatever you have written in `my_correct`,
`my_genuine` and `my_notes`. If a rule change would draw different sample rows, the builder stops
with an error instead of silently pairing the LLM judgements with the new rows. To redraw, move
the old sample and judgement files aside deliberately.

## Limitations

* The pool for recall is drawn around the same cues the detector uses. Recall outside these
  cues (for example *li-l-muʾminīn* after a frame noun without a cognition verb) is not measured.
* "Stock formula" has no fixed definition. Two families stretch it: `a_la` and `sawfa`. `a_la`
  includes narrative questions (37:91 *alā taʾkulūn*). `sawfa` includes threats inside
  speeches. Non-final rows are kept but flagged.
* Not covered: *mā lam takūnū taʿlamūn*; *lākinnakum kuntum lā …*; polemic *bal antum qawmun*
  + participle (*musrifūn*, *ʿādūn*); *wa-hum lā yuẓlamūn*; *hal yastawī …*; closings by divine
  names (*wa-huwa l-ʿalīmu l-ḥakīm*), which are a separate family. Also not covered, checked
  against the QAC table (none of these ayahs has an ayah-final detected row):
  * the Sūrat al-Qamar refrain *fa-hal min muddakir* (`hal` + `min` + root dh-k-r, ayah-final) at
    54:15, 54:17, 54:22, 54:32, 54:40 and 54:51 (6 ayahs);
  * exhortative *fa-lawlā* (QAC POS `EXH`) + a COG-root verb: 56:62 *fa-lawlā tadhakkarūn* and
    56:70 *fa-lawlā tashkurūn* (2 ayahs);
  * *akthar* + verb without *lā*: 6:111 *wa-lākinna aktharahum yajhalūn* (1 ayah; `akthar_la`
    needs *lā*).
* `wa_antum` needs QAC's `w:CIRC` tag on the *wa-*. QAC is not consistent here. In the QAC table
  there are 40 ayah-final closings of the shape *wa-* + *antum/hum* (2MP/3MP pronoun) + optional
  *lā* + an IMPF verb of the same person and a COG root. 33 have `w:CIRC` and are detected (they
  are the 33 `wa_antum` rows). 7 have `w:CONJ` and are missed: 2:216, 2:232, 3:66, 16:74
  (*wa-antum lā taʿlamūn*), 19:39 (*wa-hum lā yuʾminūn*), 28:9 (*wa-hum lā yashʿurūn*) and 43:86
  (*wa-hum yaʿlamūn*). 24:19 ends with the same words as 2:216 (*wa-antum lā taʿlamūn*) and is
  detected only because QAC tags its *wa-* `w:CIRC`.
* **The rules are frozen until the human check.** The 16 ayahs listed in the two bullets above
  (7 + 6 + 2 + 1) are known misses. They are not fixed now because a rule change adds rows to
  `closing_formulas.csv`, and that would change the seeded precision sample that is waiting for the
  human check. A rule revision is deferred until after the human has filled the frozen precision
  and recall samples. Until then the passage segmentation (A3) gets **no formula boundary** after
  these ayahs: it reads only `is_ayah_final` rows, and they have none.
* `laalla` keeps only 2MP/3MP suffixes. Singular *laʿallaka/laʿallahu* (20:44, 80:3) are left out.
* The passage range is a heuristic. The rhyme-family boundary fires often (110 of 421 starts).
  Rukūʿ divisions are a later editorial layer.
* QAC v0.4 has no syntax. A formula is a word pattern, not a parsed clause.

## Needs human review

1. Fill `my_correct` (Y/N) and `my_notes` in `closing_formula_validation_sample.csv`.
2. Fill `my_genuine` (Y/N) and `my_notes` in `closing_formula_recall_sample.csv`. Then compare with
   the LLM files and recompute the metrics.
3. Decide whether `a_la`, `sawfa`, `ma_la`, `wa_antum` and `akthar_pcpl` count as closing formulas
   for Q1, or only as context.
4. Check the cap N = 5 and the rhyme-family rule against a few passages by hand, before A3 uses them.
