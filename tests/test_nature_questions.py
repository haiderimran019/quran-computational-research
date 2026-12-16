"""Tests for src/exploratory/nature_questions.py (EXPLORATORY build D9).

The identity tests recount the ayah flags (question, negated question, verb of seeing, nature)
and the whole H14 test (strata = surah) with plain csv loops written separately from the builder
(no pandas, no numpy, no shared helpers). Other tests check the manifests, the decision rule with
Benjamini-Hochberg, the planned rows and the forbidden-input policy.
"""
from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/nature_questions"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
MENTIONS = ROOT / "data/processed/natural_world_mentions.csv"
FILES = ["question_tests.csv", "question_domain_profile.csv", "question_forms.csv",
         "question_position.csv"]
SIGHT = {"ra'aA", "n~aZara", ">aboSara"}


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def independent_flags():
    """{(surah, ayah): [question, negated_question, sight]} recomputed from raw strings."""
    flags = {}
    for w in read(MORPH):
        raw = w["raw_morphology_analysis"]
        if not raw:
            continue
        key = (int(w["surah"]), int(w["ayah"]))
        f = flags.setdefault(key, [False, False, False])
        segs = [s.split("|") for s in raw.split(" || ")]
        intg_prefix = any(s[0] == "PREFIX" and "A:INTG+" in s for s in segs)
        stems = [s for s in segs if s[0] == "STEM"]
        first = stems[0] if stems else []
        if intg_prefix or any("POS:INTG" in s for s in stems):
            f[0] = True
        if intg_prefix and ("POS:NEG" in first or "LEM:l~ayosa" in first):
            f[1] = True
        if "POS:V" in first and any(t[4:] in SIGHT for t in first if t.startswith("LEM:")):
            f[2] = True
    return flags


def nature_ayahs():
    return {(int(r["surah"]), int(r["ayah"])) for r in read(MENTIONS)}


@unittest.skipUnless((OUT / FILES[0]).exists() and MORPH.exists(), "needs D9 outputs and morphology")
class TestNatureQuestions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests = {r["test"]: r for r in read(OUT / "question_tests.csv")}
        cls.flags = independent_flags()
        cls.nature = nature_ayahs()

    def test_manifests(self):
        for f in FILES:
            man = json.loads((OUT / f).with_suffix(".manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(man["output_sha256"], hashlib.sha256((OUT / f).read_bytes()).hexdigest())
            self.assertEqual(man["spec_commit"], "27d0879")
            for i in man["inputs"]:
                for bad in ("restricted", "revelation", "gloss", "tafsir"):
                    self.assertNotIn(bad, i["path"])

    def test_flag_totals(self):
        self.assertEqual(len(self.flags), 6236)
        self.assertEqual(len(self.nature), 1735)
        self.assertEqual(sum(f[0] for f in self.flags.values()), 830)
        nat_q = sum(1 for k, f in self.flags.items() if f[0] and k in self.nature)
        self.assertEqual(nat_q, 289)  # B1's count of nature ayahs with an interrogative
        pos = read(OUT / "question_position.csv")[0]
        self.assertEqual(int(pos["nature_question_ayahs"]), nat_q)

    def test_h14_recomputed(self):
        by = defaultdict(list)
        for (s, a), f in self.flags.items():
            if f[0]:
                by[s].append((f[1], (s, a) in self.nature))
        num = den = 0.0
        n = n_nat = y_nat = y_oth = 0
        for xs in by.values():
            if len({y for y, _ in xs}) < 2 or len({x for _, x in xs}) < 2:
                continue
            a = sum(1 for y, x in xs if y and x)
            b = sum(1 for y, x in xs if not y and x)
            c = sum(1 for y, x in xs if y and not x)
            d = sum(1 for y, x in xs if not y and not x)
            t = a + b + c + d
            num += a * d / t
            den += b * c / t
            n += t
            n_nat += a + b
            y_nat += a
            y_oth += c
        row = self.tests["H14_negated_question_among_questions"]
        self.assertEqual(int(row["ayahs"]), n)
        self.assertEqual(int(row["ayahs_nature"]), n_nat)
        self.assertAlmostEqual(float(row["cmh_odds_ratio"]), num / den, places=4)
        self.assertAlmostEqual(float(row["share_nature"]), y_nat / n_nat, places=5)
        self.assertAlmostEqual(float(row["share_other"]), y_oth / (n - n_nat), places=5)

    def test_known_ayah(self):
        # 88:17 a-fa-la yanzuruna ila l-ibili kayfa khuliqat: nature, question, negated, seeing.
        self.assertIn((88, 17), self.nature)
        self.assertEqual(self.flags[(88, 17)], [True, True, True])

    def test_decision_rule_with_bh(self):
        planned = ["H13_question", "H14_negated_question_among_questions", "H15_verb_of_seeing"]
        ps = sorted((float(self.tests[t]["perm_p_two_sided"]), t) for t in planned)
        q, running = {}, 1.0
        for rank in range(len(ps), 0, -1):
            p, t = ps[rank - 1]
            running = min(running, p * len(ps) / rank)
            q[t] = running
        for t in planned:
            r = self.tests[t]
            self.assertAlmostEqual(float(r["bh_q"]), q[t], places=5)
            o = float(r["cmh_odds_ratio"])
            want = ("not supported" if q[t] >= 0.05 else "supported" if o > 1 else "reversed")
            self.assertEqual(r["verdict"], want)
            self.assertEqual(int(r["n_perm"]), 10000)
            self.assertLess(float(r["boot_ci_low"]), float(r["boot_ci_high"]))

    def test_all_planned_rows_present(self):
        want = {"H13_question", "H14_negated_question_among_questions", "H15_verb_of_seeing",
                "confound_H13_x_narrative", "confound_H15_x_narrative", "a_H13_exact_length",
                "b_H13_without_sky_earth_only", "c_H13_without_human_biology_only",
                "d_H13_prefix_only", "e_H13_non_narrative_only", "f_H14_surah_x_length"}
        self.assertEqual(set(self.tests), want)
        domains = {r["domain"] for r in read(OUT / "question_domain_profile.csv")}
        self.assertEqual(len(domains), 11)


if __name__ == "__main__":
    unittest.main()
