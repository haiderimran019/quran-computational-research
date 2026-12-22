# Phase 6: results of the five studies

Eight tests were registered before any code was run ([pre-registrations](../prereg/README.md)). They are corrected together (Holm).
A "yes" only means the registered test passed. The last column says what we think it is worth.

| Test | Question | Result | Adjusted p | Registered | What it is worth |
|---|---|---|---|---|---|
| H1a | Did medieval authors cite science more on nature verses? | 1.77 times the rate on plain verses | 0.038 | **yes** | Real but modest |
| H1b | Is that habit stronger in modern works? | 1.56 times stronger | 0.24 | **no** | Undecided: only 14 modern works |
| H2a | Do common Qur'an words have more senses? | rho 0.42 | 0.0008 | **yes** | Partly built in, see below |
| H2b | Do nature words have more meanings? | -0.02 meanings | 1.0 | **no** | No sign of it |
| H3a | Are the "scientific" senses in the early dictionaries? | 94%, chance 6% | 0.0008 | **yes** | Weaker than it looks |
| H3b | Did tafsirs before 700 AH use them on the verse? | 86%, chance 39% | 0.0012 | **yes** | Weaker than it looks |
| H4 | Are nature verses less settled? | Nature 3.1 points *easier* | 0.0025 | **yes, opposite way** | Not a finding |
| H5 | Does Urdu keep many-meaning Arabic words more? | +0.5 points | 1.0 | **no** | Clear no at this size |

## S1. Science in tafsir is an old habit
*Layer b: what scholars wrote.*

![S1](../results/kg/S1/figure.png)

- **Found.** Medieval authors named philosophers, physicians and astronomers more on nature verses. Modern works swap in modern science.
- **Checks.** It survives removing copied sentences (1.62) and leaving out any one work (1.65 to 1.91). The grammar placebo rose a third as much (1.20), within the registered limit.
- **Weak point.** Against *legal* verses the medieval gap is only 1.13. So the contrast is with plain verses, not with every other topic.
- **After the results (exploratory).** الحكماء often means "wise men"; without it the gap is 2.43. Use of old science did not fade in the later medieval period: it peaks in 1101-1300 AH, mostly because of al-Alusi and Haqqi. This does not fit the "medieval decline" in [Hamdeh 2026](https://consensus.app/papers/details/w:292abf4d-9663-41ea-a7b7-9afc9487be6d/?utm_source=claude_code), but it rests on five works.

## S2. Nature words are not richer in meanings
*Meanings counted by classical scholars (b); word groups ours (d).*

![S2](../results/kg/S2/figure.png)

- **Found.** Nature roots average 1.28 base meanings, other roots 1.26. With 82 nature roots we would probably miss a difference under 0.18.
- **H2a needs care.** Ibn al-Jawzi counted senses *from Qur'anic uses*, so a word used more often gives him more chances to list one. With Ibn Faris, who counted from the language, the link almost disappears (0.06). Poetry frequency also predicts his counts (0.29).

## S3. The words are old, but not every claim built on them is
*Modern claims and early scholars (b); claim list ours (d).*

![S3](../results/kg/S3/figure.png)

**The high scores are partly built in.** Many of the 31 claims use the ordinary meaning of the word ("weakness", "deep water"), so of course early books have it. The single cases say more. The assistant read these; **a scholar has not checked them**:

| Verse | Modern claim | What we found before 700 AH |
|---|---|---|
| 51:47 | The sky is being widened | The *widening* reading is old: Muqatil (d. 150) has "able to widen it as We wish", and al-Tabari reports "He widened it" from Ibn Zayd. It was one of about five readings. None of the passages read describes a sky that is still growing. |
| 41:11 | Vapour or gas | "Vapour of water" in al-Samarqandi (d. 375) and al-Tha'labi (d. 427). |
| 21:33 | A circular path | Muqatil explains it as "turning", and Mujahid (quoted by al-Hawwari) says they turn "like the whorl of a spindle". |
| 23:14 | A leech, or a clinging thing | Both senses are in early dictionaries. No tafsir before 700 used either on this verse; al-Tabari says "a piece of blood". |
| 79:30 | An egg-shaped earth | The computer counted 4 authors. **All 4 were false matches.** The dictionary word is an ostrich's nesting place, and al-Qurtubi says it is named so because it is *spread flat*. |

**This does not show that a verse predicts science, or that a new reading is wrong.** It only dates the readings.

## S4. Nature verses are not less settled
*Layer b.*

![S4](../results/kg/S4/figure.png)

- **Found.** Using only tafsir from before 400 AH, with the verse's words hidden, the computer picks the right verse out of 20 about 90% of the time. Chance is 5%.
- **The gap is not a finding.** It disappears when all texts are the same length (+0.7 points, p = 0.80) and points the other way against legal verses (p = 0.09). We had also agreed beforehand to call "nature is easier" a distinctive topic, not a settled meaning.
- **Exploratory.** Copied text barely matters (90% to 88% on plain verses), so later authors seem to share topics and vocabulary with early ones, not just sentences.

## S5. Urdu does not keep many-meaning words more
*Layer b.*

![S5](../results/kg/S5/figure.png)

- **Found.** Translators keep the Arabic root in about 14% of cases, whether it has one meaning or several. Persian shows the same.
- **Limits.** The margin of error is about 4 points, so a small effect could be missed. Using Ibn al-Jawzi's counts gave +9.6 points (p = 0.04, uncorrected), which is a lead and not a result.

## What failed or went wrong
- **Spelling bug.** Our word table spells words the old way, the tafsirs the modern way. Fixed and [logged with before and after](../prereg/README.md): S3 rose from 72% to 86%, and no verdict changed.
- **Word matching is not meaning matching.** The 79:30 case shows it can be fully wrong, so S3 percentages should not be quoted alone.
- The blind split of claims into "plain" and "special" senses (S3, control 3) needs a person and **has not been done**.

## What must be checked by people
The sheets are on this computer only, because they quote texts we may not republish (`data/processed/kg/private/review/`):

| Sheet | Rows | Who |
|---|---|---|
| `S3_senses.csv` | 82 | Classical Arabic scholar. **Most important** |
| `S5_urdu_matches.csv` | 100 | Urdu reader. The registration allows no S5 claim until this is done |
| `S1_term_hits.csv` | 60 | Arabic reader |
| `S2_ibn_faris_counts.csv` | 82 | Arabic reader |
| `S4_failed_nature_queries.csv` | 60 | Tafsir reader |

## Risk of misrepresentation
- Never write "classical scholars knew the universe expands". One early reading speaks of *widening*, among several.
- Never write "the egg-shaped earth is in the early sources".
- Dates of authors come from the edition's metadata, and some early works (Muqatil, Zayd, Mujahid) have debated authorship.
- Philosophers cited by medieval authors were often cited to be *refuted*. S1 counts mentions, not agreement.

**Next.** Phase 7: what is new, what only confirms others, and which one or two could become a paper.
