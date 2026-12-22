# S5: Do Urdu translators keep the Arabic word when its meaning is disputed?

**Written 2026-12-22, before any S5 code.** Seen beforehand: names of the eight translations and that they are complete;
the distribution of sense counts. Not seen: any retention figure.

* **Hypothesis.** The more Qur'anic senses a scholar lists for a word's root, the more often translators leave the Arabic
  root standing instead of choosing an Urdu word.
* **Data.** Eight Urdu translations; `wujuh_counts.csv` (Ibn al-Jawzi, d. 597 AH; highest count per root). Roots with a
  count, at least 5 occurrences in the Qur'an, and three strong, different consonants (no و ي ا ء): others cannot be spotted safely.
* **Kept.** The Urdu verse holds a word with the root's three consonants in order, with only ا و ي ت م ن س ه or nothing
  between and around them (at most 4 extra letters).
* **Chance.** The same check on 20 random verses of the same translation without that root, of similar length.
  Excess = kept rate minus chance rate, averaged over translators.
* **Main test.** Rank correlation over roots between sense count and excess, after removing (by rank regression) log frequency in the
  Qur'an, share of nouns, and availability (how often the root shows up in Urdu verses whose Arabic lacks it).
  Predicted positive. Two-sided p by 10,000 shuffles.
* **Robustness.** Al-Askari's counts; Ibn Faris' base meanings; each translator alone; nouns only.
* **Replication.** The two Persian translations.
* **Negative control.** Hindi (Devanagari script): the detector must find about nothing.
* **Check by hand.** 50 detected cases read; at least 80 % must be real, or the study stops.
* **A "no":** keeping Arabic words follows habit and availability, not ambiguity.
* **Limits.** An Urdu word of Arabic origin can have changed its meaning, so "kept" is not the same as "kept the meaning".
