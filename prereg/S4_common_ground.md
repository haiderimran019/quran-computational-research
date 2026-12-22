# S4: Are nature verses common ground between Sunni and Shii commentators?

**Written 2026-12-22, before any S4 code.** Seen beforehand: works, tags, sizes; that single-verse tafsir
spread is unreliable (0.23), which is why this study averages over thousands of verses. Not seen: any Sunni/Shii comparison.

* **Hypothesis.** The extra distance between the schools, beyond the distance inside each school, is smaller at nature verses.
* **Data.** `tafsir.parquet`, non-gloss works tagged `sunni` or `shii` with at least 4,000 verses covered, without the
  abridged Ibn Kathir. Verses in strata surah x length half that hold both nature and other verses.
* **Distance.** 1 minus cosine of TF-IDF word vectors (letters-only words, in at least 5 and at most 30 % of texts) of the two
  entries covering the verse. Words of the verse itself are removed. Entries are cut to their first 300 words so that length does not decide.
* **Statistic.** For each pair of works, c = mean over strata of (distance at nature verses minus distance at other
  verses), weighted by the smaller group. T = mean c of Sunni-Shii pairs minus mean c of same-school pairs. Predicted negative.
* **Main test.** Two-sided p by 10,000 shuffles of the school label across works.
* **Controls.** (1) Sham schools: the shuffle itself. (2) Method: only pairs with the same method tag.
  (3) Era: only pairs whose authors died within 300 years of each other. (4) Without names of imams and the word الشيعه.
  (5) Verses with a ruling frame instead of nature: law should *not* show common ground.
* **A "no":** the schools differ at nature verses as much as anywhere.
* **Could mislead if** read as a ranking of schools or as a claim about belief. It measures shared wording. School tags need a scholar's check.
