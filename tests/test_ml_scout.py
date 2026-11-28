"""Guards for the exploratory ML scout outputs (results/exploratory/ml_scout/).

Checks are independent of the builder: frequencies and example locations are
recomputed from the QAC word table, and the lexicon is re-read directly.
"""
import hashlib
import json
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "exploratory" / "ml_scout"
FORBIDDEN = ("period", "revelation", "order", "meccan", "medinan", "gloss", "rhetorical")


def _lexicon_roots():
    lex = pd.read_csv(ROOT / "data/reference/nature_science_lexicon_v1.csv", dtype=str).fillna("")
    return {r for cell in lex.root for r in cell.split("|")}


class LexiconGapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cand = pd.read_csv(OUT / "lexicon_gap_candidates.csv")
        m = pd.read_csv(ROOT / "data/processed/morphology_word_dataset.csv",
                        usecols=["surah", "ayah", "word_position_in_ayah", "root"])
        m = m[m.root.notna()]
        cls.morph = m.assign(root=m.root.str.split("|")).explode("root")

    def test_candidates_are_not_in_lexicon(self):
        self.assertEqual(set(self.cand.root_bw) & _lexicon_roots(), set())

    def test_frequencies_recompute(self):
        freq = self.morph.root.value_counts()
        for r in self.cand.itertuples():
            self.assertEqual(r.frequency, freq[r.root_bw], r.root_bw)
            self.assertGreaterEqual(r.frequency, 5)

    def test_example_locations_contain_the_root(self):
        keys = set(zip(self.morph.surah, self.morph.ayah, self.morph.word_position_in_ayah, self.morph.root))
        for r in self.cand.itertuples():
            for n in (1, 2):
                ref, pos = getattr(r, f"example_{n}_ref"), getattr(r, f"example_{n}_word_position")
                if isinstance(ref, str) and ref:
                    s, a = map(int, ref.split(":"))
                    self.assertIn((s, a, int(pos), r.root_bw), keys)

    def test_ranked_and_unique(self):
        self.assertEqual(list(self.cand["rank"]), list(range(1, len(self.cand) + 1)))
        self.assertTrue(self.cand.similarity_score.is_monotonic_decreasing)
        self.assertFalse(self.cand.root_bw.duplicated().any())

    def test_no_period_or_label_columns_anywhere(self):
        for csv in OUT.glob("*.csv"):
            cols = pd.read_csv(csv, nrows=0).columns
            leaked = [c for c in cols if any(f in c.lower() for f in FORBIDDEN)]
            self.assertEqual(leaked, [], csv.name)

    def test_manifests_match_outputs(self):
        for csv in OUT.glob("*.csv"):
            man = json.loads(csv.with_suffix(".manifest.json").read_text())
            self.assertEqual(man["output_sha256"], hashlib.sha256(csv.read_bytes()).hexdigest(), csv.name)
            self.assertEqual(man["dataset_layer"], "results/exploratory")
            self.assertTrue(all("restricted" not in i["path"] and "review" not in i["path"]
                                for i in man["inputs"]), csv.name)

    def test_map_exists(self):
        if not (OUT / "embedding_map.html").exists():
            self.skipTest("git-ignored embedding_map.html absent (clean clone / CI)")
        self.assertTrue((OUT / "embedding_map.html").stat().st_size > 100_000)


class CategoryDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assign = pd.read_csv(OUT / "category_cluster_assignments.csv")
        cls.summ = pd.read_csv(OUT / "category_cluster_summary.csv")
        cls.ex = pd.read_csv(OUT / "category_cluster_examples.csv")

    def test_nature_ayahs_recompute_from_strict_lexicon(self):
        # Independent re-match: root + lemma + POS, gloss-dependent entries left out.
        lex = pd.read_csv(ROOT / "data/reference/nature_science_lexicon_v1.csv", dtype=str).fillna("")
        lex = lex[lex.gloss_regex == ""]
        m = pd.read_csv(ROOT / "data/processed/morphology_word_dataset.csv",
                        usecols=["surah", "ayah", "root", "lemma", "part_of_speech"]).dropna(subset=["root"])
        hit = set()
        for e in lex.itertuples():
            sel = m[m.root.isin(e.root.split("|")) & m.lemma.isin(e.lemma.split("|"))]
            if e.pos != "any":
                sel = sel[sel.part_of_speech.astype(str).str.split("|").map(lambda t, pos=e.pos: pos in t).astype(bool)]
            hit |= set(zip(sel.surah, sel.ayah))
        self.assertEqual(set(zip(self.assign.surah, self.assign.ayah)), hit)

    def test_cluster_sizes_add_up(self):
        for sol, g in self.summ.groupby("solution"):
            self.assertEqual(g.n_ayahs.sum(), len(self.assign), sol)
            counts = self.assign[f"cluster_{sol}"].value_counts().sort_index()
            self.assertEqual(list(counts), list(g.sort_values("cluster").n_ayahs), sol)
        self.assertEqual(set(self.summ.solution), {"primary", "secondary"})
        self.assertGreaterEqual(self.summ[self.summ.solution == "secondary"].k.iloc[0], 6)

    def test_examples_belong_to_their_cluster(self):
        lab = {(f"{r.surah}:{r.ayah}"): r for r in self.assign.itertuples()}
        for e in self.ex.itertuples():
            self.assertEqual(getattr(lab[e.ref], f"cluster_{e.solution}"), e.cluster, e.ref)


class StyleBenchmarkTests(unittest.TestCase):
    FILES = ("style_benchmark_metrics.csv", "style_benchmark_coefficients.csv", "style_benchmark_checks.csv")

    def test_no_per_unit_predictions_written(self):
        # Nothing keyed by surah or ayah may be written, so it cannot be joined to nature data.
        for name in self.FILES:
            cols = [c.lower() for c in pd.read_csv(OUT / name, nrows=0).columns]
            self.assertFalse({"surah", "ayah"} & set(cols), name)

    def test_features_are_style_only(self):
        feats = pd.read_csv(OUT / "style_benchmark_coefficients.csv").feature
        banned = ("lem", "root", "lsa", "tri_", "nature", "cluster", "cue", "order", "page", "juz",
                  "position", "ayah_count", "qiraat")
        self.assertEqual([f for f in feats if any(b in f.lower() for b in banned)], [])

    def test_metrics_complete_and_consistent(self):
        m = pd.read_csv(OUT / "style_benchmark_metrics.csv")
        self.assertEqual(len(m), 6)
        self.assertEqual(set(m.feature_set), {"length_only", "style_no_length", "style_full"})
        self.assertTrue(((m.surah_auc_mean >= 0) & (m.surah_auc_mean <= 1)).all())
        clear = (m.surah_auc_mean > m.perm_null_auc_p95) & (m.perm_p_value < 0.01)
        self.assertEqual(list(clear), list(m.beats_chance_clearly))

    def test_label_counts_match_validated_table(self):
        chk = pd.read_csv(OUT / "style_benchmark_checks.csv").set_index("metric").value
        lab = pd.read_csv(ROOT / "data/validated/surah_revelation.csv")
        self.assertEqual(chk["surahs"], len(lab))
        self.assertEqual(chk["surahs_medinan"], (lab.period == "Medinan").sum())

    def test_sensitivity_aggregate_only(self):
        path = OUT / "style_benchmark_sensitivity.csv"
        if not path.exists():
            self.skipTest("sensitivity run not built")
        s = pd.read_csv(path)
        self.assertFalse({"surah", "ayah"} & {c.lower() for c in s.columns})
        self.assertEqual(len(s), 4)
        full = s[s.variant == "style_full"].set_index("unit").n_features
        cut = s[s.variant != "style_full"].set_index("unit").n_features
        self.assertTrue(((full - cut) == 2).all())     # exactly PN and INL removed


class DataGapReportTests(unittest.TestCase):
    """Numbers quoted in docs/data_gap_report.md must match the computed facts table."""

    QUOTED = ["strict_nature_ayahs", "ayahs_ending_in_imperfect_verb", "nature_ayahs_ending_in_imperfect_verb",
              "ayahs_with_aya_and_qawm", "nature_ayahs_with_aya_and_qawm", "nature_ayahs_with_1P_verb",
              "nature_ayahs_with_3MS_verb", "riyH_singular_F", "riyH_plural_FP", "maTar_tokens",
              "oath_waw_tokens", "oath_waw_surahs", "ayahs_opening_with_oath_waw", "ta_oath_tokens",
              "untagged_series_continuations_lower_bound", "aqsama_tokens", "la_uqsimu_tokens",
              "nature_passages_rows", "nature_ayahs_hq_spans_unambiguous_gt0",
              "nature_ayahs_hq_spans_unambiguous_explicit_gt0"]

    def test_quoted_numbers_match_facts(self):
        facts = pd.read_csv(OUT / "data_gap_facts.csv", dtype={"value": str}).set_index("metric").value
        report = (ROOT / "docs/data_gap_report.md").read_text()
        for metric in self.QUOTED:
            v = int(facts[metric])
            self.assertTrue(f"{v:,}" in report or str(v) in report, f"{metric}={v} not in report")

    def test_facts_read_no_period_data(self):
        from src.exploratory import data_gap_facts as f
        inputs = [f.MORPH, f.NATURE, f.HADITH, f.COLLECTIONS, f.QUOTES, f.PASSAGES, f.LEXICON, f.STYLE, f.SENS]
        for p in inputs:
            self.assertFalse(any(b in p.as_posix() for b in ("revelation", "noldeke", "restricted", "atlas")), p)
        manifest = json.loads((OUT / "data_gap_facts.manifest.json").read_text())
        self.assertNotIn("revelation", json.dumps(manifest.get("inputs", manifest)).lower())


class JoinableScoresTests(unittest.TestCase):
    """Per-surah model scores with period/order must stay out of results/ (and git) until Step 12."""

    def test_q2_surah_scores_not_in_results(self):
        self.assertEqual(list((ROOT / "results").rglob("q2_surah_scores.csv")), [])

    def test_discover_atlas_writes_scores_to_restricted(self):
        from src.exploratory import discover_atlas
        self.assertIn("data/restricted", discover_atlas.RESTRICTED_OUT.as_posix())
        src = (ROOT / "src/exploratory/discover_atlas.py").read_text()
        self.assertNotIn('("q2_surah_scores", sur)', src)


if __name__ == "__main__":
    unittest.main()
