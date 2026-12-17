import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import release_guard as g  # noqa: E402

PRIVATE_ONLY = ROOT / "scripts" / "build_release_export.py"


def _have_prereg_commits() -> bool:
    """The export records five old commits; a shallow clone (e.g. CI) does not have them."""
    if not PRIVATE_ONLY.exists():
        return False
    from scripts.build_release_export import PREREG_COMMITS
    return all(subprocess.run(["git", "cat-file", "-e", c + "^{commit}"], cwd=ROOT,
                              capture_output=True).returncode == 0 for c in PREREG_COMMITS)


@unittest.skipUnless(_have_prereg_commits(),
                     "needs the private repository with full history (export builder, old commits)")
class ExportGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scripts.build_release_export import build
        cls.tmp = Path(tempfile.mkdtemp())
        cls.out = cls.tmp / "export"
        build(cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_export_passes_guard(self):
        self.assertEqual(g.check_tree(self.out), [])

    def test_no_forbidden_or_fetched_files_shipped(self):
        shipped = {p.relative_to(self.out).as_posix() for p in self.out.rglob("*") if p.is_file()}
        self.assertFalse(shipped & g.FORBIDDEN_PATHS)
        self.assertFalse([s for s in shipped if s.startswith(g.FORBIDDEN_DIRS)])
        for f in ("NOTICE.md", "README.md", "PREREGISTRATION_COMMITS.txt",
                  "scripts/sources.lock.json", "results/confirmatory/natural_world_period/period_tests.csv"):
            self.assertIn(f, shipped)

    def test_no_git_history(self):
        self.assertFalse((self.out / ".git").exists())


class GuardDetectsViolations(unittest.TestCase):
    def setUp(self):
        self.tree = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tree)

    def _write_csv(self, rel, header, row):
        p = self.tree / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([header, row])

    def test_clean_tree(self):
        self._write_csv("results/x.csv", ["surah", "ayah", "estimate"], [1, 1, 0.5])
        self.assertEqual(g.check_tree(self.tree), [])

    def test_forbidden_path(self):
        self._write_csv("data/processed/atlas/edition_token_discrepancies.csv", ["a"], [1])
        self.assertTrue(any("forbidden path" in p for p in g.check_tree(self.tree)))

    def test_forbidden_column(self):
        self._write_csv("data/renamed.csv", ["lemma", "gloss_A"], ["x", "y"])
        self.assertTrue(any("forbidden column" in p for p in g.check_tree(self.tree)))

    def test_renamed_copy_of_forbidden_file(self):
        src = ROOT / "data/reference/binomial_pair_relations_v2_clean_input.csv"
        if not src.exists():
            self.skipTest("forbidden file not present locally")
        shutil.copyfile(src, self.tree / "innocent.bin")
        self.assertTrue(any("copy of forbidden file" in p for p in g.check_tree(self.tree)))

    def test_tafsir_text_detected(self):
        src = ROOT / "data/processed/world/tafsir_entries.csv"
        if not src.exists():
            self.skipTest("local tafsir table not present")
        with src.open(encoding="utf-8") as f:
            text = " ".join(r["text"] for _, r in zip(range(400), csv.DictReader(f)))
        words = g._words(text)[:1500]   # long enough to cover at least one sampled window
        (self.tree / "notes.md").write_text("Quoted: " + " ".join(words), encoding="utf-8")
        self.assertTrue(any("tafsir text" in p for p in g.check_tree(self.tree)))


if __name__ == "__main__":
    unittest.main()
