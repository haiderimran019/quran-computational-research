"""Reproducibility checks for the atmosphere pilot (AP-1)."""
import unittest

import pandas as pd

from src.atlas.common import EXPLORATORY

OUT = EXPLORATORY / "atmosphere_pilot"


class TestAtmospherePilot(unittest.TestCase):
    def test_preregistration_present(self):
        text = (OUT / "PREREGISTRATION.md").read_text()
        self.assertIn("Decision criteria (frozen)", text)

    def test_primary_result_reproduces(self):
        r = pd.read_csv(OUT / "ap1_result.csv").iloc[0]
        self.assertEqual(int(r.n_passages), 32)
        self.assertEqual(int(r["T"]), 33)
        self.assertEqual(r.decision, "supported")

    def test_independent_verification_agrees(self):
        v = pd.read_csv(OUT / "ap1_verification.csv").iloc[0]
        self.assertTrue(bool(v.passage_sets_identical))
        self.assertEqual(int(v.T_verify), 33)
        self.assertLess(float(v.p_exact_one_sided), 0.001)

    def test_atmospheric_only_component_reported_as_not_supported(self):
        s = pd.read_csv(OUT / "ap1_sensitivity.csv").set_index("analysis")
        self.assertEqual(s.loc["SA3 drop S4 (atmospheric order only)", "decision_if_primary_rule"], "not_supported")

    def test_posthoc_is_labelled(self):
        p = pd.read_csv(OUT / "ap1_posthoc_formula.csv")
        self.assertTrue(p.label.str.contains("POST-HOC").all())


if __name__ == "__main__":
    unittest.main()
