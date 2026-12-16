# B1: grammar columns per nature mention

**Status:** provisional. It follows the mention table, which is strict-only until the gloss
review is complete. Built 2026-12-16.
**Builder:** `src/build_natural_world_mention_grammar.py`. **Tests:**
`tests/test_natural_world_mention_grammar.py`.
**Output:** `data/processed/natural_world_mention_grammar.csv` + manifest. One row per
`mention_id` of `data/processed/natural_world_mentions.csv`, in the same order.
**Serves:** Q2 and Q3 (●), Q6 (●), Q4 and Q5 (○) in `docs/data_gap_report.md`. B4 and B6 build on it.

**Rebuild order:** `python -m src.build_natural_world_mentions`, then
`python -m src.build_natural_world_mention_grammar`. The manifest records the hash of the
mention table it was built from.

No revelation period or order, no `data/restricted/`, no glosses or tafsir are read. Reruns are
byte-identical.

## Columns

| Group | Columns | Source |
|---|---|---|
| Word | `stem_pos`, `gender`, `number`, `person`, `case` | QAC tags of the stem that carries the mention's lemma (some words have two stems, e.g. *mimmā*) |
| Word | `definiteness` | **Derived:** article prefix → `article`; attached pronoun → `pronoun_suffix`; QAC `INDEF` → `indefinite`; PN → `proper_noun`; otherwise `other` (mostly construct state, i.e. definite by annexation). Nouns and adjectives only |
| Word | `pron_suffix_pgn`, `conj_prefix`, `prep_prefix`, `has_interrogative_prefix` | QAC prefix and suffix segments |
| Word (verb mentions) | `verb_aspect`, `verb_voice`, `verb_mood`, `verb_form` | QAC; mood `IND` where QAC leaves an imperfect untagged; form `I` where QAC leaves it untagged |
| Nearest verbs | `prev_verb_*`, `next_verb_*` (lemma, distance, aspect, person-gender-number, voice) | The closest verb in the same ayah within 5 words |
| Ayah | `ayah_word_count` | Master word table (the canonical 77,881). **The length control** (research rule 5) |
| Ayah | `ayah_verbs_1P_active`, `_1S_active`, `_3MS_active`, `ayah_has_2nd_person`, `ayah_has_interrogative` | Counts and flags over every word of the ayah |

### Read these columns with care

* **Nearest verb ≠ governing verb.** The nearest-verb columns only measure distance, not syntax.
  In 2:22 the nearest verb after *al-samāʾ* is *anzala*, which does not govern it. Which verb acts
  on a nature word is B4's question, and it needs a validated rule.
* **1P / 3MS / 1S counts cover any referent.** Prophets, angels and people also say "we"; 3MS
  covers any masculine-singular subject. Telling when the referent is God is B6, validated against
  `docs/review/voice_referent_sample.csv`.
* **Active verbs only** in the ayah person counts, so they are a little lower than the
  any-voice counts in `docs/data_gap_report.md` (Q3). For example, ayahs with a 1P verb: 398 here
  against 401 there.
* **`ayah_has_2nd_person`** counts attached pronouns too (e.g. *ilāhukum*, "your God", in 2:163),
  not only 2nd-person verbs.
* **`number` follows QAC (Ḥafṣ).** The readings (qirāʾāt) differ on some forms, e.g. *rīḥ* /
  *riyāḥ*.

## Current contents (strict mentions only)

* 3,099 mentions in 1,735 ayahs.
* By POS: 2,742 nouns, 290 verbs, 54 adjectives, 12 time adverbs, 1 proper noun.
* 2,676 mentions (86 %) have a verb within 5 words on at least one side.
* Nature ayahs with at least one active 1P verb: 398; 1S: 107; 3MS: 1,046. With 2nd-person
  address: 898. With an interrogative: 289.
* *riyH*: 19 singular, 10 plural, matching the count in the data-gap report (tested).

## Validation

Every column is re-derived in the tests by separate string code from the raw QAC strings: case,
number, definiteness, nearest verbs, the ayah flags and the ayah length. Two facts are also
fixed: 2:22 checked by hand, and the *riyH* split. No hand-labelled sample is needed for columns
that only copy QAC tags. The nearest-verb columns will be validated in B4, where they become a
claim about syntax.
