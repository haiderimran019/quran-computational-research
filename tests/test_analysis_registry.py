import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_analysis_registry import build_registry  # noqa: E402


REGISTRY_PATH = ROOT / "docs" / "analysis_registry.json"
CATALOG_PATH = ROOT / "docs" / "feature_catalog.json"


class AnalysisRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        cls.catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cls.datasets = {
            entry["file_path"]: entry for entry in cls.registry["datasets"]
        }
        cls.families = {
            entry["analysis_family_id"]: entry
            for entry in cls.registry["analysis_families"]
        }

    def test_registry_covers_each_catalogued_result_once(self):
        catalog_results = {
            entry["file_path"]
            for entry in self.catalog["datasets"]
            if entry["dataset_layer"] == "results"
        }
        registered_results = [
            entry["file_path"] for entry in self.registry["datasets"]
        ]
        self.assertEqual(set(registered_results), catalog_results)
        self.assertEqual(len(registered_results), len(set(registered_results)))
        self.assertEqual(self.registry["dataset_count"], len(catalog_results))

    def test_continuity_methods_record_variants_and_dependence_limits(self):
        family = self.families[
            "src/test_continuity_detrending_robustness"
        ]
        design = family["design"]
        variants = design["tested_variants"]
        self.assertEqual(len(variants["features"]) * len(variants["polynomial_degrees"]), 28)
        self.assertIn("serial dependence", design["dependence_assumption"])
        self.assertIn("28 tests", design["multiplicity_scope"])
        self.assertIn("None computed", design["confidence_intervals"])

    def test_block_null_documents_boundary_and_partial_block_caveats(self):
        family = self.families["src/est_block_permutation_continuity"]
        design = family["design"]
        self.assertEqual(design["tested_variants"]["block_sizes"], [2, 3, 4, 5, 6])
        self.assertIn("boundary", design["dependence_assumption"])
        self.assertIn("partial block", design["dependence_assumption"])

    def test_outcome_selected_family_is_flagged(self):
        family = self.families[
            "src/investigate_recurring_sequential_patterns"
        ]
        self.assertIn("outcome-based selection", family["design"]["selection_and_normalization"])
        self.assertIn(
            "without multiplicity correction",
            family["design"]["multiplicity_scope"],
        )

    def test_unmapped_producers_remain_explicit(self):
        unmapped = next(
            dataset
            for dataset in self.registry["datasets"]
            if not dataset["builder_scripts"]
        )
        family = self.families[unmapped["analysis_family_id"]]
        self.assertTrue(unmapped["analysis_family_id"].startswith("unmapped::"))
        self.assertEqual(family["producer_scripts"], [])
        self.assertIn("method review needed", family["metadata_review_status"])

    def test_build_is_deterministic_for_catalog_snapshot(self):
        self.assertEqual(build_registry(), self.registry)

    def test_registered_source_and_producer_hashes_match_files(self):
        catalog_by_path = {
            entry["file_path"]: entry for entry in self.catalog["datasets"]
        }
        for dataset in self.registry["datasets"]:
            for source in dataset["source_datasets"]:
                if source["file_path"] in catalog_by_path:
                    self.assertEqual(
                        source["sha256"],
                        catalog_by_path[source["file_path"]]["sha256"],
                    )
        for family in self.registry["analysis_families"]:
            for script in family["producer_scripts"]:
                if script["sha256"] is not None:
                    actual = hashlib.sha256(
                        (ROOT / script["file_path"]).read_bytes()
                    ).hexdigest()
                    self.assertEqual(script["sha256"], actual)


if __name__ == "__main__":
    unittest.main()
