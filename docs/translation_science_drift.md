# D12: Have translations of nature verses drifted toward modern science? (exploratory)

**Exploratory, not pre-registered.** Code: `src/exploratory/translation_science_drift.py`.
Output: `results/exploratory/translation_science_drift/`.
Translation texts sit in `data/restricted/translations/` and are **not committed** (licences vary).
Source of the texts: the open `fawazahmed0/quran-api` collection on GitHub (fetched 2026-12-20).

This is a study of **reception**: how people rendered the verses. The Arabic is the same in every
row. Nothing here says a verse does or does not "contain" science.

## Short answer

**Yes, and the change is sharp, recent and selective.**

* Over 27 English translations from 1734 to 2016, the share of contested nature words given
  a modern-science reading rises with publication year (Spearman ρ = 0.61, p = 0.0007; Muslim
  translators only ρ = 0.43, p = 0.04).
* **Before 1975, nobody** renders 51:47 *wa-innā la-mūsiʿūn* as "We are expanding it" (0 of 9).
  From 1975 on, 7 of 18 do, sometimes with "steadily" or "universe". The first is Muhammad Asad
  (1980).
* *ʿalaqa* (the stage after the drop) moves from "clot of blood" (42 of 45 renderings before 1975)
  to "clinging thing / leech / embryo" (modern or mixed in 47 of 87 after).
* The drift is **selective**. Some famous "scientific miracle" readings never reach the text of
  any translation in the set: *awtād* stays "pegs", *aqṭār* (55:33) stays "regions", *daḥāhā*
  stays "spread out" (one exception), and the mountains of 27:88 stay "passing like clouds". Those
  readings live in commentary and parentheses, not in the translation itself.
* **Urdu is different.** Ten Urdu translations, read by hand: almost all stay classical. One
  translator, Ṭāhir al-Qādirī (*ʿIrfān al-Qurʾān*), carries nearly all the science framing.

## Method

**A. Ten contested words** in nature verses (13 ayahs). For each translator, a rule reads the
English and codes it as *modern*, *classical*, *both* (scored ½) or *neither* (left out):

| Item | Ayah(s) | Modern reading | Classical reading |
|---|---|---|---|
| *ʿalaqa* | 22:5, 23:14, 40:67, 75:38, 96:2 | clinging / leech / embryo / germ-cell | clot / blood |
| *mūsiʿūn* | 51:47 | expanding | vast / ample / powerful / expanse |
| *falak* | 21:33, 36:40 | orbit | sphere / firmament / course |
| *mustaqarr* | 36:38 | orbit | resting place / appointed term |
| *dukhān* | 41:11 | gas / nebula | smoke / vapour |
| *aqṭār* | 55:33 | space | regions / bounds |
| *daḥāhā* | 79:30 | egg-shaped | spread out |
| *awtād* | 78:7 | stabilisers / anchors | pegs / stakes |
| *dhāt al-rajʿ* | 86:11 | revolving / cycles | rain |
| mountains pass like clouds | 27:88 | rotation of the earth | pass / float |

The **modern index** of a translator is the mean over the items it can be scored on.
Years are first publication of each English translation, approximate (± a few years).
The Tanzil "Yusuf Ali" text was dropped because it is identical to the 1934 original.

**B. Science vocabulary** (orbit, atom, embryo, universe, gas, gravity …) per 10,000 words, in
nature ayahs and in other ayahs.

## Results

![modern index by year](../results/exploratory/translation_science_drift/d12_modern_index_by_year.png)

| Measure | n | Spearman ρ with year | p |
|---|---|---|---|
| Modern index, all translators | 27 | 0.61 | 0.0007 |
| Modern index, Muslim translators | 22 | 0.43 | 0.04 |
| Science vocabulary in nature ayahs | 27 | 0.28 | 0.16 |
| Science vocabulary, nature minus other | 27 | 0.07 | 0.72 |

Share of renderings coded modern (both = ½), before and from 1975:

| Item | Before 1975 | 1975 on |
|---|---|---|
| *falak* → orbit | 0.50 | 0.90 |
| *rajʿ* → cycles | 0.29 | 0.54 |
| *mūsiʿūn* → expanding | **0.00** | **0.47** |
| *ʿalaqa* → clinging / embryo | **0.03** | **0.43** |
| *mustaqarr* → orbit | 0.00 | 0.21 |
| *dukhān* → gas | 0.00 | 0.06 |
| *awtād*, *daḥāhā* | 0.00 | 0.03 |
| *aqṭār*, mountains 27:88 | 0.00 | 0.00 |

The general vocabulary measure (B) shows no clear trend. The drift lives in a **few chosen
words**, not in the overall language of nature verses.

### Who

Highest modern index: Sarwar (1981), Asad (1980), Ünal (2006), Kaskas (2015), Khattab (2016), Qarai
(2003). Lowest among recent ones: *The Study Quran* (2015), Bewley (2005), Bakhtiar (2007),
Mubārakpūrī's Ibn Kathīr abridgement (2000) and Hilālī–Khān (1977). The ones that stay classical
are tied to a classical tafsir (Ibn Kathīr, the *Study Quran*'s commentary tradition) or to
literalism (Bakhtiar). The ones that drift are mostly aimed at a general English readership.

### Urdu, read by hand (not scored)

| Translator | 51:47 (*mūsiʿūn*) | 23:14 (*ʿalaqa*) | 86:11 (*rajʿ*) |
|---|---|---|---|
| Maḥmūd al-Ḥasan | *ham ko sab maqdūr hai* (power) | *lahū jamā huā* (clotted blood) | *chakkar mārne wālā* (circling) |
| Fateḥ Muḥammad Jālandharī | *sab maqdūr hai* | *lothṛā* (clot) | *mīnh barsātā hai* (rain) |
| Mawdūdī | *qudrat rakhte hain* | *lothṛā* | *bārish barsāne wālā* |
| Junāgaṛhī | *kushādagī karne wāle* (widen) | *jamā huā khūn* | *bārish wālā* |
| Karam Shāh al-Azharī | *wasīʿ kar diyā* (made wide) | *khūn kā lothṛā* | *bārish barastī hai* |
| Najafī, Jawādī | *wusʿat dene wāle* (give expanse) | *munjamid khūn* / keeps *ʿalaqa* | rain / *chakkar* |
| Taqī ʿUthmānī | *wusʿat paidā karne wāle* | *jame hue khūn* | *bārish bhare* |
| **Ṭāhir al-Qādirī** | ***(is kāʾināt ko) wusʿat aur phailāʾo dete jā rahe hain*** (we keep expanding this universe) | ***(raḥim-e mādar ke andar jonk kī ṣūrat mein) muʿallaq wujūd*** (a suspended being, leech-shaped, in the womb) | ***ibtidāʾī ḥālat mein palaṭ jāne wālī*** (returns to its initial state) |

Al-Qādirī also renders the "willingly" of 41:11 as *bāham kashish* (mutual attraction). In this
sample, Urdu science framing is **one translator's project**. In English it is spread over
many translators.

## Interpretation (careful)

* The timing matches the spread of the *iʿjāz ʿilmī* ("scientific miracle") movement: Maurice
  Bucaille's *La Bible, le Coran et la Science* (1976) and the embryology work tied to Keith Moore
  in the 1980s. The data here show **correlation in time, not influence**. Showing influence would
  need the translators' own prefaces and notes.
* Translators did not adopt the movement wholesale. They took up readings that the Arabic
  allows with little strain (*falak* as orbit, *mūsiʿ* as one who widens) and left the strained
  ones in footnotes. That is an interesting picture of where translators draw a line.
* For this project, this matters for method. **English glosses are not neutral data.** A nature
  lexicon built from modern glosses would find more "science" in the text than older glosses
  would. That supports the project's choice to match on Arabic roots and lemmas, not glosses.

## Limits

* One rule per item. The codes were checked by reading all 27 renderings for 23:14, 51:47, 41:11,
  36:38 and 86:11, but not every cell. Mistakes in the other items are possible.
* Years are approximate, and some translations were revised (dates of revision unknown here).
* 27 English and 10 Urdu translations available in one open collection is not a full sample.
* Exploratory: the items were picked knowing the debate. A confirmatory version would fix a
  list of items from the classical tafsir disagreement literature before coding.

## Next steps

1. Add the tafsir layer: does each translator's choice follow a named tafsir (Ibn Kathīr,
   al-Rāzī, Ṭanṭāwī Jawharī's *al-Jawāhir*)? The local tafsir files in `data/restricted/` can show
   when "expanding" first appears in Arabic commentary.
2. Code the parenthetical notes too (Hilālī–Khān, Ünal, Khattab put science in brackets).
3. Repeat with Turkish, Indonesian and French translations, where the movement was also strong.
