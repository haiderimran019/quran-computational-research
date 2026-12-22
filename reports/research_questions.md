# Phase 5: 24 questions and how they were ranked

All questions are our own (layer d). Scores 1-5 are **our judgement**: N = novelty, F = feasible with data we hold, D = how clearly the data can say "no".

| # | Question | N | F | D | Sum |
|---|---|---|---|---|---|
| **S1** | Is citing science on nature verses a modern invention, or an old habit with new content? | 4 | 5 | 5 | **14** |
| **S5** | Do Urdu translators keep an Arabic word more when it has more meanings? | 5 | 4 | 4 | **13** |
| **S4** | Can early tafsir tell which verse a later author is explaining, and is that harder for nature verses? | 4 | 4 | 5 | **13** |
| **S2** | Do nature words have more base meanings than equally common words? | 4 | 5 | 4 | **13** |
| **S3** | Are the senses behind "scientific miracle" readings in the early dictionaries and tafsirs? | 4 | 4 | 4 | **12** |
| 6 | Do rare words get more tafsir words per verse, and did that change over time? | 3 | 5 | 4 | 12 |
| 7 | Are nature verses linked to weaker hadith than legal verses? (explicit links only) | 4 | 3 | 4 | 11 |
| 8 | Do Sunni, Shii, Ibadi and Sufi authors differ more on nature or on legal verses? | 3 | 4 | 4 | 11 |
| 9 | When translators in 12 languages disagree, do they disagree on the same verses? | 3 | 5 | 3 | 11 |
| 10 | How long after a discovery does its term first appear in a tafsir? | 4 | 3 | 4 | 11 |
| 11 | Do nature words mean the same in pre-Islamic poetry (neighbouring words)? | 4 | 3 | 3 | 10 |
| 12 | Which roots gained meanings between al-Ayn (170) and Lisan (711), and are they Qur'anic ones? | 4 | 3 | 3 | 10 |
| 13 | Do tafsirs quote poetry more for rare words, and does poetry fade over time? | 3 | 4 | 3 | 10 |
| 14 | Do later dictionaries take meanings from tafsir (does the tafsir come first)? | 5 | 2 | 3 | 10 |
| 15 | Do authors write "God knows best" more on nature or unseen-world verses? | 4 | 4 | 2 | 10 |
| 16 | Does a verse's meaning spread fall when a hadith explains it? | 4 | 3 | 3 | 10 |
| 17 | Do modern translators borrow scientific wording ("embryo", "orbit", "expanding")? | 3 | 4 | 3 | 10 |
| 18 | Do nature oaths get more competing readings than other oaths? | 3 | 4 | 2 | 9 |
| 19 | Do the wujuh books agree with each other on number of senses? | 2 | 4 | 3 | 9 |
| 20 | Does Ibn Faris's "one root, one idea" match the word neighbourhoods of the Qur'an? | 4 | 2 | 3 | 9 |
| 21 | Are verses with 3+ natural things (sky, rain, plants) read as one system or separately? | 4 | 2 | 2 | 8 |
| 22 | Did authors in dry and wet regions comment differently on rain and sea? | 5 | 1 | 2 | 8 |
| 23 | Do disputed hadith gradings cluster on certain topics? | 3 | 3 | 2 | 8 |
| 24 | Do translations into Muslim-majority languages differ less from one another? | 3 | 2 | 2 | 7 |

Q6 ties with S3 on points. S3 was kept because it speaks directly to this project's main theme, many meanings; that was a choice, not a score.

## What others have done

- **S1.** The history of scientific tafsir is much discussed, by reading rather than counting:
  [Hamdeh 2026](https://consensus.app/papers/details/w:292abf4d-9663-41ea-a7b7-9afc9487be6d/?utm_source=claude_code) describes four phases,
  including a medieval decline, which our data can check. *Added in Phase 7:* we missed Robert Morrison, who already
  showed by close reading that medieval tafsir engaged with science ([2013](https://www.bowdoin.edu/faculty/r/rgmorris/pdf/natural-theology-2013.pdf)), so S1's idea is not new, only its measurement. [Munawar 2025](https://consensus.app/papers/details/w:76dabe10-0175-4840-b0bd-ecc5b5a30cca/?utm_source=claude_code) reviews the debate.
- **S2.** Zipf's law of meanings was tested in eight languages, not Arabic, by [Bond et al. 2019](https://consensus.app/papers/details/w:507b8cb2-ecf0-4f48-8744-09200d182c90/?utm_source=claude_code).
- **S3.** [Abdur Rahim et al. 2026](https://consensus.app/papers/details/w:80adf7b9-d84b-4c56-b31a-243ed88fcb8c/?utm_source=claude_code) argue that such readings often break classical
  dictionary meanings, without a count. [QurSci-Onto 2026](https://aclanthology.org/2026.abjadnlp-1.22.pdf) lists scientific tafsir but does not test it.
- **S4.** Copying between tafsirs is already studied: [Jurczyk et al. 2026](https://consensus.app/papers/details/w:c0eda22d-d7ac-4c6e-8782-db6428b1cc75/?utm_source=claude_code),
  [Jurczyk et al. 2025](https://consensus.app/papers/details/w:5ca1d45a-81e2-4ac1-ad88-579d455a6cc8/?utm_source=claude_code), [KITAB](https://kitab-project.org/methods/text-reuse).
  Change on one verse (4:3): [Zuhri et al. 2026](https://consensus.app/papers/details/w:eb0bc8da-0dc3-4650-ba21-e8fd24c4bb21/?utm_source=claude_code). We found no test of predicting later tafsir from earlier.
- **S5.** [Ul Haq et al. 2026](https://consensus.app/papers/details/w:a36cc5c1-ac1e-4655-9327-5a48adc3ba22/?utm_source=claude_code) study Qur'anic words that changed meaning in Urdu, by hand. We found no count.

**How sure are we that these are new?** Moderately. We searched Consensus, OpenAlex, arXiv and the web (`results/kg/novelty/searches.csv`).
Semantic Scholar refused 20 of 21 automated searches and Google Scholar does not allow them, so **neither was properly searched**. Abstracts and
titles were read, not full papers. Arabic, Urdu, Persian and Turkish literature was barely covered. Say "we found no earlier study", never "the first".
