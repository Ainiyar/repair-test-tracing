from info import *
import tempfile,shutil,subprocess,shlex,sys,os,concurrent.futures as cf
def parts(d):
 return {s.split(' b/',1)[1].splitlines()[0]:s for s in re.split('(?=^diff --git )',d,flags=re.M) if s.startswith('diff --git ')}
def apply(root,d):
 if not d:return
 a=subprocess.run(['git','apply','--whitespace=nowarn','-'],input=d.encode(),cwd=root,capture_output=True)
 if a.returncode:raise ValueError(a.stderr.decode()[:1000])
def files(root):
 return {str(p.relative_to(root)):(p.read_bytes() if not p.is_symlink() else os.readlink(p)) for p in root.rglob('*') if p.is_file() or p.is_symlink()}
def safe(root,f):
 p=root/f
 if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink():raise ValueError('path '+f)
 return p
def production(n,tests):
 return ''.join(s for p,s in parts(Path('patch/'+n+'.diff').read_text()).items() if p not in tests and 'tests' not in p.split('/') and not p.startswith(('CHANGES/','docs/')))
def build(i,arm,root,v):
 n=idn(i);q=rec(i,v);h=json.load(open('history/'+n+'.json'));t=q['test_patch']
 base='H' if arm in ('H','HP') else 'M' if arm=='M' else 'B'
 shutil.copytree('src/'+h[base],root,symlinks=True)
 if arm in ('HP','P','G'):apply(root,q['patch'] if arm=='G' else production(n,paths(t)))
 if arm not in ('HP','P','G','H','M','B'):apply(root,Path('probe',n+'-'+arm+'.diff').read_text())
 if base=='B':apply(root,t)
 else:
  temp=root.with_name(root.name+'-overlay')
  try:
   shutil.copytree('src/'+h['B'],temp,symlinks=True);apply(temp,t)
   for f in paths(t):
    p=safe(root,f);a=safe(temp,f)
    if a.exists():p.parent.mkdir(parents=True,exist_ok=True);shutil.copy(a,p)
    else:p.unlink(missing_ok=True)
  finally:shutil.rmtree(temp,ignore_errors=True)
def run(args):
 i,arm,v,rep,label=args;n=idn(i);q=rec(i,v)
 name=f'{n}-{arm}-{rep}';base=Path(label);base.mkdir(exist_ok=True)
 log=base/(name+'.log');meta=base/(name+'.json')
 temp=Path(tempfile.mkdtemp(dir='tmp'));root=temp/'case'
 if meta.exists():temp.rmdir();return
 a={'id':i,'arm':arm,'v':v,'rep':rep}
 try:
  build(i,arm,root,v)
  d='dep';py='python3';extra=['-p','pytest_mock','-p','pytest_timeout','-p','pytest_cov.plugin','--no-cov']
  if n=='1115':
   c=subprocess.run(['bash','box.sh',root,d,'gcc','-shared','-fPIC','-O2','-I/usr/include/python3.10','traits/ctraits.c','-o','traits/ctraits.so'],capture_output=True)
   if c.returncode:raise ValueError(c.stderr.decode()[:600])
  if n=='10551':extra=['-o','addopts=', '-p','pytest_mock','-p','pytest_timeout']+['-p','pytest_benchmark.plugin','--benchmark-disable']
  if n=='153':py='/py37/bin/python3.7';d='cp37';extra=[]
  cmd=[py,'-m',*shlex.split(q['install_config']['test_cmd']),*extra]
  a['cmd']=cmd
  with log.open('wb') as f:
   a['rc']=subprocess.run(['bash','box.sh',root,d,*cmd],stdout=f,stderr=subprocess.STDOUT).returncode
  print(name,a['rc'],log.read_text(errors='replace').strip().split('\n')[-1][:110],flush=True)
 except ValueError as e:a['error']=str(e);print(name,str(e)[:110],flush=True)
 finally:shutil.rmtree(temp,ignore_errors=True)
 meta.write_text(json.dumps(a))
if __name__=='__main__':
 label,v,arms,reps,ns=sys.argv[1:]
 with cf.ThreadPoolExecutor(3) as ex:
  list(ex.map(run,[(i,a,v,r,label) for r in range(1,int(reps)+1) for a in arms.split(',') for i in frame if ns=='all' or idn(i) in ns.split(',')]))
