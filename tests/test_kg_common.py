"""Tests for the Knowledge Graph helpers (no downloads needed)."""
import unittest

from src.kg.common import norm, root_ar, root_key


class TestNormalising(unittest.TestCase):
    def test_vowels_and_alef_forms_are_removed(self):
        self.assertEqual(norm("ٱلسَّمَآءِ"), "السما")
        self.assertEqual(norm("رَحْمَةٌ"), "رحمه")

    def test_punctuation_is_a_space(self):
        self.assertEqual(norm("قال، ثم: ذهب"), "قال ثم ذهب")


class TestRootKey(unittest.TestCase):
    def test_qac_and_dictionary_spellings_meet(self):
        self.assertEqual(root_key(root_ar("smw")), root_key("سمو"))
        self.assertEqual(root_key(root_ar("Hyy")), root_key("حيي"))
        self.assertEqual(root_key("رجج"), root_key("رج"))
        self.assertEqual(root_key("هدي"), root_key("هدى"))

    def test_different_roots_stay_apart(self):
        self.assertNotEqual(root_key("نور"), root_key("نير"))
        self.assertNotEqual(root_key("علق"), root_key("خلق"))


if __name__ == "__main__":
    unittest.main()
