# S2: Are rulings worded with less ambiguous roots than nature verses?

**Written 2026-12-22, before any S2 code.** Seen beforehand: verse counts (395 ruling only, 1,549 nature only, by a
quick count) and the overall distribution of Ibn Faris' counts. Not seen: any comparison.

* **Hypothesis.** Rulings must be followed, so their roots have fewer base meanings than those of nature verses.
* **Groups.** Ruling = the frame frozen on 2026-12-16 (`ruling_frame()` in `src/confirmatory/natural_world_period.py`).
  Nature = `natural_world_mentions.csv`. Verses in both groups are left out.
* **Measure.** Ibn Faris' count of base meanings per root (`asl_ibn_faris`): his judgement, not ours. Share of a
  verse's rooted words whose root has 2 or more.
* **Removed first,** because they define the groups: the nature words themselves, 2MP imperative verbs, the root `Amn`.
* **Main confound.** Frequent words have more meanings in every language. So each word is first compared with the mean
  of its root-frequency group (ten equal groups of roots by Qur'an frequency); the leftover is averaged per verse.
* **Main test.** Mean leftover, ruling minus nature, inside cells of surah x verse length (short or long half of that
  surah), weighted by nr*nn/(nr+nn). Cells with one group only do not count. Predicted negative.
  Two-sided p by 10,000 shuffles of the labels inside cells.
* **Interval.** Bootstrap over surahs.
* **Secondary.** Ibn al-Jawzi's count of Qur'anic senses (listed vs not listed); passages quoted in al-Sabuni's book of
  legal verses as the ruling group; without the frequency correction; ruling and nature each against all other verses.
* **A "no":** legal precision is not visible in root choice.
* **Limits.** A root's count is not a word's count in context. Command form is not the same as law: "fear God" is included.
