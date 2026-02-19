#!/usr/bin/env bash
set -euo pipefail

python -m frontier_evals run --model dummy --out out/run.json --html out/report.html
python -m frontier_evals compare --a out/run.json --b out/run.json --html out/compare.html
