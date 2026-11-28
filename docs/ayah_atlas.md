# Multi-source Ayah Atlas and first discovery run

**Status:** built 2026-11-26. Atlas = processed layer (not yet promoted to `data/validated/`).
Discovery results = **exploratory**, `results/exploratory/atlas_discovery/`.

## 1. What was built (`src/atlas/`, outputs in `data/processed/atlas/`)

| Family | Builder | Output | Source(s) |
|---|---|---|---|
| Edition concordance | `build_edition_concordance.py` | `ayah_text_editions.csv`, `ayah_edition_concordance.csv`, `edition_token_discrepancies.csv`, `edition_ayah_boundary_differences.csv`, `edition_concordance_summary.csv` | 9 texts (below) |
| Structure | `build_structure.py` | `ayah_structure.csv` | Tanzil `quran-data.xml` (new raw: `data/raw/tanzil_metadata/`), cross-checked with quran.db and QURAN-NLP |
| Verse-counting systems | `build_counting_systems.py` | `counting_system_breaks.csv`, `surah_ayah_counts_by_counting_system.csv`, `ayah_counting_system_features.csv` | Corpus Coranicum numbering variants |
| Rhyme (fāṣila) | `build_angles.py` | `ayah_rhyme_features.csv` | master text |
| Qirāʾāt variance | `build_angles.py` | `ayah_qiraat_features.csv` | ad-Dānī *at-Taisīr* via Corpus Coranicum |
| Lexical-semantic | `build_angles.py` | `ayah_lemma_lsa.csv`, `surah_lemma_tfidf_similarity.csv` | QAC lemmas (strict alignment) |
| **Ayah Atlas** | `build_ayah_atlas.py` | `ayah_atlas.csv` (6,236 × 439) | join of all of the above + existing validated morphology, length, trigram features |

Every output has a `.manifest.json` with input SHA-256s, normalization rules and a full data
dictionary. Normalization is versioned (`letters_v1`, `skeleton_v1`, `word_tokens_v1` in
`src/atlas/common.py`). No raw file was modified.

Rebuild:
```sh
P=./.venv/bin/python
$P -m src.atlas.build_edition_concordance && $P -m src.atlas.build_structure \
 && $P -m src.atlas.build_counting_systems && $P -m src.atlas.build_angles \
 && $P -m src.atlas.build_ayah_atlas && $P -m src.exploratory.discover_atlas
$P -m unittest tests.test_atlas
```

## 2. Word-count audit: resolved by independent editions

Alignment is by token sequence within each surah (never by verse number), basmala removed
from ayah 1 of surahs ≠ 1, 9.

| Edition | Lineage | Words ex-basmala | `letters_v1` ex-basmala | Ayah ends = master |
|---|---|---|---|---|
| Tanzil Uthmani (master) | Tanzil | **77,433** | 325,386 | 6,236 |
| Tanzil Simple | Tanzil (imlāʾī) | 77,800 | 330,709 | n/a (orthography) |
| Cairo 1924 (Corpus Coranicum) | independent | 77,432 | 325,390 | 6,236 |
| QuranEnc (id `quranenc_kfgqpc`) | Tanzil-derived (re-encoded) | 77,429 | 325,386 | 6,236 |
| Kemenag (Indonesia) | independent | 77,415 | 325,813 | 6,235 |
| DigitalKhatt Indo-Pak | independent | 77,429 | 325,730 | 6,235 (Fātiḥa numbering) |
| quran.db / QURAN-NLP | likely Tanzil-derived¹ | 77,430 | 325,665 | 6,236 |
| quran-bil-quran | likely Tanzil-derived¹ (identical tokens and letters) | 77,433 | 325,386 | 6,236 |

¹ Inferred from token identity with Tanzil Uthmani; upstream provenance of these files is
undocumented, so the label is an inference, not a recorded lineage (code label
`likely_tanzil_derived`). quran.db writes *baʿda mā* as one word at exactly 2:181, 8:6 and
13:37, the same locations where QAC combines it into one token; it keeps QAC's fourth combined
location (37:130 *Il Yāsīn*) as two words, like Tanzil. This suggests a possible shared spacing
convention or source; it is **unverified**.

* The master's 77,881 = 77,433 + 448 basmala tokens (112 × 4). Confirmed.
* **Letters are ex-basmala here.** Tanzil's 325,386 is not a different count from the
  canonical 327,514 (`docs/word_count_conventions.md`): 327,514 − 2,128 basmala letters
  (112 × 19) = 325,386. On Tanzil, `letters_v1` equals the canonical `Lo` rule (its variant map
  changes 0 Tanzil characters).
* **Independent lineages: 3** (Cairo 1924, Kemenag, DigitalKhatt). The QuranEnc text is
  Tanzil-derived per its source metadata ("copy of ara-quranacademy … derived from Tanzil's
  Uthmani text with systematic re-encoding"), and its letter total equals Tanzil's exactly.
  Its agreement with QAC's 77,429 is therefore **not** independent confirmation. Corrected
  2026-11-27; earlier versions of this table listed it as independent.
* The 4-token gap to QAC (77,429) is **word-spacing convention**, not error:
  Tanzil writes *baʿda mā* (2:181, 8:6, 13:37) and *Il Yāsīn* (إِلْ يَاسِينَ, 37:130) as two words;
  the QuranEnc text instead differs at *mā lī / lau mā / mā minnā* (15:7, 27:20, 36:22, 37:164, 41:47).
* Cairo vs Tanzil rasm differences: 7:137 *kalimat*, 12:39/41, 38:55, 78:22, 73:20 *allan*.
  72:16 *allawi* is written split in Kemenag and DigitalKhatt.
* **Consequence:** "the number of words/letters in the Quran" is edition-dependent. Every
  numerical claim must name its edition and tokenization rule.

## 3. Structural and numbering layers

* Juz, page, rubʿ, sajda, ruku and Meccan/Medinan labels: **100 % agreement** across Tanzil,
  quran.db and QURAN-NLP. Revelation order has no independent cross-check
  (quran.db `order` is mushaf order).
* Counting systems: the 272 encoded break locations reproduce the documented totals for
  Kufi (6,236) and Dimashqi (6,226) only. Derived vs documented: Madani-1 6,218/6,214,
  Madani-2 6,215/6,217, Makki 6,221/6,210, Basri 6,205/6,204, Himsi 6,234/6,230.
  Several derived values sit closer to classical figures (e.g. Makki 6,219/6,220, Basri
  6,204/6,205) than the README does. **Unresolved source inconsistency**; not patched.

## 4. Exploratory discovery run (pre-declared questions, one Holm family)

| Question | Result | Holm p |
|---|---|---|
| Q1 Rhyme changes vs ruku boundaries | Rhyme changes at 68.3 % of ruku starts vs 55.1 % elsewhere; z ≈ 4.3 under uniform and spacing-preserving circular nulls. Controls behave: page starts (print layout) p = 0.74, hizb quarters p = 0.11. | **0.0008** |
| Q2 Meccan/Medinan from style | Surah-level AUC 0.92 (stylometric), 0.91 (lemmas), but **0.88 from ayah length alone**. Within-Meccan "style tracks chronology" (ρ = 0.49) **vanishes after length control** (partial ρ = 0.13, p = 0.23). | n.s. |
| Q3 Qirāʾāt variant density | Higher in Meccan surahs (mean surah rate 6.0 % vs 2.9 %; pooled 4.1 % vs 2.8 %), declining with traditional order (ρ = −0.29). | **0.046** (marginal) |
| Q4 Lexical continuity of surah order | Mushaf neighbours share more lemma vocabulary than random orders even after length control (z = 4.2); traditional chronological neighbours more so (z = 6.3). | **0.0006** each |

**Model misfits (Q2):** the surahs that Tanzil labels Medinan but that look most Meccan
lexically and stylistically are **55 (ar-Raḥmān), 99 (az-Zalzala), 76 (al-Insān)**. Their
classification is disputed in the classical literature. This is a convergence, not a proof.

### Caveats that bound the claims
* Q1: ruku divisions were placed by readers who heard the rhyme. The result shows that
  rhyme shifts and the editorial thematic segmentation are coupled; it does not establish
  which drives which. Boundary-dependent: re-run under the other six counting systems.
* Q2: ayah length dominates. Any "style vs chronology" claim must control for it.
* Q3: surah-mean rates overweight short surahs, and imāla variants concentrate at rhyme
  positions of -ā surahs. Next step: split variants by type (imāla, hamza, vowel, consonant).
* Q4: the traditional chronology may itself have been informed by content similarity
  (circularity). Mushaf adjacency includes muqaṭṭaʿāt blocks (Ḥā-Mīm 40–46, Alif-Lām-Rā
  10–15). Next step: re-test excluding those blocks.

## 5. Recommended next steps (ordered by value)
1. Q1 robustness: all 7 counting systems, rhyme_class vs final_letter definitions, and per-surah effects.
2. Q4 de-confounding: exclude muqaṭṭaʿāt blocks; compare alternative chronologies (Nöldeke, Egyptian standard).
3. Q3 variant typology from the transliteration diffs.
4. Promote the atlas to `data/validated/` after an independent audit script recomputes the joins.
5. Root/lemma co-occurrence network and information-theoretic profiles on the atlas.
