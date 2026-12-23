"""Recompute paper contrasts from the compact observation tables. Python >=3.10."""
import csv,random,statistics,json
from collections import defaultdict,Counter
from pathlib import Path
mean=statistics.mean
def read(name):
    with open('data/'+name+'.csv',encoding='utf-8') as f:return list(csv.DictReader(f))
def pairs():
    return [r for r in read('paired-transfer') if r['rule']=='subset' and r['restrict_touched']=='0']
def project(rows):
    d=defaultdict(list)
    for r in rows:
        f,a,u,b=[int(r[k]) for k in ('flagged','gone_flagged','other','gone_other')]
        d[r['repo']].append((a/f,b/u,(a+b)/(f+u),a,f*(a+b)/(f+u),f,u))
    return {k:(len(t),*[mean(y) for y in list(zip(*t))[:3]],*[sum(y) for y in list(zip(*t))[3:]]) for k,t in d.items()}
def transfer(rows):
    d=project(rows)
    print('tasks, projects',len(rows),len(d))
    v=list(d.values())
    print('project averages flagged, others, random',*[round(100*mean(t[i] for t in v),4) for i in [1,2,3]])
    for j in [2,3]:
        g=[100*(t[1]-t[j]) for t in v]
        rng=random.Random(507)
        b=sorted(mean(rng.choices(g,k=len(g))) for _ in range(5000))
        print('gap pp, percentile endpoints, sign',mean(g),b[124],b[4874],Counter((i>0)-(i<0) for i in g))
    print('pooled disappeared/total in two groups',*[sum(int(r[k]) for r in rows) for k in ['gone_flagged','flagged','gone_other','other']])
    print('actual, expected, slots',*[sum(t[j] for t in v) for j in [4,5,6]])
    print('largest by slots',sorted(d.items(),key=lambda x:-x[1][6])[:2])
if __name__=='__main__':
    T=json.load(open('study.json'))['tests']
    J=[r for r in T if all(r[k]['status']!='unknown' for k in ['native','ref'])]
    for s in [J,[r for r in J if all(r[k]['complete'] for k in ['native','ref'])]]:
        for k in ['ref','native']:
            ids={(r['p'],r['n'],u) for r in s for u in r[k]['links']}
            print(k,len(s),len({x[:2] for x in ids}),len({(p,u) for p,n,u in ids}),len(ids))
    for k in ('A','C','C-minus-extra-F','A-plus-extra-F'):
        print(k,Counter((r['profile'],r['status']) for r in read('grades') if r['list']==k and r['outcome']=='patch' and r['completeC']=='True'))
    for n in ['776','775','443','53','5189','2401','1782']:
        ids=[r for r in read('requirements') if r['task']==n]
        print(n,Counter(tuple(r[i] for i in ['B','B_PR','H','H_PR','landing','full_patch']) for r in ids))
    print('V2',[(r['cond'],r['passed_match']) for r in read('recounts')])
    print('V2.1',[(r['task'],r['arm'],int(r['Fpass'])+int(r['Ppass'])) for r in read('check21') if r['task'] in ['775','776','53']])
    print('archives',Counter((r['original'],r['scoped']) for r in read('scoring') if r['task'].endswith('5559')))
    print('interventions',Counter((r['original_local'],r['quote_added'],r['example_added']) for r in read('contrast')))
    for r in read('article_effect'):print(r['run'],*[round(int(r[i])*100/2294,2) for i in ['published_n','conditional_n']])
    transfer(pairs())
    transfer([r for r in read('paired-transfer') if r['rule']=='subset' and r['restrict_touched']=='1'])
    import gzip
    data=json.load(open('study.json'))['rows']
    for c in (True,False):
        for group in [('linear-verified',),('linear-verified','merge-head'),tuple(set(t['tier'] for t in data))]:
            z=[r for r in data if r['core']==c and r['tier'] in group]
            print('primary' if c else 'extension',len(z),{k:sum(t[k]>0 for t in z) for k in ['native','ref','parent','own']})
    with gzip.open('data/inspection.csv.gz','rt') as f:
        tests=list(csv.DictReader(f))
    print('flagged tasks',len(set(t['task'] for t in tests)))
    for mode in ('all','first','single','name_gone','added','unseen','touched','file_kept','shared'):
        g=defaultdict(lambda:[[],[]])
        if mode=='shared':transfer_rows=[r for r in read('paired-transfer') if r['rule']=='shared' and r['restrict_touched']=='0']
        for r in tests:
            if mode not in ('all','name_gone','shared') and r[mode]=='0':continue
            g[r['repo'],r['task']][int(r['subset'])].append(int(r['name_gone' if mode=='name_gone' else 'removed']))
        y=defaultdict(list)
        if mode=='shared':
            for r in transfer_rows:y[r['repo']].append(float(r['gap']))
        else:
            for (p,t),(a,b) in g.items():
                if a and b:y[p].append(mean(b)-mean(a))
        v=[mean(t) for t in y.values()]
        b=random.Random(507);q=sorted(mean(b.choices(v,k=len(v))) for _ in range(5000))
        print(mode,sum(map(len,y.values())),len(y),*[round(100*s,3) for s in (mean(v),q[124],q[4874])])
    print('reports,full',*[sum(int(r[k]) for r in read('overlap')) for k in ['reports','full']])
