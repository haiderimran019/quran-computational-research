"""Tests for src/exploratory/verb_class_candidates.py (EXPLORATORY build A4).

The identity test recomputes the counts with plain loops, written separately from the builder.
"""
from __future__ import annotations

import csv
import re
import unittest
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTD = ROOT / "results/exploratory/verb_classes"
CAND = OUTD / "verb_class_candidates.csv"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
LEXF = ROOT / "data/reference/nature_science_lexicon_v1.csv"
SCRIPT = ROOT / "src/exploratory/verb_class_candidates.py"
K, MINW = 5, 5


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def independent():
    """Re-implementation: plain csv + dict loops. Rootless tokens never match (the shared helper
    matches on root; the one rootless lexicon entry, barzakh, is therefore not an anchor)."""
    lex = [r for r in read(LEXF) if (r["gloss_regex"] or "") == ""]
    entries = [(set(r["root"].split("|")), set(r["lemma"].split("|")), r["pos"]) for r in lex]
    words = [r for r in read(MORPH) if r["raw_morphology_analysis"]]
    anchors = defaultdict(list)
    for w in words:
        pos_tags = (w["part_of_speech"] or "").split("|")
        if "V" in pos_tags and w["part_of_speech"] == "V":
            continue
        for roots, lemmas, pos in entries:
            if w["root"] and w["root"] in roots and w["lemma"] in lemmas and (pos == "any" or pos in pos_tags):
                anchors[(w["surah"], w["ayah"])].append(int(w["word_position_in_ayah"]))
                break
    stats = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0, 0])  # tot, ay, win, perf, impf, impv, 1P, 3MS
    for w in words:
        if w["part_of_speech"] != "V":
            continue
        a = anchors.get((w["surah"], w["ayah"]), [])
        p = int(w["word_position_in_ayah"])
        s = stats[w["lemma"]]
        s[0] += 1
        s[1] += bool(a)
        s[2] += any(abs(q - p) <= K for q in a)
        stem = next(x for x in w["raw_morphology_analysis"].split(" || ") if x.startswith("STEM|")).split("|")
        s[3] += "PERF" in stem
        s[4] += "IMPF" in stem
        s[5] += "IMPV" in stem
        s[6] += "1P" in stem
        s[7] += "3MS" in stem
    return stats


@unittest.skipUnless(CAND.exists() and MORPH.exists() and LEXF.exists(), "inputs or outputs absent")
class VerbClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read(CAND)
        cls.stats = independent()

    def test_identity_with_independent_counts(self):
        kept = {l for l, s in self.stats.items() if s[2] >= MINW}
        self.assertEqual({r["lemma_bw"] for r in self.rows}, kept)
        for r in self.rows:
            s = self.stats[r["lemma_bw"]]
            got = [int(r[c]) for c in ("n_total", "n_in_nature_ayahs", "n_in_window", "perf", "impf", "impv")]
            self.assertEqual(got, s[:6], r["lemma_bw"])
            self.assertAlmostEqual(float(r["share_1P"]), s[6] / s[0], places=9)
            self.assertAlmostEqual(float(r["share_3MS"]), s[7] / s[0], places=9)

    def test_known_answers(self):
        by = {r["lemma_bw"]: r for r in self.rows}
        self.assertEqual(by["sax~ara"]["proposed_class"], "subjugate")
        self.assertEqual(by["xalaqa"]["proposed_class"], "create")
        self.assertEqual(by["jarayo"]["example_1_ref"], "2:25")   # 2:25 has the rivers and the verb
        self.assertEqual(by[">anzala"]["proposed_class"], "send_down")
        self.assertEqual(by["yuwliju"]["impf"], "10")
        self.assertEqual(by["yuwliju"]["perf"], "0")
        self.assertEqual(by["xalaqa"]["gloss_qac"], "")

    def test_window_logic_on_a_known_ayah(self):
        # 2:164 has several nature words and jarayo; the verb must count as in-window there.
        by = {r["lemma_bw"]: r for r in self.rows}
        self.assertIn("2:164", (by["jarayo"]["example_1_ref"], by["jarayo"]["example_2_ref"]))
        self.assertLessEqual(int(by["jarayo"]["n_in_window"]), int(by["jarayo"]["n_in_nature_ayahs"]))

    def test_lemma_ar_has_no_ascii(self):
        """Every QAC extended-Buckwalter mark must be mapped (e.g. '[' small high meem, '#', '@')."""
        for r in read(CAND):
            self.assertTrue(r["lemma_ar"] and r["lemma_ar"].isascii() is False, r["lemma_bw"])
            self.assertFalse(any(ord(ch) < 128 for ch in r["lemma_ar"]), (r["lemma_bw"], r["lemma_ar"]))
        row = {r["lemma_bw"]: r for r in read(CAND)}
        self.assertIn("\u06e2", row[">an[bata"]["lemma_ar"])

    def test_adhhaba_is_low_confidence(self):
        row = {r["lemma_bw"]: r for r in read(CAND)}[">a*ohaba"]
        self.assertEqual(row["confidence"], "low")
        self.assertIn("benign", row["proposed_class_basis"])

    def test_columns_order_and_blank_review(self):
        self.assertEqual(list(self.rows[0])[:3], ["lemma_bw", "lemma_ar", "root"])
        keys = [(-int(r["n_in_window"]), r["lemma_bw"]) for r in self.rows]
        self.assertEqual(keys, sorted(keys))
        for r in self.rows:
            self.assertEqual(r["review_class"], "")
            self.assertEqual(r["review_notes"], "")
            self.assertEqual(r["gloss_qac"], "")
            self.assertIn(r["confidence"], {"high", "medium", "low"})
            self.assertTrue(r["gloss_source"].startswith("llm:"))
            self.assertTrue(r["example_1_ref"] and r["example_2_ref"])

    def test_manifests_exist_with_hashes(self):
        import hashlib
        import json
        for name in ("verb_class_candidates", "verb_class_summary", "verb_class_gap_overlap"):
            m = json.loads((OUTD / f"{name}.manifest.json").read_text())
            digest = hashlib.sha256((OUTD / f"{name}.csv").read_bytes()).hexdigest()
            self.assertEqual(m["output_sha256"], digest)

    def test_summary_adds_up(self):
        summ = read(OUTD / "verb_class_summary.csv")
        self.assertEqual(sum(int(r["n_lemmas"]) for r in summ), len(self.rows))
        self.assertEqual(sum(int(r["n_in_window"]) for r in summ), sum(int(r["n_in_window"]) for r in self.rows))


class BlindnessTest(unittest.TestCase):
    def test_script_never_references_forbidden_inputs(self):
        src = SCRIPT.read_text(encoding="utf-8")
        for pat in (r"revelation", r"chronolog", r"noldeke", r"data/restricted", r"my_label",
                    r"nature_word_matches", r"word_semantic_domains", r"docs/review", r"ayah_atlas"):
            self.assertIsNone(re.search(pat, src, re.I), pat)

    def test_every_proposal_class_is_known(self):
        from src.exploratory.verb_class_candidates import LLM_CLASSES, load_proposals
        self.assertTrue(set(load_proposals().proposed_class) <= set(LLM_CLASSES))


class HumanDecisionTests(unittest.TestCase):
    """User decisions of 2026-11-29: keep revive_give_life; fold move_flow into natural_process."""

    @classmethod
    def setUpClass(cls):
        cls.c = pd.read_csv(OUTD / "verb_class_candidates.csv", keep_default_na=False)
        cls.d = pd.read_csv(OUTD / "verb_class_human_decisions.csv", keep_default_na=False)

    def test_decisions_recorded(self):
        self.assertEqual(set(self.d.decided_by), {"haider"})
        rows = {(r.class_from, r.class_to) for r in self.d.itertuples()}
        self.assertEqual(rows, {("revive_give_life", "revive_give_life"), ("move_flow", "natural_process")})
        self.assertTrue((self.d.reason.str.strip() != "").all())

    def test_applied_independently(self):
        # Re-derive the final class from the LLM proposal with the two decisions written out here.
        expect = self.c.llm_proposed_class.replace({"move_flow": "natural_process"})
        self.assertEqual(list(self.c.proposed_class), list(expect))
        self.assertNotIn("move_flow", set(self.c.proposed_class))
        self.assertGreater((self.c.proposed_class == "natural_process").sum(), 0)
        self.assertGreater((self.c.proposed_class == "revive_give_life").sum(), 0)
        self.assertEqual(set(self.c.loc[self.c.llm_proposed_class == "move_flow", "proposed_class"]),
                         {"natural_process"})

    def test_review_columns_stay_blank(self):
        self.assertTrue((self.c.review_class == "").all() and (self.c.review_notes == "").all())

    def test_bad_decision_fails_loudly(self):
        from src.exploratory.verb_class_candidates import apply_decisions, load_proposals
        bad = self.d.copy()
        bad.loc[0, "class_to"] = "not_a_class"
        with self.assertRaises(ValueError):
            apply_decisions(load_proposals(), bad)


if __name__ == "__main__":
    unittest.main()
