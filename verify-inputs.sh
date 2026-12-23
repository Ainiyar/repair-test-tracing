#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
python3 -B A511/fetch.py
bash verify-events.sh
python3 -B A511/baselines.py
python3 -B A511/advice.py
for f in advice protection fields selectors; do cmp A511/$f.csv data/$f.csv; done
echo 'All four input-based tables matched.'
