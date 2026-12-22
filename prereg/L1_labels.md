# L1: Better labels for "ruling" and "nature" verses

**Frozen 2026-12-22, before any sheet was drawn and before any new label.** Later changes go under *Amendments*, with date and reason.
Seen beforehand: the results of S1, S2 and S4, and the first reading of 60 verses (`docs/review/kg/first_reading/`).

## Why

| Old label | What the program does | Verses | Right in the first reading |
|---|---|---|---|
| Ruling | any plural command, or "O you who believe" | 615 | 10 of 30 (95 % interval 19-51 %) |
| Nature | any word from a nature word list | 1,735 | 14 of 30 (30-64 %) |

192 verses carry both labels. The 60 verses read carried only one, so these rates do not cover the 192. The program also
misses rulings: 3 of the 30 nature verses held one. The first reading counted nature at the end of time as nature. Under the rule below, 69:16 and 18:47 drop out, so
the nature figure would be 12 of 30.

## The two questions

Each verse gets two separate grades. A verse can score 2 on both.

| Grade | Ruling | Nature |
|---|---|---|
| **2** | Commands, bans, allows or sets a rule for a **specific act** | A physical thing or process **of the present world** is what the verse is about, or what it points to as a sign |
| **1** | A **general** call: fear God, obey, be patient, remember | Nature is only a comparison, a setting, a passing mention or a fixed phrase, or belongs to the end of the world or the hereafter |
| **0** | Neither | No nature |

A tag is added where it applies: `story` (command to people in a story), `prophet` (addressed to the Prophet), `abrogation`
(scholars differ on whether it still applies), `end_time`, `miracle`, `body`.

**Hard cases, decided now**

| Verse | Ruling | Nature | Reason |
|---|---|---|---|
| 2:43 pray and give zakat | 2 | 0 | Specific acts |
| 2:235 no blame in hinting at marriage | 2 | 0 | Permission, without any command verb |
| 5:11 remember God's favour, fear God | 1 | 0 | General call |
| 26:181 give full measure (Shuayb) | 2 `story` | 0 | Specific act, addressed to others |
| 36:36 pairs of what the earth grows | 0 | 2 | Nature as a sign |
| 10:68 "all in the heavens and the earth" is His | 0 | 1 | Fixed phrase about ownership |
| 21:47 weight of a mustard seed | 0 | 1 | Comparison |
| 69:16 the sky splits | 0 | 1 `end_time` | About the sky, but not the present world |
| 78:30 taste the punishment; rivers of Paradise, fire of Hell | 0 | 0, or 1 `end_time` if a physical thing is named | The hereafter, not the present world |

The rules use the plain wording of the verse. They never use modern science, a tafsir's scientific reading, or our results.

## Steps

1. **Freeze** this file.
2. **Test set.** 300 verses drawn at random with a fixed seed: 75 with only the old ruling label, 75 with only the old
   nature label, 75 with both, 75 with neither. The 60 verses already read are left out, because they shaped these rules.
3. **Two independent readers** who read Arabic grade all 300. They see the verse and its neighbours, not the old labels, the
   other reader's answers or our results. Doubts are marked "unsure", never guessed.
4. **Agreement.** Kappa with linear weights per question, with a bootstrap interval. Verses that either reader marks "unsure"
   are left out of kappa and counted. If they are more than 10 % for a question, that question counts as a miss (below 0.70).
   * 0.70 or more: go on.
   * 0.50 to 0.69: improve the rules once, log the change here, then use 150 **new** verses.
   * Below 0.50, or a second miss: stop and report that the label cannot be made reliable.
5. **Settle differences.** The two readers discuss them. If they still differ, a tafsir scholar decides. Both first answers are kept.
6. **Label the Qur'an.** The project grades all 6,236 verses with the same rules, before opening the settled answers for the 300.
7. **Accept or reject** on the 300, per question, for grade 2 against the rest. Each of the four strata is weighted by its
   real size (423, 1,543, 192 and 4,078 verses), and each figure gets a bootstrap interval.
   * Precision and recall both 0.85 or more: use the label.
   * Otherwise: do not use it. Publish the figures. No second try on the same 300.

## How the labels may be used

* **Main contrast:** grade 2 against grade 0. Grade 1 is left out. Two planned checks: one leaves out `story` verses;
  one moves verses about nature at the end of the world (`end_time`) from grade 1 to grade 2.
* **S1, S2 and S4 may be run again only as sensitivity checks.** Their results are known, so a new p-value cannot confirm
  anything. All three are reported together, whatever they show, next to the original results, which stay the main ones.
* **A real confirmation needs a new question or data nobody here has looked at**, and its own plan in this folder.
* The old labels stay in the repository, so old results can be repeated.

## Limits

* "Ruling" here means the wording asks for a specific act. It is **not** a legal opinion, and not a list of ayat al-ahkam:
  jurists also derive law from stories and general verses.
* "Nature" does not mean "science".
* Verses are graded one by one, but some rulings run over several verses.
* 300 verses give rough figures: 0.85 measured on 100 verses has an interval of about 0.77 to 0.91. Recall is the least
  certain figure, because one missed verse in the large "neither" stratum stands for about 54.

## Amendments

**2026-12-22, before any verse was graded.** No independent readers are available. So the project reads the 300 verses itself.

* Steps 3, 4, 5 and 7 cannot be done: one reading by the side that wrote the rules says nothing about agreement or accuracy.
* The grades are saved as `docs/review/kg/L1/project_reading.csv` and are **provisional**. The two reader sheets stay blank.
* Allowed use: to describe how the old labels differ from the written rules, weighted by the size of the four groups.
* Not allowed: calling the new labels validated, or using them in a main test. Steps 3 to 7 stay open for later readers.
* The old-label key is opened only after all 300 grades are saved in a commit.

**2026-12-22, after the 300 grades were saved (`b21e8cc`).** Cases the rules did not settle, and what the project reading did:
practical requests between people in a story ("bring him to me") = ruling 0; commands spoken in the hereafter = 0; the word for
Hell-fire = nature 1, "the Garden" alone = 0; a body part named in passing = nature 1; a threat against one specific act
(eating orphans' property) = ruling 2. Later readers need these written into the guide before they start.
