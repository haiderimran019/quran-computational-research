"""Invariants for the multi-source Ayah Atlas (src/atlas)."""
import json
import unittest

import pandas as pd

from src.atlas.common import ATLAS, leading_basmala, letters_v1, skeleton_v1, word_tokens_v1


class TestNormalization(unittest.TestCase):
    def test_letters_drop_marks_and_map_variants(self):
        self.assertEqual(letters_v1("بِسۡمِ"), "بسم")
        self.assertEqual(letters_v1("ٱلرَّحِیمِ"), "ٱلرحيم")   # Farsi yeh -> yeh
        self.assertEqual(letters_v1("ە"), "")                  # Kemenag pause carrier

    def test_skeleton_collapses_alif_forms(self):
        self.assertEqual(skeleton_v1("ٱللَّهِ"), "الله")
        self.assertEqual(skeleton_v1("أَنزَلَ"), "انزل")

    def test_non_letter_tokens_excluded(self):
        self.assertEqual(word_tokens_v1("ذَٰلِكَ ۚ ٱلْكِتَٰبُ ۛ"), ["ذَٰلِكَ", "ٱلْكِتَٰبُ"])

    def test_basmala_detection(self):
        self.assertTrue(leading_basmala(["بسم", "الله", "الرحمن", "الرحيم", "الم"]))


class TestAtlasOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = pd.read_csv(ATLAS / "ayah_atlas.csv", low_memory=False)
        cls.summary = pd.read_csv(ATLAS / "edition_concordance_summary.csv").set_index("edition")

    def test_atlas_cardinality_and_keys(self):
        self.assertEqual(len(self.atlas), 6236)
        self.assertFalse(self.atlas.duplicated(["surah", "ayah"]).any())
        self.assertEqual(self.atlas.surah.nunique(), 114)

    def test_manifest_documents_every_column(self):
        m = json.loads((ATLAS / "ayah_atlas.manifest.json").read_text())
        self.assertEqual(set(m["columns"]), set(self.atlas.columns))

    def test_master_token_totals(self):
        # 77,881 master tokens = 77,433 ex-basmala + 448 basmala (112 surahs x 4)
        s = self.summary.loc["tanzil_uthmani"]
        self.assertEqual(s.word_tokens_ex_basmala, 77433)
        self.assertEqual(s.leading_basmala_ayahs, 112)

    def test_known_edition_word_totals(self):
        self.assertEqual(self.summary.loc["quranenc_kfgqpc", "word_tokens_ex_basmala"], 77429)
        self.assertEqual(self.summary.loc["cairo1924_cc", "word_tokens_ex_basmala"], 77432)

    def test_lineage_labels_and_independent_count(self):
        # QuranEnc text is Tanzil-derived (source metadata); 3 independent lineages remain.
        lineage = self.summary.lineage
        self.assertEqual(lineage["quranenc_kfgqpc"], "tanzil_derived")
        not_independent = {"tanzil", "tanzil_derived", "likely_tanzil_derived"}
        self.assertEqual(
            {e for e, l in lineage.items() if l == "likely_tanzil_derived"},
            {"qurancom_db", "quran_nlp", "quran_bil_quran"},
        )
        independent = {e for e, l in lineage.items() if l not in not_independent}
        self.assertEqual(independent, {"cairo1924_cc", "kemenag", "digitalkhatt_indopak"})
        self.assertLessEqual(self.atlas.ed_n_independent_editions_token_identical.max(), 3)

    def test_ex_basmala_letters_reconcile_to_canonical(self):
        # Atlas letters exclude the 112 prefixed basmalas (19 letters each): 327,514 - 2,128.
        self.assertEqual(self.summary.loc["tanzil_uthmani", "letters_v1_total_ex_basmala"], 327514 - 112 * 19)

    def test_uthmani_editions_share_all_ayah_boundaries(self):
        for ed in ["cairo1924_cc", "quranenc_kfgqpc", "qurancom_db"]:
            self.assertEqual(self.summary.loc[ed, "ayah_boundaries_agreeing"], 6236)

    def test_structure_divisions(self):
        a = self.atlas
        self.assertEqual(a.ruku_global.max(), 556)
        self.assertEqual(a.page.max(), 604)
        self.assertEqual(a.hizb_quarter.max(), 240)
        self.assertEqual((a.sajda_type.fillna("") != "").sum(), 15)

    def test_counting_kufi_total(self):
        c = pd.read_csv(ATLAS / "surah_ayah_counts_by_counting_system.csv")
        self.assertEqual(c.ayahs_kufi.sum(), 6236)
        self.assertEqual(c.ayahs_dimashqi.sum(), 6226)


if __name__ == "__main__":
    unittest.main()
