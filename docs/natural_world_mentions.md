# Natural-world mention table (Step 9)

**Status:** provisional. Strict lexicon only; the gloss review is pending. Built 2026-12-16.
**Builder:** `src/build_natural_world_mentions.py`. **Tests:** `tests/test_natural_world_mentions.py`.
**Output:** `data/processed/natural_world_mentions.csv` + manifest.
**Serves:** every sub-question in `docs/research_questions.md`. B1 (built:
`docs/natural_world_mention_grammar.md`; rebuild it after this table), B4, B6, B9, B10 and
Step 10 attach columns to this table.

One row per **nature mention**: one QAC word matched to one lexicon v1 concept. No revelation
period or order, no `data/restricted/`, no glosses or tafsir are read. Reruns are byte-identical.

## How a word becomes a mention

| Match basis | Entries | Rule |
|---|---|---|
| `strict_lexicon` | 147 lexicon entries without a gloss rule | QAC root + lemma, plus POS unless the entry says `any` (as in Task 2 and D1–D7) |
| `human_gloss_review` | the 15 gloss-dependent entries | the owner's `my_label` in `docs/review/gloss_disambiguation_review.csv`, mapped to a concept by `data/reference/gloss_review_label_map.csv` |

The reviewed rows join the table **only when all 281 review rows are labelled**. Until then the
gloss entries contribute nothing and the manifest says `gloss_review_status: pending`. Labels
are never used piecemeal. `ambiguous` labels are left out and counted in the manifest
(`gloss_review_ambiguous`). Any other unknown label stops the build.

The builder also stops if a review row no longer points at a word with the same root and lemma,
so a change to the morphology cannot silently move a label onto another word.

### Label map decisions

Most options are unambiguous (A = the nature sense, the rest = not nature). Two are proposals
for the owner to confirm or change:

* *ẓulumāt* option B (figurative darkness) → `darkness`, `sense = figurative`. The v1 gloss rule
  accepted all 26 tokens; the flag keeps them apart for the rhetorical-function work (Step 10).
* *ẓill* option B (covering / canopy) → `shade`, `sense = covering`. The v1 gloss rule accepted
  canopy / cover.

Clearing either `concept_id` in the map excludes it.

## Current contents (strict only)

* 3,099 mentions in 3,099 words and **1,735 ayahs**; 147 concepts present. No word matches two
  concepts.
* By domain: earth science 749, cosmology/astronomy 481, biology (general) 471, human biology
  314, physics/matter/energy 250, mathematics/number 240, time cycles 220, botany 147, zoology
  121, meteorology 79, materials/chemistry 27.

### Known difference from Task 2 and D1–D7 (1,733 ayahs)

The lexicon entry `barrier` (*barzakh*) has no root, because QAC assigns none. The older loaders
(`ml_scout_*`, `nature_discovery.py`) read QAC's empty root as a missing value, which never equals
the lexicon's empty root, so they never matched *barzakh*. This builder matches all three
occurrences (23:100, 25:53, 55:20). 25:53 was already a nature ayah through other words, so the
count rises by 2.

The exploratory results were left as they are. A rerun of D1–D7 with this fix would add at most
three tokens of one concept; it should be done when B9 rebuilds the older outputs on this table.

## Before it moves to `data/validated/`

1. The gloss review is complete and the build reports `complete`.
2. Step 8: lexicon v2 (`docs/natural_world_lexicon.csv`) is reviewed. That means the 150 Task 1
   candidate roots, the process-verb category and the B7 verb-class list. The builder then reads
   v2 instead of v1.
3. A validation sample of mentions is checked by hand.
