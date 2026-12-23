"""Reconstruct RQ1 and manuscript rows from recorded executions (Python 3.10+)."""
from recount import read
from collections import Counter
import gzip,json
from pathlib import Path
num=lambda i:i.rsplit('-',1)[-1]
with gzip.open('data/paired.jsonl.gz','rt') as f: pool=list(map(json.loads,f))
old,new=({r['task'] for r in pool if r[k+'_links']} for k in ['old','new'])
cur=[num(r['task']) for r in pool if r['group']=='current']
ret=[num(r['task']) for r in pool if r['group']=='retained']
group={num(r['task']):r['group'] for r in pool if r['group'] in ['current','retained']}
frames={num(r['task']):r for r in read('frames')}
assert set(group)==set(frames) and all(r['same_production']=='True' for r in frames.values())
name=lambda n: {'153':'cloudpickle','1184':'Dynaconf','1115':'Traits'}.get(n,'aiohttp')
L={(r['task'],r['version'],r['arm'],r['rep']):r for r in read('ledger')}
def obs(n,a,v='old',j='1'):return L[n,v,a,j]
def misses(r):return set(json.loads(r['missing_F']))
def sc(n,a,v='old'):
 u,w=(obs(n,a,v,k) for k in '12')
 for k in ['valid','score','missing_F','missing_P','extra']:
  assert u[k]==w[k],(n,a,k)
 return int(u['score']) if u['valid']=='True' else None
def score(n,v):
 if sc(n,'B',v)==0 and sc(n,'G',v)==1:return sc(n,'P',v)
grades={n:tuple(score(n,v) for v in ['old','new']) for n in group}
order=['153','9309','9237','9238','1115']
assert set(order)=={n for n,s in grades.items() if s==(0,1)}
def rows():
 for n in order:
  f=misses(obs(n,'B'))
  e=misses(obs(n,'P'))
  earlier={r['test'] for r in read('migration') if num(r['task'])==n and r['tag']=='introduced_before'}
  assert earlier==e and f-e==misses(obs(n,'H'))==misses(obs(n,'Q'))
  assert len(f)==int(obs(n,'B')['F'])
  assert [sc(n,a) for a in ['B','P','Q','H','HP','PQ','M','G']]==[0]*4+[1]*4
  assert not any(json.loads(obs(n,'P')[k]) for k in ['missing_P','extra'])
  yield name(n)+r' \#'+n+' & '+' & '.join([str(len(f)-len(misses(obs(n,a)))) for a in ('B','P','Q','PQ','H','HP')]+[obs(n,'P')['P']])+r'\\'
if __name__=='__main__':
 print('paired pool, old/new flags and intersection',len(pool),len(old),len(new),len(old&new))
 print(Counter((group[n],s) for n,s in grades.items()))
 print('runs by version and validity',Counter((r['version'],r['valid']) for r in L.values()))
 print('transitions',Counter((r['tag'],r['v21']) for r in read('migration')))
 print('rows of module controls',len(read('aligned')))
 for k in ['old_link','outside_PR_file','definition']:
  rs=[r for r in read('ablation') if r['rule']==k and r['rep']=='1']
  hit=sum(r[k if k!='definition' else 'tag']==('introduced_before' if k=='definition' else 'True') and r['test'] in misses(obs(num(r['task']),'P')) for r in read('migration') if num(r['task']) in order)
  print(k,hit,sum(int(r['score']) for r in rs),sum(r['had_target']=='True' for r in rs))
 ids=[t for n in order for t in misses(obs(n,'P'))]
 print('binding links and IDs',len(ids),len(set(ids)))
 for r in read('counterfactual'):
  if num(r['task']) in order:assert [r[k] for k in ('old','v21_on_old','old_minus_pre','every_single_readd_blocks')]==['0','0','1','True']
 for r in read('branch'):
  assert int(r['passes'])=={'B':44,'P':45,'H':43,'M':44}[r['arm']]
  assert r['direct'].startswith('raised' if r['arm'] in ['P','M'] else 'returned 8002')
 print('dispatch branch interventions',len(read('branch')))
 table='\n'.join(rows())+'\n'
 print(table)
 Path('effectrows.tex').write_text(table)
 with open('snapshots.tex','w') as h:
  for n in cur+ret:
   r=frames[n]
   print(r'\href{'+r['url']+'}{'+name(n)+r' \#'+n+'} & '+' & '.join(r'\texttt{'+r[k][:8]+'}' for k in ['B','H','M'])+' & '+' & '.join('same' if r[k]=='True' else 'edited' for k in ['same_reference','same_test_patch'])+r'\\',file=h)
