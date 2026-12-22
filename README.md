# Quran Computational Research

A careful, repeatable study of the Qur'an with data and code. The first big question:

> **How does the Qur'an talk about the natural world, and does that change over the course of
> revelation?**

Everything here can be rebuilt from the raw sources with one command, gives the same output
every time, and is checked by tests. Results describe **how the text is written**. They are never
offered as proof of where it came from.

## In one minute

* **What we have built:** a verified word-by-word dataset of the Qur'an (6,236 ayahs, 77,881
  words), a list of 162 nature concepts, and a table of every nature word in the text (3,099
  mentions in 1,735 ayahs), with grammar details for each one.
* **What we have found:** 12 exploratory findings and 3 confirmed ones (see below). The plain-language
  list is in **[docs/FINDINGS.md](docs/FINDINGS.md)**.
* **First confirmed results (pre-registered):** in Madani surahs, nature verses are about twice
  as often framed as rulings, and about half as often an appeal to "look" or "have you not seen".
  Predictions were frozen before the Makki/Madani labels were read
  ([docs/natural_world_preregistration.md](docs/natural_world_preregistration.md)).
* **What is waiting on people, not code:** four short review sheets (see
  [docs/review/README.md](docs/review/README.md)).

## New direction: the Qur'an Knowledge Graph

Since 2026-12-20 the project also links every word to its root, its classical dictionary meanings,
dated tafsirs, translations, graded hadith and cited science facts, and uses that to ask questions
that have not been tested with data. Four layers are always kept apart and labelled: **(a)** the
Arabic text, **(b)** what scholars said it means, **(c)** what science says now, **(d)** our own
hypotheses.

* **Results so far:** five pre-registered studies were run. Four predictions failed; the fifth shows that loose
  "scientific matching" finds nonsense facts as easily as real ones. Summary: [reports/phase7.md](reports/phase7.md)
* Reports, phase by phase: [reports/](reports/)
* Pre-registrations, each committed before its test was run: [prereg/](prereg/)
* Sources and licences: [data/SOURCES.md](data/SOURCES.md)
* Code: `src/kg/`. Setup: `uv venv --python 3.12 .venv-embed`, then
  `uv pip install --python .venv-embed/bin/python -r requirements-kg.txt`

## What we have found

### Confirmed (pre-registered, run once)

| # | In plain words | How sure |
|---|---|---|
| C3 | **Arguing *from* nature ("have you not seen …?", "look at …") is a Makki form**: half as common in Madani nature verses. | Strong |
| C2 | **Madani surahs put nature inside rulings** ("O you who believe …", commands): twice as common. | Moderate |
| C1 | **At equal verse length, Makki verses mention nature more.** | Weak–moderate |

The fixed order of nature pairs is the **same** in both periods. One prediction was **reversed**:
within Makki surahs nature does not fade along the traditional order (it rises; not with
Nöldeke's order).

### Exploratory

All exploratory: real patterns in the text, but not yet confirmed by a test written in advance
of the data. Details and caveats: [docs/FINDINGS.md](docs/FINDINGS.md) and
[docs/nature_discovery.md](docs/nature_discovery.md).

| # | In plain words | How sure |
|---|---|---|
| 1 | **Nature words come in a fixed order.** Sky before earth (201 of 222 times), night before day (40/42), sun before moon (17/18), hearing before sight (13/14). | High |
| 4 | **"We" tells history, "He" tells the cosmos.** Destroying, saving and sending messengers is mostly "We"; giving life and death and ordering nature is mostly "He". | Moderate–high |
| 9 | **The earlier thing comes first in fixed pairs** (parents → children, morning → evening, this world → hereafter). | Lead: human check pending |
| 10 | **Near nature words, the same verb leans toward the ongoing form** (*yunzilu*, "He sends down", rather than *anzala*, "He sent down"). Creation verbs lean the other way, toward a finished act. | Moderate (small effect) |
| 11 | **Nature verses don't ask more questions, but they ask "have you not …?" and tell you to look.** Verbs of seeing are almost twice as common in them, in the same surah at the same verse length. | Moderate (the "have you not" part is a lead) |
| 12 | **Classical commentary links verses that word matching cannot.** Three similarity methods together find only 37 % of Ibn Kathir's 5,367 cross-surah links in their top 100; 22 % share no Arabic root. | Moderate (one commentator) |

**Things that turned out *not* to be true** (also useful):
* The famous switch to "We" at rain and plants (6:99, 27:60) is not a general pattern.
* Nature content does not predict the verse ending ("for people who reflect …").
* The order of "X and Y" pairs is not explained by word length, frequency, gender or broad
  meaning.
* "Earth before sky means the verse is about *you*" failed its replication. Do not cite it.

## Where the project stands

| Phase | Status |
|---|---|
| 1. Foundation: verified counts, audits, licences | ✅ Done |
| 2. Revelation table (Makki/Madani, order) | ✅ Done, kept hidden from the nature analyses |
| 3. Machine-learning scouting (clusters, embeddings, style model) | ✅ Done (exploratory) |
| 4. Nature dataset: concept list, mention table, grammar columns | 🟡 Built; final version waits on the human review sheets |
| 5. Exploratory tests (D1–D11) | 🟡 Ongoing: 11 tests run, 12 findings |
| 6. Pre-registration: write the predictions down before looking | ✅ Frozen 2026-12-16: [docs/natural_world_preregistration.md](docs/natural_world_preregistration.md) |
| 7. Confirmatory tests, including change across revelation | ✅ Run once (d06c996): C1–C3 confirmed, S1 reversed |

## The questions

| # | Question | Tested so far |
|---|---|---|
| 1 | Does the kind of nature in a verse predict how it ends ("for people who reflect / understand …")? | D4: no |
| 2 | Is creation told as a finished act and its upkeep as ongoing? | D8: partly yes |
| 3 | Which nature acts go with "We" and which with "He"? | D2, D2b |
| 4 | When is nature the actor (praising, prostrating, obeying)? | Needs syntax data |
| 5 | How is nature used in argument (questions, polemic)? | D9 |
| 6 | Do near-synonyms differ in tone (*rīḥ* vs *riyāḥ*, wind)? | D3: lead |
| 7 | Oaths by natural things ("by the sun …") | Detector built, not tested |
| 8 | Fixed pairs and sequences | D1, D5, D6, D7 |
| 9 | Which nature verses the hadith quote | Not started |

Status and data needs per question: [docs/research_questions.md](docs/research_questions.md).

## The rules we follow

1. **Repeatable.** Raw sources are never edited; every output is rebuilt the same way, byte for
   byte.
2. **No miracle or number claims.** Patterns describe the text. No "scientific miracles", no
   numerology (old analyses of that kind are archived, see below).
3. **Exploratory unless written down first.** A result only counts as confirmed if its test was
   committed before the data was looked at.
4. **Blind.** Nature data is never joined to revelation period or order before the
   pre-registration. Human reviewers label with that information hidden.
5. **Control for verse length.** Length alone separates Makki from Madani surahs very well
   (AUC 0.89), so every comparison over time must control for it.
6. **Say how you counted.** Word and letter counts depend on the edition and the rules used.
7. **Checks are independent.** Audits re-implement the rules they check.
8. **Tafsir and hadith are context, not proof.** They show how the text was read; they never
   validate a scientific reading.

## Counts we use

| Unit | Count |
|---|---|
| Ayahs | 6,236 |
| Words (Tanzil Uthmani, basmalah kept as in the source) | 77,881 |
| Letters (Unicode letters only) | 327,514 |

The letter total can change by almost 4 % under other rules, so any letter claim names its rule.
Full definitions: [docs/word_count_conventions.md](docs/word_count_conventions.md).

## Try it

Needs Python 3.12.

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m unittest discover -s tests
```

Run one exploratory test, for example D9 (nature in questions):

```sh
./.venv/bin/python -m src.exploratory.nature_questions
```

Check that the raw sources are untouched:

```sh
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

## Where things are

```
data/raw/          original sources, never edited (with checksums)
data/processed/    tables built from them (word table, nature mentions, grammar)
data/validated/    audited, research-ready tables
data/reference/    the nature concept list
data/restricted/   not in git: text we may not share, blind keys
src/               the code that builds everything
src/exploratory/   the tests D1–D11 and the ML scouting
tests/             automatic checks
results/           outputs of every analysis
docs/              findings, methods, questions, review sheets
archive/           old analyses that broke the rules, kept but not used
```

Every dataset is listed in [docs/feature_catalog.md](docs/feature_catalog.md) and every result
in [docs/analysis_registry.md](docs/analysis_registry.md).

## Sources and licences

> **This repository is private.** Some sources (⚠️) have unclear sharing terms and must be
> settled before anything is made public. Plan: [docs/public_release_plan.md](docs/public_release_plan.md).

| Source | Terms | Status |
|---|---|---|
| Tanzil Qur'an text and metadata | CC BY 3.0 / CC BY, credit to tanzil.net | ✅ (derived files need the notice before release) |
| Tanzil revelation-order page | No licence stated | ⚠️ |
| Quranic Arabic Corpus morphology v0.4 | GPL and "verbatim only", which conflict | ⚠️ |
| Wikipedia chapter list (Nöldeke order) | CC BY-SA 4.0 | ✅ |
| WordNet 3.0, CILI, Arabic WordNet | WordNet licence, CC BY 4.0 | ✅ |

English tafsir, word-by-word glosses, other editions' full text and the WikiIslam snapshot are
kept only on the local machine in `data/restricted/`, never committed going forward. Revelation
sources and checks: [docs/revelation_sources.md](docs/revelation_sources.md).

## Archive

Analyses outside the rules are moved, not deleted, to `archive/exploratory/`, and are never cited.
Currently archived: the "numerical architecture" family (primes, digit sums, remainders mod
7/19/23/97). See [archive/exploratory/README.md](archive/exploratory/README.md).

## More to read

* [docs/FINDINGS.md](docs/FINDINGS.md): everything found so far, in plain words
* [docs/research_questions.md](docs/research_questions.md): the questions and their status
* [docs/data_gap_report.md](docs/data_gap_report.md): what to build next
* [docs/natural_world_preregistration.md](docs/natural_world_preregistration.md): the frozen pre-registration (predictions for the change across revelation)
* [docs/review/README.md](docs/review/README.md): the human review sheets
* [docs/citation_network.md](docs/citation_network.md): how Ibn Kathir explains the Qur'an by the Qur'an (D11), with seven readings
* [docs/open_meaning.md](docs/open_meaning.md): which verses are open to several readings (D10, no supported result)
* [docs/nature_discovery.md](docs/nature_discovery.md): full methods and numbers for D1–D9

## Author

Haider Imran, BS Data Science, Air University.
