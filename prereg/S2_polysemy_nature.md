# S2. Are the Qur'an's nature words richer in meanings than its other words?

**Layers:** meaning counts were made by classical scholars (b); the word groups are ours (d).

**Hypotheses**
- **H2a.** Zipf's meaning-frequency law (common words have more senses) holds for the Qur'an's roots, using senses counted by medieval scholars.
- **H2b.** Core nature roots have more base meanings than other roots of similar frequency. Two-sided: "fewer" is as interesting.

**Data.** `root_polysemy.csv`: Ibn Faris's own count of base meanings (`asl_ibn_faris`, 1,375 roots, 82 of the core nature roots).
`wujuh_counts.csv`: number of senses in Ibn al-Jawzi and al-Askari.

**Tests.** Unit = root.
- H2a: Spearman correlation of log Qur'an frequency with Ibn al-Jawzi's count; 10,000 shuffles, one-sided. Ibn al-Jawzi wrote
  chapters only for words he thought had several senses, so this tests the law *among* those words only.
- H2b: difference in mean base meanings, nature minus other. Null: shuffle nature labels inside strata of Qur'an frequency
  (1, 2-3, 4-10, 11-30, 31+) x Lisan entry size (thirds). 10,000 shuffles, two-sided.

**Controls.** (1) H2a with frequency in the pre-Islamic diwans instead: if poetry frequency predicts as well, the pattern is about
Arabic, not the Qur'an. (2) H2a with Ibn Faris's counts. (3) H2b on 1,000 random root sets of the same size and strata.
(4) H2b against legal roots. (5) H2b with Ibn al-Jawzi's and al-Askari's counts.

**What "no" means.** H2a: adjusted p >= 0.05 or rho < 0.15. H2b: adjusted p >= 0.05 or a difference under 0.10 meanings.

**Limits known now.** 82 roots is small: a difference under about 0.15 may be missed. "Not found" is not "equal".

**Already seen.** A table of base meanings by frequency band for all roots together (it looked weakly rising), which is why H2a does not use
Ibn Faris as its main test. In D10 nature verses did not have more recorded readings in English tafsirs (OR 1.16, not supported).
