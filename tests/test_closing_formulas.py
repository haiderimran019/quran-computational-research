"""Tests for the closing-formula extractor (build A1, EXPLORATORY).

The core rules are re-implemented here independently (regexes over the raw QAC
strings, not the builder's parser) and compared with the builder output in full.
Known-answer cases check specific ayahs. A blindness test checks that the builder
never refers to dating / sequence-of-descent files or columns.

Run: .venv/bin/python -m unittest tests.test_closing_formulas -v
"""
import hashlib
import json
import math
import re
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "closing_formulas"
CSV = OUT / "closing_formulas.csv"
MORPH = ROOT / "data" / "processed" / "morphology_word_dataset.csv"
ATLAS = ROOT / "data" / "processed" / "atlas" / "ayah_atlas.csv"
BUILDER = ROOT / "src" / "exploratory" / "closing_formulas.py"
FORBIDDEN = ("revelation", "period", "chronolog", "noldeke", "nöldeke", "surah_revelation",
             "tanzil_revelation_order", "restricted", "my_label")
SAFE_ATLAS = ["surah", "ayah", "ruku_global_start", "rhy_rhyme_consonant", "rhy_rhyme_pre_vowel"]


def _need(*paths):
    for p in paths:
        if not p.exists():
            raise unittest.SkipTest(f"missing {p.relative_to(ROOT)}")


def _words():
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "raw_morphology_analysis", "morphology_alignment_status"])
    m = m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
    m = m.sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(drop=True)
    m["raw"] = m.raw_morphology_analysis.fillna("")
    return m


def _stem_pgn(raw):
    stem = next((s for s in raw.split(" || ") if s.startswith("STEM")), "")
    hit = re.search(r"\|([123][MF]?[SDP])(?=\||$)", stem)
    return hit.group(1) if hit else ""


def _is_impf_plural(raw, persons=("2MP", "3MP")):
    return "POS:V|IMPF" in raw and _stem_pgn(raw) in persons


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _need(CSV, MORPH, ATLAS)
        cls.df = pd.read_csv(CSV)
        cls.m = _words()
        cls.groups = {k: g.reset_index(drop=True) for k, g in cls.m.groupby(["surah", "ayah"])}

    def rows(self, ftype):
        d = self.df[self.df.formula_type == ftype]
        return set(zip(d.surah, d.ayah, d.word_start, d.word_end))


class IndependentRuleTests(Fixture):
    def test_laalla_identity(self):
        """la'alla + 2MP/3MP suffix + first IMPF verb of the same person within 3 words."""
        exp = set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i, r in enumerate(raws):
                hit = re.search(r"LEM:laEal~.*SUFFIX\|PRON:(2MP|3MP)$", r)
                if not hit:
                    continue
                for j in range(i + 1, min(i + 4, len(raws))):
                    if _is_impf_plural(raws[j], (hit.group(1),)):
                        exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[j]))
                        break
        self.assertEqual(self.rows("laalla"), exp)

    def test_afala_and_a_la_identity(self):
        exp_f, exp_a = set(), set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i in range(len(raws) - 1):
                r = raws[i]
                if "A:INTG+" in r and "STEM|POS:NEG|LEM:laA" in r and _is_impf_plural(raws[i + 1]):
                    key = (s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[i + 1])
                    (exp_f if re.search(r"PREFIX\|f:", r) else exp_a).add(key)
        self.assertEqual(self.rows("afala"), exp_f)
        self.assertEqual(self.rows("a_la"), exp_a)

    def test_li_qawm_verb_identity(self):
        """li-qawmin (indefinite, no suffix, no wa-/fa-) + [la] + IMPF 2MP/3MP verb."""
        exp = set()
        pat = re.compile(r"^PREFIX\|l:P\+ \|\| STEM\|POS:N\|LEM:qawom\|ROOT:qwm\|M\|INDEF\|GEN$")
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i, r in enumerate(raws):
                if not pat.match(r):
                    continue
                j = i + 1
                if j < len(raws) and raws[j] == "STEM|POS:NEG|LEM:laA":
                    j += 1
                if j < len(raws) and _is_impf_plural(raws[j]):
                    exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[j]))
        d = self.df[(self.df.formula_type == "li_qawm") & self.df.verb_lemma.notna()]
        got = {(s, a, e) for s, a, e in zip(d.surah, d.ayah, d.word_end)}
        self.assertEqual(got, {(s, a, e) for s, a, _, e in exp})

    def test_qalilan_ma_identity(self):
        exp = set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i in range(len(raws) - 2):
                # the middle word must be a bare ma (12:47 mimma = min + ma is not this formula)
                if ("LEM:qaliyl|" in raws[i] and re.fullmatch(r"STEM\|POS:[A-Z]+\|LEM:maA", raws[i + 1])
                        and _is_impf_plural(raws[i + 2])):
                    exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[i + 2]))
        self.assertEqual(self.rows("qalilan_ma"), exp)

    def test_formula_text_and_ayah_final_recompute(self):
        last = self.m.groupby(["surah", "ayah"]).word_position_in_ayah.max()
        words = {(s, a, p): w for s, a, p, w in zip(self.m.surah, self.m.ayah,
                                                     self.m.word_position_in_ayah, self.m.original_word)}
        for r in self.df.itertuples():
            text = " ".join(words[(r.surah, r.ayah, p)] for p in range(r.word_start, r.word_end + 1))
            self.assertEqual(r.formula_text, text, (r.surah, r.ayah))
            self.assertEqual(bool(r.is_ayah_final), r.word_end == last[(r.surah, r.ayah)], (r.surah, r.ayah))
            self.assertEqual(r.n_words, r.word_end - r.word_start + 1)

    def test_closing_range_identity(self):
        """Independent re-implementation of the passage-closing heuristic (cap 5)."""
        at = pd.read_csv(ATLAS, usecols=SAFE_ATLAS).sort_values(["surah", "ayah"])
        fam = {}
        ruku = {}
        for s, a, rk, cons, pre in zip(at.surah, at.ayah, at.ruku_global_start, at.rhy_rhyme_consonant,
                                       at.rhy_rhyme_pre_vowel):
            pre = "" if not isinstance(pre, str) else ("W" if pre in ("و", "ي") else pre)
            fam[(s, a)] = pre + (cons if isinstance(cons, str) else "")
            ruku[(s, a)] = bool(rk)
        fin = self.df[self.df.is_ayah_final].sort_values(["surah", "ayah"])
        prev = {}
        for r in fin.itertuples():
            s, a = r.surah, r.ayah
            if ruku[(s, a)]:
                exp, rule = a, "own_ayah_ruku_start"
            else:
                c = [("surah_start", 1), ("cap", a - 4)]
                if s in prev:
                    c.append(("previous_formula", prev[s] + 1))
                rk = [b for b in range(1, a) if ruku[(s, b)]]
                if rk:
                    c.append(("ruku_start", rk[-1]))
                rh = [b for b in range(2, a) if fam[(s, b)] != fam[(s, b - 1)]]
                if rh:
                    c.append(("rhyme_change", rh[-1]))
                exp = max(v for _, v in c)
                order = ["previous_formula", "ruku_start", "rhyme_change", "cap", "surah_start"]
                rule = min((order.index(n), n) for n, v in c if v == exp)[1]
            self.assertEqual((int(r.closes_ayah_start), r.closing_rule), (exp, rule), (s, a))
            self.assertEqual(int(r.closes_ayah_end), a)
            self.assertLessEqual(int(r.closes_n_ayahs), 5)
            prev[s] = a
        nf = self.df[~self.df.is_ayah_final]
        self.assertTrue((nf.closing_rule == "not_ayah_final").all())
        self.assertTrue(nf.closes_ayah_start.isna().all())


class KnownAnswerTests(Fixture):
    def one(self, s, a, ftype):
        d = self.df[(self.df.surah == s) & (self.df.ayah == a) & (self.df.formula_type == ftype)]
        self.assertEqual(len(d), 1, (s, a, ftype))
        return d.iloc[0]

    def test_13_3_li_qawm_yatafakkarun(self):
        r = self.one(13, 3, "li_qawm")
        self.assertEqual((r.word_start, r.word_end), (19, 24))       # inna fi dhalika la-ayatin li-qawmin ...
        self.assertTrue(r.frame_has_aya and r.is_ayah_final)
        self.assertEqual((r.verb_lemma, r.verb_root, r.verb_person), ("yatafak~aru", "fkr", "3MP"))

    def test_2_164_long_frame_starts_at_ayat(self):
        r = self.one(2, 164, "li_qawm")
        self.assertEqual((r.word_start, r.word_end, r.verb_root), (41, 43, "Eql"))

    def test_2_44_afala_taqilun(self):
        r = self.one(2, 44, "afala")
        self.assertEqual((r.word_start, r.word_end, r.verb_person), (9, 10, "2MP"))
        self.assertTrue(r.is_ayah_final)

    def test_2_21_laallakum_tattaqun(self):
        r = self.one(2, 21, "laalla")
        self.assertEqual((r.word_start, r.word_end, r.verb_person, r.verb_root), (10, 11, "2MP", "wqy"))

    def test_li_uli(self):
        self.assertEqual(self.one(3, 190, "li_uli").head_lemma, ">aloba`b")
        self.assertEqual(self.one(20, 54, "li_uli").head_lemma, "n~uhaY`")
        self.assertEqual(self.one(3, 13, "li_uli").frame_noun_lemma, "Eiborap")

    def test_li_group_and_li_kull_and_li_man(self):
        self.assertEqual(self.one(30, 22, "li_group").head_root, "Elm")
        self.assertEqual(self.one(15, 75, "li_group").head_root, "wsm")
        self.assertEqual(self.one(14, 5, "li_kull").word_end, 21)
        self.assertTrue(self.one(79, 26, "li_man").is_ayah_final)

    def test_26_8_refrain(self):
        self.assertFalse(self.one(26, 8, "aya_frame").is_ayah_final)
        r = self.one(26, 8, "akthar_pcpl")
        self.assertTrue(r.is_ayah_final)
        self.assertEqual(r.word_start, 5)

    def test_other_families(self):
        self.assertEqual(self.one(2, 102, "kana_cond").verb_root, "Elm")
        self.assertEqual(self.one(7, 3, "qalilan_ma").verb_root, "*kr")
        self.assertTrue(bool(self.one(7, 187, "akthar_la").verb_negated))
        self.assertEqual(self.one(2, 22, "wa_antum").verb_person, "2MP")
        self.assertEqual(self.one(16, 55, "sawfa").verb_root, "Elm")
        self.assertEqual(self.one(2, 12, "lakin_la").verb_root, "$Er")
        self.assertEqual(self.one(2, 269, "uli_other").word_start, 12)

    def test_non_formula_ayahs(self):
        for s, a in [(1, 2), (112, 1), (2, 255)]:
            self.assertEqual(len(self.df[(self.df.surah == s) & (self.df.ayah == a)]), 0, (s, a))
        # 2:187 "ayatihi li-l-nas": al-nas is excluded from li_group
        self.assertFalse(((self.df.surah == 2) & (self.df.ayah == 187) & (self.df.formula_type == "li_group")).any())


class ContractAndHygieneTests(unittest.TestCase):
    def test_builder_is_blind(self):
        src = BUILDER.read_text().lower()
        for f in FORBIDDEN:
            self.assertNotIn(f, src, f)
        self.assertIn("usecols=ATLAS_COLS", BUILDER.read_text())
        from src.exploratory.closing_formulas import ATLAS_COLS
        self.assertEqual(ATLAS_COLS, SAFE_ATLAS)
        self.assertNotIn("nature_word_matches", src)
        self.assertNotIn("word_semantic_domains", src)

    def test_contract_columns_and_sort(self):
        _need(CSV)
        df = pd.read_csv(CSV)
        for c in ("surah", "ayah", "word_start", "word_end", "formula_type", "formula_text", "frame_has_aya",
                  "verb_lemma", "verb_root", "verb_person", "is_ayah_final", "closes_ayah_start",
                  "closes_ayah_end", "closing_rule"):
            self.assertIn(c, df.columns)
        self.assertEqual(df.is_ayah_final.dtype, bool)
        key = ["surah", "ayah", "word_start", "word_end", "formula_type"]
        self.assertTrue(df[key].equals(df.sort_values(key)[key].reset_index(drop=True)))
        self.assertFalse(df.duplicated(key).any())
        for csv in OUT.glob("*.csv"):
            cols = pd.read_csv(csv, nrows=0).columns
            self.assertEqual([c for c in cols if any(f in c.lower() for f in FORBIDDEN[:4])], [], csv.name)

    def test_manifests_match_files(self):
        _need(CSV)
        for csv in OUT.glob("*.csv"):
            man = json.loads(csv.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], hashlib.sha256(csv.read_bytes()).hexdigest(), csv.name)
            self.assertEqual(man["status"], "exploratory (not pre-registered)")
            self.assertEqual(man["row_count"], len(pd.read_csv(csv)))

    def test_samples_blind_and_in_sync(self):
        _need(CSV)
        vs = pd.read_csv(OUT / "closing_formula_validation_sample.csv", keep_default_na=False)
        self.assertEqual(len(vs), 50)
        self.assertTrue((vs.my_correct == "").all() and (vs.my_notes == "").all())
        self.assertFalse(any(c.startswith("ai_") for c in vs.columns))
        df = pd.read_csv(CSV)
        keys = set(zip(df.surah, df.ayah, df.word_start, df.formula_type))
        self.assertTrue(all(k in keys for k in zip(vs.surah, vs.ayah, vs.word_start, vs.formula_type)))
        rs = pd.read_csv(OUT / "closing_formula_recall_sample.csv", keep_default_na=False)
        self.assertEqual(len(rs), 50)
        self.assertTrue((rs.my_genuine == "").all())
        self.assertFalse(any("detect" in c for c in rs.columns))
        vj = pd.read_csv(OUT / "closing_formula_validation_ai_judgement.csv")
        rj = pd.read_csv(OUT / "closing_formula_recall_ai_judgement.csv")
        self.assertEqual(list(vj.review_id), list(vs.review_id))
        self.assertEqual(list(rj.review_id), list(rs.review_id))
        self.assertTrue(set(vj.ai_correct) <= {"Y", "N"} and set(rj.ai_genuine) <= {"Y", "N"})

    def test_metrics_recompute_with_wilson(self):
        _need(CSV)
        mt = pd.read_csv(OUT / "closing_formula_validation_metrics.csv").set_index("metric")
        vj = pd.read_csv(OUT / "closing_formula_validation_ai_judgement.csv")
        k, n = int((vj.ai_correct == "Y").sum()), len(vj)
        z = 1.959963984540054
        p = k / n
        lo = (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
        self.assertEqual((mt.loc["precision", "k"], mt.loc["precision", "n"]), (k, n))
        self.assertAlmostEqual(mt.loc["precision", "wilson95_low"], lo, places=9)
        df = pd.read_csv(CSV)
        fin = set(zip(df.surah[df.is_ayah_final], df.ayah[df.is_ayah_final]))
        rs = pd.read_csv(OUT / "closing_formula_recall_sample.csv")
        rj = pd.read_csv(OUT / "closing_formula_recall_ai_judgement.csv")
        gen = rj.ai_genuine == "Y"
        det = pd.Series([(s, a) in fin for s, a in zip(rs.surah, rs.ayah)])
        self.assertEqual(mt.loc["recall", "n"], int(gen.sum()))
        self.assertEqual(mt.loc["recall", "k"], int((gen & det).sum()))


if __name__ == "__main__":
    unittest.main()
