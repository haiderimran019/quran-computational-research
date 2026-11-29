"""Tests for the exploratory oath detector (build A2, src/exploratory/oath_detector.py).

The core series rule is re-implemented here with regular expressions on the raw
QAC analysis, written separately from the builder, and compared with the
builder's output in full. Known-answer cases are checked on specific ayahs.
"""
import hashlib
import json
import re
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "oaths"
MORPH = ROOT / "data" / "processed" / "morphology_word_dataset.csv"
BUILDER = ROOT / "src" / "exploratory" / "oath_detector.py"
CROSS = {"waw_series", "kalla_waw", "la_uqsimu"}

GEN_NOM = re.compile(r"STEM\|POS:(?:N|PN|ADJ)\|[^ ]*\bGEN\b")
JOIN = re.compile(r"^PREFIX\|[wf]:(?!CIRC)[A-Z]+\+ \|\| (?:PREFIX\|Al\+ \|\| )?STEM\|")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_stem(raw):
    m = re.search(r"STEM\|[^ ]*", raw)
    return m.group(0) if m else ""


def is_join(raw, nxt_raw):
    """Independent version of the continuation test on one word."""
    if not JOIN.match(raw):
        return False
    stem = first_stem(raw)
    if GEN_NOM.match(stem):
        return True
    if stem.startswith("STEM|POS:REL|LEM:maA"):
        return True
    return stem.startswith("STEM|POS:DEM") and bool(GEN_NOM.match(first_stem(nxt_raw or "")))


def is_jawab(raw):
    stem = first_stem(raw)
    return bool(re.search(r"LEM:<in~(amaA)?\b", stem) or "l:EMPH+" in raw or "LEM:qad" in stem
                or re.match(r"STEM\|POS:NEG\|LEM:(maA|<in)$", stem))


def la_uqsimu_at(raws, k):
    return (k > 0 and "LEM:>aqosamu" in raws[k] and raws[k].rstrip().endswith("1S")
            and "LEM:laA" in raws[k - 1])


@unittest.skipUnless(MORPH.exists() and (OUT / "oath_objects.csv").exists(), "inputs or outputs absent")
class OathDetectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "raw_morphology_analysis",
                                        "morphology_alignment_status"])
        m = m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
        m = m.sort_values(["surah", "ayah", "word_position_in_ayah"])
        m["raw"] = m.raw_morphology_analysis.fillna("")
        cls.m = m
        cls.ay = {k: (list(g.word_position_in_ayah), list(g.raw)) for k, g in m.groupby(["surah", "ayah"])}
        cls.obj = pd.read_csv(OUT / "oath_objects.csv")
        cls.ser = pd.read_csv(OUT / "oath_series.csv")
        cls.dis = pd.read_csv(OUT / "oath_qac_disagreements.csv")
        cls.ai = pd.read_csv(OUT / "oath_series_ai_check.csv")

    # ---------------- independent re-implementation (identity test) ----------------
    def independent_primary_ayahs(self):
        ay = self.ay
        starts = {}
        for (s, a), (_, raws) in ay.items():
            for k, r in enumerate(raws):
                if "w:P+" in r and "LEM:rab~" not in r and "LEM:{ll~ah" not in r:
                    starts[(s, a)] = "w"
                elif la_uqsimu_at(raws, k):
                    starts.setdefault((s, a), "la")
        for s in sorted({k[0] for k in ay}):
            for a in (1, 2):
                raws = ay.get((s, a), ([], []))[1]
                rest = [r for r in raws if not first_stem(r).startswith("STEM|POS:INL")]
                if not rest:
                    continue
                if re.match(r"^PREFIX\|w:", rest[0]) and "w:P+" not in rest[0] and GEN_NOM.match(first_stem(rest[0])):
                    starts[(s, a)] = "w"
                break
        got, ends = set(), {}

        def run(s, a, kind):
            got.add((s, a))
            a, gap, last = a + 1, 0, a
            while (s, a) in ay:
                raws = ay[(s, a)][1]
                if kind == "la" and len(raws) > 1 and la_uqsimu_at(raws, 1):
                    got.add((s, a)); last, gap, a = a, 0, a + 1
                    continue
                if is_join(raws[0], raws[1] if len(raws) > 1 else None):
                    got.add((s, a)); last, gap, a = a, 0, a + 1
                    continue
                if is_jawab(raws[0]) or gap >= 2:
                    break
                gap, a = gap + 1, a + 1
            ends.setdefault(s, []).append(last)

        for (s, a) in sorted(starts):
            if (s, a) not in got:
                run(s, a, starts[(s, a)])
        # re-opened oath (wa-/fa- + genitive common noun shortly after a series)
        for (s, a), (_, raws) in sorted(ay.items()):
            if (s, a) in got or s not in ends or (s, a - 1) not in ay:
                continue
            r = raws[0]
            if (re.match(r"^PREFIX\|[wf]:(CONJ|REM)\+ \|\| (PREFIX\|Al\+ \|\| )?STEM\|POS:(N|ADJ)\|[^ ]*\bGEN\b", r)
                    and any(1 <= a - e <= 5 for e in ends[s]) and " GEN" not in " " + ay[(s, a - 1)][1][-1].replace("|", " ")):
                run(s, a, "w")
        return got

    def test_identity_primary_object_ayahs(self):
        b = self.obj[self.obj.oath_type.isin(CROSS) & (self.obj.object_role == "primary")]
        self.assertEqual(set(zip(b.surah, b.ayah)), self.independent_primary_ayahs())

    def test_attached_objects_complete_and_valid(self):
        objs = set(zip(self.obj.surah, self.obj.ayah, self.obj.word_position_in_ayah))
        att = set(zip(*[self.obj[self.obj.object_role == "attached"][c] for c in
                        ("surah", "ayah", "word_position_in_ayah")]))
        expect = set()
        for (s, a, p) in sorted(objs):
            pos, raws = self.ay[(s, a)]
            k = pos.index(p) + 1
            while k < len(raws) and raws[k].startswith("PREFIX|w:") and is_join(raws[k], raws[k + 1] if k + 1 < len(raws) else None):
                expect.add((s, a, pos[k]))
                k += 1
        self.assertEqual(att, expect)

    def test_every_qac_wP_is_an_object(self):
        wp = self.m[self.m.raw.str.contains(r"w:P\+", regex=True)]
        objs = set(zip(self.obj.surah, self.obj.ayah, self.obj.word_position_in_ayah))
        self.assertEqual(len(wp), 28)
        for r in wp.itertuples():
            self.assertIn((r.surah, r.ayah, r.word_position_in_ayah), objs)

    def test_disagreements_identity(self):
        raw = {(r.surah, r.ayah, r.word_position_in_ayah): r.raw for r in self.m.itertuples()}
        exp = set()
        for r in self.obj[self.obj.oath_particle.isin(["w", "f"])].itertuples():
            k = (r.surah, r.ayah, r.word_position_in_ayah)
            if "w:P+" not in raw[k]:
                exp.add(k)
        self.assertEqual(set(zip(self.dis.surah, self.dis.ayah, self.dis.word_position_in_ayah)), exp)
        self.assertFalse((self.dis.kind == "qac_wP_detector_not_oath").any())

    # ---------------- known answers ----------------
    def row(self, s, a, p=None):
        o = self.obj[(self.obj.surah == s) & (self.obj.ayah == a)]
        return o if p is None else o[o.word_position_in_ayah == p]

    def series_at(self, s, a):
        return self.ser[(self.ser.surah == s) & (self.ser.ayah_start == a)]

    def test_known_continuations(self):
        r = self.row(91, 2)
        self.assertEqual(list(r.qac_tag_on_word), ["w:CONJ"])
        self.assertEqual(list(r.position_in_series), [3])           # sun, its morning, moon
        self.assertEqual(list(self.row(52, 2).object_form), ["indefinite"])
        for s, a in [(100, 2), (100, 3), (77, 2), (79, 4), (37, 2), (51, 4)]:
            self.assertEqual(list(self.row(s, a).oath_particle), ["f"], (s, a))
        self.assertTrue(self.row(100, 4).empty and self.row(100, 5).empty)
        self.assertTrue(self.row(90, 2).empty)
        self.assertEqual(list(self.row(90, 3).object_role), ["primary", "attached"])
        self.assertTrue(self.row(81, 16).empty)
        self.assertEqual(len(self.row(81, 17)), 1)
        self.assertEqual(len(self.row(81, 18)), 1)
        self.assertTrue(self.row(52, 3).empty and self.row(77, 6).empty)

    def test_known_attached(self):
        self.assertEqual(list(self.row(91, 1).object_role), ["primary", "attached"])
        self.assertEqual(list(self.row(92, 3).word_position_in_ayah), [1])   # wa-l-untha is not an object
        self.assertEqual(len(self.row(51, 23)), 1)                            # wa-l-ard is in the construct
        self.assertEqual(len(self.row(70, 40)), 1)

    def test_surah_openers_found_by_rule(self):
        for s in (51, 52):
            r = self.series_at(s, 1)
            self.assertEqual(list(r.opener_rule), ["surah_opening_waw_genitive"], s)
            self.assertFalse(bool(r.opener_qac_wP.iloc[0]))
        self.assertEqual(set(self.ser[self.ser.opener_rule == "surah_opening_waw_genitive"].surah), {51, 52})
        self.assertEqual(list(self.series_at(51, 7).opener_rule), ["reopened_after_series"])
        self.assertEqual(int(self.series_at(52, 1).n_objects.iloc[0]), 5)
        self.assertEqual(int(self.series_at(91, 1).n_objects.iloc[0]), 11)

    def test_la_uqsimu(self):
        la = self.ser[self.ser.oath_type == "la_uqsimu"]
        self.assertEqual(sorted(zip(la.surah, la.ayah_start)),
                         [(56, 75), (69, 38), (70, 40), (75, 1), (81, 15), (84, 16), (90, 1)])
        self.assertEqual(int(self.series_at(75, 1).ayah_end.iloc[0]), 2)
        self.assertEqual(int(self.series_at(84, 16).n_objects.iloc[0]), 4)
        self.assertTrue((la.speaker == "divine").all())

    def test_other_forms_and_speakers(self):
        def sp(s, a):
            return self.ser[(self.ser.surah == s) & (self.ser.ayah_start == a)].iloc[0]
        self.assertEqual(sp(15, 72).oath_type, "amr")
        self.assertEqual(sp(74, 32).oath_type, "kalla_waw")
        self.assertEqual(int(sp(74, 32).ayah_end), 34)
        for s, a in [(12, 85), (21, 57), (26, 97), (37, 56), (10, 53), (34, 3), (6, 30), (5, 53)]:
            self.assertEqual(sp(s, a).speaker, "human", (s, a))
        for s, a in [(16, 56), (16, 63), (4, 65), (15, 92), (19, 68), (51, 23), (91, 1), (56, 75)]:
            self.assertEqual(sp(s, a).speaker, "divine", (s, a))
        self.assertEqual(sp(10, 53).opener_rule, "waw_rabb_after_answer_particle")
        self.assertEqual(sp(91, 1).jawab_ayah, 9)
        self.assertEqual(sp(52, 1).jawab_ayah, 7)

    def test_unclear_speaker_and_neg_answer_branches(self):
        """Known answers for two rarely hit branches (checked on the Arabic by hand).

        15:72 la-amruka and 74:32 wa-l-qamar follow an ayah containing a speech verb
        (qala) but carry no first-person marker, so the speaker is 'unclear'.
        6:23 wa-llahi rabbina ma kunna ... and 4:65 fa-la wa-rabbika la yu'minuna have an
        answer introduced by a negative particle (marker 'neg') in the same ayah.
        """
        def sp(s, a):
            return self.ser[(self.ser.surah == s) & (self.ser.ayah_start == a)]
        for s, a in [(15, 72), (74, 32)]:
            r = sp(s, a).iloc[0]
            self.assertEqual(r.speaker, "unclear", (s, a))
            self.assertEqual(r.speaker_rule, "speech_verb_prev_ayah_no_first_person", (s, a))
        self.assertEqual(set(self.ser[self.ser.speaker == "unclear"].speaker_rule),
                         {"speech_verb_prev_ayah_no_first_person"})
        for s, a in [(6, 23), (4, 65)]:
            r = sp(s, a).iloc[-1] if s == 4 else sp(s, a).iloc[0]
            self.assertEqual(r.jawab_marker, "neg", (s, a))
            self.assertEqual(int(r.jawab_ayah), a, (s, a))
        self.assertEqual(int((self.ser.jawab_marker == "neg").sum()), 7)

    # ---------------- contract, provenance, blindness ----------------
    def test_contract_columns(self):
        for c in ("series_id", "surah", "ayah_start", "ayah_end", "n_objects", "oath_type", "speaker"):
            self.assertIn(c, self.ser.columns)
        for c in ("series_id", "surah", "ayah", "word_position_in_ayah", "surface", "object_lemma", "object_root",
                  "oath_particle", "oath_type", "speaker", "position_in_series", "qac_tag_on_word", "detector_rule"):
            self.assertIn(c, self.obj.columns)
        self.assertTrue(set(self.ser.speaker) <= {"divine", "human", "unclear"})
        self.assertTrue(self.ser.series_id.is_unique)
        n = self.obj.groupby("series_id").size()
        self.assertTrue((self.ser.set_index("series_id").n_objects.drop(n.index, errors="ignore") == 0).all())
        self.assertTrue((self.ser.set_index("series_id").loc[n.index].n_objects == n).all())

    def test_ai_check_covers_every_series(self):
        self.assertEqual(set(self.ai.series_id), set(self.ser.series_id))
        self.assertTrue(self.ai.ai_note.notna().all())

    def test_manifests_match_files(self):
        for csv in OUT.glob("*.csv"):
            man = json.loads(csv.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], sha(csv), csv.name)
            self.assertEqual(man["status"], "exploratory (not pre-registered)")

    def test_blind_to_dating_data(self):
        bad = re.compile(r"revelation|period|chronolog|noldeke|nöldeke|restricted|meccan|medinan", re.I)
        self.assertIsNone(bad.search(BUILDER.read_text()))
        for man in OUT.glob("*.manifest.json"):
            j = json.loads(man.read_text())
            for i in j["inputs"]:
                self.assertIsNone(bad.search(i["path"]), i["path"])
            for c in j["columns"]:
                self.assertIsNone(bad.search(c), c)

    def test_surface_is_arabic_only(self):
        for col in ("surface",):
            for v in pd.concat([self.obj[col], self.dis[col]]):
                self.assertIsNone(re.search(r"[A-Za-z]", v), v)


if __name__ == "__main__":
    unittest.main()
