# The natural world and its reception: what D10–D13 add up to

Written 2026-12-20 after four exploratory tests run in one session. **Everything here is
exploratory.** It is a map for the paper and for the next pre-registration, not a result.

## Three layers, three findings

| Layer | Question | Answer so far | Test |
|---|---|---|---|
| The text | How is nature *said*? | In concrete, shared vocabulary. Translators over a century agree on nature verses more than on any other kind of verse. | D13 |
| Early reception (hadith) | What did the tradition *use* nature verses for? | For law, worship and the Last Day, at the normal rate. The "look at the sky" sign verses are rarely quoted. | D10 |
| Modern reception (translation) | How are nature verses *rendered* today? | A few words have been pulled toward modern science since the 1970s (*mūsiʿūn*, *ʿalaqa*, *falak*). Many others were left alone. | D12 |

Plus one negative result on the text's internal structure: the things sworn by in oaths are not
repeated later in the surah (D11). Any link between oath and theme is conceptual, not verbal.

## A possible paper angle

> *The Qur'an's natural world is its most stable, most translatable layer. The tradition read it
> for practice and eschatology. Its modern "scientific" readings are recent, selective and
> concentrated in a few words and a few translators.*

This fits with the confirmed results C1–C3: the Qur'an itself uses nature as an *argument* mostly
in Makki surahs. D10 suggests that this argumentative use is exactly what hadith quotation
passes over.

## Candidate predictions for the next pre-registration (write down BEFORE re-testing)

1. **Appeal verses are quoted less** (D10 lead): among nature ayahs, the "have you not seen /
   look" frame lowers the odds of an explicit hadith quotation, within surah and length,
   **after** the formula list in the hadith builder is fixed.
2. **Science drift is word-specific**: on a fresh list of contested nature words taken from
   the classical tafsir literature (chosen without looking at translations), post-1975
   translators use the modern reading more often, but only for words whose Arabic allows it
   (to be defined by a lexicon rule, for example a sense attested in Lane's Lexicon).
3. **Contested equals dispersed**: verses where science readings entered have higher
   translator disagreement than matched nature verses (D12 × D13 overlap).
4. **Oath–answer link is semantic**: with human labels for the kind of oath object and the
   answer's theme, labels go together more than chance (D11 follow-up).

## Concrete fixes and to-dos found along the way

* `src/world/build_hadith_layer.py`: add the dhikr ending *lahu l-mulku wa lahu l-ḥamdu …* and
  *iqām aṣ-ṣalāti wa ītāʾ az-zakāh* to the formula list (they cause false "quotes" of 64:1 and 24:37).
* Use the D13 disagreement score as a covariate in later tests (it is in
  `results/exploratory/translation_disagreement/d13_ayah_disagreement.csv`).
* Add the translation fetch to the build (a script that downloads the 34 editions to
  `data/restricted/translations/` with checksums), so D12 and D13 are reproducible on your Mac.
