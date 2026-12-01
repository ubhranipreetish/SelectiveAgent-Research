#!/bin/sh
set -eu
python3 --version
for suite in evaluation leakage unit integration; do
    printf '\n%s\n' "$suite"
    PYTHONPATH=src:experiments/pilot python3 -B -m unittest discover -s "tests/$suite" -q
done
PYTHONPATH=src python3 -B -m selectiveagent.experiments.phase_ii_probe capacity "${TMPDIR:-/tmp}" | cmp - analysis/tables/phase-ii-capacity.json
python3 -B analysis/scripts/verify_phase_iii_pairs.py | cmp - analysis/tables/phase-iii-paired-summary.json
PYTHONPATH=src python3 -B analysis/scripts/phase_ii_design_capacity.py | cmp - analysis/tables/phase-ii-design-capacity.json
shasum -a 256 -c release/figures.sha256
python3 -B analysis/scripts/sealed_figures.py
shasum -a 256 -c release/figures.sha256
