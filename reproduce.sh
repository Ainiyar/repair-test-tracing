#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
unset PYTHONOPTIMIZE
sha256sum --quiet -c SHA256SUMS
bash verify-events.sh
python3 A509/tool/test_audit.py
python3 A510/test_mask.py
for f in screen recount releases checks; do python3 "$f.py"; done > observed.txt
cmp results.txt observed.txt
python3 figures.py
test "$(find . -maxdepth 1 -name '*.pdf' | wc -l)" -eq 11
for f in *.svg; do test -s "${f%.svg}.pdf"; done
echo 'Numerical output matched. Plots rebuilt.'
