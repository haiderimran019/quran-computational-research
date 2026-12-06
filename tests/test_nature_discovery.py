"""Tests for src/exploratory/nature_discovery.py (EXPLORATORY build D1-D4).

Identity tests recompute key counts with plain csv loops written separately from the
builder (no pandas, no shared helpers). Other tests check internal consistency and that
every output has a manifest whose hash matches.
"""
from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/nature_discovery"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
LEXF = ROOT / "data/reference/nature_science_lexicon_v1.csv"
FILES = ["pair_order.csv", "order_linearity.csv", "order_ranking.csv", "earth_sky_ayahs.csv",
         "earth_sky_tests.csv", "earth_sky_replication.csv", "above_below_pairs.csv", "above_below_tests.csv", "voice_transitions.csv",
         "voice_switches.csv", "voice_tests.csv", "voice_class_profile.csv", "voice_lemma_profile.csv", "voice_narrative_test.csv",
         "number_tone.csv", "wind_cases.csv", "closing_content_model.csv", "closing_content_enrichment.csv"]


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def words():
    return [r for r in read(MORPH) if r["raw_morphology_analysis"]]


def feats(r):
    return (r["grammatical_features"] or "").split("|")


class TestOutputs(unittest.TestCase):
    def test_files_and_manifests(self):
        for name in FILES:
            path = OUT / name
            self.assertTrue(path.exists(), name)
            man = json.loads(path.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], hashlib.sha256(path.read_bytes()).hexdigest(), name)
            self.assertEqual(man["status"], "exploratory (not pre-registered)")
            self.assertEqual(man["row_count"], len(read(path)), name)

    def test_no_period_inputs(self):
        for name in FILES:
            man = json.loads((OUT / name).with_suffix(".manifest.json").read_text())
            for inp in man["inputs"]:
                self.assertNotIn("revelation", inp["path"])
                self.assertNotIn("restricted", inp["path"])

    def test_pair_order_consistency(self):
        for r in read(OUT / "pair_order.csv"):
            n, u, rev = int(r["n_ayahs"]), int(r["n_usual_order"]), int(r["n_reversed"])
            self.assertEqual(n, u + rev)
            self.assertGreaterEqual(u, rev)
            self.assertGreaterEqual(n, 8)
            self.assertGreaterEqual(float(r["binom_q"]) + 1e-12, float(r["binom_p"]))

    def test_linearity_beats_null(self):
        m = {r["metric"]: float(r["value"]) for r in read(OUT / "order_linearity.csv")}
        self.assertGreater(m["majority_agreement_observed"], m["majority_agreement_null_p99"])

    def test_tests_have_p_values_in_range(self):
        for name in ["voice_tests.csv", "earth_sky_tests.csv"]:
            for r in read(OUT / name):
                p = float(r.get("p_value") or r.get("fisher_p"))
                self.assertTrue(0 <= p <= 1, (name, r))


class TestIdentity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not MORPH.exists():
            raise unittest.SkipTest("morphology dataset missing")
        cls.words = words()

    def test_sky_earth_order(self):
        """First mention of samaA^' (root smw, N) vs >aroD (root ArD, N) per ayah."""
        first = {}
        for w in self.words:
            pos = (w["part_of_speech"] or "").split("|")
            key = (w["surah"], w["ayah"])
            if "N" not in pos:
                continue
            if w["root"] == "smw" and w["lemma"] == "samaA^'":
                first.setdefault(key, {}).setdefault("sky", int(w["word_position_in_ayah"]))
            elif w["root"] == "ArD" and w["lemma"] == ">aroD":
                first.setdefault(key, {}).setdefault("earth", int(w["word_position_in_ayah"]))
        both = [v for v in first.values() if len(v) == 2]
        sky_first = sum(v["sky"] < v["earth"] for v in both)
        row = next(r for r in read(OUT / "pair_order.csv")
                   if (r["usual_first"], r["usual_second"]) == ("sky", "earth"))
        self.assertEqual(int(row["n_ayahs"]), len(both))
        self.assertEqual(int(row["n_usual_order"]), sky_first)
        es = read(OUT / "earth_sky_ayahs.csv")
        self.assertEqual(len(es), len(both))
        self.assertEqual(sum(r["order"] == "earth_first" for r in es), len(both) - sky_first)

    def test_wind_cases(self):
        toks = [w for w in self.words if w["lemma"] == "riyH"]
        rows = read(OUT / "wind_cases.csv")
        self.assertEqual(len(rows), len(toks))
        num = Counter("plural" if set(feats(w)) & {"FP", "MP", "P"} else "singular" for w in toks)
        self.assertEqual(Counter(r["number"] for r in rows), num)

    def test_lemma_person_counts(self):
        """Active 1P / 3MS counts of a few action verbs."""
        prof = {r["lemma"]: r for r in read(OUT / "voice_lemma_profile.csv")}
        for lemma in [">arosala", ">aHoyaA", "xalaqa"]:
            c = Counter()
            for w in self.words:
                f = feats(w)
                if w["part_of_speech"] == "V" and w["lemma"] == lemma and "PASS" not in f:
                    for t in ("1P", "3MS"):
                        if t in f:
                            c[t] += 1
            self.assertEqual(int(prof[lemma]["n_1P"]), c["1P"], lemma)
            self.assertEqual(int(prof[lemma]["n_3MS"]), c["3MS"], lemma)

    def test_known_switch(self):
        """6:99: He sent down (3MS) water, then We brought forth (1P)."""
        sw = read(OUT / "voice_switches.csv")
        self.assertTrue(any(r["surah"] == "6" and r["ayah"] == "99" and r["person_from"] == "3MS"
                            and r["person_to"] == "1P" and r["lemma_to"] == ">axoraja" for r in sw))


if __name__ == "__main__":
    unittest.main()
