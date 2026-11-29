"""Tests for the BASELINE passage segmentation (exploratory)."""
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.exploratory import passage_segmentation as ps

ATLAS = ps.ATLAS_CSV
OUT = ps.OUT


def indep_family(pre, cons):
    """Independent rhyme family: waw/ya pre-vowel -> one symbol, then consonant."""
    out = []
    for p, c in zip(pre, cons):
        p = "" if not isinstance(p, str) else p
        out.append(("W" if p in ("\u0648", "\u064a") else p) + ("" if not isinstance(c, str) else c))
    return out


def indep_segment(n, cls, ruku, k, m, use_rhyme, use_ruku, extra=(), extra_name="formula"):
    """Independent re-implementation: candidate -> sources map, then priority scan
    (more sources, then rhyme/ruku before others, then position); a candidate is
    kept if the nearest kept start on each side is >= m away and >= m ayahs remain."""
    src = {}
    if use_rhyme:
        for a in range(2, n + 1):                      # a = 1-based ayah
            if cls[a - 1] != cls[a - 2]:
                L = 0
                while a - 1 + L < n and cls[a - 1 + L] == cls[a - 1]:
                    L += 1
                if L >= k:
                    src.setdefault(a, set()).add("rhyme")
    if use_ruku:
        for a in ruku:
            if a > 1:
                src.setdefault(a, set()).add("ruku")
    for a in extra:
        if 1 < a <= n:
            src.setdefault(a, set()).add(extra_name)
    order = sorted(src, key=lambda a: (len(src[a]), bool(src[a] & {"rhyme", "ruku"}), -a), reverse=True)
    kept = [1]
    for a in order:
        lo = max([b for b in kept if b <= a])
        hi = min([b for b in kept if b > a], default=None)
        if a - lo >= m and (hi is None or hi - a >= m) and n - a + 1 >= m:
            kept.append(a)
    return sorted(kept)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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

    def test_rhyme_family_merges_waw_ya(self):
        d = pd.DataFrame({"rhy_rhyme_pre_vowel": ["\u0648", "\u064a", "\u0627", None],
                          "rhy_rhyme_consonant": ["\u0646", "\u0646", "\u0646", "\u0645"]})
        fam = ps.rhyme_family(d).tolist()
        self.assertEqual(fam[0], fam[1])           # -un and -in: same family
        self.assertNotEqual(fam[0], fam[2])        # -an is different
        self.assertEqual(fam[3], "\u0645")         # no long vowel: consonant only
        self.assertEqual(fam, indep_family(d.rhy_rhyme_pre_vowel, d.rhy_rhyme_consonant))

    def test_priority_multi_source_beats_earlier_single(self):
        # 7:58/7:59 pattern: formula-only start at 8, ruku+rhyme start at 9.
        cls = list("AAAAAAAABBBBBBBBBBBB")              # B run starts at 9
        segs = ps.segment_surah(20, cls, {9}, {8}, None, ["rhyme", "ruku", "formula"], 3, 3)
        self.assertEqual(segs, [(1, "surah_start"), (9, "rhyme;ruku")])
        # old greedy left-to-right rule would have kept 8 and blocked 9
        self.assertEqual(ps.accept(20, {8: {"formula"}, 9: {"rhyme", "ruku"}}, 3), [1, 9])

    def test_priority_tiers_and_position(self):
        # single sources: ruku (10) beats formula (9) and oath (12) although later
        self.assertEqual(ps.accept(20, {9: {"formula"}, 10: {"ruku"}, 12: {"oath"}}, 3), [1, 10])
        # same tier: earlier wins
        self.assertEqual(ps.accept(20, {5: {"ruku"}, 7: {"rhyme"}}, 3), [1, 5])
        # two-source formula;oath beats single-source ruku
        self.assertEqual(ps.accept(20, {6: {"ruku"}, 7: {"formula", "oath"}}, 3), [1, 7])
        # an accepted later start constrains an earlier candidate from the right
        self.assertEqual(ps.accept(20, {10: {"rhyme", "ruku"}, 8: {"ruku"}, 6: {"ruku"}}, 3), [1, 6, 10])
        # surah end: a start must leave >= m ayahs
        self.assertEqual(ps.accept(10, {9: {"rhyme", "ruku"}, 8: {"ruku"}}, 3), [1, 8])
        for n, c, m in [(20, {9: {"formula"}, 10: {"ruku"}, 12: {"oath"}}, 3),
                        (20, {10: {"rhyme", "ruku"}, 8: {"ruku"}, 6: {"ruku"}}, 3),
                        (30, {4: {"ruku"}, 5: {"rhyme", "ruku"}, 6: {"formula"}, 9: {"oath"},
                              11: {"rhyme"}, 12: {"formula", "ruku"}, 28: {"rhyme", "ruku", "formula"}}, 3)]:
            got = ps.accept(n, c, m)
            self.assertTrue(all(b - a >= m for a, b in zip(got, got[1:])))
            self.assertGreaterEqual(n - got[-1] + 1, m)

    def test_rejected_multi_counts(self):
        c = {8: {"formula"}, 9: {"rhyme", "ruku"}, 10: {"ruku", "formula"}, 19: {"rhyme", "ruku"}}
        st = ps.accept(20, c, 3)
        self.assertEqual(st, [1, 9])
        r = ps.rejected_multi(20, c, st, 3)
        self.assertEqual(r["n_multi_source_candidates"], 3)
        self.assertEqual(r["n_multi_source_rejected"], 2)           # 10 (blocked by 9), 19 (end)
        self.assertEqual(r["n_multi_source_blocked_by_surah_edge"], 1)
        self.assertEqual(r["n_multi_source_blocked_by_equal_or_more_sources"], 1)
        self.assertEqual(r["n_multi_source_displaced_by_fewer_sources"], 0)
        # under the old greedy order 8 would be kept; the counter flags 9 as displaced
        r = ps.rejected_multi(20, c, [1, 8], 3)
        self.assertEqual(r["n_multi_source_displaced_by_fewer_sources"], 2)

    def test_window_k_and_tolerance_pinned(self):
        self.assertEqual(ps.TOL, 1)
        # 30 ayahs, 3 passages -> round(30 / 6) = 5
        seg = {1: [(1, "x"), (8, "x")], 2: [(1, "x")]}
        self.assertEqual(ps.window_k(seg, {1: 20, 2: 10}), 5)
        # 30 ayahs, 4 passages -> round(3.75) = 4
        seg = {1: [(1, "x"), (6, "x"), (12, "x")], 2: [(1, "x")]}
        self.assertEqual(ps.window_k(seg, {1: 20, 2: 10}), 4)
        # floor at 2: 6 ayahs, 3 passages -> round(1) = 1 -> 2
        self.assertEqual(ps.window_k({1: [(1, "x"), (3, "x"), (5, "x")]}, {1: 6}), 2)
        # +-1 tolerance: off by 1 matches, off by 2 does not
        ref, hyp = {(1, 10)}, {(1, 11), (1, 22)}
        self.assertEqual(ps.prf(ref, hyp, ps.TOL)[:2], (0.5, 1.0))
        self.assertEqual(ps.prf({(1, 10)}, {(1, 12)}, ps.TOL)[:2], (0.0, 0.0))
        self.assertEqual(ps.prf({(1, 10)}, {(2, 10)}, ps.TOL)[:2], (0.0, 0.0))   # no cross-surah match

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
        self.assertEqual(ps.ATLAS_USECOLS, ["surah", "ayah", "rhy_rhyme_pre_vowel", "rhy_rhyme_consonant",
                                            "rhy_rhyme_class", "ruku_global_start"])
        for pat in [r"revelation_(type|order)", r"surah_revelation", r"tanzil_revelation_order",
                    r"noldeke", r"chronolog", r"data/restricted", r"nature_word_matches", r"semantic_domains"]:
            self.assertIsNone(re.search(pat, code, re.I), pat)
        self.assertNotIn("revelation_type", " ".join(ps.ATLAS_USECOLS))


@unittest.skipUnless(ATLAS.exists(), "atlas absent")
class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = pd.read_csv(ATLAS, usecols=ps.ATLAS_USECOLS).sort_values(["surah", "ayah"]).reset_index(drop=True)
        cls.atlas["fam"] = indep_family(cls.atlas.rhy_rhyme_pre_vowel, cls.atlas.rhy_rhyme_consonant)
        with tempfile.TemporaryDirectory() as d:
            cls.p0, cls.s0, cls.m0 = ps.run(formula_csv=Path(d) / "x", oath_csv=Path(d) / "y", write=False)
            f, o = Path(d) / "f.csv", Path(d) / "o.csv"
            pd.DataFrame({"surah": [2, 2, 3, 7, 7], "ayah": [20, 30, 50, 57, 58],
                          "is_ayah_final": [True, True, True, True, True]}).to_csv(f, index=False)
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

    def test_family_equals_a1(self):
        """A3's rhyme family must equal A1 closing_formulas.load_atlas().rhyme_family for every ayah."""
        from src.exploratory import closing_formulas as cf
        a1 = cf.load_atlas()
        self.assertEqual(len(a1), len(self.atlas))
        self.assertTrue((a1.surah.to_numpy() == self.atlas.surah.to_numpy()).all())
        self.assertTrue((a1.ayah.to_numpy() == self.atlas.ayah.to_numpy()).all())
        self.assertEqual(ps.rhyme_family(self.atlas).tolist(), a1.rhyme_family.tolist())
        self.assertEqual(self.atlas.fam.tolist(), a1.rhyme_family.tolist())

    def test_identity_against_independent_impl(self):
        d = self.atlas
        for v, k, m, rh, ru in [("rhyme_only", 3, 3, 1, 0), ("ruku_only", 3, 3, 0, 1),
                                ("rhyme_plus_ruku", 3, 3, 1, 1), ("rhyme_plus_ruku_k2", 2, 3, 1, 1),
                                ("rhyme_plus_ruku_k5", 5, 3, 1, 1), ("rhyme_plus_ruku_m2", 3, 2, 1, 1),
                                ("rhyme_plus_ruku_m5", 3, 5, 1, 1)]:
            for s, g in d.groupby("surah"):
                cls = g.fam.tolist()
                ruk = [int(a) for a, f in zip(g.ayah, g.ruku_global_start) if f]
                exp = indep_segment(len(g), cls, ruk, k, m, rh, ru)
                got = self.p0[(self.p0.variant == v) & (self.p0.surah == s)].ayah_start.tolist()
                self.assertEqual(got, exp, (v, s))

    def test_full_with_fixtures_uses_sources(self):
        d = self.atlas
        for s, extra, name in [(2, {21, 31}, "formula"), (3, {51}, "formula"), (7, {58, 59}, "formula"),
                               (51, set(), "oath"), (100, {6}, "oath")]:
            g = d[d.surah == s]
            exp = indep_segment(len(g), g.fam.tolist(),
                                [int(a) for a, f in zip(g.ayah, g.ruku_global_start) if f], 3, 3, 1, 1, extra, name)
            got = self.p1[(self.p1.variant == "full") & (self.p1.surah == s)].ayah_start.tolist()
            self.assertEqual(got, exp, s)
        # 7:58 formula-only must not block the 7:59 formula+ruku start (atlas: ruku 54, 59, 65)
        g = self.p1[(self.p1.variant == "full") & (self.p1.surah == 7) & self.p1.ayah_start.between(50, 66)]
        self.assertEqual(g.ayah_start.tolist(), [54, 59, 65])
        self.assertEqual(g.start_boundary_sources.tolist(), ["ruku", "formula;ruku", "ruku"])
        self.assertIn("formula;oath", self.p1[self.p1.variant == "full"].sources_used.iloc[0])
        self.assertIn("full_k2", set(self.p1.variant))
        self.assertNotIn("full_k2", set(self.p0.variant))
        # without the files, full == rhyme_plus_ruku
        a = self.p0[self.p0.variant == "full"][["surah", "ayah_start"]].reset_index(drop=True)
        b = self.p0[self.p0.variant == "rhyme_plus_ruku"][["surah", "ayah_start"]].reset_index(drop=True)
        pd.testing.assert_frame_equal(a, b)

    def test_known_answers(self):
        """Hand-derived from the atlas columns (family F = pre-vowel waw/ya merged + consonant; W = waw/ya).
        S49 (18): F 1 Wm,2 Wn,3 Wm,4 Wn,5 Wm,6-7 Wn,8 Wm,9-11 Wn,12 Wm,13 Wr,14 Wm,15 Wn,16 Wm,17-18 Wn;
          ruku 11. k=3 rhyme start {9}; 9 accepted, ruku 11 is 2 < m from 9 -> [1, 9].
          ruku_only -> [1, 11]. k=2 rhyme {6, 9, 17}: 6, 9 kept, 11 too close, 17 leaves 2 < m -> [1, 6, 9].
          (Unmerged class split 9 -in / 10-11 -un, so the old rule gave [1, 11].)
        S62 (11): F 1 Wm,2 Wn,3-4 Wm,5-11 Wn; ruku 9. rhyme {5}; 5 kept, 9 is 4 after 5 and leaves 3 -> [1, 5, 9].
        S63 (11): F all Wn (class alternates -un/-in); ruku 9 -> [1, 9]; no rhyme start at all.
        S100 (11): F 1-3 h,4-5 ',6-8 Wd,9-11 Wr; no internal ruku. rhyme {6, 9} -> [1, 6, 9].
        S59 (24): F 1 Wm,2 r,3 ar,4 ab,5 Wn,6 Wr,7 ab,8-9 Wn,10 Wm,11-14 Wn,15 Wm,16-21 Wn,22 Wm,23 Wn,24 Wm;
          ruku 11, 18. 11 rhyme+ruku first; then 16 (rhyme) before 18 (ruku) by position; 18 is 2 < m
          from 16 -> [1, 11, 16].
        S107 (7): F 1 Wn,2 Wm,3-7 Wn; no internal ruku. rhyme {3}: 3-1 = 2 < m=3 -> [1]; with m=2 -> [1, 3]."""
        def starts(v, s):
            return self.p0[(self.p0.variant == v) & (self.p0.surah == s)].ayah_start.tolist()
        exp = {("rhyme_plus_ruku", 49): [1, 9], ("ruku_only", 49): [1, 11], ("rhyme_only", 49): [1, 9],
               ("rhyme_plus_ruku_k2", 49): [1, 6, 9],
               ("rhyme_plus_ruku", 62): [1, 5, 9], ("rhyme_plus_ruku", 63): [1, 9], ("rhyme_only", 63): [1],
               ("rhyme_plus_ruku", 100): [1, 6, 9], ("rhyme_plus_ruku", 59): [1, 11, 16],
               ("rhyme_plus_ruku", 107): [1], ("rhyme_plus_ruku_m2", 107): [1, 3]}
        for (v, s), e in exp.items():
            self.assertEqual(starts(v, s), e, (v, s))
        g = self.p0[(self.p0.variant == "rhyme_plus_ruku") & (self.p0.surah == 59)]
        self.assertEqual(g.start_boundary_sources.tolist(), ["surah_start", "rhyme;ruku", "rhyme"])

    def test_stability_self_and_symmetry(self):
        r = self.s0[(self.s0.reference_variant == "rhyme_only") & (self.s0.hypothesis_variant == "ruku_only")].iloc[0]
        r2 = self.s0[(self.s0.reference_variant == "ruku_only") & (self.s0.hypothesis_variant == "rhyme_only")].iloc[0]
        self.assertAlmostEqual(r.precision_exact, r2.recall_exact)
        self.assertAlmostEqual(r.f1_pm1, r2.f1_pm1)
        self.assertTrue((self.s0.f1_pm1 >= self.s0.f1_exact - 1e-12).all())

    def test_window_k_from_passages(self):
        n_ay = len(self.atlas)
        for v, g in self.s0.groupby("reference_variant"):
            n_pass = (self.p0.variant == v).sum()
            self.assertTrue((g.window_k == max(2, int(round(n_ay / (2 * n_pass))))).all(), v)

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            a = ps.run(formula_csv=Path(d) / "x", oath_csv=Path(d) / "y", write=False)
        for x, y in zip(a, (self.p0, self.s0, self.m0)):
            pd.testing.assert_frame_equal(x, y)


@unittest.skipUnless((OUT / "passages.csv").exists() and ATLAS.exists(), "committed outputs absent")
class Committed(unittest.TestCase):
    def test_manifests_match_csvs(self):
        csvs = sorted(OUT.glob("*.csv"))
        self.assertEqual({p.name for p in csvs},
                         {"passages.csv", "segmentation_stability.csv", "segmentation_summary.csv"})
        for p in csvs:
            man = json.loads(p.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], sha(p), p.name)
            self.assertEqual(man["row_count"], len(pd.read_csv(p)), p.name)
            self.assertEqual(man["builder"], "src/exploratory/passage_segmentation.py")
            for inp in man["inputs"]:
                self.assertEqual(inp["sha256"], sha(ps.ROOT / inp["path"]), inp["path"])

    def test_run_reproduces_committed_outputs(self):
        """run(write=False) with the committed formula/oath inputs gives the committed CSVs byte for byte."""
        man = json.loads((OUT / "passages.manifest.json").read_text())
        used = man["parameters"]
        self.assertEqual(used["closing_formulas_used"], ps.FORMULA_CSV.exists())
        self.assertEqual(used["oaths_used"], ps.OATH_CSV.exists())
        out = ps.run(write=False)
        for df, name in zip(out, ("passages.csv", "segmentation_stability.csv", "segmentation_summary.csv")):
            df = df.copy()
            for c in df.columns:
                if df[c].dtype.kind == "f":
                    df[c] = df[c].round(10)
            self.assertEqual(df.to_csv(index=False, lineterminator="\n"), (OUT / name).read_text(), name)

    def test_stability_pm1_recomputed(self):
        """precision/recall at +-1 in the committed table equal a direct recount from passages.csv."""
        p = pd.read_csv(OUT / "passages.csv")
        st = pd.read_csv(OUT / "segmentation_stability.csv")
        b = {v: set(zip(g.surah[g.ayah_start > 1], g.ayah_start[g.ayah_start > 1])) for v, g in p.groupby("variant")}
        for r, h in [("rhyme_plus_ruku", "full"), ("rhyme_only", "ruku_only")]:
            row = st[(st.reference_variant == r) & (st.hypothesis_variant == h)].iloc[0]
            near = lambda x, pool: any((x[0], x[1] + d) in pool for d in (-1, 0, 1))
            self.assertAlmostEqual(row.precision_pm1, sum(near(x, b[r]) for x in b[h]) / len(b[h]), places=9)
            self.assertAlmostEqual(row.recall_pm1, sum(near(x, b[h]) for x in b[r]) / len(b[r]), places=9)

    def test_no_multi_source_displaced(self):
        m = pd.read_csv(OUT / "segmentation_summary.csv")
        d = m[(m.section == "acceptance") & (m.metric == "n_multi_source_displaced_by_fewer_sources")]
        self.assertEqual(len(d), m[m.section == "variant_shape"].variant.nunique())
        self.assertTrue((d.value == 0).all())


if __name__ == "__main__":
    unittest.main()
