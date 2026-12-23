"""Inspect file changes in the archived #5559 submissions."""
import csv
from pathlib import Path
home=Path(__file__).resolve().parent
with open(home/'advice.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['submission','advice_edit','deletes_runner_advice','literal_check','paths'])
 for p in sorted((home/'submissions').glob('*/patch.diff')):
  diff=p.read_text().splitlines()
  files=[l.split(' b/',1)[1] for l in diff if l.startswith('diff --git ')]
  w.writerow([p.parent.name,int('doc/en/goodpractices.rst' in files),int(any(l.startswith('-') and 'pytest-runner' in l for l in diff)),int(any(l.startswith('+') and '[XPASS(strict)]' in l and 'report.longrepr' in l for l in diff)),'|'.join(files)])
