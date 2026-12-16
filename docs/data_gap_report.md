# Data-gap report

**Status:** ML scout, Task 4. Written 2026-11-28. Exploratory planning document; nothing here is a
result. It is organised by the nine sub-questions in `docs/research_questions.md` and ranks what to
build next by how many of them each build unlocks.

Every number below is computed by `src/exploratory/data_gap_facts.py` and stored in
`results/exploratory/ml_scout/data_gap_facts.csv`, or comes from the Task 1–3 outputs in
`results/exploratory/ml_scout/`. No revelation period or order was read to write this report.

## Rule for every period comparison: control for ayah length

Task 3 (`style_benchmark_metrics.csv`) shows that **ayah length alone separates Meccan from Medinan
surahs with a surah-level ROC AUC of 0.89** (length_only: 0.894 at surah level, 0.888 for ayah models
scored per surah). The full style model reaches 0.932, so style beyond length adds about 0.04.
Removing the two near-lexical features (proper-noun share and Quranic initial letters) lowers the
full model by 0.017 (`style_benchmark_sensitivity.csv`). Length is the dominant period signal in this
text.

Consequences for Step 12 and every later period or order comparison:

* **Every comparison of a nature or rhetorical variable across period or order must control for
  ayah length.** Longer Medinan ayahs contain more words, so they have more chances to contain a
  nature word, a verb or a question marker. Use rates per word, or include log ayah length (in
  letter-bearing words) as a covariate, and state which in the pre-registration.
* A raw per-ayah count difference between periods is uninterpretable on its own: it may be a length
  difference.
* Report the length-only baseline next to any period model, as Task 3 does.

## Foundation: the strict mention table (Steps 8–9)

Every question needs one row per nature mention: `data/validated/natural_world_mentions.csv`
(Step 9), built from the revised lexicon `docs/natural_world_lexicon.csv` (Step 8). Today:

* Lexicon v1 has 162 concepts; 15 depend on unlicensed English glosses and wait for the blind gloss
  review (`docs/review/`).
* The strict match (gloss-dependent entries excluded) gives 1,733 nature ayahs (Task 2).
* **Update 2026-12-16:** the Step 9 builder exists (`src/build_natural_world_mentions.py`,
  `docs/natural_world_mentions.md`). It writes a provisional `data/processed/natural_world_mentions.csv`
  (strict only: 3,099 mentions, 1,735 ayahs; the extra 2 are *barzakh*, which the older loaders
  missed). It adds the reviewed gloss senses automatically once every review row is labelled.
* **Update 2026-12-16:** B1 is built on the provisional table
  (`src/build_natural_world_mention_grammar.py`, `docs/natural_world_mention_grammar.md`).
  Rebuild it after the mention table.
* Task 1 lists 150 candidate roots to consider for Step 8, many of them process verbs. These will
  get their own "natural processes / divine action" category.

This is a prerequisite, not a ranked build: it unlocks all nine questions and is blocked until the
gloss labelling is finished. Builds marked "after Step 9" below attach columns to this table.

## Ranking of builds

● = the question cannot be answered without it. ○ = it improves the answer.
Ranked by number of questions unlocked (● + ○), then by ● count, then by lower cost.

| Rank | Build | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Unlocks | Cost | Manual labels | Can start |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **B1** Grammar columns per nature mention (person, number, definiteness, case; aspect and person of nearby verbs; question marker and 2nd-person address in the ayah) | | ● | ● | ○ | ○ | ● | | | | 5 | S–M | validation sample | after Step 9 |
| 2 | **B2** Passage segmentation | ● | | ○ | | ○ | | | ● | ○ | 5 | M | boundary check on a sample | now |
| 3 | **B3** Rhetorical-function annotation (Step 10) | ○ | | | ○ | ● | ● | | | | 4 | L | yes: double annotation, Cohen's kappa | after Step 9 |
| 4 | **B4** Verb–noun link and grammatical subject of nature words | | ● | ○ | ● | | | | | | 3 | L | yes | after B1 |
| 5 | **B5** Closing-formula extractor | ● | | ○ | | ○ | | | | | 3 | S | validation sample (≈100 ayahs) | now |
| 6 | **B6** Divine-referent rule for 1P/3MS/1S forms | | ○ | ● | ○ | | | | | | 3 | M | validation sample | after B1 |
| 7 | **B7** Verb-class list (create / sustain / destroy / praise / obey / refuse …) | | ● | | ● | | | | | | 2 | S | yes: short list, reviewed by hand | now (with Step 8) |
| 8 | **B8** Oath detector that fixes the first-*wāw* tagging | | | | | | | ● | ○ | | 2 | S | yes: every oath series checked by hand | now |
| 9 | **B9** Rebuild the gloss-based nature outputs on the strict lexicon | | | | | | | | ● | | 1 | M (mostly reruns) | no | after Step 9 |
| 10 | **B10** Hadith join with coverage normalisation | | | | | | | | | ● | 1 | S | spot-check of matches | after Step 9 |

### Suggested order

The impact rank and the build order differ, because the top builds wait on Step 9.

1. **Now, while the gloss labelling is under way** (none of these needs the mention table):
   * **B8, the oath detector.** It is small, can be checked completely by hand, and repairs a known
     defect.
   * **B5, the closing-formula extractor.** It works per ayah.
   * **B2, passage segmentation.** It works per surah.
   * **B7, the verb-class list.** Draft it with the Step 8 process-verb category. Both describe what
     is done to or by nature.
2. **After Step 9:** B1, then B6 and B4 (both use B1's columns), then B9 and B10.
3. **Step 10** is B3. It should use B1–B8 as context columns for annotators, with period and order
   columns hidden.

All builds are descriptive. None of them joins period or order data before Step 12.

## Per question

### Q1. Verse-ending cognition

* **Exists:**
  * Word positions and lemmas (QAC).
  * 1,360 of the 6,236 ayahs end in an imperfect verb; 412 of the 1,733 nature ayahs do. The most
    frequent final lemmas in nature ayahs include *ʿalima*, *shakara*, *ʿaqala*, *tadhakkara* and
    *tafakkara*.
  * The lemmas *āya* and *qawm* co-occur in 57 ayahs, 37 of them nature ayahs. This is a rough proxy
    for the *inna fī dhālika la-āyātin li-qawmin* frame.
* **Missing:**
  * A closing-formula extractor: the final 1–6 words, the frame (*la-āyāt li-qawm*,
    *laʿallakum*, *afalā*), the final verb's lemma, and its person (2MP *taʿqilūn* vs 3MP
    *yaʿqilūn*).
  * A link from a formula to the nature ayahs it closes when the formula ends a passage, not the
    ayah that holds the nature word. This needs B2.
* **Builds:** B5 ●, B2 ●, B3 ○.

### Q2. Verb aspect

* **Exists:** aspect (PERF / IMPF / IMPV) and voice on every verb (QAC). Task 2's secondary cluster 3
  is built around perfect verbs of divine action.
* **Missing:**
  * Which verb acts on a nature word. QAC has no syntax, so this needs B4 or a validated window
    heuristic.
  * A creating / sustaining / destroying verb class (B7).
* **Builds:** B1 ●, B4 ●, B7 ●, B6 ○.

### Q3. Divine voice (iltifāt)

* **Exists:** person, gender and number on every verb stem and pronoun suffix. Among the 1,733
  nature ayahs:
  * 401 contain a 1P verb ("We");
  * 1,093 contain a 3MS verb;
  * 106 contain a 1S verb;
  * 448 contain a 2MP verb.

  These counts cover any referent: prophets, people and angels also say "we", and 3MS covers any
  masculine-singular subject.
* **Missing:**
  * A speaker column per mention (B1).
  * A rule for when a 1P, 3MS or 1S form refers to God (B6).
  * An iltifāt detector: a change of divine person between consecutive ayahs, best within a passage
    (B2).
* **Builds:** B6 ●, B1 ●, B4 ○, B2 ○, B5 ○ (closing formulas often switch to 2nd-person address).

### Q4. Nature as actor

* **Exists:** verb agreement only. A 3FS verb next to *samāʾ* or *arḍ* is a weak cue. Task 2's
  secondary cluster 0 holds the prostration and praise ayahs (22:18, 13:15).
* **Missing:** syntax.
  * There is no Quranic treebank in the repository. `data/raw/github/UD_Arabic-PADT` is Modern
    Standard Arabic news text, and the `masader` treebank entries are catalogue records, not
    Quranic data.
  * Option (a): acquire the QAC syntactic treebank. This would be new raw data; check its licence
    and its partial coverage first, record provenance, and do not modify `data/raw/` after adding it.
  * Option (b): an agreement-based heuristic, checked by hand.
* **Builds:** B4 ●, B7 ●, B1 ○, B3 ○, B6 ○.

### Q5. Nature in argument

* **Exists:**
  * The interrogative prefix *a-* (`A:INTG`) and interrogative particles (POS `INTG`) in QAC.
  * Task 2: `A:INTG` is a top token of secondary cluster 3, and secondary cluster 1 is the polemic
    cluster (3MP, *kafara*, negation).
* **Missing:**
  * The rhetorical-function annotation (B3). Its category list should add "polemic / refutation"
    (Task 2).
  * A flag for rhetorical vs genuine questions.
  * Passage context (B2), because arguments often span several ayahs.
* **Builds:** B3 ●, B1 ○, B2 ○, B5 ○.

### Q6. Near-synonym tone

* **Exists:** the counts are small enough to list every case.
  * QAC lemma `riyH` covers *rīḥ* and *riyāḥ*, but **QAC's number feature already separates them**:
    19 singular (F) and 10 plural (FP). No surface-form parsing is needed.
  * *maṭar*: 7 tokens.
  * *ghayth*: 3 tokens.
* **Missing:**
  * A number column per mention (B1; trivial).
  * Tone labels, mercy vs punishment (B3).
* **Builds:** B3 ●, B1 ●. Results will be case lists, not statistics.

### Q7. Oaths by natural phenomena

* **Exists:**
  * 28 tokens tagged with the oath prefix `w:P`, in 26 surahs; 20 of them open an ayah.
  * 9 *ta-llāhi* oaths (prefix `ta+` on *Allāh*).
  * 20 tokens of the lemma *aqsama*. 8 are *lā uqsimu* (1S after *lā*: 56:75, 69:38, 70:40, 75:1,
    75:2, 81:15, 84:16, 90:1). The other 12 are oaths by people or of other persons (*aqsamū*,
    *tuqsimū*), which must be kept apart from oaths spoken in the divine voice.
* **Defect, quantified:**
  * QAC tags only the first oath *wāw* of a series. At least 21 ayahs that continue an oath series
    with *wa-/fa- + al- + noun* are tagged as conjunctions (for example 91:2). This is a lower
    bound: series continuing with indefinite nouns (52:2 *wa-kitābin*) are missed.
  * Of the 15 surahs whose first word carries *wa-*, 2 (51 *wa-dh-dhāriyāt*, 52 *wa-ṭ-ṭūr*) are not
    tagged as oaths at all.
* **Missing:** a corrected detector (B8). It should record:
  * the series start and end;
  * the sworn-by noun(s);
  * the oath type: *wa-* series, *lā uqsimu*, *ta-llāhi*, a human oath;
  * the oath's answer (*jawāb al-qasam*) where it can be located.

  Oaths are few enough to check every series by hand.
* **Builds:** B8 ●.

### Q8. Paired phenomena and recurring sequences

* **Exists:**
  * Task 1 co-occurrence embeddings.
  * `nature_engine` already has pairs (`n1_concept_association.csv`), motifs (`n2_motifs.csv`,
    strongest edge earth~sky) and ordered pairs (`n3_order.csv`, A-before-B counts).
  * `data/processed/world/nature_passages.csv` has 2,032 rows. These are runs of ayahs that share a
    domain, not a passage segmentation.
  * All of these are built on the gloss-rule matches.
* **Missing:**
  * A rebuild on the strict mention table (B9).
  * Passage segmentation (B2), so that sequences are counted within meaningful units.
  * Oath series from B8 (sworn-by objects form ordered sequences).
  * A null model that keeps surah structure, designed before testing.
* **Builds:** B9 ●, B2 ●, B8 ○.

### Q9. Which nature verses the hadith quotes

* **Exists:**
  * 690 of the 1,733 nature ayahs have at least one unambiguous quotation span (all ayahs: 1,979 of
    6,236).
  * 349 nature ayahs have at least one explicit, unambiguous citation (all ayahs: 1,009).
  * 10.3% of quotation spans are flagged formulaic.
* **Limits:**
  * There are 9 Sunni collections (65,765 reports; 1,594–26,363 each) and 27 Shia collections
    (26,975 reports; 45–3,075 each). Collection size varies by almost three orders of magnitude, so
    raw counts are biased toward large collections.
  * No collection has per-report grades (0 of 36).
* **Missing:**
  * The join to the final mention table (B10).
  * Normalisation by collection: report per collection, or per 1,000 reports.
  * A spot-check of matches.
  * Separate handling of formulaic or repeated phrases.
* **Builds:** B10 ●, B2 ○ (quotations that span several ayahs).

## Leakage safeguards already in place

* Per-surah model scores with period and order (`q2_surah_scores.csv`, from
  `src/exploratory/discover_atlas.py`) now go to the git-ignored
  `data/restricted/atlas_discovery/`. They are no longer in `results/`. A test keeps them out.
* `data/restricted/` is excluded from the feature catalogue and the analysis registry.
* Task 3 writes only aggregates.
* `results/exploratory/ml_scout/category_cluster_assignments.csv` must not be joined to any period
  or order source until P1 is pre-registered (`docs/research_questions.md`).
