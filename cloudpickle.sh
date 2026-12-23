#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
test -x A509/py37/bin/python3.7 && test -d A509/cp37 || { echo 'Follow LIVE.md first'; exit 1; }
mkdir -p A509/tmp A509/more
( cd A510; python3 -B reproduce.py; python3 -B branch.py )
cmp data/issue.csv A510/issue.csv
cmp data/branch.csv A510/branch.csv
echo 'All 16 probe and eight intervention records matched.'
