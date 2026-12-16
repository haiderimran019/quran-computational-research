"""Tests for src/build_natural_world_mention_grammar.py (B1 grammar columns).

Identity tests re-derive the columns from the raw QAC strings with plain csv loops and string
operations written separately from the builder (no pandas, no shared helpers). Fixed facts:
2:22 checked by hand against QAC, and the riyH number split (19 singular, 10 plural) recorded
in docs/data_gap_report.md before this build existed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/natural_world_mention_grammar.csv"
MANIFEST = OUT.with_suffix(".manifest.json")
MENTIONS = ROOT / "data/processed/natural_world_mentions.csv"
MORPH = ROOT / "data/processed/morphology_word_dataset.csv"
MASTER = ROOT / "data/processed/master_word_dataset.csv"
WINDOW = 5
PGN_TOKENS = {f"{p}{g}{n}" for p in ("", "1", "2", "3") for g in ("", "M", "F")
              for n in ("", "S", "D", "P")} - {""}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def stem_tags(raw, lemma):
    stems = [seg.split("|")[1:] for seg in raw.split(" || ") if seg.startswith("STEM|")]
    for s in stems:
        if "LEM:" + lemma in s:
            return s
    return stems[0]


def first_pgn(tags):
    for t in tags:
        if t in PGN_TOKENS:
            return t
    return ""


@unittest.skipUnless(OUT.exists() and MORPH.exists(), "needs built B1 table and morphology")
class TestGrammar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read(OUT)
        cls.by_id = {r["mention_id"]: r for r in cls.rows}
        cls.man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.morph = {}
        cls.ayah_words = defaultdict(list)
        for w in read(MORPH):
            if not w["raw_morphology_analysis"]:
                continue
            k = (w["surah"], w["ayah"], w["word_position_in_ayah"])
            cls.morph[k] = w
            cls.ayah_words[(w["surah"], w["ayah"])].append(w)

    def test_manifest(self):
        self.assertEqual(self.man["output_sha256"], hashlib.sha256(OUT.read_bytes()).hexdigest())
        self.assertEqual(self.man["row_count"], len(self.rows))
        for i in self.man["inputs"]:
            self.assertNotIn("restricted", i["path"])
            self.assertNotIn("revelation", i["path"])

    def test_one_row_per_mention_in_order(self):
        self.assertEqual([r["mention_id"] for r in self.rows],
                         [r["mention_id"] for r in read(MENTIONS)])

    def test_case_number_definiteness_recomputed(self):
        for r in self.rows:
            w = self.morph[(r["surah"], r["ayah"], r["word_position_in_ayah"])]
            raw = w["raw_morphology_analysis"]
            tags = stem_tags(raw, w["lemma"])
            case = [c for c in ("NOM", "ACC", "GEN") if c in tags]
            self.assertEqual(r["case"], case[0] if case else "", r["mention_id"])
            p = first_pgn(tags)
            num = {"S": "singular", "D": "dual", "P": "plural"}.get(p[-1:], "")
            if not num and p in {"M", "F"}:
                num = "singular"
            self.assertEqual(r["number"], num, r["mention_id"])
            pos = [t[4:] for t in tags if t.startswith("POS:")][0]
            if pos in ("N", "ADJ"):
                has_al = "PREFIX|Al+" in raw
                has_suf = "SUFFIX|PRON:" in raw
                want = ("article" if has_al else "pronoun_suffix" if has_suf
                        else "indefinite" if "INDEF" in tags else "other")
                self.assertEqual(r["definiteness"], want, r["mention_id"])

    def test_nearest_verbs_recomputed(self):
        for r in self.rows:
            pos = int(r["word_position_in_ayah"])
            vs = []
            for w in self.ayah_words[(r["surah"], r["ayah"])]:
                for seg in w["raw_morphology_analysis"].split(" || "):
                    t = seg.split("|")
                    if t[0] == "STEM" and "POS:V" in t:
                        vs.append((int(w["word_position_in_ayah"]),
                                   [x[4:] for x in t if x.startswith("LEM:")][0]))
                        break
            before = sorted((pos - p, lem) for p, lem in vs if 0 < pos - p <= WINDOW)
            after = sorted((p - pos, lem) for p, lem in vs if 0 < p - pos <= WINDOW)
            self.assertEqual(r["prev_verb_lemma"], before[0][1] if before else "", r["mention_id"])
            self.assertEqual(r["next_verb_lemma"], after[0][1] if after else "", r["mention_id"])
            self.assertEqual(r["prev_verb_distance"], str(before[0][0]) if before else "")

    def test_ayah_flags_recomputed(self):
        seen = {}
        for r in self.rows:
            k = (r["surah"], r["ayah"])
            if k in seen:
                continue
            raws = [w["raw_morphology_analysis"] for w in self.ayah_words[k]]
            n1p = sum(1 for raw in raws for seg in raw.split(" || ")
                      if seg.startswith("STEM|POS:V|") and "|1P" in seg + "|"
                      and "|1P|" in seg + "|" and "PASS" not in seg)
            second = any(t in PGN_TOKENS and t.startswith("2") or t.startswith("PRON:2")
                         for raw in raws for seg in raw.split(" || ")
                         if seg.startswith(("STEM|", "SUFFIX|"))
                         for t in seg.split("|"))
            intg = any("A:INTG+" in raw or "POS:INTG" in raw for raw in raws)
            seen[k] = True
            self.assertEqual(int(r["ayah_verbs_1P_active"]), n1p, k)
            self.assertEqual(r["ayah_has_2nd_person"], str(second), k)
            self.assertEqual(r["ayah_has_interrogative"], str(intg), k)

    def test_ayah_length_matches_master(self):
        length = {}
        for w in read(MASTER):
            length[(w["surah"], w["ayah"])] = w["ayah_word_count"]
        for r in self.rows:
            self.assertEqual(r["ayah_word_count"], length[(r["surah"], r["ayah"])])

    def test_2_22_by_hand(self):
        got = {r["concept_id"]: r for r in self.rows if (r["surah"], r["ayah"]) == ("2", "22")}
        self.assertEqual((got["earth"]["case"], got["earth"]["definiteness"]), ("ACC", "article"))
        self.assertEqual((got["water"]["case"], got["water"]["definiteness"]), ("ACC", "indefinite"))
        self.assertEqual(got["fruit"]["number"], "plural")
        self.assertEqual((got["water"]["prev_verb_lemma"], got["water"]["next_verb_lemma"]),
                         (">anzala", ">axoraja"))
        self.assertEqual(got["earth"]["ayah_verbs_3MS_active"], "3")
        self.assertEqual(got["earth"]["ayah_has_2nd_person"], "True")

    def test_wind_number_split_from_data_gap_report(self):
        n = defaultdict(int)
        for r in self.rows:
            w = self.morph[(r["surah"], r["ayah"], r["word_position_in_ayah"])]
            if w["lemma"] == "riyH":
                n[r["number"]] += 1
        self.assertEqual(dict(n), {"singular": 19, "plural": 10})


if __name__ == "__main__":
    unittest.main()
