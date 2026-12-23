"""From the archived logs and source modules to a row per recovery requirement."""
from pathlib import Path
import ast, csv, difflib, json, functools
from collections import Counter
home=Path(__file__).resolve().parent
a=home.parent/'A509'
load=lambda p:json.loads(p.read_bytes())
read=lambda f:list(csv.DictReader(f.open()))
def write(name,rows):
 with (home/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader();w.writerows(rows)
@functools.lru_cache(None)
def module(sha,f):
 p=home/'modules'/sha/f
 src=p.read_bytes()
 d={}
 def visit(body,pre):
  for x in body:
   if isinstance(x,ast.ClassDef):visit(x.body,pre+x.name+'::')
   if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):
    k=pre+x.name
    assert k not in d
    d[k]=ast.dump(x),min([x.lineno]+[y.lineno for y in x.decorator_list]),x.end_lineno
 visit(ast.parse(src).body,'')
 return src.splitlines(),d
@functools.lru_cache(None)
def lines(h,m,f):
 return {x for op,_,_,j,k in difflib.SequenceMatcher(None,module(h,f)[0],module(m,f)[0],autojunk=False).get_opcodes() if op!='equal' for x in range(j+1,k+1)}
def passes(path):
 status={}
 for l in path.read_text(errors='replace').splitlines():
  if l.startswith(('FAILED ','PASSED ','ERROR ','SKIPPED ')):
   z,t,*_=l.split()
   status[t]=z
 assert status
 return {t for t,v in status.items() if v=='PASSED'}
data=[];meta=[]
for r in map(json.loads,(a/'manifest.jsonl').open()):
 if r['version']!='v2':continue
 q=load(a/r['row']);task=q['instance_id'].lower();n=task.rsplit('-',1)[-1]
 new=load(a/'new'/(task+'.json'))
 assert q['interface']==new['interface']
 text=lambda x:x['problem_statement'].replace('\r\n','\n').strip()
 meta.append(dict(task=task,same_after_trim=int(text(q)==text(new)),same_interface=1,label=q['meta']['llm_metadata']['code']))
 b,h,m=[load(a/'history'/(n+'.json'))[k] for k in 'BHM']
 H=[passes(a/f) for rc,f in r['arms']['H'] if rc in (0,1)]
 assert len(H)==2
 F=set(q['FAIL_TO_PASS'])
 assert H[0]&F==H[1]&F
 for t in sorted(F):
  f,_,k=t.partition('::');k=k.partition('[')[0]
  x,y,z=[module(sha,f)[1].get(k) for sha in (b,h,m)]
  assert z
  early=x is None and y is not None and y[0]==z[0]
  unchanged=not (set(range(z[1],z[2]+1)) & lines(h,m,f))
  data.append(dict(task=task,test=t,parent=int(t in H[0]),no_landing_lines=int(unchanged),earlier=int(early)))
# Join outcomes only after the three selectors have run.
L=read(a/'ledger.csv')
s=read(a/'summary.csv')
for x in data:
 i=x['task'];n=i.split('-')[-1]
 pair=[v for v in s if v['task']==i]
 valid=len(pair)==2 and all((v['B'],v['G'])==('0','1') and v['P']!='?' for v in pair)
 x['group']='open' if not valid else 'gain' if len({v['P'] for v in pair})==2 else 'stable'
 vals=[x['test'] in json.loads(v['missing_F']) for v in L if v['task']==n and v['arm']=='P' and v['version']=='old']
 assert not valid or len(vals)==2 and vals[0]==vals[1]
 x['miss']=int(vals[0]) if valid else ''
 if valid:assert x['parent']==x['earlier']==x['miss']
for i in sorted(set(x['task'] for x in data)):
 rows=[x for x in data if x['task']==i]
 print(i,rows[0]['group'],len(rows),*[sum(x[k] for x in rows) for k in ['parent','no_landing_lines','earlier']])
print('prompt matches',sum(x['same_after_trim'] for x in meta))
print('stable over-selection',[x['test'] for x in data if x['group']=='stable' and x['no_landing_lines']])
write('selectors.csv',data);write('fields.csv',meta)
q=load(a/'old/cloudpipe__cloudpickle-153.json')
F,K=set(q['FAIL_TO_PASS']),set(q['PASS_TO_PASS'])
A={x['test'] for x in data if x['task'].endswith('-153') and x['earlier']}
assert len(A)==1
out=[]
for p in sorted((home.parent/'A510/branch-logs').glob('M-*.txt')):
 S=passes(p)
 assert F|K==S|A and not S&A
 out.append(dict(log=p.name,masked=int(S-A==(F-A)|K),preserved=int(S==(F-A)|(K|A))))
assert len(out)==2 and all(v['masked']==1 and v['preserved']==0 for v in out)
print('landing with dispatch removed',out)
write('protection.csv',out)
