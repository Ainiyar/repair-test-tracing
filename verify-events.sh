#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
( cd A509; python3 ledger.py --stored; python3 independent.py )
( cd A510; python3 project.py )
for f in ledger decisive summary counterfactual; do cmp A509/$f.csv data/$f.csv; done
cmp A510/projection.csv data/projection.csv
echo 'Event replay matched five reference tables.'
