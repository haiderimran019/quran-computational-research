"""Tests for src/exploratory/verb_aspect.py (EXPLORATORY build D8).

Identity tests recount the primary test's tokens, pooled shares and CMH odds ratio with plain
csv loops written separately from the builder (no pandas, no numpy, no shared helpers). Other
tests check the manifests, the decision rule and the forbidden-input policy.
"""
from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/verb_aspect"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
MENTIONS = ROOT / "data/processed/natural_world_mentions.csv"
FILES = ["aspect_tests.csv", "aspect_class_profile.csv", "aspect_lemma_shifts.csv"]
WINDOW = 5


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def independent_tokens():
    """[(lemma, is_impf, near)] for PERF/IMPF verb tokens, recomputed from raw strings."""
    ment = defaultdict(set)
    for r in read(MENTIONS):
        ment[(r["surah"], r["ayah"])].add(int(r["word_position_in_ayah"]))
    out = []
    for w in read(MORPH):
        raw = w["raw_morphology_analysis"]
        if not raw:
            continue
        stem = None
        for seg in raw.split(" || "):
            parts = seg.split("|")
            if parts[0] == "STEM" and "POS:V" in parts:
                stem = parts
                break
        if stem is None:
            continue
        if "PERF" in stem:
            impf = False
        elif "IMPF" in stem:
            impf = True
        else:
            continue
        lemma = [p for p in stem if p.startswith("LEM:")][0][4:]
        pos = int(w["word_position_in_ayah"])
        near = any(p != pos and abs(p - pos) <= WINDOW for p in ment[(w["surah"], w["ayah"])])
        out.append((lemma, impf, near))
    return out


@unittest.skipUnless((OUT / FILES[0]).exists() and MORPH.exists(), "needs D8 outputs and morphology")
class TestVerbAspect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests = {r["test"]: r for r in read(OUT / "aspect_tests.csv")}

    def test_manifests(self):
        for f in FILES:
            man = json.loads((OUT / f).with_suffix(".manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(man["output_sha256"], hashlib.sha256((OUT / f).read_bytes()).hexdigest())
            self.assertEqual(man["spec_commit"], "a741477")
            for i in man["inputs"]:
                for bad in ("restricted", "revelation", "gloss", "tafsir"):
                    self.assertNotIn(bad, i["path"])

    def test_primary_recomputed(self):
        toks = independent_tokens()
        by = defaultdict(list)
        for lem, impf, near in toks:
            by[lem].append((impf, near))
        num = den = 0.0
        n_tok = n_near = impf_near = impf_far = 0
        for lem, xs in by.items():
            if len({i for i, _ in xs}) < 2 or len({n for _, n in xs}) < 2:
                continue
            a = sum(1 for i, n in xs if i and n)
            b = sum(1 for i, n in xs if not i and n)
            c = sum(1 for i, n in xs if i and not n)
            d = sum(1 for i, n in xs if not i and not n)
            t = a + b + c + d
            num += a * d / t
            den += b * c / t
            n_tok += t
            n_near += a + b
            impf_near += a
            impf_far += c
        row = self.tests["H12_within_lemma_window5"]
        self.assertEqual(int(row["tokens"]), n_tok)
        self.assertEqual(int(row["tokens_near"]), n_near)
        self.assertAlmostEqual(float(row["cmh_odds_ratio"]), num / den, places=4)
        self.assertAlmostEqual(float(row["impf_share_near"]), impf_near / n_near, places=5)
        self.assertAlmostEqual(float(row["impf_share_far"]), impf_far / (n_tok - n_near), places=5)

    def test_decision_rule(self):
        r = self.tests["H12_within_lemma_window5"]
        p, o = float(r["perm_p_two_sided"]), float(r["cmh_odds_ratio"])
        want = "supported" if p < 0.05 and o > 1 else "reversed" if p < 0.05 and o < 1 else "not supported"
        self.assertEqual(r["verdict"], want)
        self.assertEqual(int(r["n_perm"]), 10000)

    def test_all_planned_rows_present(self):
        want = {"H12_within_lemma_window5", "confound_lemma_x_narrative", "a_window2", "b_window10",
                "c_ayah_level", "d_indicative_imperfect_only", "e_verb_not_a_mention",
                "f_active_only", "g_third_person_only"}
        self.assertEqual(set(self.tests), want)

    def test_class_profile_counts_add_up(self):
        rows = read(OUT / "aspect_class_profile.csv")
        total = sum(int(r["tokens"]) for r in rows)
        parts = sum(int(r[k]) for r in rows for k in ("near_perf", "near_impf", "near_impv",
                                                       "far_perf", "far_impf", "far_impv"))
        self.assertEqual(total, parts)

    def test_lemma_shifts_threshold_and_order(self):
        rows = read(OUT / "aspect_lemma_shifts.csv")
        diffs = [float(r["difference"]) for r in rows]
        self.assertEqual(diffs, sorted(diffs, reverse=True))
        for r in rows:
            self.assertGreaterEqual(int(r["tokens_near"]), 10)
            self.assertGreaterEqual(int(r["tokens_far"]), 10)


if __name__ == "__main__":
    unittest.main()
