"""Invariants for the world layer (semantic domains + nature index)."""
import unittest

import pandas as pd

from src.atlas.common import ROOT

WORLD = ROOT / "data/processed/world"


class TestNatureIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # only the git-ignored word matches are optional; the other two files are tracked
        cls.m = pd.read_csv(WORLD / "nature_word_matches.csv") if (WORLD / "nature_word_matches.csv").exists() else None
        cls.cov = pd.read_csv(WORLD / "nature_lexicon_coverage.csv")
        cls.ay = pd.read_csv(WORLD / "ayah_nature_domains.csv")

    def need_matches(self):
        if self.m is None:
            self.skipTest("git-ignored nature_word_matches.csv absent (clean clone / CI)")

    def concepts_at(self, s, a):
        self.need_matches()
        return set(self.m[(self.m.surah == s) & (self.m.ayah == a)].concept_id)

    def test_every_lexicon_entry_matches(self):
        self.assertEqual(int((self.cov.matched_words == 0).sum()), 0)

    def test_ayah_table_cardinality(self):
        self.assertEqual(len(self.ay), 6236)
        self.assertFalse(self.ay.duplicated(["surah", "ayah"]).any())

    def test_ayn_disambiguation(self):
        self.assertIn("spring_ayn", self.concepts_at(2, 60))     # twelve springs
        self.assertNotIn("eye", self.concepts_at(2, 60))
        self.assertIn("eye", self.concepts_at(5, 45))            # an eye for an eye
        self.assertNotIn("spring_ayn", self.concepts_at(5, 45))

    def test_root_homographs_excluded(self):
        self.need_matches()
        # rHm: wombs only, never mercy; rwH: wind only, never spirit
        self.assertTrue(set(self.m[self.m.concept_id == "womb"].lemma) == {">aroHaAm"})
        self.assertTrue(set(self.m[self.m.concept_id == "wind"].lemma) == {"riyH"})

    def test_embryology_passage(self):
        c = self.concepts_at(23, 14)
        self.assertTrue({"sperm_drop", "clinging_clot", "embryo_lump", "bones", "flesh"} <= c)

    def test_barzakh_rootless_match(self):
        self.assertIn("barrier", self.concepts_at(25, 53))



class TestTafsirLayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # tafsir_works.csv is tracked; only tafsir_entries.csv (third-party text) is git-ignored
        cls.e = pd.read_csv(WORLD / "tafsir_entries.csv") if (WORLD / "tafsir_entries.csv").exists() else None
        cls.w = pd.read_csv(WORLD / "tafsir_works.csv")

    def need_entries(self):
        if self.e is None:
            self.skipTest("git-ignored tafsir_entries.csv absent (clean clone / CI)")

    def test_one_row_per_work_ayah(self):
        self.need_entries()
        self.assertEqual(len(self.e), 4 * 6236)
        self.assertFalse(self.e.duplicated(["work", "surah", "ayah"]).any())

    def test_known_misattribution_flagged(self):
        self.need_entries()
        # 'jalalayn' 1:2 carries al-Kashani's basmala commentary in the source
        r = self.e[(self.e.work == "jalalayn") & (self.e.surah == 1) & (self.e.ayah == 2)].iloc[0]
        self.assertIn("kashani", r.contamination_with)
        self.assertFalse(r.usable_for_ayah)

    def test_works_registry_records_attribution_caveat(self):
        ia = self.w.set_index("work").loc["ibn_abbas"]
        self.assertIn("weak", ia.attribution_note)


class TestHadithLayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = pd.read_csv(WORLD / "hadith_quran_quotations.csv")
        cls.reg = pd.read_csv(WORLD / "hadith_collections.csv")

    def test_no_grade_is_invented(self):
        self.assertEqual(set(self.q.grade), {"not_available"})
        self.assertFalse(self.reg.report_grading_available.any())

    def test_pointers_resolve_to_one_report(self):
        if not (ROOT / "data/raw/github/QURAN-NLP/data/hadith/kaggle_hadiths_clean.csv").exists():
            self.skipTest("git-ignored data/raw/github clone absent (clean clone / CI)")
        k = pd.read_csv(ROOT / "data/raw/github/QURAN-NLP/data/hadith/kaggle_hadiths_clean.csv",
                        usecols=["hadith_no"])
        six = self.q[self.q.collection.isin(["bukhari", "muslim", "nasai", "abu_dawud", "ibn_majah", "tirmidhi"])]
        self.assertTrue(six.source_row.between(0, len(k) - 1).all())
        self.assertTrue((k.hadith_no.iloc[six.source_row].to_numpy() == six.hadith_no.to_numpy()).all())

    def test_known_quotation_found(self):
        x = self.q[(self.q.surah == 99) & (self.q.ayah_start == 7) & self.q.unambiguous_explicit]
        self.assertIn("bukhari", set(x.collection))

    def test_collection_slugs_unique(self):
        self.assertTrue(self.reg.collection.is_unique)


if __name__ == "__main__":
    unittest.main()
