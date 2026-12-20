# Knowledge Graph sources

Every dataset used by `src/kg`. Raw files are **never committed**; `python -m src.kg.download`
fetches them and checks SHA-256 sums against [raw_kg.lock.json](raw_kg.lock.json).
Sources of the older work (Tanzil text, QAC morphology, WordNet) are listed in the main README.

Reading the licence column: a classical book is in the public domain, but the *digital edition* can
carry its own terms. We use both kinds for research only, keep the text local, and commit only
counts, scores, identifiers and short citations.

| Layer | Source (pinned version) | Licence stated by publisher | What we use | Caveat |
|---|---|---|---|---|
| Tafsir | [MohamedRashad/Quran-Tafseer](https://huggingface.co/datasets/MohamedRashad/Quran-Tafseer) `a0c0045` (84 works, collected from altafsir.com) | Apache-2.0 (dataset card) | Arabic works, verse by verse | The card cannot grant rights over books still in copyright (recent authors). Text stays local; only numbers are published. Check with the publisher before any text release |
| Lexicons | [islamlab/arabic-lexicons](https://huggingface.co/datasets/islamlab/arabic-lexicons) `d450782` (from OpenITI and Shamela) | CC BY-NC-SA 4.0 | al-ʿAyn, al-Ṣiḥāḥ, Maqāyīs, Shams al-ʿUlūm, Tāj al-ʿArūs, by root | Non-commercial. Entry boundaries were cut by the publisher |
| Lexicons | [OpenITI](https://openiti.org) primary versions (file ids in `src/kg/download.py`) | CC BY-NC-SA 4.0 | al-Mufradāt, Lisān al-ʿArab, Ibn al-Jawzī *Nuzhat al-aʿyun*, al-ʿAskarī *al-Wujūh* | Non-commercial; transcription errors possible |
| Lexicon | [eliyahu-freedman/arabic-lexicon](https://github.com/eliyahu-freedman/arabic-lexicon) `cc7ee70` (Lane's Lexicon XML, Perseus) | CC BY-SA | Lane, English, by root | Its Lisān copy has volume 06 = volume 07 (identical files), so we take Lisān from OpenITI |
| Control text | OpenITI *dīwāns* tagged pre-Islamic (15 poets) | CC BY-NC-SA 4.0 | Control corpus | Authenticity of some pre-Islamic poetry is debated |
| Translations | [tanzil.net/trans](https://tanzil.net/trans/) (files as of 2026-12-20) | Non-commercial use; link back required; no re-listing | 9 English, 8 Urdu, 12 others | Not versioned upstream, hence the checksums |
| Hadith | [fawazahmed0/hadith-api](https://github.com/fawazahmed0/hadith-api) `df57907` | Unlicense | 7 collections, Arabic and English, with named graders | Compiled from public sites. Bukhari and Muslim carry no per-hadith grade there: their status comes from the collection |

## Looked at and not used

| Source | Why not |
|---|---|
| Asad and Abdel Haleem translations | In copyright, no open licence found |
| [mousadirksz/quran-analysis](https://github.com/mousadirksz/quran-analysis) (wujūh database, Lane) | Good work that overlaps ours, but **no licence file**. Ask the author before using |
| [QurSci-Onto](https://doi.org/10.18653/v1/2026.abjadnlp-1.22) (194 verses with scientific exegesis) | Cited as prior work for Phase 4; not rebuilt |
