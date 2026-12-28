"""House numbers for the navigator: every address of OpenStreetMap inside the big map, packed street by street (OpenStreetMap contributors, ODbL)."""
import sys,os,json,base64,re,collections,pickle,numpy as np,shapely
D='/tmp/claude-0/s/013309093350/scratchpad/'; sys.path.insert(0,D+'wide'); os.chdir(D+'wide'); from prepr import LON,LAT,KX,KZ
from shapely.geometry import Point,Polygon
A=json.load(open('out/all.json'))['m']; TW=[(n,Polygon(np.array(p).reshape(-1,2)).buffer(0)) for n,_,p in A['towns']]; T=shapely.STRtree([q for _,q in TW]); PL=[q for q in A['plc']]; PX=np.array([[q[1],q[2]] for q in PL],float)
rows={}
for k in range(5):
    for l in open(f'../addr/b{k}.tsv').read().split('\n')[1:]:
        q=l.split('\t')
        if len(q)<6 or not q[5].strip(): continue
        rows[(q[0],q[1],q[2],q[3],q[5])]=q
x=[];z=[];S=[];N=[];K=[]
for q in rows.values():
    a,b=(float(q[2])-LON)*KX,-(float(q[1])-LAT)*KZ
    if not(-49000<a<14000 and -17500<b<37500): continue
    n=re.sub(r'\s+',' ',q[5].strip()).replace('\\','/'); st=(q[3] or q[4]).strip(); st=re.sub(r'""([^"]+)""',r'«\1»',st).strip('"').strip(); st=re.sub(r'\s+',' ',st)
    if not st or len(n)>12 or not re.search(r'\d',n): continue
    n=re.sub(r'(\d)\s+([а-яА-Я])$',r'\1\2',n); n=re.sub(r'(\d[а-я]*)$',lambda m:m[1].upper(),n) if re.search(r'\d[а-я]$',n) else n; x.append(a);z.append(b);S.append(st);N.append(n);K.append(q[0]!='node')
P=shapely.points(x,z); hit=collections.defaultdict(list)
for i,j in zip(*T.query(P,predicate='within')): hit[i].append(j)
tw=[TW[min(hit[i])][0] if i in hit else PL[int(np.argmin(np.hypot(*(PX-[x[i],z[i]]).T)))][0] for i in range(len(x))]
G=collections.defaultdict(dict)
for i in range(len(x)):
    g=G[(S[i],tw[i])]; o=g.get(N[i])
    if o is None or (K[i] and not o[2]): g[N[i]]=(x[i],z[i],K[i])
nat=lambda n:[int(t) if t.isdigit() else t for t in re.findall(r'\d+|\D+',n)]
key=lambda n:(nat(n)[0] if isinstance(nat(n)[0],int) else 10**6,str(nat(n)[1:]))
cn=collections.Counter(n for g in G.values() for n in g); num=[n for n,_ in cn.most_common()]; ni={n:i for i,n in enumerate(num)}; towns=sorted({t for _,t in G}); ti={t:i for i,t in enumerate(towns)}; buf=bytearray(); R=[]; c=0
for(s,t),g in sorted(G.items(),key=lambda q:-len(q[1])):
    L=sorted(g,key=key); X=np.array([[g[n][0],g[n][1]] for n in L]); b=np.round((X.min(0)+X.max(0))/2).astype(int); d=np.round((X-b)*2)
    if np.abs(d).max()>32000: continue
    R.append([s,ti[t],int(b[0]),int(b[1]),len(L)]); buf+=np.hstack([d.astype('<i2'),np.array([[ni[n]] for n in L]).astype('<i2')]).astype('<i2').tobytes(); c+=len(L)
assert len(num)<32000; json.dump({'t':towns,'n':num,'s':R,'b':base64.b64encode(bytes(buf)).decode()},open('out/addr.json','w'),ensure_ascii=False,separators=(',',':')); print('addresses',c,'streets',len(R),'numbers',len(num),'KB',os.path.getsize('out/addr.json')//1024); road=set(A['names']); print('streets without a road of that name',sum(r[0] not in road for r in R),[r[0] for r in R if r[0] not in road][:14]); print(collections.Counter(tw).most_common(12))
