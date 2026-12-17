"""Build the paper release as a folder with no git history (docs/public_release_plan.md, section 8).

Copies an explicit allowlist from the private repository, writes NOTICE.md, the release README
and the pre-registration commit record, then runs the release guard on the result. Nothing is
uploaded. Third-party sources that are not shipped are listed in scripts/sources.lock.json.

Usage: python scripts/build_release_export.py OUT_DIR
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.release_guard import check_tree  # noqa: E402

# ---------------------------------------------------------------- what is shipped
CODE = [
    "src/atlas/__init__.py", "src/atlas/common.py",
    "src/build_master_word_dataset.py", "src/build_morphology_dataset.py",
    "src/build_natural_world_mentions.py", "src/build_surah_revelation.py",
    "src/confirmatory/__init__.py", "src/confirmatory/natural_world_period.py",
    "src/exploratory/__init__.py", "src/exploratory/closing_formulas.py",
    "src/exploratory/ml_scout_lexicon_gaps.py", "src/exploratory/nature_questions.py",
    "src/exploratory/oath_detector.py", "src/exploratory/period_second_classification.py",
    "src/exploratory/verb_aspect.py",
    "src/report/__init__.py", "src/report/period_report_figures.py",
    "scripts/__init__.py", "scripts/fetch_sources.py", "scripts/sources.lock.json",
    "scripts/release_guard.py", "scripts/release_guard_fingerprints.json", "scripts/reproduce_paper.sh",
    "requirements.txt",
]
TESTS = [
    "tests/test_natural_world_period.py", "tests/test_period_second_classification.py",
    "tests/test_release_guard.py",
]
DATA = [
    # Tanzil: verbatim, with its notice inside the file (redistribution allowed with notice and link)
    "data/raw/quran-uthmani.txt",
    "data/raw/tanzil_metadata/quran-data.xml",           # CC BY 3.0
    # Project's own work
    "data/reference/nature_science_lexicon_v1.csv",
    "data/reference/gloss_review_label_map.csv",
    "docs/review/gloss_disambiguation_review.csv",       # own options/labels + Tanzil verse text
    "results/exploratory/oaths/oath_series_human_decisions.csv",
    # Structural facts only (counts, juz/page numbers, agreement flags); no text
    "data/processed/atlas/ayah_structure.csv",
    "data/processed/atlas/ayah_structure.manifest.json",
]
RESULTS = [
    "results/confirmatory/natural_world_period/period_tests.csv",
    "results/confirmatory/natural_world_period/period_tests.manifest.json",
    "results/confirmatory/natural_world_period/period_sensitivity.csv",
    "results/confirmatory/natural_world_period/period_sensitivity.manifest.json",
    # development run on scrambled labels (evidence that the code was tested blind)
    "results/confirmatory/natural_world_period_scrambled/period_tests.csv",
    "results/confirmatory/natural_world_period_scrambled/period_tests.manifest.json",
    "results/confirmatory/natural_world_period_scrambled/period_sensitivity.csv",
    "results/confirmatory/natural_world_period_scrambled/period_sensitivity.manifest.json",
    "results/exploratory/period_second_classification/noldeke_primary.csv",
    "results/exploratory/period_second_classification/noldeke_primary.manifest.json",
]
DOCS = [
    "docs/natural_world_preregistration.md",
    "docs/paper/second_classification_check.md",
    "docs/paper/statistics_notes.md",
    "docs/revelation_sources.md",
    "docs/report/nature_makki_madani.md",
    "docs/report/figures/fig1_confirmed_results.png",
    "docs/report/figures/fig2_robustness.png",
    "docs/report/figures/fig3_raw_shares.png",
]
SHIP = CODE + TESTS + DATA + RESULTS + DOCS

# Commits whose record proves the order of events (pre-registration, code, run)
PREREG_COMMITS = ["27d0879", "a7d8bfc", "f6897f8", "621c017", "d06c996"]

NOTICE = """# NOTICE: third-party sources

| Source | Shipped? | Licence / terms | Attribution |
|---|---|---|---|
| Tanzil Quran Text (Uthmani, v1.1), `data/raw/quran-uthmani.txt` | yes, verbatim | Tanzil terms: verbatim copies with this notice; link to tanzil.net | Tanzil Project, https://tanzil.net |
| Tanzil metadata, `data/raw/tanzil_metadata/quran-data.xml` | yes, verbatim | CC BY 3.0 | (C) 2008-2009 Tanzil.info |
| Tanzil, Revelation Order page | no (fetch script) | none stated | Tanzil Project, citing al-Zanjani |
| Quranic Arabic Corpus morphology v0.4 | no (manual download) | QAC terms in file header | Kais Dukes, http://corpus.quran.com |
| Wikipedia, List of chapters in the Quran, rev. 1385978971 | no (fetch script) | CC BY-SA 4.0 | Wikipedia contributors |

Files derived from the Tanzil text or the Quranic Arabic Corpus, rebuilt locally by
`scripts/reproduce_paper.sh`, contain material derived from those sources:

> Tanzil Quran Text, Copyright (C) 2007-2026 Tanzil Project. https://tanzil.net
> Quranic Arabic Corpus, Copyright (C) 2011 Kais Dukes. http://corpus.quran.com

`data/processed/atlas/ayah_structure.csv` holds structural facts (verse counts, juz and page
numbers, cross-source agreement flags) derived from Tanzil metadata and compared with two other
public datasets; it contains no text from them.
"""

README = """# Release: nature in Makki and Madani surahs (paper code and data)

This folder reproduces the results of the paper "From Argument to Instruction". It has no git
history; the order of the pre-registration events is recorded in `PREREGISTRATION_COMMITS.txt`,
copied from the private repository.

## Reproduce

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/fetch_sources.py   # downloads two files; QAC needs a manual download
bash scripts/reproduce_paper.sh
```

`reproduce_paper.sh` rebuilds every derived table, checks that the inputs of the frozen
analysis match the hashes in `docs/natural_world_preregistration.md`, reruns the confirmatory
and robustness analyses, and compares the outputs byte for byte with the shipped results.

## Contents

* `src/`: the builders and analyses used by the paper (nothing else).
* `data/`: Tanzil text and metadata (verbatim), the project's nature lexicon and label files.
* `results/`: the shipped outputs of the single pre-registered run and the exploratory check.
* `docs/`: the frozen pre-registration, the statistics notes and the report.

See `NOTICE.md` for third-party sources and licences.
"""


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          text=True).stdout


def build(out: Path) -> list[str]:
    if out.exists():
        raise SystemExit(f"{out} exists; remove it first")
    for rel in SHIP:
        src = ROOT / rel
        if not src.exists():
            raise SystemExit(f"missing: {rel}")
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    (out / "NOTICE.md").write_text(NOTICE, encoding="utf-8")
    (out / "README.md").write_text(README, encoding="utf-8")
    log = git("show", "-s", "--format=%H%n%ci%n%s%n", *PREREG_COMMITS)
    (out / "PREREGISTRATION_COMMITS.txt").write_text(
        "Commits from the private repository (hash, committer date, subject), in order:\n"
        "D9 spec, pre-registration draft, freeze, code on scrambled labels, real run.\n"
        "Git dates are recorded by the author's own tools and are not independent proof.\n\n"
        + log, encoding="utf-8")
    problems = check_tree(out)
    if problems:
        raise SystemExit("release guard failed:\n" + "\n".join(problems))
    return SHIP


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1]).resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("write the export outside the repository")
    files = build(out)
    print(f"export written to {out}: {len(files) + 3} files; release guard passed")


if __name__ == "__main__":
    main()
