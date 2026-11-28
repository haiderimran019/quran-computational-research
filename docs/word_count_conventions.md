# Word and Letter Count Conventions

**Document status:** Decided (v2, 2026-11-27). Supersedes Draft v1 ("Pre-audit").
**Scope:** The canonical word and letter units used by every master dataset in this
repository, and their reconciliation with the raw source and with the Quranic Arabic Corpus.
**Evidence:** Every number below was computed from `data/raw/quran-uthmani.txt` or read
from the audit outputs named in each section. It is enforced by the checks and tests listed
in §7.

## 1. Canonical counts

| Unit | Count |
|---|---|
| Ayahs | 6,236 |
| Raw whitespace tokens | 82,459 |
| **Canonical words** | **77,881** |
| **Canonical letters** | **327,514** |

These counts are **convention-dependent**: they hold for the Tanzil Uthmani text under the
rules in §2 and §3. Other editions and other rules give different totals (§6).

## 2. Word definition (decided)

**A canonical word is a whitespace-delimited token of the Tanzil Uthmani text
(`data/raw/quran-uthmani.txt`) that contains at least one character of Unicode category `Lo`.**

* **Tokenization:** Python `str.split()` on each ayah's text (any whitespace). No token is
  split or merged; attached particles and clitics stay inside their orthographic word.
* **Excluded tokens:** tokens with no `Lo` character are standalone symbols, not words (§4).
* **Basmalah:** kept exactly where the source has it. The source prefixes the 4-token basmalah
  to ayah 1 of every surah except 1 (where the basmalah *is* ayah 1) and 9 (no basmalah). That
  makes **112 prefixed basmalahs = 448 words (2,128 letters)**, all included in the canonical
  counts. The basmalah inside 27:30 is part of that ayah's text and counted normally.
* **Units kept distinct:** orthographic word (this definition), linguistic word, and
  morphological segment (QAC) are never interchangeable.
* **Raw files** are never modified; the rule is applied by
  `src/build_master_word_dataset.py` (`is_letter`, `extract_letters`).

## 3. Letter definition (decided)

**A canonical letter is a character of Unicode category `Lo` (Letter, other) inside a
canonical word.** Nothing else counts as a letter: no combining marks (`Mn`), no modifier
letters (`Lm`), no symbols (`So`).

**The total of 327,514 letters depends on this rule.** The audit
(`src/audit/audit_feature_integration.py`, `_letter_sequence`) keeps an independent copy of
the rule. `tests/test_feature_integration.py::test_audit_letter_rule_matches_master_builder`
proves it identical to the builder's rule over all five Arabic Unicode blocks and all 82,459
raw tokens.

### 3.1 Excluded letter-like characters (counts in `data/raw/quran-uthmani.txt`)

These characters represent or modify sounds and look letter-like in the Uthmani script, but are
**not** category `Lo`, so they are **not counted**:

| Code point | Category | Name | Occurrences | Note |
|---|---|---|---|---|
| U+0670 | Mn | ARABIC LETTER SUPERSCRIPT ALEF (dagger alif) | 9,838 | Long *ā* not written in the rasm |
| U+06E5 | Lm | ARABIC SMALL WAW | 1,257 | Small *wāw* (e.g. pronoun lengthening) |
| U+06E6 | Lm | ARABIC SMALL YEH | 957 | Small *yāʾ* |
| U+06E7 | Mn | ARABIC SMALL HIGH YEH | 38 | |
| U+06E8 | Mn | ARABIC SMALL HIGH NOON | 1 | |
| U+06E3 | Mn | ARABIC SMALL LOW SEEN | 1 | |
| U+06DC | Mn | ARABIC SMALL HIGH SEEN | 7 | 2 inside words (2:245 وَيَبْصُۜطُ, 7:69 بَصْۜطَةًۭ: *sīn* reading over *ṣād*); 5 standalone pause marks |
| U+0654 | Mn | ARABIC HAMZA ABOVE (combining) | 773 | 772 on tatweel, 1 on superscript alef |
| U+06ED | Mn | ARABIC SMALL LOW MEEM | 4,807 | Recitation (*iqlāb*) sign |
| U+06E2 | Mn | ARABIC SMALL HIGH MEEM ISOLATED FORM | 2,445 | Recitation (*iqlāb*) sign |
| U+0640 | Lm | ARABIC TATWEEL | 6,848 | Elongation stroke, not a letter |

Also excluded, as clearly non-letters: vowel and orthographic marks (fatha 123,396;
kasra 46,642; sukun 37,372; damma 37,320; shadda 23,016; maddah 5,376; small high rounded
zero 3,988; fathatan 3,741; kasratan 2,633; dammatan 2,519; small high upright rectangular
zero 66; three stop signs U+06EA EMPTY CENTRE LOW STOP, U+06EB EMPTY CENTRE HIGH STOP and
U+06EC ROUNDED HIGH STOP WITH FILLED CENTRE, 1 each),
plus the standalone symbols in §4.

**Known inconsistency of the `Lo` rule:** precomposed hamza letters (أ إ ؤ ئ ء, category
`Lo`) are counted, but the 773 hamzas encoded as combining U+0654 are not. The rule is kept
because it is explicit and reproducible; any analysis sensitive to hamza must account for it.

### 3.2 Sensitivity of the letter total to the rule

| Rule | Letters |
|---|---|
| **A. `Lo` only (canonical)** | **327,514** |
| B. A + superscript alef (U+0670) | 337,352 |
| C. B + small waw, small yeh (U+06E5, U+06E6) | 339,566 |
| D. C + small high yeh, small high noon, small low seen, in-word small high seen (2), combining hamza (U+06E7, U+06E8, U+06E3, U+06DC, U+0654) | 340,381 |

Any numerical claim about letter counts must name the rule. The difference between A and D
is 12,867 letters (3.9 %).

## 4. Reconciliation: raw tokens → canonical words

| Item | Tokens |
|---|---|
| Raw whitespace tokens | 82,459 |
| − Standalone pause marks (7 types, below) | 4,364 |
| − Standalone ۞ U+06DE ARABIC START OF RUB EL HIZB (category So) | 199 |
| − Standalone ۩ U+06E9 ARABIC PLACE OF SAJDAH (category So) | 15 |
| **= Canonical words** | **77,881** |

Non-letter tokens total 4,578 (4,364 + 199 + 15). Every one is a single character. The 7
pause-mark types (all category Mn):

| Code point | Name | Standalone tokens |
|---|---|---|
| U+06DA | ARABIC SMALL HIGH JEEM | 1,972 |
| U+06D6 | ARABIC SMALL HIGH LIGATURE SAD WITH LAM WITH ALEF MAKSURA | 1,682 |
| U+06D7 | ARABIC SMALL HIGH LIGATURE QAF WITH LAM WITH ALEF MAKSURA | 603 |
| U+06D9 | ARABIC SMALL HIGH LAM ALEF | 68 |
| U+06D8 | ARABIC SMALL HIGH MEEM INITIAL FORM | 22 |
| U+06DB | ARABIC SMALL HIGH THREE DOTS | 12 |
| U+06DC | ARABIC SMALL HIGH SEEN | 5 |
| | **Total** | **4,364** |

Raw and canonical counts differ in **2,719 of 6,236 ayahs**. Datasets therefore keep
`raw_whitespace_token_count` and `letter_bearing_word_count` as separate, labelled columns;
an unlabelled legacy `word_count` must not be used as a word denominator.

## 5. Reconciliation: canonical words → Quranic Arabic Corpus (QAC v0.4)

Source B: `data/raw/quranic-corpus-morphology-0.4.txt` (128,219 morphological segments; 77,429
word locations). Alignment rule: post-basmalah positions are mapped by a verified offset of
4 tokens; no annotation is copied across incompatible token boundaries.

| Status (`data/processed/morphology_alignment_audit.csv`) | Master words | Matched |
|---|---|---|
| `exact_1_to_1` | 77,425 | 77,425 |
| `basmala_not_annotated_by_source` | 448 | 0 |
| `source_token_combines_master_tokens` | 8 | 0 |
| **Total** | **77,881** | **77,425** |

* **448:** QAC word coordinates start after the surah-initial basmalah, so the 112 prefixed
  basmalahs (§2) have no QAC annotation. Listed in
  `data/processed/morphology_unmatched_master_words.csv`.
* **8 master words / 4 QAC tokens:** at four locations QAC writes one token where Tanzil
  writes two. The 8 master words are in `morphology_unmatched_master_words.csv` and the 4 QAC
  tokens in `data/processed/morphology_unmatched_source_words.csv`:

| Location | Master tokens (Tanzil) | QAC token |
|---|---|---|
| 2:181, words 3–4 | بَعْدَ مَا | baEoda maA (*baʿda mā*) |
| 8:6, words 4–5 | بَعْدَ مَا | baEoda maA |
| 13:37, words 8–9 | بَعْدَ مَا | baEoda maA |
| 37:130, words 3–4 | إِلْ يَاسِينَ | <ilo yaAsiyna (*Il Yāsīn*) |

* Arithmetic: 77,425 + 448 + 8 = 77,881 master words; 77,425 + 4 = 77,429 QAC word locations.
* Strict one-to-one morphology coverage is 77,425 / 77,881 (99.41 %). Unannotated words are a
  provenance safeguard, not a claim that they lack linguistic content; derived morphology fields
  carry coverage columns, and zeros are never imputed for them.
* Also recorded by the audit: 208 QAC segments with an empty surface form, all `PRON` suffixes,
  preserved at segment and word level.

## 6. Scope: other editions

The canonical counts apply to Tanzil Uthmani only. The multi-edition concordance
(`docs/ayah_atlas.md`, `data/processed/atlas/edition_concordance_summary.csv`) shows
ex-basmalah word totals from 77,415 to 77,433 across editions, all due to word-spacing and
orthographic conventions. It also shows that letter totals vary more. Cross-edition claims
must cite that table.

## 7. Verification

| What | Check / test | Reads |
|---|---|---|
| 82,459 − 4,578 = 77,881, and per-ayah letter-bearing counts | `src/audit/audit_feature_integration.py` → `run_checks()` check **"Raw Tanzil tokens reconcile: 82,459 - 4,578 non-letter = 77,881 master words"** | raw file |
| Raw and letter-bearing counts kept distinct; 2,719 differing ayahs | same audit, check **"Raw whitespace and letter-bearing token counts stay distinct"** | processed ayah table |
| 327,514 letters | same audit, check **"327,514 unique canonical letter-occurrence keys"** | processed letter table |
| Audit letter rule = builder letter rule | `tests/test_feature_integration.py::FeatureIntegrationTests::test_audit_letter_rule_matches_master_builder` | raw file + all Arabic code points |
| All integration checks pass | `tests/test_feature_integration.py::FeatureIntegrationTests::test_cross_scale_integrity_audit_passes` | |
| QAC 448 / 8 | `src/audit/audit_morphology_alignment.py` → `main()` check **"Alignment classifications"**; `tests/test_morphology_alignment.py::MorphologyAlignmentTests::test_alignment_quarantines_known_convention_differences` | processed audit CSV / live alignment |
| QAC 4 | same audit, check **"Unmatched source tokenization cases"**; `test_validation_uses_current_alignment_not_a_saved_report` (`EXPECTED_TOKENIZATION_DIFFERENCE_SOURCE_WORDS = 4`) | |

Note: the letter-total check reads the processed letter table. The raw-file derivation of
327,514 and of the §3 tables is reproduced by the commands below.

## 8. Reproduce

```sh
cd quran-computational-research
./.venv/bin/python -m src.audit.audit_feature_integration
./.venv/bin/python -m src.audit.audit_morphology_alignment
./.venv/bin/python -m unittest tests.test_feature_integration tests.test_morphology_alignment -v

# Raw-file derivation of the token, letter and excluded-character counts in §3-§4
./.venv/bin/python - <<'EOF'
import unicodedata as u
from collections import Counter
raw = letters = 0; nonletter = Counter(); excluded = Counter()
for line in open("data/raw/quran-uthmani.txt", encoding="utf-8"):
    p = line.rstrip("\n").split("|", 2)
    if len(p) != 3 or line.startswith("#"):
        continue
    for t in p[2].split():
        raw += 1
        lo = [c for c in t if u.category(c) == "Lo"]
        letters += len(lo)
        if not lo:
            nonletter[f"U+{ord(t[0]):04X} {u.name(t[0])}"] += 1
        excluded.update(f"U+{ord(c):04X} {u.category(c)} {u.name(c)}" for c in t if u.category(c) != "Lo")
print("raw", raw, "non-letter", sum(nonletter.values()), "words", raw - sum(nonletter.values()), "letters", letters)
for k, v in nonletter.most_common(): print("standalone", v, k)
for k, v in excluded.most_common(): print("excluded", v, k)
EOF
```

## 9. Pre-audit hypotheses (Draft v1): outcomes

| Hypothesis | Outcome |
|---|---|
| H1 tokenization conventions explain differences | **Confirmed**: the 4 QAC combined tokens; other editions' spacing (§6) |
| H2 non-letter tokens contribute | **Confirmed**: 4,578 standalone symbol tokens (§4) |
| H3 orthographic differences | **Confirmed across editions** (§6); not relevant to Tanzil vs QAC token counts |
| H4 basmalah treatment | **Confirmed**: 448 words (§5) |
| H5 morphological segmentation explains segment vs word counts | **Confirmed**: 128,219 segments vs 77,429 QAC word locations; kept as separate units |
| H6 Unicode marks affect extraction | **Confirmed for letters** (§3); no effect on word tokens beyond §4 |

## 10. Change policy

Changing the word or letter rule requires a new version of this document, new constants in the
builders and audits, and regenerated datasets. Earlier outputs remain interpretable only under
the version they were built with.
