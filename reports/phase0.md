# Phase 0: audit

## What already exists, and is reused

| Asset | Where | Reused for |
|---|---|---|
| Verified word table (77,881 words) with QAC root, lemma, part of speech | `data/processed/unified_morphology_word_dataset.csv` | The spine of the graph. Not rebuilt |
| Nature index: 163 concepts, 1,735 verses | `data/processed/natural_world_mentions.csv` | Defines "nature verse" in every new study, so the definition was fixed before the questions were |
| Makki/Madani study (pre-registered, C1-C3 confirmed) | `docs/natural_world_preregistration.md`, `results/confirmatory/` | Finished. Not repeated |
| Noun-pair studies (D1, D5-D7) | `docs/nature_discovery.md` | Finished. Not repeated |
| Other exploratory tests (voice, aspect, questions; D10-D11 in progress on this machine) | `docs/FINDINGS.md` | Finished or owned by another working session. Not touched |
| English tafsir (4 works), 92,740 hadith reports **without grades** | `src/world/` | Extended: 80+ Arabic tafsirs with dates, and graded hadith |
| Scientific-literature slots in the passage dossiers (empty) | `nature_passage_dossiers.csv` | Filled in Phase 4 |

## What did not exist

Root meanings from dictionaries; Arabic tafsir with dates and schools; Urdu translations; hadith
grades; any science facts with citations; any test on a control text.

## Decisions

* **Structure.** New folders: `src/kg/`, `prereg/`, `reports/`, `notebooks/`, `data/processed/kg/`,
  `results/kg/`. **Old files are not moved**: about 150 manifests, the registry and a frozen
  pre-registration record exact paths and hashes, and moving them would break the proof of order.
* **Environment.** The old pins stay in `requirements.txt`. New tools live in `.venv-embed`
  (`requirements-kg.txt`).
* **Storage.** The graph is one DuckDB file you can query with SQL. It holds licensed text, so it
  stays local. Git gets code, counts and scores.
* **No duplicates of other people's work.** See "Looked at and not used" in
  [data/SOURCES.md](../data/SOURCES.md).

## Failed or limited

* The Lisān al-ʿArab copy bundled with the Lane repository has two identical volumes, so one is
  missing. Replaced by the OpenITI text.
* Bukhari and Muslim have no per-hadith grades in the open source used.
