"""Tests for the BASELINE passage segmentation (exploratory)."""
import re
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.exploratory import passage_segmentation as ps

ATLAS = ps.ATLAS_CSV


def indep_segment(n, cls, ruku, k, m, use_rhyme, use_ruku, extra=()):
    """Independent re-implementation: candidate list then min-length scan."""
    cand = set()
    if use_rhyme:
        for a in range(2, n + 1):                      # a = 1-based ayah
            if cls[a - 1] != cls[a - 2]:
                L = 0
                while a - 1 + L < n and cls[a - 1 + L] == cls[a - 1]:
                    L += 1
                if L >= k:
                    cand.add(a)
    if use_ruku:
        cand |= {a for a in ruku if a > 1}
    cand |= {a for a in extra if 1 < a <= n}
    out = [1]
    for a in sorted(cand):
        if a - out[-1] >= m and (n - a + 1) >= m:
            out.append(a)
    return out


class Synthetic(unittest.TestCase):
    def test_rhyme_flicker_ignored(self):
        cls = list("AAAAABAAAAACCCCC")  # single B flicker at ayah 6; A resumes at 7 (len 5), C from 12 (len 5)
        self.assertEqual(ps.rhyme_starts(cls, 3), {7, 12})  # B at 6 is flicker
        self.assertEqual(ps.rhyme_starts(cls, 1), {6, 7, 12})

    def test_min_length_and_short_surah(self):
        segs = ps.segment_surah(5, list("AAAAA"), {3}, None, None, ["ruku"], 3, 3)
        self.assertEqual([a for a, _ in segs], [1])      # 5 < 2m -> one passage
        segs = ps.segment_surah(8, list("AAAAAAAA"), {3, 4, 6}, None, None, ["ruku"], 3, 3)
        self.assertEqual([a for a, _ in segs], [1, 4, ])  # 3 rejected (<m from 1)... 4 ok, 6 too close

    def test_formula_oath_sources(self):
        segs = ps.segment_surah(20, ["A"] * 20, set(), {9}, {14}, ["rhyme", "formula", "oath"], 3, 3)
        self.assertEqual(segs, [(1, "surah_start"), (9, "formula"), (14, "oath")])

    def test_metrics(self):
        ref = {(1, 5), (1, 9)}
        hyp = {(1, 6), (1, 9), (1, 20)}
        p, r, f = ps.prf(ref, hyp, 0)
        self.assertAlmostEqual(p, 1 / 3); self.assertAlmostEqual(r, 0.5)
        p, r, f = ps.prf(ref, hyp, 1)
        self.assertAlmostEqual(p, 2 / 3); self.assertAlmostEqual(r, 1.0)
        sizes = {1: 10}
        a = {1: [(1, "x"), (5, "x")]}
        self.assertEqual(ps.pk_wd(a, a, sizes, 3), (0.0, 0.0))
        b = {1: [(1, "x")]}
        pk, wd = ps.pk_wd(a, b, sizes, 3)   # windows i=0..6; boundary between 4|5 crossed by i=2,3,4 (i+3>=5, i<5 -> i=2,3,4)
        self.assertAlmostEqual(pk, 3 / 7); self.assertAlmostEqual(wd, 3 / 7)

    def test_optional_files_loaded_from_fixtures(self):
        with tempfile.TemporaryDirectory() as d:
            f, o = Path(d) / "f.csv", Path(d) / "o.csv"
            pd.DataFrame({"surah": [2, 2], "ayah": [5, 6], "is_ayah_final": [True, False]}).to_csv(f, index=False)
            pd.DataFrame({"surah": [91], "ayah_start": [1]}).to_csv(o, index=False)
            fo, oa = ps.load_optional(f, o)
            self.assertEqual(fo, {2: {6}})
            self.assertEqual(oa, {91: {1}})
            self.assertEqual(ps.load_optional(Path(d) / "no.csv", Path(d) / "no2.csv"), (None, None))

    def test_no_forbidden_references(self):
        src = Path(ps.__file__).read_text()
        code = "\n".join(l for l in src.splitlines() if not l.strip().startswith("#"))
        self.assertEqual(ps.ATLAS_USECOLS, ["surah", "ayah", "rhy_rhyme_class", "ruku_global_start"])
        for pat in [r"revelation_(type|order)", r"surah_revelation", r"tanzil_revelation_order",
                    r"noldeke", r"chronolog", r"data/restricted", r"nature_word_matches", r"semantic_domains"]:
            self.assertIsNone(re.search(pat, code, re.I), pat)
        self.assertNotIn("revelation_type", " ".join(ps.ATLAS_USECOLS))


@unittest.skipUnless(ATLAS.exists(), "atlas absent")
class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = pd.read_csv(ATLAS, usecols=ps.ATLAS_USECOLS)
        with tempfile.TemporaryDirectory() as d:
            cls.p0, cls.s0, cls.m0 = ps.run(formula_csv=Path(d) / "x", oath_csv=Path(d) / "y", write=False)
            f, o = Path(d) / "f.csv", Path(d) / "o.csv"
            pd.DataFrame({"surah": [2, 2, 3], "ayah": [20, 30, 50], "is_ayah_final": [True, True, True]}).to_csv(f, index=False)
            pd.DataFrame({"surah": [51, 100], "ayah_start": [1, 6]}).to_csv(o, index=False)
            cls.p1, _, cls.m1 = ps.run(formula_csv=f, oath_csv=o, write=False)

    def test_tiling(self):
        for p in (self.p0, self.p1):
            for (v, s), g in p.groupby(["variant", "surah"]):
                g = g.sort_values("ayah_start")
                n = (self.atlas.surah == s).sum()
                self.assertEqual(g.ayah_start.iloc[0], 1)
                self.assertEqual(g.ayah_end.iloc[-1], n)
                self.assertTrue((g.ayah_start.iloc[1:].to_numpy() == g.ayah_end.iloc[:-1].to_numpy() + 1).all())
                self.assertEqual(g.n_ayahs.sum(), n)
                self.assertTrue((g.n_ayahs >= 2).all())

    def test_identity_against_independent_impl(self):
        d = self.atlas.sort_values(["surah", "ayah"])
        for v, k, m, rh, ru in [("rhyme_only", 3, 3, 1, 0), ("ruku_only", 3, 3, 0, 1),
                                ("rhyme_plus_ruku", 3, 3, 1, 1), ("rhyme_plus_ruku_k2", 2, 3, 1, 1),
                                ("rhyme_plus_ruku_m5", 3, 5, 1, 1)]:
            for s, g in d.groupby("surah"):
                cls = g.rhy_rhyme_class.astype(str).tolist()
                ruk = [int(a) for a, f in zip(g.ayah, g.ruku_global_start) if f]
                exp = indep_segment(len(g), cls, ruk, k, m, rh, ru)
                got = self.p0[(self.p0.variant == v) & (self.p0.surah == s)].ayah_start.tolist()
                self.assertEqual(got, exp, (v, s))

    def test_full_with_fixtures_uses_sources(self):
        d = self.atlas.sort_values(["surah", "ayah"])
        for s, extra in [(2, {21, 31}), (3, {51}), (51, set()), (100, {6})]:
            g = d[d.surah == s]
            exp = indep_segment(len(g), g.rhy_rhyme_class.astype(str).tolist(),
                                [int(a) for a, f in zip(g.ayah, g.ruku_global_start) if f], 3, 3, 1, 1, extra)
            got = self.p1[(self.p1.variant == "full") & (self.p1.surah == s)].ayah_start.tolist()
            self.assertEqual(got, exp, s)
        self.assertIn("formula;oath", self.p1[self.p1.variant == "full"].sources_used.iloc[0])
        self.assertIn("full_k2", set(self.p1.variant))
        self.assertNotIn("full_k2", set(self.p0.variant))
        # without the files, full == rhyme_plus_ruku
        a = self.p0[self.p0.variant == "full"][["surah", "ayah_start"]].reset_index(drop=True)
        b = self.p0[self.p0.variant == "rhyme_plus_ruku"][["surah", "ayah_start"]].reset_index(drop=True)
        pd.testing.assert_frame_equal(a, b)

    def test_known_answers(self):
        # Surah 1 has 7 ayahs; Fatiha: exactly 3 ayahs of rhyme run -> check tiling only via ruku
        s1 = self.p0[(self.p0.variant == "ruku_only") & (self.p0.surah == 1)]
        self.assertEqual(len(s1), 1)
        # Surah 108 (3 ayahs) is a single passage in every variant
        for v, g in self.p0[self.p0.surah == 108].groupby("variant"):
            self.assertEqual(len(g), 1, v)
        # surah 2 first ruku start in atlas must be a start in ruku_only (if >= m after 1)
        a2 = self.atlas[(self.atlas.surah == 2) & self.atlas.ruku_global_start & (self.atlas.ayah > 1)].ayah.iloc[0]
        self.assertIn(a2, self.p0[(self.p0.variant == "ruku_only") & (self.p0.surah == 2)].ayah_start.tolist())

    def test_stability_self_and_symmetry(self):
        r = self.s0[(self.s0.reference_variant == "rhyme_only") & (self.s0.hypothesis_variant == "ruku_only")].iloc[0]
        r2 = self.s0[(self.s0.reference_variant == "ruku_only") & (self.s0.hypothesis_variant == "rhyme_only")].iloc[0]
        self.assertAlmostEqual(r.precision_exact, r2.recall_exact)
        self.assertAlmostEqual(r.f1_pm1, r2.f1_pm1)
        self.assertTrue((self.s0.f1_pm1 >= self.s0.f1_exact - 1e-12).all())

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            a = ps.run(formula_csv=Path(d) / "x", oath_csv=Path(d) / "y", write=False)
        for x, y in zip(a, (self.p0, self.s0, self.m0)):
            pd.testing.assert_frame_equal(x, y)


if __name__ == "__main__":
    unittest.main()
