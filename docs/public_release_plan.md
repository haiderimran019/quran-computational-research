# Public release plan

**Status:** plan only (2026-11-27). The repository stays **private**. No history is rewritten
now. This document records how a future public repository would hold only code, pointers and
fetch scripts, so that third-party text with uncleared rights is never redistributed.

This is a project plan, not legal advice. Rights questions marked "decision needed" should be
settled with the rights holders before release.

## 1. Why a separate public repository

The private repository's history contains committed files with third-party text whose
redistribution rights are not cleared (§2). Removing them from future commits does not remove
them from history. A public release therefore starts as a **fresh repository with no carried-over
history**, built from a reviewed export of the private one. History rewriting of the private
repository is not required and not planned.

## 2. Inventory of uncleared text (as of 2026-11-27)

| Committed file | Size | Embedded content | Upstream terms | Read by |
|---|---|---|---|---|
| `data/processed/world/tafsir_entries.csv` | 7.4 MB | Full English text of 4 tafsir works | QURAN-NLP: data "retain their own copyrights … clear rights before redistributing" | `src/world/build_tafsir_layer.py`, `build_passage_dossiers.py`, `tests/test_world.py` |
| `data/processed/world/tafsir_nature_passages.csv` | 4.2 MB | Same tafsir text, grouped by passage | as above | `build_tafsir_layer.py` (writes it) |
| `data/processed/world/word_semantic_domains.csv` | 14 MB | Word-by-word English glosses (column `gloss_en`) | `quran-bil-quran` has no license file | `build_semantic_domains.py`, `build_nature_index.py`, `atmosphere_pilot_verify.py` |
| `data/processed/world/nature_word_matches.csv` | 260 KB | Same glosses (column `gloss_en`) | as above | `build_nature_index.py`, `explore_nature.py`, `atmosphere_pilot*.py`, `tests/test_world.py` |
| `data/processed/atlas/ayah_text_editions.csv` | 20 MB | Full text of 9 Quran editions (column `text`) | Mixed: QuranEnc "no grant"; quran.db / quran-bil-quran undocumented; Cairo 1924 CC BY-SA 4.0 | `build_edition_concordance.py`, `build_counting_systems.py`, `build_hadith_layer.py` |

Also to resolve before release (decision needed):

* **Tanzil notice in derived files.** Tanzil's terms require its notice in files "derived from or
  containing substantial portion of this text". Derived CSVs that reproduce Quran text
  (`master_word_dataset.csv`, `master_letter_dataset.csv`, morphology word tables, atlas text
  columns) do not carry it.
* **QAC v0.4 terms.** The header says "GNU General Public License" and also "verbatim copies
  only". Derived morphology tables are modified forms. Clarify with corpus.quran.com, or ship
  only fetch-and-build scripts for QAC-derived tables.
* **Revelation sources (added 2026-11-28; see `docs/revelation_sources.md`).**
  * Tanzil "Revelation Order" page (`data/raw/tanzil_revelation_order/revelation_order.html`):
    **no license stated** (footer "Tanzil © 2007–2026"). The derived tables hold facts (order,
    period) plus verbatim exception notes; clarify reuse terms with Tanzil, or ship a fetch script.
  * Wikipedia wikitext (`data/raw/noldeke_secondary/…wikitext`): CC BY-SA 4.0, so attribution and
    share-alike apply to redistributed text.
  * WikiIslam Internet Archive snapshot: **CC BY-NC 3.0 (non-commercial)**. Kept only in
    git-ignored `data/restricted/noldeke_secondary/` (never committed). A public release must use a
    fetch script pointing to the archive URL.
  * Future check: King Fahd (Madinah) mushaf (KFGQPC print) for period labels and any stated
    exceptions. Terms of use for any digital copy must be reviewed before it is added.

`.gitignore` already excludes these five files and the folder `data/restricted/`. The rules take
effect for the five files only once they are untracked (§5, step 1).

## 3. What the public repository contains

| Kept | Form |
|---|---|
| All code: `src/`, `tests/` | as is |
| Documentation: `docs/`, `README.md`, archive README | reviewed for quoted third-party text |
| Manifests (`*.manifest.json`), catalog and registry | as is (paths and hashes, no text) |
| `requirements.txt` | as is |
| Fetch scripts (new, `scripts/fetch_sources.py`) | download each source from its upstream URL and verify SHA-256 against a committed lock file |
| Raw sources with a clear redistribution grant | verbatim with their notices: Tanzil text and metadata, Princeton WordNet 3.0, CILI, Arabic WordNet 4.0 (CC BY 4.0) |
| Derived datasets without third-party text | e.g. counts, coordinates, alignment statuses, concept tags, hadith pointers |
| **Pointer versions** of the uncleared tables (§4) | text columns replaced by pointers |

Not included: `data/raw/github/` clones, `data/restricted/`, the five uncleared files, and any
derived file whose rights are not cleared (decision list in §2).

## 4. Pointer formats

Each pointer must let a user who fetched the source locally regenerate the text exactly.

| Table | Replace column(s) | With pointer columns |
|---|---|---|
| `tafsir_entries` | `text` | `work`, `surah`, `ayah`, `source_path`, `source_row`, `source_sha256`, `text_sha256` |
| `tafsir_nature_passages` | `text` | list of `(work, surah, ayah)` keys; text rebuilt locally from `tafsir_entries` |
| `word_semantic_domains`, `nature_word_matches` | `gloss_en` | `gloss_source` (file + key `surah:ayah` + word index), `gloss_sha256` |
| `ayah_text_editions` | `text`, `skeleton_tokens` | `edition`, `surah`, `ayah`, `source_path`, `source_sha256`, `text_sha256` (counts and lengths stay) |

`text_sha256` lets a user confirm that their fetched copy matches the text the analyses used.
Pointer tables are generated by builders that write full-text versions only to `data/restricted/`
(git-ignored) and pointer versions to `data/processed/`.

## 5. Steps (when a release is decided)

1. In the private repository, untrack the five files with `git rm --cached` (files stay on disk
   and in history), so the existing `.gitignore` rules apply from then on.
2. Change the four builders that write uncleared text (`build_tafsir_layer.py`,
   `build_semantic_domains.py`, `build_nature_index.py`, `build_edition_concordance.py`) to write
   full text to `data/restricted/` and pointer tables to `data/processed/`. Update their
   consumers to read text from `data/restricted/` when needed.
3. Add `scripts/fetch_sources.py` with a lock file (`sources.lock.json`: name, URL, commit or
   version, license, SHA-256) covering every `data/raw/github/` file the builders read.
4. Add a **release guard test**: no committed CSV may contain the columns `text` (tafsir,
   editions) or `gloss_en`, and no committed file may contain a sample of known tafsir sentences.
5. Resolve the §2 decisions (Tanzil notice in derived files; QAC terms; any edition without a
   grant), and record each decision in this document.
6. Export: copy the reviewed tree (step 3 contents only) into a new repository with a single
   initial commit; run fetch → build → full test suite from a clean clone to prove
   reproducibility.
7. Add a LICENSE for the project's own code and documentation, plus a NOTICE file listing every
   third-party source, its license, and the required attribution text.

## 6. Acceptance criteria for a public release

* A clean clone, followed by `fetch_sources.py`, the builders, and
  `python -m unittest discover -s tests`, reproduces all committed derived datasets
  (hash-identical) and passes all tests.
* The release guard test passes: no uncleared third-party text in any committed file.
* Every bundled third-party file carries its required notice, and NOTICE lists all sources.
* All §2 decisions are recorded with their outcome.
