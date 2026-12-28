"""Where the steles and the name signs stand (points of the city limits: OpenStreetMap contributors, ODbL) and the outlines of their letters."""
import sys,os,json,re,math,pickle,numpy as np,shapely,collections
D='/tmp/claude-0/s/013309093350/scratchpad/'; sys.path.insert(0,D+'wide'); os.chdir(D+'wide'); from prepr import tab,LON,LAT,KX,KZ
from shapely.geometry import Point,Polygon,LineString,box
from shapely import STRtree
G=pickle.load(open('roads.pkl','rb')); NM=G['NM']; RO=[dict(p=r['p'],k=r['k'],hw=r['hw'],ow=bool(r['ow']),n=NM[r['n']],c=r['c']) for r in G['RO']]
for p,k,hw,n,f in pickle.load(open('old_roads.pkl','rb')):
    if len(p)>1: RO.append(dict(p=np.asarray(p),k=k,hw=float(hw),ow=None,n=n,c='old'))
# one way or not is kept in the old files
import base64; o_=[]
for f in('map','north','pers'):
    j=json.load(open('/home/user/gloria-y33/page/city/'+f+'.json')); m=j['m']; b=base64.b64decode(j['b']); ri=np.frombuffer(b,m['ri'][2],m['ri'][1],m['ri'][0]).reshape(-1,4); rn=np.frombuffer(b,m['rn'][2],m['rn'][1],m['rn'][0]); o_+=[bool(q[3]&1) for q,n in zip(ri,rn) if n>1]
i=0
for r in RO:
    if r['ow'] is None: r['ow']=o_[i]; i+=1
L=np.array([LineString(r['p']) for r in RO]); T=STRtree(L); CAR=np.array([r['k']<=4 for r in RO]); DK={d[0] for d in pickle.load(open('decks.pkl','rb'))}
_,bg=tab('building',['geometry']); bg=list(bg)
for f,oz in(('map',0),('north',3200),('pers',8400)):      # houses, fences and lamps of the old files count too
    j=json.load(open('/home/user/gloria-y33/page/city/'+f+'.json')); m=j['m']; b=base64.b64decode(j['b']); g=lambda k:np.frombuffer(b,m[k][2],m[k][1],m[k][0]).astype(float); assert m.get('oz',0)==oz; P=g('bp').reshape(-1,2)/10-[0,oz]; o=0
    for n in g('bn').astype(int): bg.append(Polygon(P[o:o+n]).buffer(0)); o+=n
    for l in g('lp').reshape(-1,4): bg.append(Point(l[0]/10,l[1]/10-oz).buffer(.3))
bg=np.asarray(bg); BT=STRtree(bg); A=json.load(open('out/all.json'))['m']; TW=[(n,Polygon(np.array(p).reshape(-1,2)).buffer(0)) for n,_,p in A['towns']]; MIL=G['MIL']
def near(x,z,R,kmax): return [k for k in T.query(Point(x,z).buffer(R),predicate='intersects') if RO[k]['k']<=kmax and k not in DK]
def dirat(k,q): l=L[k]; s=l.project(q); a,b=l.interpolate(max(0,s-4)),l.interpolate(min(l.length,s+4)); return math.atan2(b.y-a.y,b.x-a.x),l.interpolate(s)
def rd(q,skip=()): 
    m=[k for k in T.query(q.buffer(40),predicate='intersects') if CAR[k]]; return min([L[k].distance(q)-RO[k]['hw'] for k in m if k not in skip],default=40)
def hd(q,r=30): m=BT.query(q.buffer(r)); return min([bg[k].distance(q) for k in m],default=r)
S=[]; seen=[]
def sign(n,x,z,kmax=3,R=26):
    P=[q for a,q in TW if a==n]
    if not P: return
    P=min(P,key=lambda q:q.distance(Point(x,z))); q=Point(x,z)
    for k in near(x,z,R,kmax):
        r=RO[k]; a,p=dirat(k,q)
        if L[k].distance(q)>R or L[k].project(q) in(0,L[k].length) and L[k].distance(q)>6: continue
        for w in((0,) if r['ow'] else(0,math.pi)):
            h=a+w; d=np.array([math.cos(h),math.sin(h)]); f=[P.distance(Point(p.x+d[0]*u,p.y+d[1]*u)) for u in(-260,260)]; ins=[P.contains(Point(p.x+d[0]*u,p.y+d[1]*u)) for u in(-260,260)]
            if f[0]==f[1] and ins[0]==ins[1]: c=P.representative_point(); inn=(c.x-p.x)*d[0]+(c.y-p.y)*d[1]>0
            else: inn=f[1]<f[0]
            best=None
            for u in(0,8,-8,16,-16,26,-26,40,-40):
                s=L[k].project(p)+(u if w==0 else -u)
                if not 2<s<L[k].length-2: continue
                b,p2=dirat(k,L[k].interpolate(s)); hh=b+w; e=(-math.sin(hh),math.cos(hh)); o=r['hw']+1.7+(1.2 if r['k']<=1 else .3); X,Z=p2.x+e[0]*o,p2.y+e[1]*o; Q=Point(X,Z)
                if rd(Q)>.9 and hd(Q,6)>1.5 and not MIL.contains(Q): best=(X,Z,hh); break
            if not best: continue
            if any(t[0]==n and t[1]==inn and math.hypot(t[2]-best[0],t[3]-best[1])<(70 if t[5]!=k else 400) and math.cos(t[4]-best[2])>.5 for t in seen): continue
            seen.append((n,inn,best[0],best[1],best[2],k)); S.append([n,round(best[0],1),round(best[1],1),round(math.remainder(best[2],2*math.pi),3),0 if inn else 1])
real=collections.Counter()
for e in json.load(open('../addr/st.json'))['elements']:
    t=e['tags']
    if t.get('traffic_sign')!='city_limit' or 'район' in t.get('name',''): continue
    la,lo=(e.get('lat') or e['center']['lat'],e.get('lon') or e['center']['lon']); n=re.sub(r'^(х|г|с|п|ст-ца)\.\s*','',t['name']); m=len(S); sign(n,(lo-LON)*KX,-(la-LAT)*KZ); real[n]+=len(S)-m
print('по знакам карты',len(S),dict(real))
# settlements that have no sign in the data: where their main streets cross the border
RC=box(-48800,-17300,13800,37300)
for n,P in TW:
    if P.area<3.5e5: continue
    B=P.boundary; c=0
    for k in T.query(B,predicate='intersects'):
        r=RO[k]
        if r['k']>2 or k in DK: continue
        q=L[k].intersection(B); q=q.representative_point()
        if not RC.contains(q) or any(s[0]==n and math.hypot(s[1]-q.x,s[2]-q.y)<900 for s in S if not(s[0]==n and math.hypot(s[1]-q.x,s[2]-q.y)<45)): continue
        m=len(S); sign(n,q.x,q.y,2,12); c+=len(S)>m
print('всего знаков',len(S),collections.Counter(s[0] for s in S).most_common(12))
# ---- steles: kind, point near the road, wanted name of the road, clear radius, distance of the middle from the edge of the road, turn towards the road; toward: the name whose sign faces the incomer
ST=[]
def stele(kind,x,z,town,R,off,turn=.55,kmax=1,reach=260,fixed=None):
    if fixed: ST.append([kind,*fixed]); return
    P=min([q for a,q in TW if a==town],key=lambda q:q.distance(Point(x,z))); C=P.representative_point(); best=None
    for k in near(x,z,60,kmax):
        r=RO[k]; a,p=dirat(k,Point(x,z))
        for w in((0,) if r['ow'] else(0,math.pi)):
            h=a+w; d=(math.cos(h),math.sin(h)); f=[P.distance(Point(p.x+d[0]*u,p.y+d[1]*u)) for u in(-400,400)]; inn=f[1]<f[0] if f[0]!=f[1] else (C.x-p.x)*d[0]+(C.y-p.y)*d[1]>0
            if not inn: continue
            for u in range(0,reach,12):
                for s in((1,-1) if u else(1,)):
                    X,Z=p.x+d[0]*u*s,p.y+d[1]*u*s
                    for kk in near(X,Z,9,kmax):
                        b,p2=dirat(kk,Point(X,Z)); b=b if math.cos(b-h)>0 else b+math.pi
                        if RO[kk]['ow'] and math.cos(dirat(kk,Point(X,Z))[0]-h)<.7: continue
                        for oo in(0,3,7,12):
                            e=(-math.sin(b),math.cos(b)); o=RO[kk]['hw']+off+oo; cx,cz=p2.x+e[0]*o,p2.y+e[1]*o; Q=Point(cx,cz)
                            if rd(Q)<R*.62+1 or hd(Q,R*2)<R*(1.9 if kind=='nov2' else .95) or MIL.distance(Q)<R: continue
                            sc=u+oo*6
                            if best is None or sc<best[0]: best=(sc,cx,cz,b+math.pi-turn)
    if best: ST.append([kind,round(best[1],1),round(best[2],1),round(math.remainder(best[3],2*math.pi),3)]); print(kind,ST[-1],'сдвиг',best[0])
    else: print(kind,'НЕТ МЕСТА')
stele('nov1',-5544,-241,'Новочеркасск',11,14); stele('nov2',189,-8418,'Новочеркасск',9,12,kmax=2); stele('ros1',-20634,15988,'Ростов-на-Дону',14,17); stele('ros3',-27368,25888,'Ростов-на-Дону',11,14); stele('bat',-26906,28713,'Батайск',5,8,.3); stele('aks1',-18759,15382,'Аксай',4,6.5,.3); stele('aks2',-19008,18191,'Аксай',8,13)
stele('aksr',-30009,5771,'Аксай',0,0,fixed=[-30009,5771,1.2])
# the ring at Taganrogskaya and Malinovskogo: the middle of the circle
k=[m for m in range(len(RO)) if abs(RO[m]['p'][0][0]+36090)<90 and abs(RO[m]['p'][0][1]-17490)<90 and RO[m]['c']=='trunk' and L[m].length<60]; X=np.vstack([RO[m]['p'] for m in k]); 
def circ(X): M=np.c_[2*X,np.ones(len(X))]; s=np.linalg.lstsq(M,(X**2).sum(1),rcond=None)[0]; return s[0],s[1],math.sqrt(max(0,s[2]+s[0]**2+s[1]**2))
b=None
for t in range(4000):
    i=np.random.default_rng(t).choice(len(X),3,replace=False); 
    try: c=circ(X[i])
    except Exception: continue
    if 12<c[2]<45:
        n=(np.abs(np.hypot(X[:,0]-c[0],X[:,1]-c[1])-c[2])<1.2).sum()
        if b is None or n>b[0]: b=(n,*c)
print('кольцо',b); q=Point(b[1],b[2]); print('до проезжей',round(rd(q),1)); ST.append(['ros2',round(b[1],1),round(b[2],1),2.2])
ST.append(['slava',-22538,17871,round(math.atan2(17950-17871,-22480+22538),2)]); print('слава до дороги',round(rd(Point(-22538,17871)),1),'до дома',round(hd(Point(-22538,17871)),1),'район',round(rd(Point(-30009,5771)),1))
R_={'nov1':12,'nov2':11,'ros1':15,'ros3':12,'bat':6,'aks1':5,'aks2':9,'aksr':3,'ros2':15,'slava':17}
json.dump({'st':ST,'sn':S,'R':R_},open('stela.json','w'),ensure_ascii=False)
# ---- letters: outlines cut into triangles, one unit is the height of a capital
from fontTools.ttLib import TTCollection,TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; import subprocess,glob
fn=lambda q:subprocess.run(['fc-match','-f','%{file}|%{index}',q],capture_output=True,text=True).stdout.split('|'); F={}
def font(q):
    if q not in F: f,i=fn(q); F[q]=TTCollection(f).fonts[int(i)&0xffff] if f.endswith('ttc') else TTFont(f); print(q,'->',os.path.basename(f))
    return F[q]
def rings(gs,g):
    pen=DecomposingRecordingPen(gs); gs[g].draw(pen); R=[];c=[]
    for op,a in pen.value:
        if op=='moveTo': c=[a[0]]
        elif op=='lineTo': c.append(a[0])
        elif op=='qCurveTo':
            P=list(a); p0=c[-1]
            for i in range(len(P)-1):
                q=P[i]; e=P[i+1] if i==len(P)-2 else((P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2)
                for t in(.34,.67,1.): c.append(((1-t)**2*p0[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=c[-1]; q,r,e=a
            for t in(.25,.5,.75,1.): c.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*q[j]+3*t*t*(1-t)*r[j]+t**3*e[j] for j in(0,1)))
        elif op in('closePath','endPath'): R.append(c)
    return R
def text(s,q,big=None,sp=0.,sq=1.):   # big: letters drawn larger; sq: narrower
    f=font(q); gs=f.getGlyphSet(); cm=f.getBestCmap(); cap=max(p[1] for r in rings(gs,cm[ord('Н')]) for p in r); x=0; V=[];E=[];TT=[]
    for i,ch in enumerate(s):
        g=cm.get(ord(ch)); k=(big or {}).get(i,1.)
        if g is None: continue
        P=[Polygon(r).buffer(0) for r in rings(gs,g) if len(r)>2]; P.sort(key=lambda p:-p.area); u=Polygon()
        for p in P: u=u.difference(p) if u.contains(p.representative_point()) else u.union(p)
        u=shapely.affinity.scale(u.simplify(cap*.004),sq*k/cap,k/cap,origin=(0,0)); u=shapely.affinity.translate(u,x,0) if not u.is_empty else u
        for p in getattr(u,'geoms',[u]):
            if p.is_empty: continue
            for t in shapely.constrained_delaunay_triangles(p).geoms: TT+=np.round(np.array(t.exterior.coords)[:3],3).ravel().tolist()
            for r in[p.exterior,*p.interiors]:
                c=np.array(r.coords)[:,:2]; c=c if (r is p.exterior)==bool(shapely.is_ccw(r)) else c[::-1]; E.append(np.round(c,3).ravel().tolist())
        x+=gs[g].width/cap*k*sq+sp
    return{'w':round(x-sp,3),'t':TT,'e':E}
import shapely.affinity
B_='Inter Display:style=Black'; X_='Inter Display:style=ExtraBold'; Q_='Inter:style=Bold'
W={'nov':text('НОВОЧЕРКАССК',X_,sp=.05),'1805':text('1805',X_,sp=.04),'osn':text('ОСНОВАН В 1805 Г.',X_,sp=.05),'ros':text('Ростов-на-Дону',B_,{0:1.35,10:1.75},.02),'gvs':text('ГОРОД ВОИНСКОЙ СЛАВЫ',X_,sp=.06),'rosc':text('РОСТОВ-НА-ДОНУ',X_,sp=.04),'1749':text('ОСНОВАН В 1749 ГОДУ',X_,sp=.04),'1769':text('1769',X_,sp=.04),'rn1':text('РОССИЯ НАЧИНАЕТСЯ',X_,sp=.05),'rn2':text('С ТАКИХ ГОРОДОВ, КАК БАТАЙСК',X_,sp=.05),'aks':text('АКСАЙ',B_,sp=.05),'1570':text('1570',X_,sp=.04),'godu':text('ГОДУ',X_,sp=.05),'o1570':text('ОСНОВАН В 1570 г.',X_,sp=.04)}
for w in('БАТАЙСК','АКСАЙ','ОСНОВАНВ','АКСАЙСКИЙ','РАЙОН'):
    for ch in w: W['_'+ch]=W.get('_'+ch) or text(ch,B_)
json.dump(W,open('/home/user/gloria-y33/page/city/letters.json','w'),ensure_ascii=False,separators=(',',':')); print('letters KB',os.path.getsize('/home/user/gloria-y33/page/city/letters.json')//1024)
