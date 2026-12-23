from releases import *
sel=read('selectors')
assert len(sel)==204
with open('selectorrows.tex','w') as out:
 for group in ['gain','stable','open']:
  if group!='gain':print(r'\midrule',file=out)
  for n in sorted({num(r['task']) for r in sel if r['group']==group},key=int):
   s=[r for r in sel if num(r['task'])==n]
   y=[sum(int(r[k]) for r in s) for k in ['parent','no_landing_lines','earlier']]
   m=sum(int(r['miss']) for r in s) if group!='open' else '--'
   print(name(n)+r' \#'+n+' & '+' & '.join(map(str,[len(s),*y,m]))+r'\\',file=out)
mig={(r['task'],r['test']):r for r in read('migration')}
for method in ['old_link','outside_PR_file','no_landing_lines','parent','earlier']:
 result=Counter()
 for g in ['gain','stable']:
  for r in sel:
   if r['group']!=g:continue
   m=mig[r['task'],r['test']]
   if r.get(method,m.get(method)) in ('True','1'):
    result[g+(' misses' if r['miss']=='1' else ' passing')]+=1
 print(method,sorted(result.items()))
promoted={r['submission'] for r in read('contrast') if r['quote_added']=='RESOLVED_FULL'}
print('Full after quotation change',len(promoted),'installation advice edits', [x['submission'][:8] for x in read('advice') if x['submission'] in promoted and x['advice_edit']=='1'])
print('Landing control with branch removed',read('protection'))
