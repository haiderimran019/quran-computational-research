# S1: Did science replace the early authorities, or join them?

**Written 2026-12-22, before any S1 code.** Seen beforehand: list of works, dates, sizes; Phase 4 reading of about 21
verses in several tafsirs. Not seen: any count of authorities or science words.

* **Hypothesis.** In modern tafsirs, early authorities are cited relatively less at nature verses than elsewhere,
  compared with the same gap in older tafsirs.
* **Data.** `tafsir.parquet`. Works with method other than `gloss`, at least 4,000 verses covered, at least 300 entries
  and at least 200 authority citations. Modern = author died 1300 AH or later. Older = died before 1250 AH.
  1250-1299 AH is left out as a transition. The abridged Ibn Kathir (`sabuni_ibnkathir`) is left out: it is a 14th-century text.
* **Authority citation.** Any of these names in normalised text (with or without one-letter prefix): ابن عباس، مجاهد،
  قتاده، عكرمه، الضحاك، السدي، سعيد بن جبير، الحسن البصري، ابن مسعود، ابن زيد، مقاتل، عطاء، ابن جريج، الربيع بن انس،
  ابو العاليه، الشعبي، ابن عمر، ابي بن كعب. For Shii works also: الصادق، الباقر، ابي جعفر، ابي عبد الله.
* **Nature share** of an entry = part of its verses found in `natural_world_mentions.csv`.
* **Statistic.** For each work, a Poisson regression of citations on nature share, with log words as offset, and log
  verses covered and surah-length group (three equal groups) as controls. The slope is that work's "nature gap".
* **Main test.** Mean gap in modern minus mean gap in older works. Predicted negative. Two-sided p from 10,000 shuffles of
  the modern/older label across works.
* **Manipulation check.** Modern works must use more science terms at nature verses: العلم الحديث، العلوم الحديثه،
  الجاذبيه، الكهرباء، الاكسجين، الهيدروجين، الكيمياء، الفيزياء، الجيولوجيا، المجموعه الشمسيه، الغلاف الجوي، المجرات،
  التلسكوب، المجهر، الميكروب، الاكتشافات. If not, S1 cannot answer its question.
* **Robustness.** Median instead of mean; Sunni works only; without the longest work; entries of 5 verses or fewer.
* **A "no"** (interval includes 0): science was added without replacing the reports.
* **Could mislead if** read as "modern scholars abandoned tradition". It measures naming of authorities, nothing more.
