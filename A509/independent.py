from ledger import *
import ast
from swe_constants import TestStatus
program=ast.parse(Path('eval.py').read_text())
def up(nodes,src):
 exec(compile(ast.Module(body=nodes,type_ignores=[]),src,'exec'),globals())
up([n for n in ast.parse(Path('log_parsers.py').read_text()).body if getattr(n,'name','')=='parse_log_pytest'],'log_parsers.py')
up([n for n in program.body if getattr(n,'name','')=='_normalize_test_name' or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='_TIMING_NORMALIZE_RES')],'eval.py')
f=next(n for n in program.body if getattr(n,'name','')=='evaluate_instance')
ix=next(i for i,n in enumerate(f.body) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='parsed')
graded=compile(ast.Module(body=f.body[ix:-1],type_ignores=[]),'eval.py','exec')
def official(q,txt):
 env=dict(globals(),parser=parse_log_pytest,output=txt,spec=q,instance_id=q['instance_id'],log_path=Path('raw'),exit_code=0)
 exec(graded,env)
 return int(env['result']['passed_match'])
N=0;result=[]
history={(t['task'],t['test']):t['tag'] for t in csv.DictReader(open('hist.csv')) if t['v']=='old'}
for row in csv.DictReader(open('ledger.csv')):
 if row['version']!='old' or row['valid']!='True':continue
 n=row['task'];p=snapshot('old',n,row['arm'],int(row['rep']));txt=p.with_suffix('.log').read_text()
 i=next(i for i in frame if idn(i)==n);q=rec(i,'old');o=official(q,txt);assert o==int(row['score']),p;N+=1
 if row['arm']!='P':continue
 m=json.loads(row['missing_F']);pre=[t for t in q[audit.F] if history[i,t]=='introduced_before']
 revised={**q,audit.F:[t for t in q[audit.F] if t not in pre]}
 def rename(q):return audit.grade(q,txt,'v21')['score']
 result.append(dict(task=i,rep=row['rep'],old=o,pre=len(pre),removed_missing=len(set(pre)&set(m)),old_minus_pre=official(revised,txt),v21_on_old=rename(q),v21_minus_pre=rename(revised),only_missing_F=not json.loads(row['missing_P']) and not json.loads(row['extra']),every_single_readd_blocks=bool(pre) and all(not official({**revised,audit.F:revised[audit.F]+[t]},txt) for t in pre)))
save('counterfactual.csv',result)
print('V2 official checks',N)
