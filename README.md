# Quran Computational Research

A reproducible, auditable data infrastructure for studying the text of the Qur'an
computationally: textual integrity across editions, morphology, structure, and how the text
refers to the natural world. Every dataset is traceable to raw sources, built by
deterministic scripts, and checked by independent audits and tests.

## Research rules

1. **Rigor and reproducibility.** Every result must be reproducible from documented code and
   data. Raw sources in `data/raw/` are never modified.
2. **No claims of divine origin, "scientific miracles", or numerical significance.** Patterns
   are reported as observations about the text, never as evidence of origin. Descriptive
   frequencies are fine; numerology is not (see "Archive policy").
3. **Exploratory unless pre-registered.** All results are exploratory unless a pre-registration
   was committed before the analysis ran. Pre-registered so far: atmosphere pilot test AP-1
   (`results/exploratory/atmosphere_pilot/PREREGISTRATION.md`, commit `ab71e13`).
4. **Counting conventions are explicit.** Word and letter counts depend on the edition and the
   rules used; always cite them (below).
5. **Audits stay independent of builders.** Audits re-implement the rules they check, and
   identity tests prove the copies match.
6. **Interpretive sources are context, not validation.** Tafsir and hadith record
   interpretive and transmission history. They never validate a scientific reading.

## Canonical counts

| Unit | Count |
|---|---|
| Ayahs | 6,236 |
| Words (letter-bearing whitespace tokens of Tanzil Uthmani, basmalah kept as in source) | 77,881 |
| Letters (Unicode category `Lo` only) | 327,514 |

Raw text has 82,459 whitespace tokens; 4,578 contain no letter (4,364 pause marks, 199 ۞,
15 ۩). QAC morphology aligns one-to-one for 77,425 words (448 basmalah words absent from QAC;
8 master words combined into 4 QAC tokens). Definitions, reconciliation tables, sensitivity of
the letter total to the rule, and the checks that enforce them are in
**[docs/word_count_conventions.md](docs/word_count_conventions.md)**.

## Data sources and license status

> **Repository visibility: private.** Items marked ⚠️ have unclear or restrictive
> redistribution terms for data **committed in this repository**. They must be resolved
> (removed, replaced with pointers, or cleared with the rights holder) **before the repository
> is made public or shared**.

### Raw sources committed in `data/raw/`

| Source | File(s) | License / terms | Status |
|---|---|---|---|
| Tanzil Quran text, Uthmani v1.1 (master text) | `quran-uthmani.txt` | CC BY 3.0 with Tanzil terms: verbatim copies only ("CHANGING IT IS NOT ALLOWED"), source must be credited with a link to tanzil.net, and the notice must be reproduced in files derived from it | ✅ Raw file kept verbatim with its notice. ⚠️ Derived CSVs in `data/processed/` reproduce substantial text without the notice, so the notice requirement must be met before any public release |
| Tanzil Quran text, Simple v1.1 | `quran-simple.xml`, `quran-simple-clean.txt` | Same Tanzil terms | ✅ Verbatim with notice; same note for derived files |
| Tanzil metadata (juz, hizb, ruku, page, sajda, revelation order) | `tanzil_metadata/quran-data.xml` | CC BY ("(C) 2008-2009 Tanzil.info", per file attribute) | ✅ Attribution required |
| Quranic Arabic Corpus morphology v0.4 (Kais Dukes, 2011) | `quranic-corpus-morphology-0.4.txt` | Header states "GNU General Public License" **and** verbatim-copies-only terms with attribution and a link to corpus.quran.com | ✅ Raw file verbatim with notice. ⚠️ The GPL label and the "no changes" rider conflict; derived morphology datasets are redistributed modified forms, so clarify before public release |
| Princeton WordNet 3.0 (via NLTK data) | `pwn30/corpora/wordnet.zip` | WordNet 3.0 license: use, copy, modify, distribute with the copyright notice on all copies | ✅ Notice is inside the zip |
| Collaborative Interlingual Index (ILI → PWN 3.0 map) | `cili/ili-map-pwn30.tab` | CC BY 4.0 (`cili/LICENSE`) | ✅ |
| Arabic WordNet 4.0 (S. Abdo) | `awn4 (1).xml.gz` | CC BY 4.0 (per its repository README) | ✅ Attribution required |

### Third-party repositories (not committed)

`data/raw/github/` (~2 GB of cloned repositories) is git-ignored. Each file actually used is
recorded with path and SHA-256 in the dataset manifests (`*.manifest.json`).

### Third-party text embedded in committed processed datasets

| Committed file(s) | Embedded content | Upstream terms | Status |
|---|---|---|---|
| `data/processed/world/tafsir_entries.csv`, `tafsir_nature_passages.csv` | **Full English text** of four tafsir works (Jalalayn, Tanwir al-Miqbas, al-Kashani, al-Qushayri), translations matching the altafsir.com / Royal Aal al-Bayt Institute series | QURAN-NLP: code is Apache 2.0, but "individual translations and tafaseer retain their own copyrights … Always clear rights before redistributing beyond research use" | ⚠️ **Unclear: rights not cleared.** Before any public release, replace the text with pointers (work, surah, ayah, source row) |
| `data/processed/world/word_semantic_domains.csv`, `nature_word_matches.csv` | Word-by-word English glosses | From `quran-bil-quran` (`wbw.en.json`, quran.com word-by-word); that repository has **no license file** | ⚠️ **Unclear** |
| `data/processed/atlas/ayah_text_editions.csv` | Full text of 9 Quran editions | Tanzil (terms above); Cairo 1924 via Corpus Coranicum (CC BY-SA 4.0, share-alike); Kemenag (no copyright on mushaf text under Indonesian regulation, per source metadata); DigitalKhatt (MIT); **QuranEnc text: "modified derivative with no grant", derived from Tanzil**; quran.db and quran-bil-quran: upstream license not documented | ⚠️ **Mixed.** Several editions lack a redistribution grant |
| `data/processed/world/hadith_*` | Pointers only (collection, row, number) plus matched Quran skeleton text and narrator names; no hadith text | Kaggle hadith/narrator data (license not recorded) | ✅ Pointers; narrator names are low risk |

## Folder map

```
data/
  raw/          immutable sources + SHA256SUMS.txt (never edited)
  processed/    source-specific parsing and derived tables
    atlas/      multi-edition concordance, structure, counting systems, Ayah Atlas
    world/      semantic domains, nature index, tafsir and hadith layers
  validated/    audited, research-ready feature tables (each with a manifest)
  reference/    curated reference artefacts (e.g. nature lexicon v1, pending review)
src/            builders and analysis scripts
  audit/        independent audits (re-implement the rules they check)
  atlas/        multi-source atlas builders
  world/        natural-world, tafsir and hadith layer builders
  exploratory/  exploratory and pre-registered analyses
tests/          unittest suite
docs/           conventions, dataset catalog, analysis registry, research documentation
results/        analysis outputs (exploratory unless pre-registered)
  exploratory/  discovery runs and the atmosphere pilot
archive/exploratory/  archived analyses, not maintained or cited (see below)
```

Indexes: [docs/feature_catalog.md](docs/feature_catalog.md) (every dataset, schema and
provenance) and [docs/analysis_registry.md](docs/analysis_registry.md) (every result and its
producing script).

## Setup

Requires Python 3.12 (developed on 3.12.16, macOS).

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

`requirements.txt` pins the exact versions the full test suite was run with. **Tested pandas
range: 2.2.3 – 3.1.1.** All three audits (`audit_feature_integration`,
`audit_ayah_morphology_composition`, `audit_surah_morphology`) pass across that range (commit
`7493dac`); the full suite was run with the pinned versions. WordNet data is committed in
`data/raw/pwn30/`, so no `nltk.download()` is needed.

## Running the tests and audits

The suite uses the standard-library `unittest` (pytest is not required):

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
`archive/exploratory/` with `git mv` (history preserved), together with a README explaining
why. Archived files are excluded from the feature catalog and analysis registry, are not
maintained, and must not be cited or used as inputs. Currently archived: the
"global numerical architecture" family (primality, digit sums, remainders mod 7/19/23/97 of
surah and count values). See [archive/exploratory/README.md](archive/exploratory/README.md).

## Key documents

* [docs/word_count_conventions.md](docs/word_count_conventions.md): canonical word and letter definitions
* [docs/ayah_atlas.md](docs/ayah_atlas.md): multi-edition atlas and first discovery run
* [docs/nature_science_program.md](docs/nature_science_program.md): natural-world layer, tafsir and hadith layers
* [results/exploratory/atmosphere_pilot/PILOT_DOSSIER.md](results/exploratory/atmosphere_pilot/PILOT_DOSSIER.md): first pre-registered pilot
