"""Tests for D10 (open_meaning), D11 (citation_network) and the citation extractor.

Committed outputs are recounted with plain csv loops; extractor rules are tested on small made-up
inputs, so nothing here needs the cloned third-party repositories (absent in CI).
"""
from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

from src.exploratory import citation_network as net
from src.exploratory import kathir_citations as kc
from src.exploratory import open_meaning as om

ROOT = Path(__file__).resolve().parents[1]
D10 = ROOT / "results/exploratory/open_meaning"
D11 = ROOT / "results/exploratory/citation_network"
MENTIONS = ROOT / "data/processed/natural_world_mentions.csv"


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class Extractor(unittest.TestCase):
    def test_reference_forms(self):
        for text, want in (("[7-الأعراف:23]", ("7", "23")), ("[ 40- غافر: 57 ]", ("40", "57")),
                           ("[74-المدثر:43-47]", ("74", "43-47"))):
            m = kc.REF.search(text)
            self.assertEqual((m[1], m[3]), want)

    def test_hadith_reference_is_not_a_verse(self):
        self.assertIsNone(kc.REF.search("[سنن ترمذي:3140]"))

    def test_skeleton_joins_spellings(self):
        self.assertEqual(kc.skeleton("ٱلْكِتَـٰبُ"), kc.skeleton("الکتاب"))

    def test_coverage_separates_right_and_wrong_ayah(self):
        q = kc.load_quran()
        self.assertGreater(kc.coverage(q[112, 4], q[112, 4]), 0.99)
        self.assertLess(kc.coverage(q[112, 4], q[108, 3]), 0.5)


class Measures(unittest.TestCase):
    def test_alternative_marker_ignores_reported_speech(self):
        self.assertTrue(om.has_alternative("and it is also said: this means the dawn"))
        self.assertFalse(om.has_alternative("and it is said unto them: Taste"))
        self.assertFalse(om.has_alternative("it is said to them"))

    def test_supply_and_hit_rate(self):
        idf = {"a": 1.0, "b": 3.0}
        self.assertAlmostEqual(om.supply({"a", "b"}, {"b"}, idf), 0.75)
        self.assertAlmostEqual(om.hit_rate({"a", "b"}, {"a"}, idf), 0.25)

    def test_parallel_is_in_another_surah(self):
        r = [{"x", "y", "z"}, {"x", "y", "z"}, {"x", "y", "w"}, {"p", "q", "r"}]
        p = om.parallels(r, np.array([1, 1, 2, 3])).set_index("i").j.to_dict()
        self.assertEqual(p[0], 2)
        self.assertNotIn(3, p)

    def test_returned_share(self):
        self.assertAlmostEqual(net.returned(np.array([0, 1, 2]), np.array([1, 0, 0]), 3), 2 / 3)

    def test_holm(self):
        np.testing.assert_allclose(om.holm(np.array([.01, .04, .03])), [.03, .06, .06])


class Outputs(unittest.TestCase):
    def test_manifest_hashes_and_no_text(self):
        for d in (D10, D11):
            for f in d.glob("*.csv"):
                m = json.loads(f.with_suffix(".manifest.json").read_text())
                self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), m["output_sha256"], f.name)
                self.assertFalse([i["path"] for i in m["inputs"] if "revelation" in i["path"]])
                longest = max(len(v) for r in read(f) for v in r.values())
                self.assertLess(longest, 80, f"{f.name} may hold commentary text")

    def test_times_cited_recount(self):
        c = Counter((r["cited_surah"], r["cited_ayah"]) for r in read(D11 / "citations.csv"))
        for r in read(D11 / "key_verses.csv"):
            self.assertEqual(int(r["times_cited"]), c[r["surah"], r["ayah"]])

    def test_no_passage_cites_itself(self):
        for r in read(D11 / "citations.csv"):
            if r["passage_surah"] == r["cited_surah"] and r["passage_first_ayah"] == r["passage_last_ayah"]:
                self.assertNotEqual(r["passage_first_ayah"], r["cited_ayah"])

    def test_nature_flag_matches_mention_table(self):
        nat = {(r["surah"], r["ayah"]) for r in read(MENTIONS)}
        for r in read(D11 / "key_verses.csv"):
            self.assertEqual(r["nature"] == "True", (r["surah"], r["ayah"]) in nat)

    def test_reported_results(self):
        t = {r["test"]: r for r in read(D11 / "citation_network_tests.csv")}
        self.assertEqual(sum(r["role"] == "planned" for r in t.values()), 5)
        self.assertGreater(float(t["N3_explaining_nature_passages"]["estimate"]), 1)
        self.assertLess(float(t["N3_explaining_other_passages"]["estimate"]), 1)
        o = {r["test"]: r for r in read(D10 / "open_meaning_tests.csv")}
        self.assertTrue(all(float(r["holm_p"]) > .05 for r in o.values() if r["role"] == "corrected"))
        self.assertLess(float(o["placebo_of_planned_strict_score"]["estimate"]), 0)


if __name__ == "__main__":
    unittest.main()
