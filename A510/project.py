"""Hold logs fixed and compare list-only vs symmetric masking. Run beside A509/."""
from pathlib import Path
import sys,os,csv,json
from collections import Counter
home=Path(__file__).resolve().parent
os.chdir(home.parent/'A509')
sys.path.insert(0,os.getcwd())
# Use the archived evaluator adapter without changing any source tables.
exec(Path('independent.py').read_text().split('N=0;result=')[0])
def project(spec,txt,mask):
    # Mask exactly the named observations. Leave all other extras and K in place.
    env=dict(globals(),parser=lambda out:{k:v for k,v in parse_log_pytest(out).items() if _normalize_test_name(k) not in mask},
             output=txt,spec=spec,instance_id=spec['instance_id'],log_path=Path('raw'),exit_code=0)
    exec(graded,env)
    return int(env['result']['passed_match'])
def run(q,txt,A):
    f,k=q[audit.F],q[audit.P]
    assert len(set(map(audit.norm,f+k)))==len(f+k)
    assert not set(k)&A and set(f)-A
    new={**q,audit.F:[t for t in f if t not in A]}
    return official(q,txt),official(new,txt),project(new,txt,set(map(audit.norm,A)))
tags={(t['task'],t['test']):t['tag'] for t in csv.DictReader(open('hist.csv')) if t['v']=='old'}
sys.path.insert(0,str(home))
import score_mask
records=[]
for i in frame:
    n=idn(i);q=rec(i,'old')
    A={t for t in q[audit.F] if tags[i,t]=='introduced_before'}
    # Use the predeclared B and G controls and both releases for the paired sample.
    idx={(r['version'],r['arm'],r['rep']):r for r in csv.DictReader(open('ledger.csv')) if r['task']==n}
    if not all(idx[v,a,u]['valid']=='True' and (a=='P' or idx[v,a,u]['score']==str(int(a=='G'))) for a in 'BGP' for u in '12' for v in ('old','new')):continue
    for a in ['B','P','G','Q','PQ','H','HP','M']:
        if ('old',a,'1') not in idx:continue
        for r in [1,2]:
            path=snapshot('old',n,a,r).with_suffix('.log')
            txt=path.read_text()
            original,one,both=run(q,txt,A)
            check=score_mask.compare(q,txt,A)
            assert (original,one,both)==tuple(check[k] for k in ("original","list_only","symmetric"))
            assert original==int(idx['old',a,str(r)]['score'])
            records.append(dict(task=i,arm=a,rep=r,masked=len(A),original=original,list_only=one,symmetric=both))
for r in csv.DictReader(open(home/'branch.csv')):
    q=rec('cloudpipe__cloudpickle-153','old')
    log=(home/'branch-logs'/(r['arm']+'-'+r['repeat']+'.txt')).read_text()
    assert official(q,log)==int(r['score'])
print('statement logs, archived grader: 8')
save(home/'projection.csv',records)
for k in [True,False]:
 print('mask nonempty',k,Counter((r['arm'],r['original'],r['list_only'],r['symmetric']) for r in records if bool(r['masked'])==k and r['rep']==1))
print(len(records))
