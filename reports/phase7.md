# Phase 7: what is new, what is not, and what could become a paper

No paper has been written. "New" below means **we found no earlier study**, not "we are the first". Google Scholar and Semantic Scholar
have not been searched properly, and work in Arabic, Urdu, Persian and Turkish was barely covered.

## 1. Every result, sorted

### Possibly new

| Result | Evidence | What is new about it |
|---|---|---|
| Medieval authors name scientists and philosophers 1.8 times as often on nature verses (S1) | Registered, passed | **The measurement, not the idea.** Robert Morrison showed by close reading that medieval tafsir took part in natural philosophy ([2013 article](https://www.bowdoin.edu/faculty/r/rgmorris/pdf/natural-theology-2013.pdf), and his work on al-Nisaburi). We add counts over 62 works with controls |
| Dates for the word senses behind 31 "scientific" readings (S3) | Registered, passed, but the score is inflated | A dated table across 37 tafsirs before 700 AH. Single verses have been studied, for example 21:30, 41:11 and 51:47 by [Amiruddin et al. 2026](https://consensus.app/papers/details/w:9e3799e1-2cea-497e-a317-3c6b662b9084/?utm_source=claude_code) |
| Early tafsir picks the verse a later author is explaining about 90% of the time, even with quotations and copied text removed (S4) | Exploratory: this was not the registered question | No earlier test of this kind found. It needs its own registration |

### Confirms or repeats what others said
- **Common words have more senses (S2).** A known law, tested in eight languages by [Bond et al. 2019](https://consensus.app/papers/details/w:507b8cb2-ecf0-4f48-8744-09200d182c90/?utm_source=claude_code). Our version is partly circular.
- **23:14.** That classical tafsir reads the word as blood, and "clinging" is a newer choice, was already argued for one translation by [Rahmawati 2025](https://consensus.app/papers/details/w:0f5cc5e1-7969-488d-9f25-3ff0a9a0018d/?utm_source=claude_code).
- **79:30.** That the verb means "spread out" is the common scholarly answer to the egg claim. We only add which early books were checked.
- **Later tafsirs copy earlier ones.** Known from the Bochum and KITAB projects.

### Negative results, reported on purpose
- Nature words do **not** have more meanings than other words (S2). A difference under about 0.18 meanings could be missed.
- Nature verses are **not** less settled than others (S4).
- Urdu translators do **not** keep many-meaning words more (S5), pending the Urdu check.
- That the science habit **grew** in modern works is undecided (S1). Fourteen works are too few.

### Failed tools, so nobody relies on them
- "Meaning spread" of tafsirs is too unreliable (0.23) to use.
- Automatic hadith links by similarity were right in only about 2-3 of 20 cases.

## 2. Recommendation

### First choice: "When did each scientific reading begin?" (from S3)
**Why.** People argue about it on both sides, usually without dates. The single cases are clear, and they cut both ways: "widening the sky" is
truly old, while "egg-shaped earth" has no support in the early books we read. A dated, checked table would be useful whatever it shows.

**It is not ready.** The 94% and 86% scores should **not** be the headline. Before writing:
1. Take the claims from published books that make them, not from the assistant's list.
2. Have two people who know classical Arabic label every passage separately, and report how often they agree.
3. Split claims into ordinary and special meanings *before* looking at results.
4. Extend from 700 AH to today, so each reading gets a first known date.
5. Register the new version as a new study. The present one becomes its pilot.

### Second choice: "Science in tafsir, measured" (from S1)
**Why.** It passed its registered test and gives numbers to a debate held in words. It may also question the "medieval decline" described by
[Hamdeh 2026](https://consensus.app/papers/details/w:292abf4d-9663-41ea-a7b7-9afc9487be6d/?utm_source=claude_code).

**It is not ready either.**
1. The gap nearly vanishes against legal verses (1.13). Compare all major topics before claiming anything special about nature.
2. A person must label about 300 mentions as *agreeing*, *reporting* or *refuting*. We only counted names.
3. Add more modern works, to settle whether the habit grew.
4. Read Morrison's book and articles, Dallal's "Science and the Qur'an", and "Text Mining Tafsir" (2025), which built a similar
   [80-tafsir corpus](https://doi.org/10.1163/27732363-bja00010). We could read only its abstract.

### Not recommended
S2, S4 as registered, and S5. They are honest negatives that fit in an appendix.

**From the older work in this repo:** the Makki/Madani result C3 (arguing *from* nature is a Makki form) was confirmed on a frozen test and is rated "strong".
It is better proven than either choice above, and could be the safer first paper.

## 3. What only people can do
1. A classical Arabic scholar: `S3_senses.csv` (82 rows), and the author dates and schools in `tafsir_works.csv`.
2. An Urdu reader: `S5_urdu_matches.csv` (100 rows).
3. Search Google Scholar and Semantic Scholar by hand for both recommended topics.
4. Decide about the **public repository**: its older commits hold third-party text that
   [the release plan](../docs/public_release_plan.md) says not to publish.
5. Read the seven science papers cited in Phase 4. We only confirmed that they exist.

## 4. How to say it safely
- Say: "This reading is found as early as ...". Not: "the Qur'an predicted ...", and not: "this reading is false".
- Say: "a computer count, not yet checked by a scholar", until it has been.
- A date is the oldest book *we hold*, so the reading may be older.
