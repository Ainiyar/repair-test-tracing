"""Generate vector data plots with editable text. Run from the directory containing study.json."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import json
from collections import Counter
import math
from pathlib import Path
S=json.loads(Path("study.json").read_text())
T=S['tests']
R=S['rows']
D={h['n']:h for h in T}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,'svg.fonttype':'none','axes.linewidth':.6})
navy='#122D42';mut='#425C6A';blue='#176188';red='#AE4215';light='#E6F1F6';warm='#FFEBDD';line='#BDCBD1';grey='#F1F4F6';white='white'
def init(h):
    global fig,a
    fig=plt.figure(figsize=(6.2,h/72))
    a=fig.add_axes([0,0,1,1],xlim=(0,446),ylim=(h,0));a.axis('off')
def txt(x,y,t,c=navy,size=8.9,w='normal',ha='left',**kw):
    return a.text(x,y,t,ha=ha,va='center',color=c,fontsize=size,weight=w,**kw)
def stroke(x,y,u,v,c=line,lw=.75,ls='-'):
    a.plot([x,u],[y,v],color=c,lw=lw,ls=ls,solid_capstyle='butt')
def dot(x,y,c=blue,m='o',s=6):
    a.plot(x,y,marker=m,color=c,ms=s,mew=0 if m not in ['+','x'] else 1.8,ls='')
def box(x,y,w,h,c):
    a.add_patch(Rectangle((x,y),w,h,lw=0,fc=c))
def save(name):
    fig.canvas.draw()
    b=fig.canvas.get_renderer()
    for t in a.texts:
        area=t.get_window_extent(renderer=b)
        if area.x0<-.2 or area.y0<-.2 or area.x1>fig.bbox.width+.2 or area.y1>fig.bbox.height+.2:print('edge',name,t.get_text())
    for ext in ['pdf','svg']:fig.savefig(name+'.'+ext,facecolor='white')
    plt.close(fig)
def heading(x,y,s):txt(x,y,s,navy,9.6,'bold')
# Pointwise results for all 23 planned comparisons.
init(361)
heading(2,9,'Confirmed recovery links in each planned comparison')
for x,s in [(1,'Pull request'),(146,'Start'),(212,'Reference'),(282,'Fixed'),(341,'Reselect'),(412,'PR diff')]:txt(x,28,s,mut,8.2,ha='left' if x==1 else 'center')
stroke(1,36,445,36)
for i,h in enumerate(T):
    y=44+i*13.3
    if i and T[i-1]['p']!=h['p']:stroke(1,y-6.65,445,y-6.65)
    txt(1,y,h['p'].split('/')[-1]+' #'+str(h['n'])+(' *' if not h['core'] else ''),navy,8.45)
    txt(146,y,'Same' if h['same'] else 'Earlier',mut,8.1,ha='center')
    for x,k in [(212,'ref'),(282,'fixed'),(341,'native'),(412,'own')]:
        v=h[k];yes=v['status']=='yes'
        label='?' if v['status']=='unknown' else str(len(v['links']))+('+' if yes and not v['complete'] else '')
        changed=yes and h['ref']['status']=='yes' and v['links']!=h['ref']['links']
        box(x-26,y-5.9,52,11.8,warm if changed else light if yes else grey)
        txt(x,y,label,red if changed else blue if yes else mut,8.5,'bold' if yes else 'normal','center')
txt(1,349,'* Extension       ? Unresolved       + Lower bound       Orange cells include additional links.',mut,8.3)
save('ledger')
# Repeated test IDs. The flagging rule only sees links from interval reselection.
def links(rows,k):
    return {(r["p"],r["n"],t) for r in rows for t in r[k]["links"]}
J=[r for r in T if all(r[k]["status"]!="unknown" for k in ("native","ref"))]
F=[r for r in J if r["native"]["complete"] and r["ref"]["complete"]]
C=links(J,"native")
A=links(J,"ref")
init(152)
heading(2,9,"Which links appear in the queue for review?")
for x,c,s in [(3,red,'Additional link'),(134,blue,'Shared link'),(245,mut,'Unpaired link')]:
    box(x,23,9,9,c); txt(x+14,27,s,mut,8.6)
for i,(s,scope) in enumerate([("9 complete pairs",F),("10 decidable pairs",J),("All 23 planned PRs",T)]):
    pool=links(scope,'native')
    mult=Counter((p,t) for p,n,t in pool)
    flags={(p,n,t) for p,n,t in pool if mult[p,t]>1}
    x=111;y=52+i*32
    txt(1,y,s,navy,8.6)
    for c,v in [(red,len(flags&(C-A))),(blue,len(flags&A)),(mut,len(flags-C))]:
        if not v:continue
        box(x,y-9,v*8-1,18,c);txt(x+4*v,y,str(v),white,9,'bold','center')
        x+=8*v
    txt(x+5,y,str(len(flags))+' of '+str(len(pool)),navy,8.6)
txt(1,142,'Each bar counts flagged links. The denominator includes every observed link in that group.',mut,8.35)
save('queue')
from recount import read,pairs,project
def cell(x,y,s,c=navy,w='normal',size=8.6):
    txt(x,y,s,c,size,w,'center')
def band(x,y,width,s,clr=blue):
    box(x,y-8,width,16,clr)
    cell(x+width/2,y,s,'white','bold',8.2)
# 1. Shared branch. Keep time and grade separate.
init(185)
origin={r['number']:r for r in read('origin')}
u,v=origin['776'],origin['775']
assert u['landed']==v['parent'] and u['base']==v['base']
X=[36,160,285,410]
for i,(x,h,n) in enumerate(zip(X,[u['base'],u['parent'],u['landed'],v['landed']],['Shared base','Before #776','After #776','After #775'])):
    cell(x,9,n,navy,'bold',8.7)
    if i: a.annotate('',(x-6,34),(X[i-1]+5,34),arrowprops=dict(arrowstyle='-|>',lw=1,color=mut))
    dot(x,34,navy,'o',6)
    cell(x,48,h[:7],mut,size=8.3)
for x,s in zip([98,222,347],['Week of month','Deep copy','Add duration']):
    cell(x,25,s,blue,size=8.15)
stroke(1,62,445,62)
heading(2,76,'Where each Pendulum task gets its recovery tests')
for j,(n,y) in enumerate([('776',102),('775',127)]):
    rr=[r for r in read('requirements') if r['task']==n]
    q=sum(r['owner']=='prior' for r in rr)
    txt(2,y,'#'+n,navy,9,'bold')
    band(49,y,169,str(sum('test_week_of_month' in r['ID'] for r in rr))+' earlier week checks',red)
    band(220,y,103,'1 earlier copy' if j else '1 new copy',red if j else blue)
    if j:band(325,y,95,'1 new duration',blue)
    cell(435,y,str(len(rr)),navy,'bold')
    assert q==16+j and len(rr)==q+1
    stroke(49,y-8,218,y-8,red)
box(2,150,9,9,red);txt(16,155,'Passing before the named PR',mut,8.6)
box(220,150,9,9,blue);txt(234,155,'Restored by the named PR',mut,8.6)
txt(2,177,'Blocks group related tests. Counts refer to test IDs, including parameter instances.',mut,8.4)
save('pendulum')
# 3. Real proposals and extra requirements, A505
init(221)
g=[r for r in read('grades') if r['profile']=='base' and r['outcome']=='patch']
heading(1,10,'Patch grades after transferring recovery tests between lists')
for x,s in zip([175,251,326,405],['Integration','Wider','Drop extra F','Add extra F']):
    cell(x,33,s,navy,'bold',8.5)
stroke(1,44,445,44)
for i,n in enumerate(['506','509','2578','510','2575','741','1678']):
    m={r['list']:r for r in g if r['pr']==n}
    y=58+17*i
    txt(2,y,m['A']['project'].split('/')[-1]+' #'+n,navy,8.8)
    for x,s in zip([175,251,326,405],['A','C','C-minus-extra-F','A-plus-extra-F']):
        r=m[s];ok=r['status']=='RESOLVED_FULL'
        box(x-35,y-7.7,70,15.4,light if ok else warm)
        cell(x,y,'Full' if ok else 'Partial',blue if ok else red,'bold',8.2)
stroke(1,173,445,173)
txt(2,187,'Drop extra F    Remove only the extra recovery tests from the wider list.',mut,8.45)
txt(2,204,'Add extra F    Add only those recovery tests to the integration list.',mut,8.45)
save('controlled')
# 4. Factorial interventions on three tasks.
init(210)
heading(1,10,'Does passing the recovery tests resolve the reported problem?')
for x,s in zip([211,277,343,410],['Neither','Issue edit','Other edit','Both']):
    cell(x,33,s,navy,'bold',8.5)
stroke(1,44,445,44)
for i,(n,l) in enumerate(zip(['5559','5281','8633'],['pytest #5559','pytest #5281','Sphinx #8633'])):
    z={r['arm']:r for r in read('controls') if r['task']==n and r['base']=='published'}
    y=58+i*47
    txt(1,y,l,navy,8.7,'bold')
    txt(94,y,['Stops','Starts','Builds'][i],mut,8.6)
    txt(94,y+17,'Tests passed',mut,8.6)
    for x,k in zip([211,277,343,410],['00','10','01','11']):
        r=z[k]
        ok=r['issue_probe'].startswith('PASS')
        if n=='5559':ok=next(z for z in read('cli') if z['patch']==k)['strict_xpass_stops_at_a']=='True'
        box(x-30,y-7,60,14,light if ok else grey)
        cell(x,y,'Yes' if ok else 'No',blue if ok else mut,'bold')
        allpass=r['Fpass']==r['Ftotal']
        box(x-30,y+10,60,14,light if allpass else warm)
        cell(x,y+17,r['Fpass']+' / '+r['Ftotal'],blue if allpass else red,'bold')
    stroke(1,y+32,445,y+32)
txt(1,199,'Each row pair uses the published base and the same benchmark tests in all four runs.',mut,8.4)
save('scope')
# Project contrasts and sample sizes
init(463)
d=project(pairs())
heading(1,10,'Removal rate for flagged IDs minus that for other IDs (percentage points)')
txt(1,32,'Repository',mut,8.2,'bold')
cell(100,32,'Tasks',mut,'bold',8.2)
cell(139,32,'Flags',mut,'bold',8.2)
for x in [-100,-50,0,50,100]:
    j=285+1.1*x
    cell(j,32,('%+d'%x) if x else '0',mut,'bold',8.1);stroke(j,43,j,411,mut if not x else line,.75 if x==0 else .45)
for i,(k,(n,b,c,e,w,q,f,u)) in enumerate(sorted(d.items(),key=lambda p:p[1][2]-p[1][1])):
    y=52+13.45*i;gap=100*(b-c);col=blue if gap>0 else red if gap<0 else mut
    txt(1,y,k.split('/')[-1],navy,8.1)
    cell(100,y,n,mut,size=8.1);cell(139,y,f,mut,size=8.1)
    stroke(285,y,285+1.1*gap,y,col,1.45)
    dot(285+1.1*gap,y,col,'o' if gap>0 else 'D' if gap<0 else 's',4.9)
    txt(444,y,('%+.1f'%gap) if gap else '0',col,8.1,'normal','right')
stroke(1,414,445,414)
txt(2,428,'Project mean',navy,8.6,'bold');cell(100,428,sum(v[0] for v in d.values()));cell(139,428,sum(v[6] for v in d.values()))
import random,statistics
rng=random.Random(507)
diffs=[100*(v[1]-v[2]) for v in d.values()]
boot=sorted(statistics.mean(rng.choices(diffs,k=len(diffs))) for _ in range(5000))
stroke(285+boot[124]*1.1,428,285+boot[4874]*1.1,428,navy,1.7)
dot(285+statistics.mean(diffs)*1.1,428,navy,'D',6)
txt(444,428,'%+.1f'%statistics.mean(diffs),navy,8.3,'bold','right')
txt(1,452,'Positive values indicate more removals among flagged IDs than among other IDs in the same tasks.',mut,8.1)
save('projects')
from releases import grades,cur,ret,name,obs,misses,sc
def mark(x,y,ok,w=62,s=None):
    box(x-w/2,y-7.6,w,15.2,light if ok else warm)
    cell(x,y,s or ('Pass' if ok else 'Fail'),blue if ok else red,'bold',8.55)
init(176)
for x,l in [(3,'Released base'),(179,'Integration parent'),(377,'Landing')]:
    txt(x,10,l,navy,8.8,'bold')
for u,v,s in [(34,223,'Support interactive classes'),(223,403,'Re-raise the exception')]:
    a.annotate('',(v-5,37),(u+4,37),arrowprops=dict(arrowstyle='-|>',color=mut,lw=1))
    cell((v+u)/2,27,s,mut,size=8.35)
for x in [34,223,403]:dot(x,37,blue)
stroke(1,47,445,47)
txt(1,62,'Edits at the base',navy,8.6,'bold')
for x,s in zip([142,228,304,368,425],['User example','Re-raise test','Round trip','Passed','Score']):cell(x,62,s,navy,'bold',8.4)
for j,(arm,s) in enumerate(zip(['B','P','Q','PQ'],['Neither','Exception only','Earlier edits only','Both'])):
    y=84+j*24
    txt(1,y,s,navy,8.65,'bold' if j==1 else 'normal')
    r=obs('153',arm)
    values=[v['output'] for v in read('issue') if v['arm']==arm]
    assert len(set(values))==1 and len(values)==2 and r['missing_P']=='[]'
    ok=values[0].startswith('raised')
    cell(142,y,'Raises error' if ok else 'Two bytes',navy if ok else mut,'normal',8.55)
    for x,k in [(228,'reraise'),(304,'interactive')]:
        mark(x,y,not any(k in h for h in misses(r)),70)
    total=int(r['F'])+int(r['P'])
    cell(368,y,str(total-len(misses(r)))+'/'+str(total),navy,'bold',8.95)
    dot(425,y,blue if int(r['score']) else red,'o' if int(r['score']) else 's',13)
    cell(425,y,r['score'],white,'bold',8.8)
stroke(1,171,445,171)
save('opening')


init(306)
for x,s in [(2,'Task'),(136,'V2'),(205,'V2.1'),(250,'V2 recovery checks missed')]:txt(x,10,s,navy,8.65,'bold')
y=13
why={'9319':'Both references hit a proxy error','8566':'Extra passes in V2 reference','10551':'V2 base and edit fail collection'}
for groupname,ids in [('Current match in V2.1',cur),('Lost the match in V2.1 but retained a flagged test',ret)]:
    y+=20;box(0,y-8,446,16,grey);txt(3,y,groupname,navy,8.5,'bold')
    for n in sorted(ids,key=lambda n:({(0,1):0,(1,1):1,(None,1):2,(None,None):3}[grades[n]],int(n))):
        y+=18
        txt(2,y,name(n)+' #'+n+(' *' if n in ['9237','9238'] else ''),navy,8.6)
        left,right=grades[n];c=red if left==0 else mut
        if left==0:
            a.annotate('',(201,y),(155,y),arrowprops=dict(arrowstyle='-|>',color=c,lw=1.2))
        elif left==1:stroke(155,y,201,y,line)
        for x,z in [(142,left),(214,right)]:
            if z is None:cell(x,y,'—',mut)
            else:
                dot(x,y,blue if z else red,'o' if z else 's',12)
                cell(x,y,z,white,'bold',8.2)
        if left is None:
            txt(250,y,why[n],mut,8.35)
        else:
            r=obs(n,'P')
            count=len(misses(r));total=int(r['F'])
            txt(250,y,str(count)+' of '+str(total),c,8.55,'bold' if count else 'normal')
            for t in range(total):
                box(306+7.5*t,y-4.75,6.2,9.5,red if t<count else line)
stroke(1,y+11,445,y+11)
save('paired')

init(204)
txt(1,10,'ETag edit',navy,8.65,'bold');txt(69,10,'Earlier edits',navy,8.65,'bold')
for x,s in zip([200,277,348,418],['ETag tests','Parser','CLI','Score']):cell(x,10,s,navy,'bold',8.55)
stroke(1,22,445,22)
for i,(k,s) in enumerate(zip(['B','Q1','Q2','Q','P','PQ1','PQ2','PQ'],['None','Parser','CLI','Parser + CLI','ETag','ETag + parser','ETag + CLI','ETag + parser + CLI'])):
    y=36+19*i+(6 if i>=4 else 0)
    if i in [0,4]:
        box(1,y-7.6,56,72.2,light if i else grey)
        cell(29,y+28.5,'Present' if i else 'Absent',blue if i else mut,'bold',8.5)
    txt(69,y,['None','Parser','CLI','Parser + CLI'][i%4],navy,8.65)
    if i==4:stroke(1,y-13,445,y-13)
    r=obs('9238',k);m=misses(r)
    assert r['missing_P']=='[]'
    p=4-sum('sendfile' in h for h in m)
    mark(200,y,p==4,72,str(p)+' / 4')
    for x,t in [(277,'http_parser'),(348,'web_cli')]:mark(x,y,not any(t in h for h in m),65)
    score=sc('9238',k)
    dot(418,y,blue if score else red,'o' if score else 's',13)
    cell(418,y,score,white,'bold',8.8)
stroke(1,190,445,190)
save('joint')

init(141)
mist=[next(h for h in T if str(h['n'])==n) for n in ['510','509','506']]
txt(1,12,'Mistune repair',navy,8.8,'bold')
for x,s in zip([160,232,304,394],['Renderer','Footnotes','Indentation','Wider list']):cell(x,12,s,navy,'bold',8.6)
stroke(1,24,445,24)
for i,h in enumerate(mist):
    y=42+i*27
    txt(1,y,['#510   Renderer','#509   Footnotes','#506   Indentation'][i])
    for j,(x,z) in enumerate(zip([160,232,304],mist)):
        v=len(set(z['ref']['links'])&set(h['native']['links']))
        if v:mark(x,y,i==j,65,str(v) if i==j else '+'+str(v))
        else: cell(x,y,'·',mut)
    g=next(r for r in read('grades') if r['profile']=='base' and r['outcome']=='patch' and r['list']=='C' and r['pr']==str(h['n']))
    cell(394,y,('Full' if g['status']=='RESOLVED_FULL' else 'Partial')+'  '+g['Fpass']+'/'+str(int(g['Fpass'])+int(g['Ffail'])),navy,'bold',8.5)
stroke(1,112,445,112)
txt(1,128,'+   Tests from an earlier repair. Each patch earned full credit on its own integration list.',mut,8.3)
save('mistune')

init(264)
for x,s in [(189,'Regrade archived reports'),(359,'Run original list locally')]:cell(x,11,s,navy,'bold',8.6)
stroke(129,22,249,22);stroke(265,22,445,22)
coords=[158,220,293,354,416]
for x,s in zip(coords,['Original','Step only','Original','+ Example','+ Quotes']):cell(x,34,s,mut,'bold',8.15)
txt(1,34,'Archive run',mut,8.3,'bold')
cell(97,34,'Advice',mut,'bold',8.2)
docs={r['submission']:r['advice_edit'] for r in read('advice')}
rows={r['submission']:r for r in read('scoring') if r['task'].endswith('5559')}
for i,z in enumerate(sorted(read('contrast'),key=lambda z:rows[z['submission']]['original'],reverse=True)):
    key=z['submission'];r=rows[key];y=55+17*i+(6 if i>=6 else 0)
    if i in [0,6]:stroke(1,y-12,445,y-12)
    cell(97,y,'Yes' if docs[key]=='1' else 'No',mut,size=8.15)
    txt(2,y,key[:4]+'-'+key[4:6]+'-'+key[6:8],navy,8.7)
    for x,h in zip(coords,[r['original'],r['scoped'],z['original_local'],z['example_added'],z['quote_added']]):
        label,fg,bg={'RESOLVED_FULL':('Full',white,blue),'RESOLVED_PARTIAL':('Partial',red,warm),'RESOLVED_NO':('None',mut,grey),'incomplete':('?',navy,white)}[h]
        box(x-28,y-7.5,56,15,bg)
        cell(x,y,label,fg,'bold' if fg!=mut else 'normal',8.3)
stroke(1,228,445,228)
txt(2,239,'Advice marks edits to installation guidance. Step only keeps all 28 preservation checks.',mut,8.45)
txt(2,254,'?   Internal error during replay. Dates identify submissions. None indicates zero credit.',mut,8.45)
save('matched')
