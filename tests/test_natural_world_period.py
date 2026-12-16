"""Tests for src/confirmatory/natural_world_period.py (pre-registered; docs/natural_world_preregistration.md).

They run only against the SCRAMBLED development outputs and never open a revelation file:
* blindness guard: only `real_labels` (and the manifest writer, in real mode) name the
  revelation files, and the scrambled labels open no file at all;
* the frozen hashes in the code equal those in the pre-registration;
* independent recounts (plain loops) of the ruling-frame flag and of the C1 CMH odds ratio;
* Holm and the decision rules; a planted effect is detected; exception overrides work.
"""
from __future__ import annotations

import ast
import builtins
import csv
import hashlib
import json
import re
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/confirmatory/natural_world_period.py"
PREREG = ROOT / "docs/natural_world_preregistration.md"
OUT = ROOT / "results/confirmatory/natural_world_period_scrambled"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
MASTER = ROOT / "data/processed/master_word_dataset.csv"
MENTIONS = ROOT / "data/processed/natural_world_mentions.csv"
REV_NAMES = {"REVELATION", "EXCEPTIONS", "NOLDEKE", "REVELATION_FILES"}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


class TestBlindnessGuard(unittest.TestCase):
    def test_only_real_labels_names_revelation_files(self):
        tree = ast.parse(SRC.read_text(encoding="utf-8"))
        users = set()
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for n in ast.walk(fn):
                if isinstance(n, ast.Name) and n.id in REV_NAMES:
                    users.add(fn.name)
        self.assertEqual(users, {"real_labels", "write"})
        src = SRC.read_text(encoding="utf-8")
        self.assertIn('if mode == "real" else []', src)  # write lists them only in real mode
        self.assertIn('ap.add_argument("--real", action="store_true"', src)

    def test_scrambled_labels_open_no_file(self):
        from src.confirmatory import natural_world_period as N
        with mock.patch.object(builtins, "open", side_effect=AssertionError("file opened")), \
             mock.patch.object(pd, "read_csv", side_effect=AssertionError("csv read")):
            lab = N.scrambled_labels()
        self.assertEqual(lab["mode"], "scrambled")
        self.assertEqual(int(lab["period"].sum()), 28)
        self.assertEqual(sorted(lab["order"]), list(range(1, 115)))
        self.assertEqual(len(lab["exceptions"]), 0)

    def test_frozen_hashes_match_preregistration(self):
        from src.confirmatory import natural_world_period as N
        doc = PREREG.read_text(encoding="utf-8")
        table = dict(re.findall(r"\| `((?:data|results)/[^`]+\.csv)` \|[^|]*\| `([0-9a-f]{64})` \|", doc))
        code = {str(p.relative_to(N.ROOT)): h for p, h in N.FROZEN_HASHES.items()}
        self.assertEqual(code, table)
        for rel in ("data/processed/natural_world_mentions.csv", "data/processed/morphology_word_dataset.csv",
                    "data/processed/master_word_dataset.csv", "results/exploratory/oaths/oath_objects.csv"):
            self.assertEqual(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest(), table[rel], rel)


@unittest.skipUnless((OUT / "period_tests.csv").exists(), "needs the scrambled development outputs")
class TestScrambledOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests = {r["test"]: r for r in read(OUT / "period_tests.csv")}
        from src.confirmatory import natural_world_period as N
        cls.N = N
        cls.L = N.scrambled_labels()["period"].reindex(range(1, 115)).to_numpy()

    def test_manifests_say_scrambled(self):
        for f in ("period_tests.csv", "period_sensitivity.csv"):
            man = json.loads((OUT / f).with_suffix(".manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(man["label_mode"], "scrambled")
            self.assertIn("SCRAMBLED", man["status"])
            self.assertEqual(man["freeze_commit"], "f6897f8")
            self.assertEqual(man["output_sha256"], hashlib.sha256((OUT / f).read_bytes()).hexdigest())
            for i in man["inputs"]:
                self.assertNotIn("revelation", i["path"])
                self.assertNotIn("restricted", i["path"])

    def test_ruling_frame_recount(self):
        ruling = set()
        words = defaultdict(list)
        for w in read(MORPH):
            raw = w["raw_morphology_analysis"]
            if not raw:
                continue
            key = (int(w["surah"]), int(w["ayah"]))
            stems = [s.split("|") for s in raw.split(" || ") if s.startswith("STEM")]
            verbs = [s for s in stems if "POS:V" in s]
            if any("IMPV" in s and "2MP" in s for s in verbs):
                ruling.add(key)
            words[key].append((int(w["word_position_in_ayah"]), w["lemma"],
                               any("LEM:'aAmana" in s for s in verbs)))
        for key, ws in words.items():
            ws.sort()
            for i in range(len(ws) - 2):
                if ws[i][1] == ">ay~uhaA" and ws[i + 1][1] == "{l~a*iY" and ws[i + 2][2]:
                    ruling.add(key)
        nature = {(int(r["surah"]), int(r["ayah"])) for r in read(MENTIONS)}
        c2 = self.tests["C2"]
        n, n_mad = int(c2["n_units"]), int(c2["n_madani_units"])
        from_output = float(c2["share_madani"]) * n_mad + float(c2["share_makki"]) * (n - n_mad)
        self.assertEqual(n, len(nature))
        self.assertEqual(round(from_output), len(ruling & nature))  # shares are written to 6 significant digits

    def test_c1_odds_ratio_recount(self):
        lengths = {}
        for r in read(MASTER):
            lengths[(int(r["surah"]), int(r["ayah"]))] = int(r["ayah_word_count"])
        keys = sorted(lengths)
        band = dict(zip(keys, pd.qcut([lengths[k] for k in keys], 10, labels=False, duplicates="drop")))
        nature = {(int(r["surah"]), int(r["ayah"])) for r in read(MENTIONS)}
        cells = defaultdict(lambda: [0, 0, 0, 0])  # a: mad&nat, b: mad&not, c: mak&nat, d: mak&not
        for k in keys:
            mad = self.L[k[0] - 1] == 1
            nat = k in nature
            cells[band[k]][(0 if nat else 1) if mad else (2 if nat else 3)] += 1
        num = sum(a * d / (a + b + c + d) for a, b, c, d in cells.values())
        den = sum(b * c / (a + b + c + d) for a, b, c, d in cells.values())
        self.assertAlmostEqual(float(self.tests["C1"]["estimate"]), num / den, places=4)

    def test_holm_and_verdicts(self):
        prim = ["C1", "C2", "C3"]
        ps = sorted((float(self.tests[t]["p_two_sided"]), t) for t in prim)
        run, adj = 0.0, {}
        for rank, (p, t) in enumerate(ps):
            run = max(run, min(1.0, (3 - rank) * p))
            adj[t] = run
        pred = {"C1": -1, "C2": 1, "C3": -1}
        for t in prim:
            r = self.tests[t]
            self.assertAlmostEqual(float(r["p_holm"]), adj[t], places=5)
            est = float(r["estimate"])
            want = ("not confirmed" if adj[t] >= 0.05 else
                    "confirmed" if (est < 1 if pred[t] < 0 else est > 1) else "reversed")
            self.assertEqual(r["verdict"], want)
            self.assertLess(float(r["ci_low"]), float(r["ci_high"]))
        self.assertEqual(set(self.tests), {"C1", "C2", "C3", "S1", "S2", "S3", "S4", "S1_noldeke"})
        s4 = self.tests["S4"]
        same = float(s4["ci_low"]) > -0.10 and float(s4["ci_high"]) < 0.10
        self.assertEqual(s4["verdict"].startswith("same"), same)

    def test_sensitivity_rows(self):
        rows = read(OUT / "period_sensitivity.csv")
        got = {(r["test"], r["variant"]) for r in rows}
        variants = {"a_exceptions_applied", "b_exact_length", "c_non_narrative", "d_leave_one_surah_out",
                    "e_without_sky_earth_only", "f_surah_level_van_elteren", "g_full_lexicon"}
        self.assertEqual(got, {(t, v) for t in ("C1", "C2", "C3") for v in variants})


class TestMachinery(unittest.TestCase):
    def test_planted_effect_is_detected(self):
        from src.confirmatory import natural_world_period as N
        df = pd.DataFrame({"surah": np.repeat(np.arange(1, 115), 20), "band": np.tile(np.arange(4), 570)})
        rng = np.random.default_rng(0)
        L = np.zeros(114, int)
        L[:28] = 1
        p_y = np.where(L[df.surah - 1] == 1, 0.5, 0.2)
        df["y"] = rng.random(len(df)) < p_y
        d = N.Design(df, {"exceptions": None}, "band", "y")
        obs = d.odds_ratio(L)
        self.assertGreater(obs, 2.5)
        self.assertLess(N.perm_p(d, L, obs, np.random.default_rng(1), n_perm=300), 0.01)
        null = rng.permutation(L)
        d0 = N.Design(df.assign(y=rng.random(len(df)) < 0.3), {"exceptions": None}, "band", "y")
        self.assertGreater(N.perm_p(d0, null, d0.odds_ratio(null), np.random.default_rng(2), n_perm=300), 0.01)

    def test_exception_override(self):
        from src.confirmatory import natural_world_period as N
        df = pd.DataFrame({"surah": [2, 2, 2, 3], "ayah": [1, 5, 9, 1], "b": 0, "y": [True, False, True, False]})
        ex = pd.DataFrame({"surah": [2], "ayah_start": [4], "ayah_end": [9], "madani": [0]})
        d = N.Design(df, {"exceptions": ex}, "b", "y", use_exceptions=True)
        L = np.zeros(114, int)
        L[1] = 1
        self.assertEqual(d.x(L).tolist(), [True, False, False, False])

    def test_holm_function(self):
        from src.confirmatory import natural_world_period as N
        self.assertEqual(N.holm(np.array([0.01, 0.04, 0.03])).round(6).tolist(), [0.03, 0.06, 0.06])


if __name__ == "__main__":
    unittest.main()
