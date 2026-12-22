# S3. Are the word senses behind "scientific miracle" readings already in the early dictionaries, and did early tafsirs use them?

**Layers:** the claims are modern (b), the lists are ours (d). A sense being old does **not** show that a verse predicts science,
and a sense being new does not show that the verse is wrong.

**Hypotheses**
- **H3a.** The senses these readings need are attested for that root in dictionaries finished by 400 AH more often than chance.
- **H3b.** Where the sense is attested, tafsirs written before 700 AH use it on that verse more often than chance.

**Data.** `prereg/lists/sense_claims.csv`: 31 claims (verse, root, sense words), written from general knowledge of this literature before
looking anything up. Dictionaries: al-Ayn (170), al-Sihah (393), Maqayis (395). Tafsirs: all works dated before 700 AH.

**Measure.** H3a: does any sense word occur in the root's entry in any of the three? H3b: does any sense word occur within 15 words of a
word of that root, in a pre-700 entry on that verse?

**Tests.**
- H3a: share attested. Null: give each claim's sense words to a random other Qur'anic root with a similar amount of dictionary text
  (same tenth), 10,000 times. One-sided.
- H3b: mean share of attested claims used by at least two authors. Null: same sense words looked for near the root word in entries of the
  same works on a random other verse containing that root; if none exists, a random verse of the same length fifth with its rarest root.
  5,000 times. One-sided.

**Controls.** (1) Sense words shuffled between claims. (2) Pre-Islamic diwans: is the sense word near the root there (reported, not tested)?
(3) Claims split into "sense is the plain meaning" and "sense is a special one" by a human, blind to results.

**What "no" means.** Adjusted p >= 0.05. H3a "no": the needed senses are no better attested than random ones, so these readings rest on new
meanings. H3a yes and H3b no: the sense is old but its use on that verse is new. This is the most interesting outcome.

**Limits known now.** 31 claims picked by one non-specialist. Matching words is not matching meaning, so every hit goes on a human check sheet.
The study is **exploratory in weight** even though it is pre-registered.

**Already seen.** Phase 4 windows for 9 of these verses (51:47, 21:30, 23:14, 78:7, 21:33, 15:22, 57:25, 24:43, 41:11), and the first lines of
Ibn Faris for their roots. These 9 must also be reported separately from the other claims.
