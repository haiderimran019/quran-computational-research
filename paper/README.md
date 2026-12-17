# Paper draft: Makki/Madani use of nature (ACL format)

**Status:** first draft, 2026-12-17. **Not compiled yet** (no LaTeX on the drafting machine).
Nothing has been submitted, uploaded or published.

## Files

| File | What |
|---|---|
| `main.tex` | The paper, ACL template in anonymous `review` mode |
| `refs.bib` | References; each entry has a `verification` note |
| `acl.sty`, `acl_natbib.bst` | Official ACL style files, unmodified (acl-org/acl-style-files, commit d5adc82) |
| `figures/` | Figure 1 (and the raw-share figure, not used yet) |
| `../docs/paper/statistics_notes.md` | Plain-language explanation of every test, for defending it |
| `../docs/paper/related_work_check.md` | Which sources were verified and which were not |
| `../docs/paper/second_classification_check.md` | Spec of the exploratory Nöldeke check |
| `../docs/paper/release_audit.md` | What to remove before any Zenodo deposit (proposal only) |

## Compile

Upload this folder to Overleaf, or locally:

```sh
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Venues and deadlines (checked 2026-12-17; confirm on each site)

| Venue | Deadline (AoE) | Length | Notes |
|---|---|---|---|
| NAACL 2027 Student Research Workshop | **11 January 2027** | long 8 / short 4 pages + references | First author must be a student (undergraduates welcome); proof of status due the same day; double-blind; archival or non-archival; OpenReview. Pre-submission mentorship closed. |
| AbjadNLP 2027 (Arabic-script NLP workshop, listed with COLING 2027) | 22 January 2027 (official site; another page says 20 January) | check | Closest Arabic NLP venue with a known date |
| NLP4DH 2027 (with ACL 2027, Kyoto) | 17 May 2027 | long 8 / short 4 | Double-blind; also takes ARR papers |
| ArabicNLP 2027 | **not announced** | — | No call for papers found on 2026-12-17 |

## Before submission: checklist

- [ ] Compile; check the 8-page limit (content) and that nothing reveals the author.
- [ ] Resolve every red `[UNVERIFIED]` and `[TODO: ...]` marker.
- [ ] Read every cited source; fix anything the paper says about it.
- [ ] Complete "Use of AI Assistants" with your own role. Check the venue's AI policy
      (NAACL SRW: AI use must be "responsible, accurate, and disclosed where required").
- [ ] Decide on an OSF deposit of the frozen pre-registration (label it a retrospective deposit).
- [ ] Ask a supervisor to read it (they can be a non-first co-author at the SRW).
- [ ] Before any preprint: approve the release audit; check the venue's anonymity rules, since
      a public preprint with your name may conflict with double-blind review.
- [ ] For the SRW: prepare proof of student status.
