"""In the cloudpickle module, toggle only the __main__ dispatch branch."""
import os,sys,subprocess,shlex,tempfile,csv,shutil,json
from pathlib import Path
home=Path.cwd()
os.chdir('../A509')
sys.path.insert(0,os.getcwd())
from run import build,rec
from oldgrade import grade
out=home/'branch-logs'
out.mkdir(exist_ok=True)
i='cloudpipe__cloudpickle-153'
q=rec(i,'old')
needle='        try:\n            return Pickler.save_global(self, obj, name=name)'
prefix='        if obj.__module__ == "__main__":\n            return self.save_dynamic_class(obj)\n\n'
with open(home/'branch.csv','w') as f:
 w=csv.writer(f);w.writerow(['arm','edit','repeat','rc','score','passes','missing','extra','direct'])
 arms=['B','P','H','M']
 for rep in (1,2):
  for arm in arms if rep==1 else reversed(arms):
   with tempfile.TemporaryDirectory(dir='tmp') as d:
    p=Path(d)/'case'; build(i,arm,p,'old')
    path=p/'cloudpickle/cloudpickle.py';s=path.read_text()
    assert s.count(needle)==1
    add=arm in ('B','P')
    assert s.count(prefix+needle)==int(not add)
    path.write_text(s.replace(needle,prefix+needle) if add else s.replace(prefix+needle,needle))
    base=['bash','box.sh',p,'cp37','/py37/bin/python3.7']
    run=subprocess.run(base+['-m',*shlex.split(q['install_config']['test_cmd'])],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    raw=run.stdout.decode(errors='replace'); (out/f'{arm}-{rep}.txt').write_text(raw)
    score,n,miss,extra=grade(q,raw)
    shutil.copy(home/'issue.py',p)
    probe=subprocess.run(base+['issue.py'],capture_output=True,check=True,text=True)
    w.writerow([arm,'add' if add else 'remove',rep,run.returncode,score,n,json.dumps(miss),json.dumps(extra),probe.stdout.strip().replace('\n',' | ')])
