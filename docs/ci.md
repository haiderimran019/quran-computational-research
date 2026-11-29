# Continuous integration

Status: infrastructure (not an analysis, nothing here is pre-registered or a finding). It serves all of Q1-Q9 indirectly: it keeps the reproducibility checks running on every change.

## What runs

Workflow: `.github/workflows/tests.yml`. It runs on every push and pull request.

1. Check out the repository.
2. Set up Python 3.12 with the pip cache (keyed on `requirements.txt`).
3. `python -m pip install -r requirements.txt`.
4. `python -m unittest discover -s tests`.

The job has read-only permissions and a 30 minute timeout.

Measured on a fresh clean clone of the `scout-builds` branch on a laptop (as of commit 2d5c995): 208 tests, about 48 seconds, 11 skipped. The count grows as builds add tests, so treat it as a rough size, not a contract. A GitHub runner also has to install the packages (numba, umap-learn, scipy), so expect a few minutes in total. The YAML was reviewed by hand (PyYAML is not installed in the project environment).

## Tests that skip in CI

A clean clone does not contain git-ignored files. These tests skip with a clear message instead of failing:

- `tests/test_world.py`: the `TestNatureIndex` tests that read word matches need `data/processed/world/nature_word_matches.csv`, and the `TestTafsirLayer` tests that read entries need `tafsir_entries.csv` (third-party glosses and tafsir, not redistributed). The other tests in those classes use only tracked files (`nature_lexicon_coverage.csv`, `ayah_nature_domains.csv`, `tafsir_works.csv`) and run in CI.
- `tests/test_world.py`: `test_pointers_resolve_to_one_report` needs the `data/raw/github/` clone.
- `tests/test_ml_scout.py`: `test_map_exists` needs the git-ignored `results/exploratory/ml_scout/embedding_map.html`.
- `tests/test_review_sheets.py`: `test_force_overwrites` needs `nature_word_matches.csv`.

`tests/test_feature_catalog.py` is relaxed, not skipped. Catalogued files may be missing only if git ignores them (checked with `git check-ignore`). Every file that is present must still be catalogued, and none may be missing from the catalog. With a full local checkout the original strict equality still applies.

Tests that need `data/restricted/` must use `skipTest` when the file is absent. New tests should follow the same rule.

## Needs human review

- The first real run on GitHub has not happened (nothing was pushed). Check install time and that the Python 3.12 wheels for numpy 2.5.5, pandas 3.1.1 and umap-learn 0.6.0 resolve on `ubuntu-latest`.
- `test_feature_catalog` fails locally whenever new output CSVs exist that the catalog does not list yet. Regenerate the catalog after adding outputs.

## The failing Vercel check

The failing Vercel check on the GitHub repository is unrelated to this project. There is no web app. The check comes from the Vercel GitHub App.

To remove it, do one of these:

- In Vercel: Project, Settings, Git, Disconnect (or delete the project).
- On GitHub: Settings, Applications, Installed GitHub Apps, Vercel, Configure, then remove this repository from repository access.
