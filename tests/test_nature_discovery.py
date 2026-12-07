"""Tests for src/exploratory/nature_discovery.py (EXPLORATORY build D1-D7).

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
         "number_tone.csv", "wind_cases.csv", "closing_content_model.csv", "closing_content_enrichment.csv",
         "binomial_tokens.csv", "binomial_types.csv", "binomial_tests.csv", "binomial_ml.csv",
         "binomial_lemma_semantics.csv", "binomial_semantic_tests.csv", "binomial_semantic_ml.csv",
         "binomial_pair_relations.csv", "binomial_relation_tests.csv", "binomial_relation_metrics.csv"]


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

    def test_binomial_tests_consistency(self):
        for r in read(OUT / "binomial_tests.csv"):
            self.assertLessEqual(int(r["n_agree"]), int(r["n_decided"]))
            if r["role"] == "primary":
                self.assertGreaterEqual(float(r["q_primary"]) + 1e-12, float(r["binom_p"]))
                self.assertIn(r["decision"], {"followed", "reversed", "no evidence either way"})
        types = read(OUT / "binomial_types.csv")
        for r in types:
            self.assertGreater(2 * int(r["n_majority"]), int(r["n_tokens"]))
        self.assertEqual(sum(int(r["n_tokens"]) for r in types) <= len(read(OUT / "binomial_tokens.csv")), True)


    def test_semantic_tests_consistency(self):
        rows = read(OUT / "binomial_semantic_tests.csv")
        prim = [r for r in rows if r["role"] == "primary"]
        self.assertEqual(sorted(r["test"] for r in prim), ["H5_animate_first", "H6_concrete_first", "H7_positive_first"])
        for r in rows:
            self.assertLessEqual(int(r["n_agree"]), int(r["n_decided"]))
        for r in prim:
            self.assertGreaterEqual(float(r["q_primary"]) + 1e-12, float(r["binom_p"]))
            self.assertIn(r["decision"], {"followed", "reversed", "no evidence either way"})

    def test_semantic_inputs_frozen(self):
        """Every pair lemma has exactly one blind valence/vertical code and one blind class."""
        ref = ROOT / "data/reference"
        sem = read(OUT / "binomial_lemma_semantics.csv")
        val = {r["lemma"]: r for r in read(ref / "binomial_lemma_semantics_v1.csv")}
        anim = {r["lemma"]: r["sem_class"] for r in read(ref / "binomial_lemma_animacy_v1.csv")}
        lemmas = {r["lemma_first"] for r in read(OUT / "binomial_tokens.csv")} | \
                 {r["lemma_second"] for r in read(OUT / "binomial_tokens.csv")}
        self.assertEqual({r["lemma"] for r in sem}, lemmas)
        typed = {r["first"] for r in read(OUT / "binomial_types.csv")} | \
                {r["second"] for r in read(OUT / "binomial_types.csv")}
        self.assertEqual(set(val), typed)          # coding covers every lemma of a majority-order type
        self.assertEqual(set(anim), typed)
        self.assertLessEqual(len(lemmas - typed), 2)  # the rest occur only in tied (dropped) types
        for r in sem:
            if r["lemma"] not in typed:
                continue
            self.assertEqual(int(r["valence"]), int(val[r["lemma"]]["valence"]))
            self.assertEqual(r["sem_class_blind"], anim[r["lemma"]])
            self.assertIn(r["vertical"], {"high", "low", "none"})

    def test_relation_consensus_recount(self):
        """Recount H9-H11 from the raw coder files with plain csv loops (A/B mapped to Quranic order)."""
        ref = ROOT / "data/reference"
        inp = {r["pair_id"]: r for r in read(ref / "binomial_pair_relations_v1_input.csv")}
        ca = {r["pair_id"]: r for r in read(ref / "binomial_pair_relations_v1_coderA.csv")}
        cb = {r["pair_id"]: r for r in read(ref / "binomial_pair_relations_v1_coderB.csv")}
        guess = {r["pair_id"]: r["guess"] for r in read(ref / "binomial_pair_relations_v1_guess.csv")}
        self.assertEqual(len(inp), 564)
        for d in (ca, cb):
            self.assertEqual(set(d), set(inp))
            for r in d.values():
                for rel in ("earlier", "cause", "greater"):
                    self.assertIn(r[rel], {"A", "B", "neither"})
        self.assertEqual(set(guess), set(inp))
        self.assertTrue(set(guess.values()) <= {"A", "B", "unknown"})
        first = {r["type"]: r["first"] for r in read(OUT / "binomial_types.csv")}
        self.assertEqual({r["type"] for r in inp.values()}, set(first))
        tests = {(r["subset"], r["test"]): r for r in read(OUT / "binomial_relation_tests.csv") if r["unit"] == "type"}
        for name, rel in (("H9_earlier_first", "earlier"), ("H10_cause_first", "cause"), ("H11_greater_first", "greater")):
            k = n = 0
            for pid, r in inp.items():
                if ca[pid][rel] != cb[pid][rel] or ca[pid][rel] == "neither":
                    continue
                named = r["lemma_A"] if ca[pid][rel] == "A" else r["lemma_B"]
                n += 1
                k += named == first[r["type"]]
            row = tests[("all_types", name)]
            self.assertEqual((int(row["n_agree"]), int(row["n_decided"])), (k, n), name)
        right = sum((inp[p]["lemma_A"] if g == "A" else inp[p]["lemma_B"]) == first[inp[p]["type"]]
                    for p, g in guess.items() if g != "unknown")
        met = {(r["metric"], r["subset"]): r for r in read(OUT / "binomial_relation_metrics.csv")}
        answered = sum(g != "unknown" for g in guess.values())
        self.assertEqual(int(float(met[("guess_answered", "all_types")]["value"])), answered)
        if answered:
            self.assertAlmostEqual(float(met[("guess_accuracy", "all_types")]["value"]), right / answered, places=9)

    def test_relation_v2_clean_input(self):
        """v2 input keeps v1 pair ids and carries no word forms (no 'and'); v2 codes cover every pair."""
        ref = ROOT / "data/reference"
        v1 = {r["pair_id"]: r for r in read(ref / "binomial_pair_relations_v1_input.csv")}
        v2 = {r["pair_id"]: r for r in read(ref / "binomial_pair_relations_v2_clean_input.csv")}
        self.assertEqual(set(v1), set(v2))
        for pid, r in v2.items():
            self.assertTrue(v1[pid]["gloss_A"].startswith(r["gloss_A"]))
            self.assertTrue(v1[pid]["gloss_B"].startswith(r["gloss_B"]))
            self.assertNotIn("(", r["gloss_A"] + r["gloss_B"])
        for name, vals in (("v2_coderA", {"A", "B", "neither"}), ("v2_coderB", {"A", "B", "neither"}),
                           ("v2_guess", {"A", "B", "unknown"})):
            rows = read(ref / f"binomial_pair_relations_{name}.csv")
            self.assertEqual({r["pair_id"] for r in rows}, set(v1))
            for r in rows:
                for k, v in r.items():
                    if k != "pair_id":
                        self.assertIn(v, vals)

    def test_human_sheet(self):
        """D7h sheet: every decided type plus equal controls, blind glosses that match the key."""
        rev = ROOT / "docs/review"
        sheet = read(rev / "d7_pair_relations_human.csv")
        key = {r["review_id"]: r for r in read(rev / "d7_pair_relations_human_key.csv")}
        self.assertEqual(len(sheet), 190)
        self.assertEqual({r["review_id"] for r in sheet}, set(key))
        man = json.loads((rev / "d7_pair_relations_human.manifest.json").read_text())
        self.assertEqual(man["output_sha256"], hashlib.sha256((rev / "d7_pair_relations_human.csv").read_bytes()).hexdigest())
        decided = set()
        for r in read(OUT / "binomial_pair_relations.csv"):
            if any(r[p + "consensus_" + rel] != "undecided" for p in ("", "v2_") for rel in ("earlier", "cause", "greater")):
                decided.add(r["pair_id"])
        sets = Counter(k["set"] for k in key.values())
        self.assertEqual(sets["llm_decided"], len(decided))
        self.assertEqual(sets["control"], len(decided))
        self.assertEqual({k["pair_id"] for k in key.values() if k["set"] == "llm_decided"}, decided)
        self.assertFalse({k["pair_id"] for k in key.values() if k["set"] == "control"} & decided)
        gl = {r["pair_id"]: r for r in read(ROOT / "data/reference/binomial_pair_relations_v2_clean_input.csv")}
        for r in sheet:
            k = key[r["review_id"]]
            g = gl[k["pair_id"]]
            want = (g["gloss_A"], g["gloss_B"]) if k["a_is_input_A"] == "True" else (g["gloss_B"], g["gloss_A"])
            self.assertEqual((r["word_A"], r["word_B"]), want)
            for c in ("earlier", "cause", "greater"):
                self.assertIn(r[c], {"", "A", "B", "neither"})
            self.assertIn(r["recognise"], {"", "yes", "no"})

    def test_relation_tests_consistency(self):
        rows = read(OUT / "binomial_relation_tests.csv")
        prim = [r for r in rows if r["role"] == "primary"]
        self.assertEqual(sorted(r["test"] for r in prim), ["H10_cause_first", "H11_greater_first", "H9_earlier_first"])
        for r in rows:
            self.assertLessEqual(int(r["n_agree"]), int(r["n_decided"]))
            self.assertLessEqual(int(r["n_decided"]), int(r["n_types"]))
        for r in prim:
            self.assertGreaterEqual(float(r["q_primary"]) + 1e-12, float(r["binom_p"]))
            self.assertIn(r["decision"], {"followed", "reversed", "no evidence either way"})
            self.assertEqual(r["reliability"], "ok" if float(r["kappa_AB"]) >= 0.4 else "unreliable (kappa < 0.4)")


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

    def test_binomial_tokens(self):
        """Adjacent N + w:CONJ N, same case, different lemma: recount and check sky/earth order."""
        def case(f):
            return next((c for c in ("NOM", "ACC", "GEN") if c in f), "")
        found = []
        ws = self.words
        for x, y in zip(ws, ws[1:]):
            if (x["surah"], x["ayah"]) != (y["surah"], y["ayah"]):
                continue
            if int(y["word_position_in_ayah"]) != int(x["word_position_in_ayah"]) + 1:
                continue
            if x["part_of_speech"] != "N" or y["part_of_speech"] != "N" or "w:CONJ+" not in feats(y):
                continue
            if not x["lemma"] or not y["lemma"] or x["lemma"] == y["lemma"]:
                continue
            if not case(feats(x)) or case(feats(x)) != case(feats(y)):
                continue
            found.append((x["lemma"], y["lemma"]))
        rows = read(OUT / "binomial_tokens.csv")
        self.assertEqual(len(rows), len(found))
        self.assertEqual(Counter((r["lemma_first"], r["lemma_second"]) for r in rows), Counter(found))
        self.assertGreater(Counter(found)[("samaA^'", ">aroD")], 10 * Counter(found)[(">aroD", "samaA^'")])


if __name__ == "__main__":
    unittest.main()
