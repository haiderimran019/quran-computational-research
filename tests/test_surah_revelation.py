"""Tests for the surah revelation tables (src/build_surah_revelation.py).

The primary table is re-derived here independently of the builder: the raw Tanzil
page is re-parsed with the standard-library HTMLParser (the builder uses regular
expressions), and ayah ranges are validated against the master ayah table (the
builder uses the atlas structure table).
"""
import hashlib
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
VALIDATED = ROOT / "data" / "validated"
REV = ROOT / "data" / "processed" / "revelation"
TANZIL = ROOT / "data" / "raw" / "tanzil_revelation_order" / "revelation_order.html"
WIKIISLAM = (ROOT / "data" / "restricted" / "noldeke_secondary"
             / "wikiislam_chronological_order_wayback_20260210031856.html")
WIKIISLAM_SHA256 = "e77650fb409897a4adac1e1cf394ea8ee5b5cca1724aebe2d0ca08a1f9ba4a11"


class _TableRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self._row, self._cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def raw_tanzil_rows():
    parser = _TableRows()
    parser.feed(TANZIL.read_text(encoding="utf-8"))
    return [r for r in parser.rows if len(r) == 5 and r[0].isdigit()]


class SurahRevelationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prim = pd.read_csv(VALIDATED / "surah_revelation.csv")
        cls.ex = pd.read_csv(VALIDATED / "surah_revelation_exceptions.csv")
        cls.raw = raw_tanzil_rows()
        ayahs = pd.read_csv(ROOT / "data" / "processed" / "master_ayah_dataset.csv", usecols=["surah", "ayah"])
        cls.n_ayahs = ayahs.groupby("surah").ayah.max()

    def test_114_rows_unique_order_and_split(self):
        self.assertEqual(len(self.prim), 114)
        self.assertEqual(sorted(self.prim.surah), list(range(1, 115)))
        self.assertEqual(sorted(self.prim.revelation_order), list(range(1, 115)))
        self.assertEqual(self.prim.period.value_counts().to_dict(), {"Meccan": 86, "Medinan": 28})

    def test_primary_matches_independent_reparse_of_raw_page(self):
        self.assertEqual(len(self.raw), 114)
        raw = {int(r[2]): (int(r[0]), r[3]) for r in self.raw}
        for row in self.prim.itertuples():
            self.assertEqual((row.revelation_order, row.period), raw[row.surah], row.surah)

    def test_exception_notes_are_verbatim_and_fully_covered(self):
        raw_notes = {int(r[2]): r[4] for r in self.raw if r[4]}
        self.assertEqual(set(self.ex.surah), set(raw_notes))
        for row in self.ex.itertuples():
            self.assertEqual(row.note_verbatim, raw_notes[row.surah])
        self.assertFalse((self.ex.parse_status == "unparsed").any())
        self.assertEqual(
            self.prim.set_index("surah").has_exception_note.sum(), len(raw_notes))

    def test_exception_ranges_reference_valid_ayahs(self):
        ranged = self.ex.dropna(subset=["ayah_start", "ayah_end"])
        self.assertTrue((self.ex.claim_scope == "whole_surah_note").eq(self.ex.ayah_start.isna()).all())
        for row in ranged.itertuples():
            n = self.n_ayahs[row.surah]
            self.assertTrue(1 <= row.ayah_start <= row.ayah_end <= n, (row.surah, row.ayah_start, row.ayah_end, n))

    def test_noldeke_interim_is_flagged_and_complete(self):
        nol = pd.read_csv(REV / "noldeke_order_interim.csv")
        self.assertEqual(sorted(nol.surah), list(range(1, 115)))
        self.assertEqual(sorted(nol.noldeke_rank), list(range(1, 115)))
        self.assertEqual(set(nol.source_status), {"interim_unverified_secondary"})
        ranks = nol.set_index("surah").noldeke_rank
        # values read verbatim from the Wikipedia table during sourcing
        self.assertEqual((ranks[1], ranks[2]), (48, 91))
        self.assertNotIn("noldeke_rank", self.prim.columns)

    def test_crosscheck_records_every_comparison(self):
        xc = pd.read_csv(REV / "revelation_order_crosscheck.csv")
        manifest = json.loads((REV / "revelation_order_crosscheck.manifest.json").read_text())
        self.assertEqual(len(xc), 114)
        for col in ["order_agree_wikipedia", "period_agree_wikipedia"]:
            self.assertTrue(xc[col].notna().all(), col)
        for col in ["order_agree_wikiislam", "period_agree_wikiislam"]:
            self.assertIn(col, xc.columns)
            if manifest["wikiislam_available_at_build"]:
                self.assertTrue(xc[col].notna().all(), col)
            else:
                self.assertTrue(xc[col].isna().all(), col)

    def test_restricted_wikiislam_snapshot_matches_documented_hash(self):
        if not WIKIISLAM.exists():
            self.skipTest(
                f"WikiIslam snapshot absent at {WIKIISLAM.relative_to(ROOT)} "
                "(CC BY-NC, kept only in git-ignored data/restricted/); see docs/revelation_sources.md")
        digest = hashlib.sha256(WIKIISLAM.read_bytes()).hexdigest()
        self.assertEqual(digest, WIKIISLAM_SHA256)
        self.assertIn(WIKIISLAM_SHA256, (ROOT / "docs" / "revelation_sources.md").read_text())


if __name__ == "__main__":
    unittest.main()
