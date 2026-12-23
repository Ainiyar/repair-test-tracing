from info import *
import csv,sys,collections
sys.path.insert(0,'tool')
import audit
def save(name,rows):
 with open(name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
  for r in rows:w.writerow({k:json.dumps(x) if isinstance(x,(list,dict)) else x for k,x in r.items()})
def snapshot(v,n,a,r):
 p=Path('logs' if v=='new' else 'oldlog')/f'{n}-{a}-{r}.json'
 if n=='8566' and (Path('ref'+v)/p.name).exists() and ((r==1 and a in ['H','HP','M']) or (r==2 and a in ['B','G','P'])):p=Path('ref'+v)/p.name
 return p
if __name__=='__main__':
 records=[];hist=[];critical=[];summ=[];debug=[]
 for i in frame:
  n=idn(i);h=json.load(open('history/'+n+'.json'))
  for v,sc in [('old','v2'),('new','v21')]:
   q=rec(i,v)
   if "--stored" in sys.argv:
    di={r["test"]:r["tag"] for r in csv.DictReader(open("hist.csv")) if r["v"]==v and r["task"]==i}
   else:di={row['test']:row['history'] for row in audit.history(q,*[Path('src')/h[z] for z in 'BHM'])}
   hist.extend(dict(v=v,task=i,kind='F' if t in q[audit.F] else 'P',test=t,tag=tag) for t,tag in di.items())
   base=Path('logs' if v=='new' else 'oldlog')
   arms=sorted({p.name.split('-')[1] for p in base.glob(n+'-*.json')}|set('B G P H HP M'.split()))
   summary={'task':n,'version':v};D={}
   for a in arms:
    obs=[]
    for r in [1,2]:
     p=snapshot(v,n,a,r)
     if not p.exists():continue
     m=json.load(p.open());txt=p.with_suffix('.log').read_text(errors='replace') if 'rc' in m else ''
     g=audit.grade(q,txt,sc)
     valid=m.get('rc') in [0,1] and g['observed']>0
     row=dict(task=n,version=v,arm=a,rep=r,rc=m.get('rc','error'),valid=valid,F=len(q[audit.F]),P=len(q[audit.P]),**g)
     records.append(row);obs.append(row)
    def status(z):
     return [z['score'],z['missing_F'],z['missing_P'],z['extra']] if z['valid'] else ['?']
    if len(obs)<2:summary[a]='-'
    elif status(obs[0])!=status(obs[1]):summary[a]='!';debug.append((n,v,a,str(status(obs[0]))[:130],str(status(obs[1]))[:130]))
    else:summary[a]=str(status(obs[0])[0]);D[a]=obs[0]
   s=' '.join(a+summary.get(a,'-') for a in ['B','G','P','H','HP','M','Q','PQ'] if a in summary)
   print(n,v,s,' '.join(k+v for k,v in summary.items() if k not in 'task version B G P H HP M Q PQ'.split()))
   summ.append(dict(task=i,group=frame[i]['group'],version=v,**{a:summary.get(a,'') for a in 'B G P H HP M Q PQ prevGold newGold'.split()}))
   if 'P' in D and D['P']['valid']:
    for k in ('missing_F','missing_P'):
     for t in D['P'][k]:
      critical.append(dict(task=i,version=v,kind=k,test=t,tag=di.get(t),newF=t in rec(i)[audit.F],newP=t in rec(i)[audit.P],Qpass=('Q' in D and D['Q']['valid'] and t not in D['Q'][k]),Hpass=('H' in D and D['H']['valid'] and t not in D['H'][k])))
 if '--stored' not in sys.argv:save('hist.csv',hist)
 print('unstable',debug[:6])
 save('ledger.csv',records);save('decisive.csv',critical);save('summary.csv',summ)
 print('affected',collections.Counter((r['task'],r['tag']) for r in critical))
