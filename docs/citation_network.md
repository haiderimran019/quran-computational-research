# D11: The Qur'an explaining the Qur'an, as a network

**Status:** exploratory. Specification written after building and checking the citation extractor
(coverage and accuracy only) and before any network statistic was computed. Not committed to git
before the run, so treat it as planned, not registered. No revelation period or order is read.

## Why

D10 tried to see *tafsīr al-Qurʾān bi-l-Qurʾān* through shared vocabulary and found nothing
reliable. This step observes the method directly. Ibn Kathīr (d. 774/1373) is the classical
commentator best known for it, and his text prints each cross-reference next to the Arabic it
quotes. Each reference is an arrow: *to understand this passage, read that verse*.

## Data and its quality

* Ibn Kathīr, Urdu edition, 2,101 commentary passages covering all 6,236 ayahs
  (`data/raw/github/quran-bil-quran`). Its reference labels were added by editors; the quotations
  are the commentator's. The Urdu edition may shorten the Arabic original.
* A citation is **verified** when the ayah exists, the surah name fits the number, and at least
  70 % of the quoted Arabic is found in the cited ayah. With a random wrong ayah of the same surah
  this check passes about 0.5 % of the time.
* Only verified citations are used. A passage citing one of its own ayahs is dropped. Repeated
  citations of one ayah by one passage count once.

## Planned tests (Holm over five)

| ID | Prediction | Test |
|---|---|---|
| N1 | Cited verses share roots with the passage more than chance | percentile of the cited ayah's root cosine among other-surah ayahs of its length decile; mean minus 0.5; sign flip by citing surah |
| N2 | A few *key verses* carry much of the explaining, more than their length explains | share of arrows going to the 62 most cited ayahs (1 %), against redrawing targets at each length decile's rate |
| N3 | Nature verses are used as explanations at a different rate (no direction) | CMH odds ratio, cited at least once, surah x length decile |
| N4 | Explaining is mutual: if A's commentary cites B, B's commentary cites A more than chance | share of returned arrows, against shuffling targets across arrows (in- and out-degree kept) |
| N5 | Other commentators reach for the same verses | share of references printed in al-Jalālayn and al-Kāshānī also made by Ibn Kathīr at the same place, against shuffling the citing ayah among that work's references |

**Descriptive, fixed now:** recall at 10 and 100 for root cosine, translation TF-IDF and a
100-dimension latent semantic model (how much of the interpreter's linking could a computer
find?); the share of arrows with no shared root of 100 ayahs or fewer (**hidden bridges**); the
most cited ayahs; pairs of ayahs repeatedly cited together.

## What it could not mean

It describes how one learned tradition read the text, not the text's intended links. Many-cited
does not mean more important. Nothing here is a religious ruling or a new tafsir.

## Results

Builders `src/exploratory/kathir_citations.py` and `src/exploratory/citation_network.py`; outputs in
`results/exploratory/citation_network/`. 5,196 printed references; 4,923 verified (94.7 %, after
reading reversed ranges such as "8, 7" correctly); 5,644 distinct arrows to 2,718 ayahs.

| Test | Observed | Expected | Effect | Holm p | Verdict |
|---|---|---|---|---|---|
| N1 shared roots | percentile 0.73 | 0.50 | +0.23 (CI 0.22-0.24) | 0.0005 | supported |
| N2 key verses (top 1 %) | 9.6 % of arrows | 5.0 % | 1.9 times | 0.0005 | supported |
| N3 nature verses cited | 52 % | 41 % | OR 1.28 (CI 1.09-1.48) | 0.001 | supported, **but see below** |
| N4 mutual | 12.7 % returned | 0.2 % | 55 times | 0.001 | supported |
| N5 other commentators | 14.6 % shared | 0.2 % | +14.3 points | 0.0005 | supported |

**N3 does not mean "nature is the Qur'an's general proof".** A check added after the result splits
it: nature verses are cited more to explain passages that mention nature (OR 1.67, CI 1.42-1.94)
and *less* to explain the others (OR 0.76, CI 0.62-0.92). Nature explains nature.

**Finding 12: most of the interpreter's links are invisible to word matching.**

| Method | Finds the cited verse in its top 10 | top 100 |
|---|---|---|
| Shared Arabic roots | 6 % | 21 % |
| English translations | 9 % | 29 % |
| Latent semantic model | 5 % | 20 % |
| Any of the three | 13 % | 37 % |

22 % of cross-surah arrows share no root at all. 160 arrows are returned by the other passage, rank
beyond 500 for every method, and share no distinctive root: links that rest on meaning alone. These
are older, simple methods. A modern Arabic language model was not tried and would probably do better.

## Seven readings (what the arrows say)

Each was read in the commentary itself. These are Ibn Kathir's links, summarised, not new tafsir.

1. **Certainty means death (15:99 and 74:47).** "Worship your Lord until *al-yaqin* comes to you."
   He settles the word from 74:47, where the people of Hell say they denied "until *al-yaqin* came
   to us": there it can only be death. So worship has no finishing line in this life.
2. **The Fatiha in one line of al-Muzzammil (1:5 and 73:9, mutual).** "You alone we worship, You
   alone we ask for help" is paired with "no god but He, so take Him as your trustee". Worship and
   reliance are one movement. The two share no distinctive root.
3. **The spirit and the sea of ink (17:85 and 31:27, mutual).** "You have been given only a little
   knowledge" is read with the verse where all seas and trees could not write out God's words. The
   answer about the spirit becomes a statement of scale: a drop against an ocean.
4. **The sky as the argument for resurrection (40:57).** "The creation of the heavens and earth is
   greater than the creation of mankind" is cited by ten passages. In the three read closely
   (17:99, 36:81, 79:27) it answers the same doubt: can the dead be raised?
5. **The murderer and the open door (4:93 and 25:70).** The harshest threat is read beside "except
   one who repents". He reports both views, that such repentance is not accepted and the majority
   view that it is, and uses 25:70 for the majority.
6. **The same plea, too late (63:9-11 and 14:44).** "If only You would delay me a little" and "Lord,
   reprieve us for a short while" are one scene, at death and at the punishment.
7. **The seen worshipper (10:61 and 26:217-219).** "You are in no matter but We are witness" is read
   with "who sees you when you stand, and your movement among those who prostrate". Being watched
   turns from warning into company.

**Most cited verses:** 16:36 (14 passages: every nation was sent a messenger with one message),
10:96 (13), 2:255, 7:158 and 10:97 (12 each).

## Limits

* One commentator, in an Urdu edition that may be shortened; labels are the editors'.
* al-Jalalayn and al-Kashani references were probably added by their English translator, and
  al-Jalalayn's print without the colon (2:273 as 2273), so every valid split was allowed, in the
  null as well. Agreement is 25 % for al-Jalalayn and 4 % for the Sufi al-Kashani. Later
  commentators also knew earlier ones, so agreement is not independence.
* N4's null ignores topic: passages on one subject naturally cite each other. Its size shows
  coherence, not design.
* N3's split, the 500-rank cut and the choice of seven readings came after seeing results.
