import re
def grade(q,txt):
 passed={}
 for line in txt.splitlines():
  if line.startswith(('PASSED','FAILED','SKIPPED','ERROR')) and len(line.split())>1:passed[line.split()[1]]=line.split()[0]
 got=sorted(k for k,v in passed.items() if v=='PASSED')
 req=sorted(q['FAIL_TO_PASS']+q['PASS_TO_PASS'])
 return int(got==req),len(got),sorted(set(req)-set(got)),sorted(set(got)-set(req))
