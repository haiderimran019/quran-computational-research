#!/usr/bin/env bash
# Rebuild every derived table the paper needs, rerun the frozen analysis and the exploratory
# check, and compare the outputs byte for byte with the shipped results.
# Requires the fetched sources (python scripts/fetch_sources.py --check must pass).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python}"

"$PY" scripts/fetch_sources.py --check

SHIPPED="$(mktemp -d)"
trap 'rm -rf "$SHIPPED"' EXIT
cp -R results "$SHIPPED/"

"$PY" -m src.build_master_word_dataset
"$PY" -m src.build_morphology_dataset
"$PY" -m src.build_natural_world_mentions
"$PY" -m src.exploratory.oath_detector
"$PY" -m src.build_surah_revelation
"$PY" -m src.confirmatory.natural_world_period --real
"$PY" -m src.exploratory.period_second_classification

status=0
for f in results/confirmatory/natural_world_period/period_tests.csv \
         results/confirmatory/natural_world_period/period_sensitivity.csv \
         results/exploratory/period_second_classification/noldeke_primary.csv; do
  if cmp -s "$f" "$SHIPPED/$f"; then echo "IDENTICAL $f"; else echo "DIFFERENT $f"; status=1; fi
done
exit $status
