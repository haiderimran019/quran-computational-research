"""Checks of the S1-S5 helpers on small made-up examples. Need the Knowledge Graph environment, else skipped."""
import unittest

try:
    import numpy as np
    import pandas as pd
    import statsmodels  # noqa: F401
    import sklearn  # noqa: F401
    import duckdb  # noqa: F401
    from src.kg.studies import s1_displacement as s1, s2_ruling_polysemy as s2, s3_flexible_matching as s3
    from src.kg.studies import s4_common_ground as s4, s5_urdu_retention as s5
    READY = True
except ImportError:
    READY = False


@unittest.skipUnless(READY, "needs requirements-kg.txt")
class StudyHelperTests(unittest.TestCase):
    def test_s1_counts_names_with_prefix_and_not_inside_words(self):
        self.assertEqual(s1.count("قال ابن عباس ومجاهد"), (2, 2, 0))
        self.assertEqual(s1.count("المجاهدون في سبيل الله"), (0, 0, 0))

    def test_s2_effect_is_measured_inside_cells(self):
        # cell 1 has higher values for everyone; inside each cell the groups differ by exactly 1
        cell, a, y = np.array([0, 0, 1, 1]), np.array([1., 0, 1, 0]), np.array([1., 0, 11, 10])
        self.assertAlmostEqual(s2.effect(cell, a, y), 1.0)

    def test_s3_frozen_lists_are_read_from_the_plan(self):
        c, f = s3.concepts(), s3.facts()
        self.assertEqual((len(c), len(f)), (40, 24))
        self.assertTrue(all(a in c and b in c for a, b in f))

    def test_s3_one_word_cannot_match_a_fact_alone(self):
        n = len(s3.concepts()); both = np.zeros(n, bool); both[[0, 1]] = True
        old, s3.roots_of = s3.roots_of, lambda x: x
        try:
            one = s3.hits([["r"] + [None] * 9], {"r": both}); two = s3.hits([["r", "r"] + [None] * 8], {"r": both})
        finally:
            s3.roots_of = old
        self.assertFalse(one[0, 0, 1]); self.assertTrue(two[0, 0, 1])

    def test_s3_water_is_not_what(self):
        self.assertTrue(s3.WATER.match("الماء")); self.assertFalse(s3.WATER.match("ما"))

    def test_s4_contrast_finds_a_planted_gap(self):
        D = np.full((4, 2, 2), .9); D[:2] = .7
        c = s4.contrast(D, np.zeros(4), np.array([1, 1, 0, 0], bool), np.array([0, 0, 1, 1], bool))
        self.assertAlmostEqual(c[0, 1], -.2)

    def test_s5_detector_keeps_urdu_words_whole(self):
        self.assertTrue(s5.pattern("كتب").search(s5.urdu("اور کتاب میں")))
        self.assertIsNone(s5.pattern("كتب").search(s5.urdu("پاک تب")))


if __name__ == "__main__":
    unittest.main()
