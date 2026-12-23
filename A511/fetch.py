import csv,pathlib,hashlib,urllib.request,concurrent.futures
root=pathlib.Path(__file__).resolve().parent
def fetch(row):
 p=(root/row['path']).resolve()
 if not p.is_relative_to(root) or not row['url'].startswith(('https://raw.githubusercontent.com/','https://swe-bench-submissions.s3.amazonaws.com/test/')):raise ValueError(row['path'])
 if p.exists():data=p.read_bytes()
 else:
  with urllib.request.urlopen(row['url'],timeout=30) as f:data=f.read(5000000)
 if hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError(row['path'])
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(data)
 return row['path']
if __name__=='__main__':
 with (root/'inputs.csv').open() as f,concurrent.futures.ThreadPoolExecutor(4) as pool:
  for p in pool.map(fetch,csv.DictReader(f)):print('verified',p)
