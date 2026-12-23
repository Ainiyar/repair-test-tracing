"""Rebuild compact path/header index from raw Python rows, or replay the released index."""
import sys,json,re,gzip,itertools
from pathlib import Path
from collections import defaultdict,Counter
data=Path(__file__).resolve().parent/'data'
def extract(glob):
    import duckdb
    con=duckdb.connect(config={'threads':2,'memory_limit':'1300MB'})
    cur=con.execute("""select lower(instance_id),lower(repo),base_commit,patch,test_patch,FAIL_TO_PASS
      from read_parquet(?,union_by_name=true) where language='python'""",[glob])
    for i,r,b,p,t,f in iter(cur.fetchone,None):
        d={}
        for path,body in re.findall(r'^diff --git a/\S+ b/(\S+)\n((?:(?!^diff --git ).)*)',t,re.M|re.S):
            for line,n in re.findall(r'^(\+[ \t]*(?:async )?def (test\w+)\(.*)$',body,re.M):
                d[path,n]=line.strip()
        header=[d.get((x.split('::')[0],x.split('[')[0].split('::')[-1])) for x in f]
        yield i,r,b,sorted(set(re.findall('^diff --git a/.*? b/(.*)$',p,re.M))),f,header
    con.close()
def build(args):
    out={}
    for v in range(2):
        p=data/('screen-'+str(v)+'.jsonl.gz')
        if args:
            with gzip.open(p,'wt',encoding='utf8') as f:
                for z in extract(args[v]):print(json.dumps(z,ensure_ascii=False),file=f)
        tasks={}
        with gzip.open(p,'rt',encoding='utf8') as f:
            for i,r,b,paths,tests,h in map(json.loads,f):
                assert i not in tasks and len(tests)==len(h)
                tasks[i]=(r,b,set(paths),tests,h)
        out[v]=tasks
    return out[0],out[1]
def flags(rows,idx):
    groups=defaultdict(set)
    for i in idx:
        r,_,_,ts,heads=rows[i]
        for t,h in zip(ts,heads):
            if h:groups[r,t,h].add(i)
    links=defaultdict(dict)
    for (_,t,_),ids in groups.items():
        if len(ids)<2:continue
        for i in ids:
            src=sorted(j for j in ids if rows[j][2] and rows[j][2]<rows[i][2])
            if src:links[i][t]=src
    return links
if __name__=='__main__':
    if len(sys.argv) not in [1,3]:sys.exit('screen.py [V2.parquet "V21/*.parquet"]')
    old,new=build(sys.argv[1:])
    omit=set((data/'exclude.txt').read_text().split())
    paired={i for i in old.keys()&new.keys() if old[i][1]==new[i][1]}
    pool={i for i in paired if old[i][0] not in omit}
    all_old=flags(old,old)
    broad=all_old.keys()&pool
    eligible=[i for i in broad if set(old[i][3])-all_old[i].keys()]
    print('old, new, paired, recovery IDs, pool',len(old),len(new),len(paired),sum(len(old[i][3]) for i in paired),len(pool))
    print('broad, eligible, projects',len(broad),len(eligible),len({old[i][0] for i in eligible}))
    a,b=flags(old,pool),flags(new,pool)
    print('within pool old, new, both',len(a),len(b),len(a.keys()&b.keys()))
    rows={r['task']:r for r in map(json.loads,gzip.open(data/'paired.jsonl.gz','rt'))}
    assert set(rows)==pool
    for i in sorted(pool):
        x,y=a.get(i,{}),b.get(i,{})
        retained=sorted(x.keys()&set(new[i][3]))
        group='current' if y else 'retained' if retained else 'lost' if x else 'other'
        assert (x,y,retained,group)==tuple(rows[i][k] for k in ('old_links','new_links','retained','group')),i
    print('all links and assignments agree',sorted(Counter(r['group'] for r in rows.values()).items()))
