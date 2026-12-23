"""Run beside an extracted A509 directory with the stored CPython 3.7 environment."""
import os,sys,subprocess,shutil,tempfile,csv
from pathlib import Path
home=Path.cwd()
os.chdir('../A509')
sys.path.insert(0,os.getcwd())
from run import build
with open(home/'issue.csv','w') as f:
 w=csv.writer(f);w.writerow(['arm','repeat','rc','output'])
 for rep in (1,2):
  for arm in ['B','P','Q','PQ','H','HP','M','G']:
   with tempfile.TemporaryDirectory(dir='tmp') as d:
    p=Path(d)/'case'; build('cloudpipe__cloudpickle-153',arm,p,'old')
    shutil.copy(home/'issue.py',p)
    a=subprocess.run(['bash','box.sh',p,'cp37','/py37/bin/python3.7','issue.py'],capture_output=True,text=True)
    w.writerow([arm,rep,a.returncode,(a.stdout+a.stderr).strip().replace('\n',' | ')])
