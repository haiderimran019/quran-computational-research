"""Tests for the closing-formula extractor (build A1, EXPLORATORY).

The core rules are re-implemented here independently (regexes over the raw QAC
strings, not the builder's parser) and compared with the builder output in full.
IndependentCogFamilyTests covers the COG-gated families and both sawfa forms; it was
checked by mutation (dropping each COG gate, or either sawfa branch, makes it fail).
Known-answer cases check specific ayahs. A blindness test checks that the builder
never refers to dating / sequence-of-descent files or columns.

Run: .venv/bin/python -m unittest tests.test_closing_formulas -v
"""
import hashlib
import json
import math
import re
import unicodedata
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "closing_formulas"
CSV = OUT / "closing_formulas.csv"
MORPH = ROOT / "data" / "processed" / "morphology_word_dataset.csv"
ATLAS = ROOT / "data" / "processed" / "atlas" / "ayah_atlas.csv"
BUILDER = ROOT / "src" / "exploratory" / "closing_formulas.py"
FORBIDDEN = ("revelation", "period", "chronolog", "noldeke", "nöldeke", "surah_revelation",
             "tanzil_revelation_order", "restricted", "my_label")
SAFE_ATLAS = ["surah", "ayah", "ruku_global_start", "rhy_rhyme_consonant", "rhy_rhyme_pre_vowel"]


def _need(*paths):
    for p in paths:
        if not p.exists():
            raise unittest.SkipTest(f"missing {p.relative_to(ROOT)}")


def _words():
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                    "raw_morphology_analysis", "morphology_alignment_status"])
    m = m[m.morphology_alignment_status != "basmala_not_annotated_by_source"]
    m = m.sort_values(["surah", "ayah", "word_position_in_ayah"]).reset_index(drop=True)
    m["raw"] = m.raw_morphology_analysis.fillna("")
    return m


def _stem_pgn(raw):
    stem = next((s for s in raw.split(" || ") if s.startswith("STEM")), "")
    hit = re.search(r"\|([123][MF]?[SDP])(?=\||$)", stem)
    return hit.group(1) if hit else ""


def _is_impf_plural(raw, persons=("2MP", "3MP")):
    return "POS:V|IMPF" in raw and _stem_pgn(raw) in persons


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _need(CSV, MORPH, ATLAS)
        cls.df = pd.read_csv(CSV)
        cls.m = _words()
        cls.groups = {k: g.reset_index(drop=True) for k, g in cls.m.groupby(["surah", "ayah"])}

    def rows(self, ftype):
        d = self.df[self.df.formula_type == ftype]
        return set(zip(d.surah, d.ayah, d.word_start, d.word_end))


class IndependentRuleTests(Fixture):
    def test_laalla_identity(self):
        """la'alla + 2MP/3MP suffix + first IMPF verb of the same person within 3 words."""
        exp = set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i, r in enumerate(raws):
                hit = re.search(r"LEM:laEal~.*SUFFIX\|PRON:(2MP|3MP)$", r)
                if not hit:
                    continue
                for j in range(i + 1, min(i + 4, len(raws))):
                    if _is_impf_plural(raws[j], (hit.group(1),)):
                        exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[j]))
                        break
        self.assertEqual(self.rows("laalla"), exp)

    def test_afala_and_a_la_identity(self):
        exp_f, exp_a = set(), set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i in range(len(raws) - 1):
                r = raws[i]
                if "A:INTG+" in r and "STEM|POS:NEG|LEM:laA" in r and _is_impf_plural(raws[i + 1]):
                    key = (s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[i + 1])
                    (exp_f if re.search(r"PREFIX\|f:", r) else exp_a).add(key)
        self.assertEqual(self.rows("afala"), exp_f)
        self.assertEqual(self.rows("a_la"), exp_a)

    def test_li_qawm_verb_identity(self):
        """li-qawmin (indefinite, no suffix, no wa-/fa-) + [la] + IMPF 2MP/3MP verb."""
        exp = set()
        pat = re.compile(r"^PREFIX\|l:P\+ \|\| STEM\|POS:N\|LEM:qawom\|ROOT:qwm\|M\|INDEF\|GEN$")
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i, r in enumerate(raws):
                if not pat.match(r):
                    continue
                j = i + 1
                if j < len(raws) and raws[j] == "STEM|POS:NEG|LEM:laA":
                    j += 1
                if j < len(raws) and _is_impf_plural(raws[j]):
                    exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[j]))
        d = self.df[(self.df.formula_type == "li_qawm") & self.df.verb_lemma.notna()]
        got = {(s, a, e) for s, a, e in zip(d.surah, d.ayah, d.word_end)}
        self.assertEqual(got, {(s, a, e) for s, a, _, e in exp})

    def test_qalilan_ma_identity(self):
        exp = set()
        for (s, a), g in self.groups.items():
            raws = list(g.raw)
            for i in range(len(raws) - 2):
                # the middle word must be a bare ma (12:47 mimma = min + ma is not this formula)
                if ("LEM:qaliyl|" in raws[i] and re.fullmatch(r"STEM\|POS:[A-Z]+\|LEM:maA", raws[i + 1])
                        and _is_impf_plural(raws[i + 2])):
                    exp.add((s, a, g.word_position_in_ayah[i], g.word_position_in_ayah[i + 2]))
        self.assertEqual(self.rows("qalilan_ma"), exp)

    def test_formula_text_and_ayah_final_recompute(self):
        last = self.m.groupby(["surah", "ayah"]).word_position_in_ayah.max()
        words = {(s, a, p): w for s, a, p, w in zip(self.m.surah, self.m.ayah,
                                                     self.m.word_position_in_ayah, self.m.original_word)}
        for r in self.df.itertuples():
            text = " ".join(words[(r.surah, r.ayah, p)] for p in range(r.word_start, r.word_end + 1))
            self.assertEqual(r.formula_text, text, (r.surah, r.ayah))
            self.assertEqual(bool(r.is_ayah_final), r.word_end == last[(r.surah, r.ayah)], (r.surah, r.ayah))
            self.assertEqual(r.n_words, r.word_end - r.word_start + 1)

    def test_closing_range_identity(self):
        """Independent re-implementation of the passage-closing heuristic (cap 5)."""
        at = pd.read_csv(ATLAS, usecols=SAFE_ATLAS).sort_values(["surah", "ayah"])
        fam = {}
        ruku = {}
        for s, a, rk, cons, pre in zip(at.surah, at.ayah, at.ruku_global_start, at.rhy_rhyme_consonant,
                                       at.rhy_rhyme_pre_vowel):
            pre = "" if not isinstance(pre, str) else ("W" if pre in ("و", "ي") else pre)
            fam[(s, a)] = pre + (cons if isinstance(cons, str) else "")
            ruku[(s, a)] = bool(rk)
        fin = self.df[self.df.is_ayah_final].sort_values(["surah", "ayah"])
        prev = {}
        for r in fin.itertuples():
            s, a = r.surah, r.ayah
            if ruku[(s, a)]:
                exp, rule = a, "own_ayah_ruku_start"
            else:
                c = [("surah_start", 1), ("cap", a - 4)]
                if s in prev:
                    c.append(("previous_formula", prev[s] + 1))
                rk = [b for b in range(1, a) if ruku[(s, b)]]
                if rk:
                    c.append(("ruku_start", rk[-1]))
                rh = [b for b in range(2, a) if fam[(s, b)] != fam[(s, b - 1)]]
                if rh:
                    c.append(("rhyme_change", rh[-1]))
                exp = max(v for _, v in c)
                order = ["previous_formula", "ruku_start", "rhyme_change", "cap", "surah_start"]
                rule = min((order.index(n), n) for n, v in c if v == exp)[1]
            self.assertEqual((int(r.closes_ayah_start), r.closing_rule), (exp, rule), (s, a))
            self.assertEqual(int(r.closes_ayah_end), a)
            self.assertLessEqual(int(r.closes_n_ayahs), 5)
            prev[s] = a
        nf = self.df[~self.df.is_ayah_final]
        self.assertTrue((nf.closing_rule == "not_ayah_final").all())
        self.assertTrue(nf.closes_ayah_start.isna().all())


# --- independent helpers for the COG-gated families and sawfa ---------------------------
# Written here from the rule text in docs/closing_formulas.md; nothing is imported from the builder.
COG = {"fkr", "Eql", "smE", "Elm", "*kr", "$kr", "yqn", "bSr", "fqh", "dbr", "Amn", "$Er", "nZr", "jhl"}
SAWFA_ROOTS_T = {"Elm", "bSr"}
LEAD_LEMMAS = {"la`kin": "lakin_la", "la`kin~": "lakin_la", "Hayov": "haythu_la", "bal": "bal_la"}


def _stem(raw):
    """First STEM segment only (QAC words such as mimma = min + ma carry two stems)."""
    hit = re.search(r"(?:^| \|\| )(STEM\|[^ ]*)", raw)
    return hit.group(1) if hit else ""


def _tag(raw, key):
    hit = re.search(r"\|" + key + r":([^|]+)", _stem(raw))
    return hit.group(1) if hit else ""


def _has(raw, flag):
    return re.search(r"\|" + re.escape(flag) + r"(?=\||$)", _stem(raw)) is not None


def _impf(raw, persons=("2MP", "3MP")):
    return _tag(raw, "POS") == "V" and _has(raw, "IMPF") and _stem_pgn(raw) in persons


def _la(raw):
    return _tag(raw, "POS") == "NEG" and _tag(raw, "LEM") == "laA"


def _cog_family_rows(groups, gate=True):
    """Expected (surah, ayah, word_start, word_end) per COG family; gate=False drops the root test."""
    ok = (lambda r: _tag(r, "ROOT") in COG) if gate else (lambda r: True)
    exp = {k: set() for k in ("qawm_pred", "wa_antum", "kana_cond", "lakin_la", "ma_la", "haythu_la",
                              "bal_la")}
    for (s, a), g in groups.items():
        raws, pos = list(g.raw), list(g.word_position_in_ayah)
        n = len(raws)
        for i, r in enumerate(raws):
            lem = _tag(r, "LEM")
            # qawm (indefinite, no pronoun suffix, no li-) + [la] + IMPF 2MP/3MP verb
            if (lem == "qawom" and "PREFIX|l:P+" not in r and _has(r, "INDEF")
                    and "SUFFIX|PRON:" not in r):
                j = i + 2 if i + 1 < n and _la(raws[i + 1]) else i + 1
                if j < n and _impf(raws[j]) and ok(raws[j]):
                    exp["qawm_pred"].add((s, a, pos[i], pos[j]))
            # wa- (w:CIRC) + pronoun 2MP/3MP + [la] + IMPF verb of the same person
            pgn = _stem_pgn(r)
            if "PREFIX|w:CIRC+" in r and _tag(r, "POS") == "PRON" and pgn in ("2MP", "3MP"):
                j = i + 2 if i + 1 < n and _la(raws[i + 1]) else i + 1
                if j < n and _impf(raws[j], (pgn,)) and ok(raws[j]):
                    exp["wa_antum"].add((s, a, pos[i], pos[j]))
            # in/law (COND) + kana PERF 2MP/3MP + [la] + IMPF verb of the same person
            if _tag(r, "POS") == "COND" and lem in ("<in", "law") and i + 2 < n:
                k = raws[i + 1]
                kp = _stem_pgn(k)
                if _tag(k, "LEM") == "kaAna" and _has(k, "PERF") and kp in ("2MP", "3MP"):
                    j = i + 3 if _la(raws[i + 2]) else i + 2
                    if j < n and _impf(raws[j], (kp,)) and ok(raws[j]):
                        exp["kana_cond"].add((s, a, pos[i], pos[j]))
            # lakin / haythu / bal / relative ma + la + IMPF 2MP/3MP verb
            fam = LEAD_LEMMAS.get(lem) or ("ma_la" if lem == "maA" and _tag(r, "POS") == "REL" else None)
            if fam and i + 2 < n and _la(raws[i + 1]) and _impf(raws[i + 2]) and ok(raws[i + 2]):
                exp[fam].add((s, a, pos[i], pos[i + 2]))
    return exp


def _sawfa_rows(groups):
    """sawfa + IMPF 2MP/3MP (Elm/bSr) -> (sawfa word, verb); sa- prefixed IMPF -> (verb, verb)."""
    word, pref = set(), set()
    for (s, a), g in groups.items():
        raws, pos = list(g.raw), list(g.word_position_in_ayah)
        for i, r in enumerate(raws):
            if (_tag(r, "POS") == "FUT" and _tag(r, "LEM") == "sawof" and i + 1 < len(raws)
                    and _impf(raws[i + 1]) and _tag(raws[i + 1], "ROOT") in SAWFA_ROOTS_T):
                word.add((s, a, pos[i], pos[i + 1]))
            if re.search(r"(?:^| \|\| )PREFIX\|sa\+", r) and _impf(r) and _tag(r, "ROOT") in SAWFA_ROOTS_T:
                pref.add((s, a, pos[i], pos[i]))
    return word, pref


class IndependentCogFamilyTests(Fixture):
    """Full row-set identity for the COG-gated families and sawfa (mutation-checked, see the doc)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.exp = _cog_family_rows(cls.groups)
        cls.exp_ungated = _cog_family_rows(cls.groups, gate=False)

    def test_qawm_pred_identity(self):
        self.assertEqual(self.rows("qawm_pred"), self.exp["qawm_pred"])

    def test_wa_antum_identity(self):
        self.assertEqual(self.rows("wa_antum"), self.exp["wa_antum"])

    def test_kana_cond_identity(self):
        self.assertEqual(self.rows("kana_cond"), self.exp["kana_cond"])

    def test_lakin_ma_haythu_bal_identity(self):
        for fam in ("lakin_la", "ma_la", "haythu_la", "bal_la"):
            self.assertEqual(self.rows(fam), self.exp[fam], fam)

    def test_cog_gate_is_load_bearing(self):
        """Without the root gate these patterns match more rows, so the identity tests see a dropped gate."""
        for fam in ("qawm_pred", "wa_antum", "kana_cond"):
            self.assertTrue(self.exp[fam] < self.exp_ungated[fam], fam)
        lead = ("lakin_la", "ma_la", "haythu_la", "bal_la")
        self.assertTrue(set().union(*(self.exp[f] for f in lead))
                        < set().union(*(self.exp_ungated[f] for f in lead)))
        d = self.df[self.df.formula_type.isin(list(self.exp))]
        self.assertTrue(set(d.verb_root) <= COG)

    def test_sawfa_identity_both_forms(self):
        word, pref = _sawfa_rows(self.groups)
        self.assertTrue(word and pref)
        self.assertEqual(word & pref, set())
        got = self.rows("sawfa")
        self.assertEqual(got, word | pref)
        # each branch on its own: one-word rows are exactly the sa- forms
        self.assertEqual({r for r in got if r[2] == r[3]}, pref)
        self.assertEqual({r for r in got if r[2] != r[3]}, word)


class KnownAnswerTests(Fixture):
    def one(self, s, a, ftype):
        d = self.df[(self.df.surah == s) & (self.df.ayah == a) & (self.df.formula_type == ftype)]
        self.assertEqual(len(d), 1, (s, a, ftype))
        return d.iloc[0]

    def test_13_3_li_qawm_yatafakkarun(self):
        r = self.one(13, 3, "li_qawm")
        self.assertEqual((r.word_start, r.word_end), (19, 24))       # inna fi dhalika la-ayatin li-qawmin ...
        self.assertTrue(r.frame_has_aya and r.is_ayah_final)
        self.assertEqual((r.verb_lemma, r.verb_root, r.verb_person), ("yatafak~aru", "fkr", "3MP"))

    def test_2_164_long_frame_starts_at_ayat(self):
        r = self.one(2, 164, "li_qawm")
        self.assertEqual((r.word_start, r.word_end, r.verb_root), (41, 43, "Eql"))

    def test_2_44_afala_taqilun(self):
        r = self.one(2, 44, "afala")
        self.assertEqual((r.word_start, r.word_end, r.verb_person), (9, 10, "2MP"))
        self.assertTrue(r.is_ayah_final)

    def test_2_21_laallakum_tattaqun(self):
        r = self.one(2, 21, "laalla")
        self.assertEqual((r.word_start, r.word_end, r.verb_person, r.verb_root), (10, 11, "2MP", "wqy"))

    def test_li_uli(self):
        self.assertEqual(self.one(3, 190, "li_uli").head_lemma, ">aloba`b")
        self.assertEqual(self.one(20, 54, "li_uli").head_lemma, "n~uhaY`")
        self.assertEqual(self.one(3, 13, "li_uli").frame_noun_lemma, "Eiborap")

    def test_li_group_and_li_kull_and_li_man(self):
        self.assertEqual(self.one(30, 22, "li_group").head_root, "Elm")
        self.assertEqual(self.one(15, 75, "li_group").head_root, "wsm")
        self.assertEqual(self.one(14, 5, "li_kull").word_end, 21)
        self.assertTrue(self.one(79, 26, "li_man").is_ayah_final)

    def test_26_8_refrain(self):
        self.assertFalse(self.one(26, 8, "aya_frame").is_ayah_final)
        r = self.one(26, 8, "akthar_pcpl")
        self.assertTrue(r.is_ayah_final)
        self.assertEqual(r.word_start, 5)

    def test_other_families(self):
        self.assertEqual(self.one(2, 102, "kana_cond").verb_root, "Elm")
        self.assertEqual(self.one(7, 3, "qalilan_ma").verb_root, "*kr")
        self.assertTrue(bool(self.one(7, 187, "akthar_la").verb_negated))
        self.assertEqual(self.one(2, 22, "wa_antum").verb_person, "2MP")
        self.assertEqual(self.one(16, 55, "sawfa").verb_root, "Elm")
        self.assertEqual(self.one(2, 12, "lakin_la").verb_root, "$Er")
        self.assertEqual(self.one(2, 269, "uli_other").word_start, 12)

    def arabic(self, s, a, start, end):
        """Words from master_word_dataset.csv (a different file from the QAC table the builder reads)."""
        w = self.master_words
        d = w[(w.surah == s) & (w.ayah == a) & w.word_position_in_ayah.between(start, end)]
        return " ".join(d.sort_values("word_position_in_ayah").original_word)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        p = ROOT / "data" / "processed" / "master_word_dataset.csv"
        _need(p)
        cls.master_words = pd.read_csv(p, usecols=["surah", "ayah", "word_position_in_ayah", "original_word"])

    def test_cog_family_known_answers(self):
        # (surah, ayah, family, word_start, word_end, Arabic, verb_root, verb_person, negated, ayah_final)
        cases = [
            (2, 30, "ma_la", 26, 28, "مَا لَا تَعْلَمُونَ", "Elm", "2MP", True, True),
            (7, 182, "haythu_la", 6, 8, "حَيْثُ لَا يَعْلَمُونَ", "Elm", "3MP", True, True),
            (23, 56, "bal_la", 5, 7, "بَل لَّا يَشْعُرُونَ", "$Er", "3MP", True, True),
            (59, 14, "qawm_pred", 21, 23, "قَوْمٌۭ لَّا يَعْقِلُونَ", "Eql", "3MP", True, True),
            (7, 138, "qawm_pred", 22, 23, "قَوْمٌۭ تَجْهَلُونَ", "jhl", "2MP", False, True),
            (78, 4, "sawfa", 2, 2, "سَيَعْلَمُونَ", "Elm", "3MP", False, True),      # sa- prefixed form
            (19, 75, "sawfa", 19, 19, "فَسَيَعْلَمُونَ", "Elm", "3MP", False, False),  # fa-sa-, mid-ayah
        ]
        for s, a, fam, ws, we, text, root, pgn, neg, fin in cases:
            r = self.one(s, a, fam)
            self.assertEqual((r.word_start, r.word_end), (ws, we), (s, a, fam))
            src = self.arabic(s, a, ws, we)
            self.assertEqual(r.formula_text, src, (s, a))
            # NFC on both sides: the Tanzil text stores shadda before fatha (non-canonical order)
            self.assertEqual(unicodedata.normalize("NFC", src), unicodedata.normalize("NFC", text), (s, a))
            self.assertEqual((r.verb_root, r.verb_person), (root, pgn), (s, a))
            self.assertEqual((bool(r.verb_negated), bool(r.is_ayah_final)), (neg, fin), (s, a))

    def test_wa_antum_conj_misses_documented(self):
        """Known limitation (docs Limitations): QAC w:CONJ instead of w:CIRC means no wa_antum row."""
        for s, a in [(2, 216), (2, 232), (3, 66), (16, 74), (19, 39), (28, 9), (43, 86)]:
            self.assertFalse(((self.df.surah == s) & (self.df.ayah == a) & self.df.is_ayah_final).any(), (s, a))
        self.assertEqual(self.one(24, 19, "wa_antum").formula_text, self.arabic(2, 216, 23, 25))

    def test_non_formula_ayahs(self):
        for s, a in [(1, 2), (112, 1), (2, 255)]:
            self.assertEqual(len(self.df[(self.df.surah == s) & (self.df.ayah == a)]), 0, (s, a))
        # 2:187 "ayatihi li-l-nas": al-nas is excluded from li_group
        self.assertFalse(((self.df.surah == 2) & (self.df.ayah == 187) & (self.df.formula_type == "li_group")).any())


class ContractAndHygieneTests(unittest.TestCase):
    def test_builder_is_blind(self):
        src = BUILDER.read_text().lower()
        for f in FORBIDDEN:
            self.assertNotIn(f, src, f)
        self.assertIn("usecols=ATLAS_COLS", BUILDER.read_text())
        from src.exploratory.closing_formulas import ATLAS_COLS
        self.assertEqual(ATLAS_COLS, SAFE_ATLAS)
        self.assertNotIn("nature_word_matches", src)
        self.assertNotIn("word_semantic_domains", src)

    def test_contract_columns_and_sort(self):
        _need(CSV)
        df = pd.read_csv(CSV)
        for c in ("surah", "ayah", "word_start", "word_end", "formula_type", "formula_text", "frame_has_aya",
                  "verb_lemma", "verb_root", "verb_person", "is_ayah_final", "closes_ayah_start",
                  "closes_ayah_end", "closing_rule"):
            self.assertIn(c, df.columns)
        self.assertEqual(df.is_ayah_final.dtype, bool)
        key = ["surah", "ayah", "word_start", "word_end", "formula_type"]
        self.assertTrue(df[key].equals(df.sort_values(key)[key].reset_index(drop=True)))
        self.assertFalse(df.duplicated(key).any())
        for csv in OUT.glob("*.csv"):
            cols = pd.read_csv(csv, nrows=0).columns
            self.assertEqual([c for c in cols if any(f in c.lower() for f in FORBIDDEN[:4])], [], csv.name)

    def test_manifests_match_files(self):
        _need(CSV)
        for csv in OUT.glob("*.csv"):
            man = json.loads(csv.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], hashlib.sha256(csv.read_bytes()).hexdigest(), csv.name)
            self.assertEqual(man["status"], "exploratory (not pre-registered)")
            self.assertEqual(man["row_count"], len(pd.read_csv(csv)))

    def test_samples_blind_and_in_sync(self):
        _need(CSV)
        vs = pd.read_csv(OUT / "closing_formula_validation_sample.csv", keep_default_na=False)
        self.assertEqual(len(vs), 50)
        self.assertTrue((vs.my_correct == "").all() and (vs.my_notes == "").all())
        self.assertFalse(any(c.startswith("ai_") for c in vs.columns))
        df = pd.read_csv(CSV)
        keys = set(zip(df.surah, df.ayah, df.word_start, df.formula_type))
        self.assertTrue(all(k in keys for k in zip(vs.surah, vs.ayah, vs.word_start, vs.formula_type)))
        rs = pd.read_csv(OUT / "closing_formula_recall_sample.csv", keep_default_na=False)
        self.assertEqual(len(rs), 50)
        self.assertTrue((rs.my_genuine == "").all())
        self.assertFalse(any("detect" in c for c in rs.columns))
        vj = pd.read_csv(OUT / "closing_formula_validation_ai_judgement.csv")
        rj = pd.read_csv(OUT / "closing_formula_recall_ai_judgement.csv")
        self.assertEqual(list(vj.review_id), list(vs.review_id))
        self.assertEqual(list(rj.review_id), list(rs.review_id))
        self.assertTrue(set(vj.ai_correct) <= {"Y", "N"} and set(rj.ai_genuine) <= {"Y", "N"})

    def test_metrics_recompute_with_wilson(self):
        _need(CSV)
        mt = pd.read_csv(OUT / "closing_formula_validation_metrics.csv").set_index("metric")
        vj = pd.read_csv(OUT / "closing_formula_validation_ai_judgement.csv")
        k, n = int((vj.ai_correct == "Y").sum()), len(vj)
        z = 1.959963984540054
        p = k / n
        lo = (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
        self.assertEqual((mt.loc["precision", "k"], mt.loc["precision", "n"]), (k, n))
        self.assertAlmostEqual(mt.loc["precision", "wilson95_low"], lo, places=9)
        df = pd.read_csv(CSV)
        fin = set(zip(df.surah[df.is_ayah_final], df.ayah[df.is_ayah_final]))
        rs = pd.read_csv(OUT / "closing_formula_recall_sample.csv")
        rj = pd.read_csv(OUT / "closing_formula_recall_ai_judgement.csv")
        gen = rj.ai_genuine == "Y"
        det = pd.Series([(s, a) in fin for s, a in zip(rs.surah, rs.ayah)])
        self.assertEqual(mt.loc["recall", "n"], int(gen.sum()))
        self.assertEqual(mt.loc["recall", "k"], int((gen & det).sum()))


class FrozenSampleGuardTests(unittest.TestCase):
    """A rerun must never blank human checks or re-pair judgements with different rows."""

    def _new(self, ayahs):
        return pd.DataFrame({"review_id": [f"CFV{i:02d}" for i in range(1, len(ayahs) + 1)],
                             "surah": [2] * len(ayahs), "ayah": ayahs, "my_correct": "", "my_notes": ""})

    def test_keeps_human_cells_and_refuses_changed_rows(self):
        import tempfile
        from src.exploratory.closing_formulas import write_frozen_sample
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sample.csv"
            write_frozen_sample(path, self._new([5, 9]), ["surah", "ayah"], ["my_correct", "my_notes"])
            filled = pd.read_csv(path, dtype=str, keep_default_na=False)
            filled.loc[0, "my_correct"] = "Y"
            filled.loc[1, "my_notes"] = "span too short"
            filled.to_csv(path, index=False)
            write_frozen_sample(path, self._new([5, 9]), ["surah", "ayah"], ["my_correct", "my_notes"])
            again = pd.read_csv(path, dtype=str, keep_default_na=False)
            self.assertEqual(list(again.my_correct), ["Y", ""])
            self.assertEqual(list(again.my_notes), ["", "span too short"])
            before = path.read_bytes()
            with self.assertRaises(SystemExit):
                write_frozen_sample(path, self._new([5, 10]), ["surah", "ayah"], ["my_correct", "my_notes"])
            self.assertEqual(path.read_bytes(), before)


class FormulaTierTests(unittest.TestCase):
    """User decision 2026-11-29: five families are 'secondary', every other type 'core'.
    The expected mapping is written out here, not imported from the builder."""

    SECONDARY = {"a_la", "sawfa", "ma_la", "wa_antum", "akthar_pcpl"}

    def test_tier_column_matches_decision(self):
        _need(CSV)
        df = pd.read_csv(CSV)
        cols = list(df.columns)
        self.assertEqual(cols[cols.index("formula_type") + 1], "formula_tier")
        for t, tier in zip(df.formula_type, df.formula_tier):
            self.assertEqual(tier, "secondary" if t in self.SECONDARY else "core", t)
        self.assertEqual(set(df.formula_type[df.formula_tier == "secondary"]), self.SECONDARY)

    def test_tier_counts_recomputed(self):
        _need(CSV)
        rows = list(csv_rows(CSV))
        tt = pd.read_csv(OUT / "closing_formula_tier_counts.csv").set_index("formula_tier")
        self.assertEqual(list(tt.index), ["core", "secondary", "ALL"])
        for tier in ("core", "secondary", "ALL"):
            sel = [r for r in rows if tier == "ALL" or r["formula_tier"] == tier]
            fin = [r for r in sel if r["is_ayah_final"] == "True"]
            self.assertEqual(tt.loc[tier, "n_rows"], len(sel), tier)
            self.assertEqual(tt.loc[tier, "n_ayah_final"], len(fin), tier)
            self.assertEqual(tt.loc[tier, "n_distinct_ayahs"], len({(r["surah"], r["ayah"]) for r in sel}), tier)
            self.assertEqual(tt.loc[tier, "n_distinct_ayahs_ayah_final"],
                             len({(r["surah"], r["ayah"]) for r in fin}), tier)
            self.assertEqual(tt.loc[tier, "n_surahs_ayah_final"], len({r["surah"] for r in fin}), tier)
            self.assertEqual(tt.loc[tier, "n_types"], len({r["formula_type"] for r in sel}), tier)
        self.assertEqual(tt.loc["core", "n_rows"] + tt.loc["secondary", "n_rows"], tt.loc["ALL", "n_rows"])
        self.assertEqual(set(tt.loc["secondary", "formula_types"].split("|")), self.SECONDARY)

    def test_type_counts_carry_tier(self):
        _need(CSV)
        tc = pd.read_csv(OUT / "closing_formula_type_counts.csv")
        for t, tier in zip(tc.formula_type, tc.formula_tier):
            exp = "all" if t == "ALL" else ("secondary" if t in self.SECONDARY else "core")
            self.assertEqual(tier, exp, t)

    def test_tier_does_not_touch_detection_or_samples(self):
        """The frozen samples and judgement files keep their columns (no tier column added)."""
        _need(CSV)
        vs = pd.read_csv(OUT / "closing_formula_validation_sample.csv", nrows=0).columns
        self.assertEqual(list(vs), ["review_id", "surah", "ayah", "word_start", "word_end", "formula_type",
                                    "formula_text", "ayah_text", "is_ayah_final", "closes_ayah_start",
                                    "closes_ayah_end", "my_correct", "my_notes"])
        from src.exploratory.closing_formulas import SECONDARY_TYPES, formula_tier
        self.assertEqual(set(SECONDARY_TYPES), self.SECONDARY)
        self.assertEqual(formula_tier("laalla"), "core")
        self.assertEqual(formula_tier("sawfa"), "secondary")


class FrozenGuardWithoutReviewIdTests(unittest.TestCase):
    def test_id_col_none_keys_on_key_cols(self):
        import tempfile
        from src.exploratory.closing_formulas import write_frozen_sample
        mk = lambda pos: pd.DataFrame({"surah": [1, 1], "ayah": [2, 3], "word_position_in_ayah": pos,
                                       "my_verdict": "", "my_notes": ""})
        keys = ["surah", "ayah", "word_position_in_ayah"]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "dis.csv"
            write_frozen_sample(path, mk([4, 5]), keys, ["my_verdict", "my_notes"], id_col=None)
            f = pd.read_csv(path, dtype=str, keep_default_na=False)
            f.loc[1, "my_verdict"] = "qac"
            f.to_csv(path, index=False)
            write_frozen_sample(path, mk([4, 5]), keys, ["my_verdict", "my_notes"], id_col=None)
            self.assertEqual(list(pd.read_csv(path, dtype=str, keep_default_na=False).my_verdict), ["", "qac"])
            with self.assertRaises(SystemExit):
                write_frozen_sample(path, mk([4, 6]), keys, ["my_verdict", "my_notes"], id_col=None)


def csv_rows(path):
    import csv
    with open(path, encoding="utf-8", newline="") as fh:
        yield from csv.DictReader(fh)


if __name__ == "__main__":
    unittest.main()
