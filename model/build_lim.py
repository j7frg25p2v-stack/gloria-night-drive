"""Speed limits: the value of every piece of street and the places of the signs. Limits: OpenStreetMap through Overture Maps (ODbL); where none is given, the rule: 60 in a settlement, 90 outside, 110 on a motorway."""
import json,math,collections,numpy as np,sys
import build_stela as B; from build_stela import *
from scipy.spatial import cKDTree
import pyarrow.parquet as pq
t,g=tab('segment',['class','speed_limits','subtype','geometry']); V=np.zeros(len(RO)); mid=[l.interpolate(.5,normalized=True) for l in L]; ok=0
MT=STRtree(mid)
for q,k,s,b in zip(g,t['class'].to_pylist(),t['speed_limits'].to_pylist(),t['subtype'].to_pylist()):
    if b!='road' or not s: continue
    m=[i for i in MT.query(q.buffer(1.),predicate='intersects') if mid[i].distance(q)<.9]
    for i in m:
        f=q.project(mid[i])/max(q.length,.1); v=[x for x in s if (x.get('max_speed') or {}).get('unit')=='km/h' and not x.get('when') and (not x.get('between') or x['between'][0]<=f<=x['between'][1])]
        if v: V[i]=v[-1]['max_speed']['value']
TT=STRtree([q for _,q in TW]); inn=np.zeros(len(RO),bool); 
for i,j in zip(*TT.query(mid,predicate='within')): inn[i]=True
DF=np.where([r['c']=='motorway' for r in RO],110,np.where(inn,60,90)); EF=np.where(V>0,V,DF); print('кусков с лимитом',int((V>0).sum()),'из',len(RO),collections.Counter(V[V>0].astype(int)).most_common(8))
E_=np.vstack([[r['p'][0],r['p'][-1]] for r in RO]); T2=cKDTree(E_); lab=np.arange(len(E_)); par=list(range(len(E_)))
def fnd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for a,b in T2.query_pairs(.8): par[fnd(a)]=fnd(b)
nd=[fnd(a) for a in range(len(E_))]; AT=collections.defaultdict(list)
for i,r in enumerate(RO):
    if r['k']<=4: AT[nd[2*i]].append((i,0)); AT[nd[2*i+1]].append((i,1))
def hd_(i,e,out):      # heading at an end, going out of it or coming into it
    p=RO[i]['p'] if e==0 else RO[i]['p'][::-1]; j=1; s=0
    while j<len(p)-1 and np.hypot(*(p[j]-p[0]))<9: j+=1
    a=math.atan2(p[j][1]-p[0][1],p[j][0]-p[0][0]); return a if out else a+math.pi
LM=[]; grid=collections.defaultdict(list)
def free(v,x,z,h,D):
    for i in range(-1,2):
        for j in range(-1,2):
            for w,X,Z,H in grid[(int(x//700)+i,int(z//700)+j)]:
                if w==v and math.cos(H-h)>.6 and math.hypot(X-x,Z-z)<D: return False
    return True
def put(i,e,v,kind,D):
    r=RO[i]; n=r['L_']; 
    for s in(14,22,30,44,60):
        if s>n-3: break
        p=L[i].interpolate(s if e==0 else n-s); a,_=dirat(i,p); a+=0 if e==0 else math.pi; o=r['hw']+(1.15 if r['k']>1 else 1.6); X,Z=p.x-math.sin(a)*o,p.y+math.cos(a)*o; Q=Point(X,Z)
        if not free((v,kind),X,Z,a,D): return
        if rd(Q)>.7 and hd(Q,5)>1.2 and not MIL.contains(Q) and all(math.hypot(X-w[1],Z-w[2])>5 for w in S_N if abs(X-w[1])<6): LM.append([int(v),round(X,1),round(Z,1),round(math.remainder(a,2*math.pi),3),kind]); grid[(int(X//700),int(Z//700))].append(((v,kind),X,Z,a)); return
S_N=json.load(open('stela.json'))['sn']; order=sorted(range(len(RO)),key=lambda i:RO[i]['k'])
for i in range(len(RO)): RO[i]['L_']=L[i].length
for i in order:
    r=RO[i]
    if r['k']>3 or r['L_']<20 or i in DK and r['c']!='old': continue
    for e in((0,) if r['ow'] else(0,1)):
        n=nd[2*i+e]; h=hd_(i,e,True); P=None; big=0
        for j,f in AT[n]:
            if j==i: continue
            if RO[j]['k']<=2: big+=1
            if RO[j]['ow'] and f==0: continue         # nobody arrives from there
            d=abs(math.remainder(hd_(j,f,False)-h,2*math.pi))-(.3 if RO[j]['n'] and RO[j]['n']==r['n'] else 0)
            if d<.75 and (P is None or d<P[0]): P=(d,j)
        v=EF[i]
        if P is None:
            if V[i]>0 and v!=DF[i] and r['k']<=2: put(i,e,v,0,260)
            continue
        w=EF[P[1]]
        if v!=w:
            if V[i]>0 and not(v==60 and inn[i] and not inn[P[1]]): put(i,e,v,0,200)
            elif V[P[1]]>0 and w!=DF[P[1]] and inn[i]==inn[P[1]]: put(i,e,w,1,300)
        elif V[i]>0 and v!=DF[i] and len(AT[n])>2 and big>1: put(i,e,v,0,650)
        elif V[i]>0 and r['k']<=1 and len(AT[n])>2 and v>=90: put(i,e,v,0,2600)
print('знаков',len(LM),collections.Counter((a[0],a[4]) for a in LM).most_common(14)); n=len(G['RO']); json.dump({'lm':LM,'v':(V[:n]/5).astype(int).tolist(),'o':(V[n:]/5).astype(int).tolist()},open('lim.json','w'))
