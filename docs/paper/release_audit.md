# Release audit before any Zenodo deposit (approved 2026-12-17)

**Status:** approved by the owner as listed, 2026-12-17; implemented as a paper-scoped export (see `docs/public_release_plan.md` §8). **Nothing has been deleted, untracked or rewritten** in the private repository. This
lists what I would remove, following `docs/public_release_plan.md`, for the owner to approve
item by item.

## How "remove from git history" should be done

The release plan (§1, §5.6) does **not** rewrite the private repository's history. A public
release (and any Zenodo deposit) is built as a **fresh repository with one initial commit**
from a reviewed export, so the old history, and every uncleared file in it, never leaves the
private repository. For Zenodo this has the same effect as deleting the files from history,
with no force-push and no risk to the private record (which also holds the pre-registration's
commit evidence).

If you still want the private history itself rewritten (e.g. with `git filter-repo`), that is a
separate, irreversible step: every commit hash changes, including `f6897f8` (the pre-registration
freeze) and `d06c996` (the real run) that the paper cites. I recommend **against** it.

The pre-registration evidence can still be shown publicly without the history: export
`git log` for the relevant commits plus the frozen file and its hash into the release.

## A. Uncleared third-party text in git history (already untracked, still in history)

Never copy these, or any commit that contains them, into the release. Untracked in `6ba11c3`;
present in history since `8b0b9bd` / `6c8ae7a`. Pack size of the private repository: 100 MB.

| File | Content | Why uncleared |
|---|---|---|
| `data/processed/world/tafsir_entries.csv` | Full English text of 4 tafsir works | QURAN-NLP: data keep their own copyrights |
| `data/processed/world/tafsir_nature_passages.csv` | Same tafsir text by passage | as above |
| `data/processed/world/word_semantic_domains.csv` | Word-by-word English glosses (`gloss_en`) | `quran-bil-quran` has no license |
| `data/processed/world/nature_word_matches.csv` | Same glosses | as above |
| `data/processed/atlas/ayah_text_editions.csv` | Full text of 9 Qur'an editions | QuranEnc "no grant"; others undocumented |

## B. Currently tracked files that carry uncleared text (found in this audit; not in the plan's inventory)

These would be **left out of the export** (or replaced by pointer versions, plan §4):

| File | Content | Source of the text | Proposal |
|---|---|---|---|
| `data/reference/binomial_lemma_semantics_v1_input.csv` | Up to three English glosses per lemma (615 rows) | `gloss_en` from `quran-bil-quran` (no license) | Leave out; ship a script that rebuilds it locally |
| `data/reference/binomial_pair_relations_v1_input.csv` | Glosses with sample word forms (564 pairs) | same | Leave out |
| `data/reference/binomial_pair_relations_v2_clean_input.csv` | Head glosses (564 pairs) | same | Leave out |
| `data/processed/atlas/edition_token_discrepancies.csv` | Short word tokens from other editions (9,758 rows: Tanzil simple 6,290; Kemenag 1,751; DigitalKhatt IndoPak 1,695; Cairo 1924, QuranEnc, quran.com db, QURAN-NLP 5–6 each) | Editions; QuranEnc has "no grant"; Kemenag and DigitalKhatt terms **not yet checked** | Keep only Tanzil and Cairo 1924 (CC BY-SA) rows, or replace tokens by pointers; decision needed |

## C. Tracked files with text that looks cleared (keep, with notices)

* Arabic verse text in results and review sheets (`text`, `ayah_text`, `example_*_text`,
  `context`, `ayah_arabic`): **Tanzil Uthmani**. Tanzil allows redistribution of verbatim text
  with its notice and a link; derived files do not carry the notice yet (plan §2, decision
  needed). Proposal: add the notice in NOTICE and in each manifest.
* `proposed_gloss_en`, `gloss_used`: short glosses written by the project's own LLM coders, not
  copied from a source. Keep.
* Review-sheet `options` (e.g. "A=bone | B=great / mighty"): the project's own lexicon labels. Keep.

## D. Raw sources with rights questions (plan §2)

| File | Issue | Proposal |
|---|---|---|
| `data/raw/tanzil_revelation_order/revelation_order.html` | No license stated | Fetch script instead of the file |
| `data/raw/noldeke_secondary/…wikitext` | CC BY-SA 4.0 | Keep with attribution and share-alike notice, or fetch script |
| `data/raw/quranic-corpus-morphology-0.4.txt` and derived morphology tables | QAC terms unclear ("GPL" and "verbatim copies only") | Fetch script for raw; ask corpus.quran.com about derived tables |
| `data/restricted/` (WikiIslam, CC BY-NC) | Never committed | Keep out |

## E. What the paper's analysis needs

The paper's results use only: Tanzil text, QAC morphology, the strict lexicon, the mention table,
the oath objects, Tanzil's revelation table and exceptions, and the Nöldeke ranks. **None of the
files in A or B is needed to reproduce the paper.** A release for the paper could therefore be
small: code + strict lexicon + fetch scripts + the confirmatory and robustness outputs.

## Next steps (each needs your OK)

1. Approve or change the list in A–D.
2. Then I would: add a release-guard test (plan §5.4), write `scripts/fetch_sources.py` and a lock
   file, and produce an export folder for you to inspect. Nothing would be uploaded.
