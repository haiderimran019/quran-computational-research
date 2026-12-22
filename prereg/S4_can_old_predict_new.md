# S4. Are nature verses less settled? Can early tafsir tell which verse a later author is explaining?

**Layers:** measures scholars' wording (b).

**Idea.** Take a later comment, hide the verse's own words, and ask a computer to pick the verse using only tafsirs from before 400 AH.
If it succeeds, later authors still talk about what early authors talked about. If it fails, the discussion moved on.

**Hypothesis H4.** Success is lower for core nature verses than for plain verses of the same length. Two-sided test.

**Data.** Pool: the 11 eligible works dated 400 AH or earlier, joined per verse. Queries: the 51 eligible works after 400 AH
(eligibility as in S1), entries of at most 3 verses and at least 30 words left after masking, first 400 words.

**Measure.** Each query gets 20 candidate verses: the true one and 19 random verses from the same length tenth and not within 10 verses of it.
All words of all 20 candidate verses are removed from the query and from the pool texts, so quoting cannot help. Score = TF-IDF cosine.
Success = true verse ranked first (chance 5%).

**Test.** Mean over works of success(nature) - success(plain), after weighting plain verses to the nature length distribution (fifths).
Null: shuffle nature/plain labels over verses inside surah x length fifth, same shuffle for all works, 2,000 times.

**Controls.** (1) Copying: remove from the query every run of 5+ words also found in the pool text of its true verse, then repeat. **The result must
hold in this version.** (2) Pool texts shuffled between verses: success must fall to about 5%. (3) Legal verses. (4) By century and method.
(5) Pool and query text cut to equal length.

**What "no" means.** Adjusted p >= 0.05, or a gap under 2 percentage points, or the sign flips once copying is removed.

**Warning.** Nature verses have distinctive topics (rain, camels) that may make them *easier* to pick. That is why the test is two-sided,
and a "nature is easier" result may only be reported as "distinctive topic", not "settled meaning".

**Already seen.** Nothing for this question. Text copying between tafsirs is known from others' work (Bochum and KITAB projects) and is not our finding.
