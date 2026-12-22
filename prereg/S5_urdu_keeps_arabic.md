# S5. Do Urdu translators keep the Arabic word when it has many meanings?

**Layers:** translators' choices (b) against scholars' meaning counts (b).

**Idea.** Urdu has thousands of Arabic loanwords, so a translator can keep the Arabic root (rahmat for rahma) or replace it. Keeping it may let the
reader inherit the ambiguity; an English translator usually cannot.

**Hypothesis H5.** Roots with two or more base meanings are kept more often in Urdu than single-meaning roots of similar frequency. Two-sided test.

**Data.** 8 Urdu translations. Roots with three strong consonants (no weak letter, hamza or doubling) and an Ibn Faris count.

**Measure.** A root is *kept* in a verse if some Urdu word of that verse's translation contains its three consonants in order, with at most two other
consonants. Urdu-only letters never match. False matches are measured with the translation of a random other verse of the same length tenth that lacks
the root (20 draws). Root score = kept rate - false rate, averaged over verses and translators.

**Test.** Unit = root. Mean score, 2+ meanings minus 1 meaning. Null: shuffle inside strata of Qur'an frequency (1, 2-3, 4-10, 11-30, 31+) x Lisan size
(thirds), 10,000 times.

**Controls.** (1) Persian, 2 translations: does it repeat? (2) Each Urdu translator alone: at least 6 of 8 must share the sign. (3) Ibn al-Jawzi's count
instead. (4) Proper names and "Allah" left out. (5) 100 matches checked by a human Urdu reader; under 85% correct means the measure failed and
no result is claimed.

**What "no" means.** Adjusted p >= 0.05, or a difference under 3 percentage points, or fewer than 6 of 8 translators agree.

**Known problem.** Everyday Arabic words in Urdu may be both common and many-sensed for reasons unrelated to translation. Frequency *in Urdu* is not
controlled, so a "yes" is an association, not proof of a translator's intention.

**Already seen.** Average translation length only.
