# Phase 5: questions, novelty and the five chosen studies

**Built.** 24 questions, a novelty check for the leading ones, and five pre-registrations in
[prereg/](../prereg/). No outcome was looked at. Only sizes were (how many verses, works, words).

## How novelty was checked, and how far to trust it

Two rounds of searching. Round 1 (`results/kg/novelty/searches.csv`) was weak: about half the queries were refused
(HTTP 429) and most of the rest were off topic. Round 2 (2026-12-22) was a web search on each leading idea.
**"Nothing found" means these searches found nothing. It is not proof that nobody did it.** Arabic, Urdu, Persian and
Turkish journals are badly covered. A full literature review is needed before any paper says "first".

Closest earlier work found:

| Work | What it did | What it leaves open |
|---|---|---|
| Jurczyk et al. 2025, *Text Mining Tafsir*, J. Digital Islamicate Research 3(1), [doi](https://doi.org/10.1163/27732363-bja00010) | 80 tafsirs from altafsir.com (**largely the same source as ours**); clustering, case study on *sirat* | Change over time at nature verses (S1), Sunni/Shii comparison (S4). Only abstracts and summaries were read |
| [Exegetical Edges](https://ulumaldata.substack.com/p/exegetical-edges) | 100,000+ verse-to-verse citations from 30+ tafsirs | Overlaps D11 (Ibn Kathir network), not S1-S5. **D11 is less new than it looked** |
| [Talebpour et al. 2022](https://iqs.sbu.ac.ir/article_102666.html) | A scoring method for "scientific miracle" claims, said to apply to all texts | From the abstract, no control text is reported. S3 adds one |
| [Alshahrani 2020](https://etheses.whiterose.ac.uk/26745/) (Leeds PhD) | 154 nature words in the Qur'an with corpus tools | Polysemy, control texts |
| [KITAB on al-Tabari](https://kitab-project.org/tabari/Dispatches-from-al-Tabari-7-Text-Reuse/) | Copying between Arabic books | Makes a general "who copies whom" study not new; Q6 dropped to rank 6 |

## The questions

N = novelty, F = feasible with our data, D = decisive (would a "no" teach something?). Scores 1-3, our judgement.

| # | Question | N | F | D | Fate |
|---|---|---|---|---|---|
| Q1 | When modern tafsirs add science at nature verses, do the early authorities drop out? | 3 | 3 | 3 | **S1** |
| Q2 | Are rulings worded with less ambiguous roots than nature verses? | 3 | 3 | 3 | **S2** |
| Q3 | If any dictionary meaning is allowed, does pre-Islamic poetry "contain science" too? | 3 | 3 | 3 | **S3** |
| Q4 | Are nature verses common ground between Sunni and Shii commentators? | 3 | 3 | 3 | **S4** |
| Q5 | Do Urdu translators keep the Arabic word when its meaning is disputed? | 3 | 2 | 3 | **S5** |
| Q6 | In which century did commentators stop copying and start adding? | 1 | 3 | 2 | Text reuse is well studied |
| Q7 | Do Sufi commentaries drift further from a verse's own words? | 2 | 3 | 2 | Later |
| Q8 | Do translators disagree more where Ibn Faris gives a root several base meanings? | 2 | 3 | 1 | Spread score too unreliable (0.46) |
| Q9 | Which verses gained the most commentary over time? | 2 | 3 | 1 | Descriptive |
| Q10 | Do weak hadith attach to nature verses more than sound ones do? | 3 | 1 | 2 | Only 797 linked verses |
| Q11 | Do graders disagree more on hadith about nature? | 3 | 2 | 1 | Topic labels unverified |
| Q12 | Does the Qur'an share nature vocabulary with pre-Islamic poetry? | 1 | 3 | 1 | Already studied |
| Q13 | Do English translations after 1950 choose more "scientific" words? | 2 | 1 | 2 | Too few open translations |
| Q14 | Do translations in one language copy each other? | 2 | 3 | 1 | Side issue |
| Q15 | Did dictionaries after al-Razi absorb tafsir meanings? | 3 | 1 | 2 | Meanings are not dated inside a dictionary |
| Q16 | Is a root's concrete meaning older than its abstract one? | 2 | 1 | 2 | Same dating problem |
| Q17 | Which verses do legal and modern commentators read most differently? | 2 | 2 | 1 | Descriptive |
| Q18 | Do tafsirs quote poetry more at rare words? | 2 | 3 | 1 | Expected answer |
| Q19 | Do Mutazili and Ashari works differ at verses on God's hand or throne? | 1 | 2 | 1 | Known scholarship |
| Q20 | Do oath verses get more varied tafsir than other short verses? | 3 | 2 | 1 | Few oaths; score unreliable (0.23) |
| Q21 | Do Urdu translators from different schools differ at creed verses? | 2 | 2 | 2 | Eight translators only |
| Q22 | Can a modern language model find Ibn Kathir's links that word matching missed? | 2 | 1 | 2 | Belongs to D11 |
| Q23 | Do nature words have fewer figurative senses than other nouns? | 2 | 2 | 1 | Partly covered by S2 |
| Q24 | Do tafsirs describe the visible sky with period astronomy? | 1 | 2 | 1 | Known; Razi is well studied |

## The five studies

| Study | A "yes" would mean | A "no" would mean |
|---|---|---|
| [S1](../prereg/S1_displacement.md) | Science *replaced* inherited reports | Science was *added on top* |
| [S2](../prereg/S2_ruling_polysemy.md) | Commands use more single-meaning roots | "Law is worded precisely" is not visible at root level |
| [S3](../prereg/S3_flexible_matching.md) | Flexible matching works on any old Arabic text, so it proves nothing | The Qur'an's word pairs differ from poetry's: a fact about the text, not about its origin |
| [S4](../prereg/S4_common_ground.md) | Nature is shared ground between the schools | The schools read nature as separately as the rest |
| [S5](../prereg/S5_urdu_retention.md) | Translators protect ambiguity by not translating | Keeping Arabic words is just habit |

**Rules for all five.** One main test each; Holm correction over the five main p-values at 0.05. Everything else is
labelled secondary. If the main test and its robustness checks disagree, the result is "not robust", not a finding.

**Failed / limits.** Novelty rests on web searches. The author of the tests knows the Qur'an and these books in
general, so predictions are informed guesses, not blind ones. Tradition and method tags still need a scholar.
