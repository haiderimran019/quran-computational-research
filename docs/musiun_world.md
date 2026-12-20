# D14: One verse, 30 languages. How the world translates 51:47 (exploratory)

**Exploratory, not pre-registered.** Code: `src/exploratory/musiun_world.py`. Codes (one row per
translation, with a note quoting the key words): `data/reference/musiun_51_47_codes.csv`. Output:
`results/exploratory/musiun_world/`. Verse texts are fetched to `data/restricted/verses/` and
not committed.

## Why this verse

*wa-s-samāʾa banaynāhā bi-aydin wa-innā la-mūsiʿūn* (51:47) is the flagship verse of the modern
"expanding universe" reading. The classical tafsir *al-Jalālayn* (15th c.) glosses *mūsiʿūn* as
*qādirūn*, "able / having power". So the same five Arabic words support two very different
sentences. That makes the verse a clean test of how translators around the world read it.

## Data and coding

146 distinct translations in 31 languages plus two Arabic tafsirs, from the open
`fawazahmed0/quran-api` collection. Each was read and given one code:

| Code | Meaning | Example |
|---|---|---|
| **P** | power / ability | *We are able* (Jalālayn: *qādirūn*) |
| **W** | made it vast, a finished act or quality | *gave it a vast expanse* |
| **A** | agent noun, literal, time left open | *We are its wideners* (Turkish *genişleticiyiz*) |
| **E** | ongoing expansion | *We are expanding it*, *Nous ne cessons de l'élargir*, *hamvāre vosʿat mī-bakhshīm* |

Duplicate texts, transliterations and three machine-like texts were left out. Coding was done
by Claude reading each rendering, so **a human check of the 146 codes is needed before citing
this** (most are unambiguous; the borderline ones are present-tense "we widen it", coded E).

## Results

Overall: P 43, A 39, E 39, W 25.

**Over time** (only the 76 translations with a known approximate year):

| Period | Power (P) | Static (W) | Literal (A) | **Ongoing (E)** | n |
|---|---|---|---|---|---|
| before 1975 | 36 % | 41 % | 18 % | **5 %** | 22 |
| 1975–1999 | 41 % | 17 % | 21 % | **21 %** | 29 |
| 2000 on | 8 % | 16 % | 20 % | **56 %** | 25 |

The single pre-1975 "ongoing" case is Hamidullah's French (1959), where the word is in brackets
(*Nous l'étendons [constamment]*). The bracket may be a later revision, which needs checking
against the first edition.

**By language** (figure: `d14_musiun_by_language.png`):

![by language](../results/exploratory/musiun_world/d14_musiun_by_language.png)

* **All four French translations** read ongoing expansion. One adds "(le ciel est en expansion)".
* **Persian** splits three ways. The well-known modern ones (Makarem Shirazi, Qaraati,
  Khorramdel) say "we *always* give it expanse". Older or literalist ones (Ayati, Khorramshahi)
  keep "we are able".
* **Turkish** mostly keeps the literal agent noun *genişleticiyiz* ("we are wideners", 14 of 24),
  which avoids choosing. The Elmalılı (1935) and Gölpınarlı (1955) translations say power. Only
  Edip Yüksel, Celal Yıldırım and the Turkish Asad say ongoing.
* **Indonesia**: the Ministry of Religious Affairs' own translation *changed* from *benar-benar
  berkuasa* ("truly powerful", older text) to *benar-benar meluaskannya* ("truly expanding it",
  revised edition). It is the clearest institutional switch in the set.
* **Asad spreads it**: Muhammad Asad's English (1980) "steadily expanding" reappears in his
  Spanish (2001), Turkish (1999) and Swedish-derived (Bernström 1998) versions, all coded E.
* **Bosnian, Dutch, Uzbek, Urdu**: mostly power or literal. Korkut (1977) has "we can do
  immeasurably more".
* **The two Arabic tafsirs** do *not* say expansion: Jalālayn says *qādirūn*. The Saudi
  *al-Tafsīr al-Muyassar* (2000s) says "widening its regions and sides", which is spatial, not
  cosmological.

## What it means

* The "expanding universe" reading of 51:47 is a **late-20th-century development in
  translation**. It rises from 5 % to 56 % of dated translations, and it happens in many
  languages at once, not only in English.
* It entered through **translations, not the Arabic commentaries in this set**. The classical
  tafsir and even a modern official Saudi tafsir do not say it. Translators made a choice that
  the commentaries they cite did not make.
* There are clear **channels**: one translator's choice (Asad) travels into other languages, and a
  state institution (Indonesia's ministry) can switch a whole country's standard text.
* The Turkish preference for the literal *genişletici* shows a third way: keep the Arabic's
  openness and let the reader decide.

## Limits

* Years are known for only 76 of 146, and some are approximate or revisions.
* One collection, not a full census; languages with 1–2 translations say little.
* Codes need a human check (see above). The coding table quotes the deciding words for each one.
* Reception only: nothing here bears on what 51:47 "really" means.

## Next steps

1. Human-check the codes (one hour). Add the first-edition text for Hamidullah 1959 and the
   Indonesian ministry's edition years.
2. Repeat for *ʿalaqa* (23:14, 96:2) across the same 146 translations.
3. Add Arabic tafsirs over time (al-Ṭabarī, al-Rāzī, Ṭanṭāwī Jawharī 1920s, Ibn ʿĀshūr, *Tafsīr
   al-Muntakhab* 1960s) to find where the expansion reading first appears in Arabic.
