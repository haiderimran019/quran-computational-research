# Phase 7: what we know now

## New here, already known, and not true

| Statement | Status | Strength |
|---|---|---|
| Arguing *from* nature ("have you not seen") is a Makki form; Madani surahs put nature inside rulings (C2, C3) | Confirmed earlier with a frozen plan. That Makki and Madani differ in style is old knowledge; the controlled measurement is ours | Strong / moderate |
| Matching verses to science by picking any dictionary meaning finds scrambled facts as easily as real ones (S3) | The criticism is old; we found no earlier control test, in a limited search | Moderate; matcher is crude |
| Most of Ibn Kathir's verse links are invisible to word matching (D11) | Exploratory. [Exegetical Edges](https://ulumaldata.substack.com/p/exegetical-edges) works on the same subject with 30+ tafsirs | Moderate |
| Rain feeding springs was the plain reading from the earliest tafsirs (Phase 4) | Our reading of selected entries, not a test | Needs a scholar |
| Modern tafsirs dropped early authorities at nature verses (S1) | Not supported | The science-word premise is thin |
| Rulings use clearer roots (S2) | Not robust | Do not cite |
| Nature is Sunni-Shii common ground (S4) | Not supported | Narrow interval, only 8 Shii works |
| Urdu translators keep disputed words in Arabic (S5) | Not supported | Small sample |

## Recommendation for a future paper (not written)

1. **First choice: the Makki/Madani result (C1-C3).** It is the only finding about the Qur'an here that was predicted,
   frozen and confirmed. A draft already exists.
2. **Second choice, only after more work: a control-text test of "scientific matching" (S3).** It needs a fact list
   written by someone outside the project, two people judging matches without knowing the source, a narrower margin and a
   new pre-registration on another text. In its present form it is not ready.

S1, S4 and S5 could be a short note on negative results. They are not a paper on their own.

## What still needs a person

1. **Decide on the repository.** It is public. The README says texts with unclear rights must stay private, and older commits contain some.
2. A tafsir scholar: school and method tags, and the 21 topic summaries.
3. Two independent readers for the check sheets in `docs/review/kg/`. A first reading inside the project is done (see phase6.md):
   the ruling and nature labels are too broad. Any new study needs better labels, written down before it runs.
4. A real literature search in Arabic, Urdu, Persian and Turkish.
5. Seven science papers cited by title only (listed in [phase4.md](phase4.md)). No test uses them.

## Known gaps

* `src/kg/download.py` does not fetch Lane's Lexicon (a separate GitHub repository, see SOURCES), so the Lane column of
  `root_polysemy.csv` cannot be rebuilt from that script alone. No study uses it.
* The two dictionary-based counts of ambiguity (Ibn Faris, Ibn al-Jawzi) disagree in S2. Any later study of
  ambiguity should first ask whether they measure the same thing.
