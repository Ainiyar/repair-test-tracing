"""Score one SWE-rebench V2 pytest log with an explicit review mask.
Place next to A509 tool's audit.py and grade21.py. Never executes project code.
"""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'A509'/'tool'))
import audit

def compare(row,text,ids):
    f,k=row[audit.F],row[audit.P]
    norm=audit.norm
    expected=set(map(norm,f+k))
    if len(expected)!=len(f+k):raise ValueError("ambiguous expected IDs")
    if not set(ids)<set(f):raise ValueError("mask must be a proper subset of recovery IDs")
    original=audit.grade(row,text,'v2')
    if not original['observed']:raise ValueError("no events")
    smaller={**row,audit.F:[t for t in f if t not in ids]}
    one=audit.grade(smaller,text,'v2')
    masked=set(map(norm,ids))
    # Identity: projecting removes only masked extras from the smaller-list comparison.
    extras=[t for t in one['extra'] if norm(t) not in masked]
    return dict(original=original['score'],list_only=one['score'],
                symmetric=int(not(one['missing_F'] or one['missing_P'] or extras)),
                missing_F=one['missing_F'],missing_K=one['missing_P'],unrelated_extras=extras)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['row','log','mask']:p.add_argument(k,type=Path)
    x=p.parse_args()
    print(json.dumps(compare(json.loads(x.row.read_text()),x.log.read_text(),json.loads(x.mask.read_text())),indent=2))
