import json, re, pathlib
from pathlib import Path
frame=json.load(open('frame.json'))
def rec(i,v='new'): return json.loads((Path(v)/(i+'.json')).read_text())
def idn(i): return i.rsplit('-',1)[-1]
def paths(t):return set(re.findall('^diff --git a/.*? b/(.*)$',t,re.M))
if __name__=='__main__':
 for p in sorted(Path('new').glob('*')):
  i=p.stem;q=rec(i);m=q['meta']
  print(idn(i),q['repo'],str(m.get('merge_commit_sha',m.get('merge_commit')))[:8],str(q.get('pr_description'))[:83].replace('\n',' '),','.join(sorted(paths(q['patch'])))[:125])
 q=rec(next(iter(frame)));print(q.keys(),q['meta'].keys());print(str(q['meta'])[:530])
