# Quran Computational Research

A reproducible, auditable dataset and research programme for studying the Qur'an
computationally, starting with one question:

> **How does the Qur'an use the natural world, and does that use change across revelation?**

Every dataset traces back to raw sources, is built by deterministic scripts, and is checked by
independent audits and tests. Results are reported as observations about the text. They are
never offered as evidence of origin.

## Project status

| Phase | Status |
|---|---|
| 1. Foundation: verified counts, counting conventions, audits, licences | Done |
| 2. Revelation table: Makki/Madani, revelation order, ayah-level exceptions | Done (validated) |
| 3. Exploratory ML scouting: lexicon gaps, category discovery, style benchmark, data-gap report | Done (exploratory) |
| 4. Natural-world dataset: lexicon, mention table, annotation guide | In progress: mention-table builder done (strict only, [docs/natural_world_mentions.md](docs/natural_world_mentions.md)); B1 grammar columns done ([docs/natural_world_mention_grammar.md](docs/natural_world_mention_grammar.md)); waiting on the human review queue ([docs/review/README.md](docs/review/README.md)) |
| 5. Pre-registration and confirmatory tests | Not started |

## Research questions

The main question has two parts. *How* the Qur'an uses nature is descriptive and is explored
now. *Whether that changes across revelation* is confirmatory, so it waits for a committed
pre-registration, and period and order stay out of every analysis until then.

| # | Sub-question |
|---|---|
| 1 | **Verse-ending cognition:** does the phenomenon in a nature verse predict its closing formula ("for people who reflect / understand / listen …")? |
| 2 | **Verb aspect:** is the creation of nature told in the perfect and its sustaining in the imperfect? |
| 3 | **Divine voice:** which phenomena go with "We" and which with "He" (iltifāt)? |
| 4 | **Nature as actor:** when is nature the grammatical subject, and what does it do (praise, prostrate, obey, refuse)? |
| 5 | **Nature in argument:** rhetorical questions and polemic that use nature |
| 6 | **Near-synonym tone:** rīḥ vs riyāḥ (wind), maṭar vs ghayth (rain) |
| 7 | **Oaths** by natural phenomena |
| 8 | **Paired phenomena** and recurring sequences |
| 9 | **Hadith uptake:** which nature verses the hadith literature quotes |

**What has been found so far** (all exploratory) is summarised in plain language in
**[docs/FINDINGS.md](docs/FINDINGS.md)**.

Status, required data and open gaps for each question are in
**[docs/research_questions.md](docs/research_questions.md)**. The builds that unlock them are
ranked in **[docs/data_gap_report.md](docs/data_gap_report.md)**.

## Research rules

1. **Rigor and reproducibility.** Every result must be reproducible from documented code and
   data. Raw sources in `data/raw/` are never modified, and outputs are byte-identical on rerun.
2. **No claims of divine origin, "scientific miracles" or numerical significance.** Patterns
   are observations about the text. Descriptive frequencies are fine; numerology is not (see
   "Archive policy").
3. **Exploratory unless pre-registered.** A result is confirmatory only if its pre-registration
   was committed before the analysis ran. Pre-registered so far: atmosphere pilot AP-1
   (`results/exploratory/atmosphere_pilot/PREREGISTRATION.md`).
4. **Blindness.** Nature data, clusters, labels and annotations are never joined to revelation
   period or order before the relevant pre-registration. Annotators label with period and
   order hidden.
5. **Length control.** Any comparison across revelation periods controls for ayah length:
   length alone separates Makki from Madani surahs with AUC 0.89.
6. **Counting conventions are explicit.** Word and letter counts depend on the edition and
   the rules used; always cite them (below).
7. **Audits stay independent of builders.** Audits re-implement the rules they check, and
   identity tests prove the copies match.
8. **Interpretive sources are context, not validation.** Tafsir and hadith record interpretive
   and transmission history. They never validate a scientific reading.

## Canonical counts

| Unit | Count |
|---|---|
| Ayahs | 6,236 |
| Words (letter-bearing whitespace tokens of Tanzil Uthmani, basmalah kept as in source) | 77,881 |
| Letters (Unicode category `Lo` only) | 327,514 |

The raw text has 82,459 whitespace tokens; 4,578 contain no letter (4,364 pause marks, 199 ۞,
15 ۩). QAC morphology aligns one-to-one for 77,425 words (448 basmalah words are absent from
QAC; 8 master words are combined into 4 QAC tokens). Word counts are cross-checked against 3
independent editions. The letter total changes by up to 12,867 (3.9%) depending on the letter
rule, so letter-count claims always name the rule. Full definitions, reconciliation tables and
the checks that enforce them are in
**[docs/word_count_conventions.md](docs/word_count_conventions.md)**.

## Validated datasets

| Dataset | Contents |
|---|---|
| `data/validated/ayah_morphology_features.csv` | Per-ayah morphology features |
| `data/validated/ayah_morphology_composition_features.csv` | Per-ayah part-of-speech composition |
| `data/validated/surah_revelation.csv` | Period (86 Makki / 28 Madani) and revelation order for all 114 surahs, from Tanzil's table citing al-Zanjānī |
| `data/validated/surah_revelation_exceptions.csv` | 77 ayah-level exception claims, kept verbatim as source claims |

Sources, parsing rules and cross-checks for the revelation tables are in
[docs/revelation_sources.md](docs/revelation_sources.md). Nöldeke's chronology is kept separately
as an interim, unverified secondary ordering (`data/processed/revelation/`).

## Exploratory findings so far

All exploratory and not pre-registered. Details in `results/exploratory/ml_scout/` and
`results/exploratory/nature_discovery/`.

- **Nature words group by role, not by science category.** Embeddings built from the Qur'an's
  own co-occurrences place sun, moon, star, night and day together, and maṭar (rain) near
  "stones". Parts of the lexicon's "mathematics" domain turn out to be inheritance law.
- **Nature ayahs cluster by speaker and addressee:** divine "We" acting, direct commands,
  statements about disbelievers, prophetic dialogue, cosmic-upheaval scenes. Structure is weak
  (silhouette under 0.1), so these are tendencies.
- **Style alone recovers the Makki/Madani split** (surah AUC 0.93; 0.92 without proper nouns
  and the disjoined letters), but ayah length does most of the work.
- **Nature concepts come in a near-fixed order** (`docs/nature_discovery.md`, D1). Sky comes
  before earth in 201 of 222 ayahs, night before day in 40 of 42, sun before moon in 17 of 18,
  hearing before sight in 13 of 14. 82.6 % of ordered pairs follow their pair's majority
  direction, against 62.4 % when the order inside each ayah is shuffled (p < 0.001), with half
  the expected intransitive triads. A post hoc lead (earth-first reversals say "for you",
  *lakum*) failed a replication test fixed in advance on 29 other pairs, and is not claimed.
- **"We" is the voice of intervention in history, "He" of cosmic acts** (D2). Sending, revealing,
  drowning, destroying and saving lean "We"; giving life and death, subjugating and originating
  lean "He" (BH q < 0.05). A within-verb test fixed in advance agrees: the same verb is in
  "We" 63 % of the time in narrative ayahs vs 42 % elsewhere (p = 0.0001). Referents are not yet
  checked by hand. The well-known switch to "We"
  at vegetation (6:99, 27:60) is not a general pattern: three tests are null.
- **Plural wind (*riyāḥ*) is never near punishment; the punishment winds are singular** (D3,
  0/10 vs 5–10/19; small n, not significant with the planned cue list). Nature content does not
  predict the closing formula beyond its frame (D4, p = 0.15).
- **The order of "X and Y" pairs is fixed, but not by form** (D5, test fixed in advance). Of 133
  noun pairs that occur more than once, 92 % always come in the same order. Yet none of the
  ordering tendencies found in other languages (shorter, more frequent, masculine or singular
  word first) holds: shares 0.45–0.54 over 107–519 pair types, all q > 0.38. An ML model on the
  same features does no better than chance.
- **Nor is the order set by broad meaning classes** (D6, test fixed in advance, blind lemma
  coding). Animate-first, concrete-first and positive-first all fail (shares 0.40–0.59, all
  q ≥ 0.08). A second blind coder showed that the repo's automatic WordNet classes are wrong for
  about a quarter of these lemmas (κ = 0.62). With corrected classes, the animacy and
  concreteness shares are 0.47–0.49. Seven general constraints tested, none holds: each pair
  keeps its own fixed order (sky→earth but fear→hope).
- **But time order does show up pair by pair** (D7, test fixed in advance, blind pair coding by
  two LLM coders, κ = 0.82). When two nouns stand in a clear sequence, the earlier comes first in
  27 of 33 pairs (q = 0.001): parents→children, morning→evening, this world→hereafter. Cause first
  also passes (19/26, q = 0.04); greater first does not (q = 0.11). A clean recheck holds for
  earlier first (20/26, p = 0.009). Caveats: few decided pairs, and LLM coders know the Quranic
  order (a guesser was 96 % right), so human coders are needed before this counts as a finding.

## Human review

`docs/review/gloss_disambiguation_review.csv` holds 281 word occurrences whose sense (for
example ʿayn as eye or spring) was previously decided from unlicensed English glosses. They are
being labelled blind from the Arabic. The rule-based guess is kept out of the repository so it
cannot bias the labels. Instructions are in [docs/review/README.md](docs/review/README.md).

## Data sources and licence status

> **Repository visibility: private.** Items marked ⚠️ have unclear or restrictive
> redistribution terms. They must be resolved before the repository is made public. The plan
> for a public release (a fresh repository holding code, pointers and fetch scripts only) is in
> [docs/public_release_plan.md](docs/public_release_plan.md).

### Raw sources committed in `data/raw/`

| Source | Licence / terms | Status |
|---|---|---|
| Tanzil Quran text, Uthmani and Simple v1.1 | CC BY 3.0 with Tanzil terms (verbatim copies only, credit with a link to tanzil.net, notice reproduced in derived files) | ✅ Raw files verbatim with notice. ⚠️ Derived CSVs need the notice before public release |
| Tanzil metadata (juz, hizb, ruku, page, sajda, revelation order) | CC BY | ✅ Attribution required |
| Tanzil revelation-order page (snapshot) | No licence stated | ⚠️ Review before public release |
| Quranic Arabic Corpus morphology v0.4 (Kais Dukes, 2011) | Header says GNU GPL and also verbatim copies only | ⚠️ The two terms conflict; clarify before public release |
| Wikipedia chapter-list wikitext (Nöldeke column) | CC BY-SA 4.0 | ✅ Attribution and share-alike |
| Princeton WordNet 3.0, CILI, Arabic WordNet 4.0 | WordNet licence; CC BY 4.0; CC BY 4.0 | ✅ Notices kept |

### Kept local only (git-ignored, never committed going forward)

| Content | Why |
|---|---|
| English tafsir text (four works), word-by-word English glosses, full text of 9 editions | Redistribution rights not cleared |
| WikiIslam snapshot used to cross-check the revelation table | CC BY-NC (non-commercial) |
| Review blind key, per-surah prediction scores | Kept out of sight to protect blind labelling and blind tests |

These live in `data/restricted/`. Builders read them from there and skip cleanly if they are
absent. Some of these files exist in earlier commits; the public release plan explains why a
fresh repository is used instead of rewriting history.

## Folder map

```
data/
  raw/          immutable sources + SHA256SUMS.txt (never edited)
  processed/    source-specific parsing and derived tables
    atlas/      multi-edition concordance, structure, counting systems
    revelation/ interim Nöldeke ordering
    world/      semantic domains, nature index, tafsir and hadith layers
  validated/    audited, research-ready tables (each with a manifest)
  reference/    curated references (nature lexicon v1, pending review)
  restricted/   git-ignored: uncleared text and blind keys
src/            builders and analysis scripts
  audit/        independent audits
  atlas/        multi-edition atlas builders
  world/        natural-world, tafsir and hadith layers
  review/       review-sheet builders (with an overwrite guard)
  exploratory/  exploratory and pre-registered analyses, ML scouting
tests/          unittest suite
docs/           conventions, research questions, catalog, registry, review sheets
results/        analysis outputs (exploratory unless pre-registered)
archive/exploratory/  archived analyses, not maintained or cited
```

Indexes: [docs/feature_catalog.md](docs/feature_catalog.md) (every dataset, schema and
provenance) and [docs/analysis_registry.md](docs/analysis_registry.md) (every result, its
producing script and whether it was pre-registered).

## Setup

Requires Python 3.12.

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

`requirements.txt` pins the exact versions the full test suite was run with. Tested pandas
range for the audits: 2.2.3 – 3.1.1. WordNet data is committed in `data/raw/pwn30/`, so no
`nltk.download()` is needed.

## Running the tests and audits

```sh
./.venv/bin/python -m unittest discover -s tests
```

Individual audits:

```sh
./.venv/bin/python -m src.audit.audit_feature_integration
./.venv/bin/python -m src.audit.audit_morphology_alignment
./.venv/bin/python -m src.audit.audit_ayah_morphology_composition
./.venv/bin/python -m src.audit.audit_surah_morphology
```

Verify raw-source checksums:

```sh
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

## Archive policy

Analyses that fall outside the research rules are moved, never deleted, to
`archive/exploratory/` with `git mv`, with a README explaining why. Archived files are excluded
from the catalog and registry and must not be cited or used as inputs. Currently archived: the
"global numerical architecture" family (primality, digit sums, and remainders mod 7/19/23/97 of
surah and count values). See [archive/exploratory/README.md](archive/exploratory/README.md).

## Key documents

* [docs/research_questions.md](docs/research_questions.md): the main question, nine sub-questions and their status
* [docs/data_gap_report.md](docs/data_gap_report.md): what to build next, ranked by how many questions it unlocks
* [docs/word_count_conventions.md](docs/word_count_conventions.md): canonical word and letter definitions
* [docs/revelation_sources.md](docs/revelation_sources.md): revelation table sources and checks
* [docs/ayah_atlas.md](docs/ayah_atlas.md): multi-edition atlas and edition lineage
* [docs/nature_science_program.md](docs/nature_science_program.md): natural-world, tafsir and hadith layers
* [docs/public_release_plan.md](docs/public_release_plan.md): licence review and public release plan

## Author

Haider Imran, BS Data Science, Air University.
