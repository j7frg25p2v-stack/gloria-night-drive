"""Novocherkassk for the drive: streets, houses, fences, trees and lamps out of open map data (Overture Maps: OpenStreetMap contributors, ODbL; Microsoft footprints, ODbL), relief from open terrain tiles."""
import shapely.ops,sys,os,json,base64,math,collections,numpy as np,shapely
PERS='pers' in sys.argv; D='/tmp/claude-0/s/013309093350/scratchpad/'+('pers/' if PERS else 'city/'); sys.path.insert(0,D); os.chdir(D)
from prep1 import tab,nm,LON,LAT,KX,KZ
from scipy.ndimage import gaussian_filter,map_coordinates
from shapely import STRtree,LineString,Point,Polygon,box
import shapely.ops
NORTH='north' in sys.argv or PERS; OLD=shapely.union(box(-1950,-1550,1950,1750),box(-1000,-4780,1550,-1550)) if PERS else box(-1950,-1550,1950,1750); OZ=8400 if PERS else 3200 if NORTH else 0 # the north is a file of its own, joined to the town in the page
R=np.random.default_rng(11 if NORTH else 7); BX=(-500,-12000,1900,-4780) if PERS else (-1000,-4780,1550,-1550) if NORTH else (-1950,-1550,1950,1750); area=box(*BX)
if PERS: # the road to Persianovsky and the village itself; military land is left out altogether
    import pickle; ROUTE,END=pickle.load(open('route.pkl','rb')); lu_,lg_=tab('land_use'); MIL=shapely.unary_union([q for q,c,t in zip(lg_,lu_['class'].to_pylist(),lu_['subtype'].to_pylist()) if 'milit' in f'{c}{t}'])
    area=LineString(ROUTE).buffer(330).union(box(450,-11780,1720,-10900)).intersection(area).difference(MIL.buffer(6)); area=max(getattr(area,'geoms',[area]),key=lambda q:q.area)
beyond=lambda q,b:q.difference(OLD.buffer(b)) if NORTH else q
# ---- relief: 20 m grid, smoothed so that streets do not ripple
dem=np.load('dem.npy'); Z=14; GZ0=-12100 if PERS else -5100 if NORTH else -1900; NX,NZ=(4600//20)+1,((2100-GZ0)//20)+1; gx=np.linspace(-2300,2300,NX); gz=np.linspace(GZ0,2100,NZ); X,ZZ=np.meshgrid(gx,gz)
lon=X/KX+LON; lat=-ZZ/KZ+LAT; tx=(lon+180)/360*2**Z*256-10013*256-.5; ty=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*2**Z*256-(5721 if PERS else 5730)*256-.5; H=map_coordinates(gaussian_filter(dem,6.5),[ty,tx],order=1); print('relief',H.min().round(),H.max().round())
# ---- streets
s,g=tab('segment'); cls=s['class'].to_pylist(); sub=s['subtype'].to_pylist(); sc=s['subclass'].to_pylist(); names=nm(s); con=s['connectors'].to_pylist(); acc=s['access_restrictions'].to_pylist()
def oneway(a): return any((q.get('access_type')=='denied') and ((q.get('when') or {}).get('heading') in('backward','forward')) and not (q.get('when') or {}).get('mode') for q in (a or []))
HW=dict(primary=(4.1,6.6),secondary=(3.9,5.6),tertiary=(3.6,4.3),residential=(2.9,3.2),unclassified=(2.9,3.2),service=(2.1,2.4),living_street=(2.4,2.6),pedestrian=(3.,3.),track=(1.9,2.),unknown=(2.2,2.4)); SW=dict(primary=3.2,secondary=3.0,tertiary=2.4,residential=1.5,unclassified=1.3,living_street=1.4,pedestrian=.6); KIND=dict(primary=0,secondary=1,tertiary=2,residential=3,unclassified=3,living_street=4,service=4,pedestrian=5,track=6,unknown=4)
b,bg=tab('building'); keep=[i for i,q in enumerate(bg) if q.intersects(area) and q.area>14 and not(NORTH and q.intersects(OLD))]; bcl=b['class'].to_pylist(); fl=b['num_floors'].to_pylist(); bn=nm(b)
P0=[]; 
for i in keep:
    q=bg[i]; q=max(q.geoms,key=lambda a:a.area) if q.geom_type!='Polygon' else q; q=Polygon(q.exterior).simplify(.35)
    if q.distance(Point(622.5,318))<3 and q.area<260: continue # the base of Yermak
    if q.is_valid and q.area>14: P0.append((i,shapely.geometry.polygon.orient(q,1)))
bt=STRtree([q for _,q in P0])
roads=[]; foot=[]; deg=collections.Counter()
for i,q in enumerate(g):
    if sub[i]!='road' or not q.intersects(area): continue
    k=cls[i]
    if k in('footway','path','steps','cycleway','bridleway'):
        foot.append((q,sc[i])); continue
    if k not in HW: continue
    L=con[i] or []
    for c in L: deg[c['connector_id']]+=1 if c['at'] in(0,1) or c['at']<1e-6 or c['at']>1-1e-6 else 2
    roads.append((i,q,k))
RO=[]; NM=['']; nid={'':0}
for i,q,k in roads:
    ow=oneway(acc[i]); hw=HW[k][0 if ow else 1]; n=names[i] or ''; nid.setdefault(n,len(nid)); near=bt.query(q.buffer(hw+1)); 
    if len(near): dmin=np.percentile([q.distance(P0[j][1]) for j in near],8); hw=max(min(hw,dmin-.5),min(hw,2.1))
    # split where streets meet: paint stops short of the crossing
    at=sorted({0.,1.}|{c['at'] for c in con[i] or [] if deg[c['connector_id']]>=3}); node={c['at']:deg[c['connector_id']] for c in con[i] or []}; Ln=q.length
    for a,z in zip(at,at[1:]):
        p=shapely.ops.substring(q,a*Ln,z*Ln) if hasattr(shapely,'ops') else None
        if p is None or p.geom_type!='LineString' or p.length<1: continue
        p=beyond(p.intersection(area.buffer(120)),120); p=max(p.geoms,key=lambda x:x.length) if p.geom_type=='MultiLineString' else p
        if p.geom_type!='LineString' or p.length<1: continue
        p=p.simplify(.12); RO.append(dict(p=np.array(p.coords)[:,:2],k=KIND[k],hw=hw,sw=SW.get(k,0),ow=ow,n=nid[n],t0=node.get(a,0)>=3,t1=node.get(z,0)>=3,L=p.length))
NM=[a for a,_ in sorted(nid.items(),key=lambda t:t[1])]; print('streets',len(RO),'names',len(NM),'km',round(sum(r['L'] for r in RO)/1000)); lines=[LineString(r['p']) for r in RO]; rt=STRtree(lines)
def rdist(p): # distance from a point to the nearest road edge
    j=rt.query(p.buffer(14)); return min([lines[i].distance(p)-RO[i]['hw'] for i in j],default=14)
# ---- houses
def lm(t,*a): return any(w in t for w in a)
B=[]; core=Point(60,560)
for i,q in P0:
    j=rt.query(q); ov=max([q.intersection(lines[m].buffer(RO[m]['hw']*.8)).area for m in j],default=0)
    if ov>.30*q.area or(ov>8 and q.area<200): continue
    k=bcl[i] or ''; a=q.area; f=fl[i]; n=(bn[i] or ''); c=q.centroid; dc=c.distance(core); old=dc<900; mr=q.minimum_rotated_rectangle; e=np.array(mr.exterior.coords); w=sorted([np.hypot(*(e[1]-e[0])),np.hypot(*(e[2]-e[1]))]); asp=w[1]/max(w[0],1)
    low=n.lower(); big=a>420
    if lm(low,'собор') and a>2000: t=20
    elif lm(low,'арка'): t=21
    elif lm(low,'церк','храм') and a<1400: t=22
    elif k in('garage','garages') or(a<45 and not f): t=6
    elif k in('industrial','warehouse','hangar','greenhouse') or(a>2500 and not f and k==''): t=5
    elif k=='apartments' or(f and f>=4) or(k=='residential' and big): t=3 if (f or 5)>=7 else 2
    elif k in('commercial','retail','supermarket','kiosk'): t=4
    elif k in('school','university','college','hospital','public','office','government','civic','train_station','kindergarten','museum','theatre'): t=1
    elif k in('house','detached','semidetached_house') and a<260: t=7
    elif a<190: t=7 if not(old and R.random()<.25) else 0
    elif big and asp>3.2 and w[0]<17 and not old: t=2
    elif old: t=0 if R.random()<.5 else 1
    else: t=7 if a<260 else(0 if R.random()<.6 else 1)
    K=next((v for w_,v in dict(((('музей истории'),23),(('атаманский дворец'),24),(('главный корпус'),25),(('энергетический корпус'),25),(('робототехнический'),25),(('горногеологический'),25),(('лабораторный корпус'),25),(('театр драмы'),26),(('дом офицеров'),24),(('администрация нов'),27))).items() if w_ in low),None)
    if K: t=K; f=f or(3 if K==25 else 2)
    if not f: f={0:1+(R.random()<.62 if a>150 else R.random()<.2)+(a>700)*(R.random()<.4),1:2+(a>700)*(R.random()<.5),2:5,3:9,4:1+(a>500),5:1+(a>900),6:1,7:1,20:4,21:3,22:2,23:2,24:2,25:3,26:3,27:3}[t]
    if t==2 and a<300: f=min(f,3)
    f=int(min(16,max(1,round(f)))); rf=0
    if t in(7,0,6) or(t in(1,23,24,25) and f<=3): rf=1 if a/max(mr.area,1)>.86 and w[0]<19 else(2 if t!=6 else 0)
    if t==6: rf=0
    B.append((q,t,f,rf,n))
print('houses',len(B),collections.Counter(x[1] for x in B)); bt=STRtree([x[0] for x in B]); bd=lambda p,r=8:min([B[m][0].distance(p) for m in bt.query(p.buffer(r))],default=r)
# ---- fences of the private quarters, on the building line
F=[]; allr=shapely.unary_union([l.buffer(r['hw']+.8,cap_style='flat') for l,r in zip(lines,RO)]); shapely.prepare(allr)
for l,r in zip(lines,RO):
    if r['k'] not in(3,4,2) or r['L']<18: continue
    for sd in(1,-1):
        band=l.buffer(sd*17,single_sided=True); m=[j for j in bt.query(band) if B[j][0].intersects(band)]
        if len(m)<2 or sum(B[j][1] in(7,6,0) for j in m)<.65*len(m): continue
        dd=np.percentile([l.distance(B[j][0]) for j in m],22); off=min(max(dd+.25,r['hw']+1.7),r['hw']+7.5); c=l.offset_curve(sd*off)
        c=c.difference(allr); 
        for j in bt.query(c): c=c.difference(B[j][0].buffer(.12))
        for q in getattr(c,'geoms',[c]):
            if q.geom_type=='LineString' and q.length>2.2: F.append(np.array(q.simplify(.15).coords))
print('fences',len(F),'km',round(sum(LineString(f).length for f in F)/1000)); ft=STRtree([LineString(f) for f in F])
# ---- lawns, squares, yards
PG=[]; paved=[]; GR=dict(park=1,garden=1,forest=1,cemetery=1,recreation_ground=1,village_green=3,meadow=1,grass=3,flowerbed=3,grassland=1,wood=1,scrub=1,pedestrian=2,parking=4,playground=5,pitch=5)
for tb in('land_use','land','infrastructure'):
    u,ug=tab(tb)
    for q,c in zip(ug,u['class'].to_pylist()):
        if c not in GR or not q.intersects(area) or q.geom_type not in('Polygon','MultiPolygon'): continue
        qq=beyond(q.intersection(area.buffer(60)),60)
        for p in getattr(qq,'geoms',[qq]):
            if p.geom_type=='Polygon' and p.area>6: PG.append((GR[c],p.simplify(.25)))
PG.sort(key=lambda a:a[0]); paved=shapely.unary_union([p for k,p in PG if k in(2,4,5)]).difference(shapely.unary_union([p for k,p in PG if k==3])); shapely.prepare(paved); TRI=[];TK=[]
for k,p in PG:
    for t_ in shapely.constrained_delaunay_triangles(p).geoms: c=np.array(t_.exterior.coords)[:3]; TRI.append(c); TK.append(k)
print('grounds',len(PG),collections.Counter(k for k,_ in PG),'triangles',len(TRI))
# ---- lamps, trees
LMP=[];TR=[];WI=[]
def tk(p,where): k=int(R.choice(5,p=p)); lo,hi=((4.6,7.6),(7.5,12.5),(7.5,12.5),(14,22),(5,11))[k]; return k,R.uniform(lo,hi)*(.85 if where=='s' and k<3 else 1)
def side(l,s_,o): p=l.interpolate(s_); q=l.interpolate(min(l.length,s_+.5)); a=l.interpolate(max(0,s_-.5)); d=np.array([q.x-a.x,q.y-a.y]); d/=np.hypot(*d)+1e-9; return np.array([p.x,p.y])+np.array([-d[1],d[0]])*o,math.atan2(d[1],d[0])
for l,r in zip(lines,RO):
    if r['k']<=3 and r['L']>14:
        st=31 if r['k']<2 else 38; n=int(r['L']/st)
        for i in range(max(1,n)):
            p,a=side(l,(i+.5)*r['L']/max(1,n),r['hw']+.65)
            if rdist(Point(p))>.4 and bd(Point(p),3)>.5 and Point(p).within(area):
                if i and LMP and LMP[-1][4]==id(r): WI.append((len(LMP)-1,len(LMP)))
                LMP.append((*p,a,8.6 if r['k']<2 else 7.4,id(r)))
    if r['k']<=4 and r['L']>10:
        for sd in(1,-1):
            t=R.uniform(2,8)
            while t<r['L']-3:
                p,a=side(l,t,sd*(r['hw']+R.uniform(1.3,2.2))); pt=Point(p)
                if R.random()<(.62 if r['k']<3 else .40) and rdist(pt)>.9 and bd(pt)>2.0 and pt.within(area) and not paved.contains(pt): TR.append((*p,*tk([.52,.30,.15,.01,.02] if r['k']<3 else [.30,.22,.36,.07,.05],'s')))
                t+=R.uniform(6,12)
lt=STRtree([Point(a[:2]) for a in LMP]); TR=[t for t in TR if len(lt.query(Point(t[:2]).buffer(2.4)))==0]; n0=len(TR)
u,ug=tab('land_use'); uc=u['class'].to_pylist(); parks=[q for q,c in zip(ug,uc) if c in('park','garden','grass','forest','cemetery','recreation_ground','village_green','meadow','flowerbed') and q.intersects(area) and q.geom_type in('Polygon','MultiPolygon')]
for q in parks:
    q=q.intersection(area); x0,z0,x1,z1=q.bounds; shapely.prepare(q)
    for _ in range(int(min(6000,(x1-x0)*(z1-z0)/85))):
        pt=Point(R.uniform(x0,x1),R.uniform(z0,z1))
        if q.contains(pt) and rdist(pt)>1.2 and bd(pt)>2.5 and not paved.contains(pt) and R.random()<.62: TR.append((pt.x,pt.y,*tk([.26,.34,.20,.07,.13],'p')))
n1=len(TR); cx=R.uniform(BX[0],BX[2],26000); cz=R.uniform(BX[1],BX[3],26000)
for x,z in zip(cx,cz):
    pt=Point(x,z)
    if len(TR)-n1>9000: break
    e=bd(pt,16)
    if 1.8<e<16 and rdist(pt)>4 and not paved.contains(pt): TR.append((x,z,*tk([.34,.16,.40,.05,.05],'y')))
print('lamps',len(LMP),'trees',n0,n1-n0,len(TR)-n1)
# spruces along the museum
for m in B:
    if m[1]==23:
        c=np.array(m[0].exterior.coords)
        for a,b_ in zip(c,c[1:]):
            l=np.hypot(*(b_-a)); n_=np.array([(b_-a)[1],-(b_-a)[0]])/max(l,.1); q=(a+b_)/2+n_*4
            if l>9 and rdist(Point(q))<11 and bd(Point(q))>2:
                for t in np.arange(3,l-2,4.2): p=a+(b_-a)*t/l+n_*3.4; TR.append((*p,4,R.uniform(2.4,3.6)))
# ---- crossings, lights, stops, trams
inf,ig=tab('infrastructure'); ic=inf['class'].to_pylist(); iN=nm(inf); ZB=[];SIG=[];BUS=[]
def onroad(q,mx,kk=5):
    b_=None
    for m in rt.query(q.buffer(mx+8)):
        if RO[m]['k']>kk: continue
        d=lines[m].distance(q)
        if d<mx+(RO[m]['hw'] if mx>3 else 0) and(b_ is None or d<b_[0]): b_=(d,m)
    return b_ and b_[1]
def dirat(m,q): l=lines[m]; t=l.project(q); a=l.interpolate(max(0,t-.6)); c=l.interpolate(min(l.length,t+.6)); return l.interpolate(t),math.atan2(c.y-a.y,c.x-a.x)
for q,c,n_ in zip(ig,ic,iN):
    if q.geom_type!='Point' or not q.within(area): continue
    if c=='crossing':
        m=onroad(q,1.5,4)
        if m is not None and RO[m]['k']<4 and all((q.x-z[0])**2+(q.y-z[1])**2>9 for z in ZB): p,a=dirat(m,q); ZB.append((p.x,p.y,a,RO[m]['hw']))
    if c=='traffic_signals':
        m=onroad(q,2.,4)
        if m is not None: p,a=dirat(m,q); hw=RO[m]['hw']+.7; SIG.append((p.x-math.sin(a)*hw,p.y+math.cos(a)*hw,a)); 
        if m is not None and not RO[m]['ow']: SIG.append((p.x+math.sin(a)*hw,p.y-math.cos(a)*hw,a+math.pi))
    if c=='bus_stop':
        m=onroad(q,14.,4)
        if m is not None:
            p,a=dirat(m,q); s_=np.sign(-(q.x-p.x)*math.sin(a)+(q.y-p.y)*math.cos(a)) or 1; o=RO[m]['hw']+2.1; X_,Z_=p.x-math.sin(a)*o*s_,p.y+math.cos(a)*o*s_
            if bd(Point(X_,Z_))>2.2 and rdist(Point(X_,Z_))>.8: BUS.append((X_,Z_,a if s_>0 else a+math.pi))
TM=[]
for i_,q in enumerate(g):
    if cls[i_]=='tram' and q.intersects(area):
        p=q.intersection(area); p=max(p.geoms,key=lambda x:x.length) if p.geom_type!='LineString' else p; TM.append(np.array(p.simplify(.08).coords)[:,:2])
keepT=[]; st_=STRtree([Point(z[:2]) for z in ZB+SIG+BUS])
for t in TR:
    if len(st_.query(Point(t[:2]).buffer(2.2)))==0: keepT.append(t)
TR=keepT; print('crossings',len(ZB),'lights',len(SIG),'stops',len(BUS),'tram km',round(sum(LineString(t).length for t in TM)/1000,1))
# ---- shops: the real names on the wall that looks at the street
import re
pt,pg=tab('place'); pn=nm(pt); pc=pt['basic_category'].to_pylist(); SHOP=[]; used=[]; CH=[('магнит',0),('пят',0),('чижик',1),('fix price',1),('сбер',2),('втб',3),('мтс',0),('мегафон',2),('wildberries',4),('ozon',3),('сдэк',2),('почта',3),('эльдорадо',0),('связной',4),('аптека',2),('роснефть',1),('агрокомплекс',2),('стомат',3),('банк',2)]; seen=set()
bad=re.compile(r'военн|воинск|в/ч|кпп|гарнизон|[^0-9A-Za-zА-Яа-яЁё №"«»\-&.\'’!+]|матвеев|instagram|_|новости|news|фест|клуб "икар|профсоюз|ппо |паспортный|муниц|росреестр|войск|памятник|арка|площад|сад |парк|школ|колледж|храм|церк|собор|общежит|корпус|университ|институт|npi|куксы|калинин|студенч',re.I)
for q,n_,c in zip(pg,pn,pc):
    if not n_ or not q.within(area): continue
    n_=re.sub(r'\s*(г\. ?)?новочеркасск[а-я]*|novocherkassk','',n_,flags=re.I).strip(' ,.-|'); n_=re.sub(r'^(магазин|салон-магазин|кафе|бар|ресторан|салон красоты|стоматология|тц|торговый центр)\s+["«](.+?)["»]$',r'\2',n_,flags=re.I).strip('"«» ')
    if not 2<len(n_)<24 or bad.search(n_) or len(n_.split())>3: continue
    b_=None
    for m in bt.query(q.buffer(28)):
        if B[m][1] in(6,7,20,21,22,5): continue
        c_=np.array(B[m][0].exterior.coords); dq=B[m][0].distance(q)
        for a,e in zip(c_,c_[1:]):
            l=np.hypot(*(e-a))
            if l<4: continue
            nx_=np.array([(e-a)[1],-(e-a)[0]])/l; t=np.clip(((np.array([q.x,q.y])-a)@(e-a))/l,2.,l-2.); p=a+(e-a)*t/l; rd_=rdist(Point(p+nx_*3)); sc=dq*1.2+np.hypot(*(p-[q.x,q.y]))*.5+rd_*1.1
            if any((p[0]-w[0])**2+(p[1]-w[1])**2<30 for w in used): sc+=14
            if b_ is None or sc<b_[0]: b_=(sc,p,nx_,l)
    if b_ is None or b_[0]>38 or (n_.lower(),round(b_[1][0]/60),round(b_[1][1]/60)) in seen: continue
    seen.add((n_.lower(),round(b_[1][0]/60),round(b_[1][1]/60))); used.append(b_[1]); lo_=n_.lower(); k=next((v for w_,v in CH if w_ in lo_),5+int(R.integers(0,4))); SHOP.append([n_,round(float(b_[1][0]),1),round(float(b_[1][1]),1),round(math.atan2(b_[2][1],b_[2][0]),3),round(float(min(b_[3]-.6,1.2+len(n_)*.36)),1),k])
print('shops',len(SHOP),[x[0] for x in SHOP][:60])
# ---- parked cars
CAR=[]; ex=STRtree([Point(z[:2]) for z in ZB+SIG+BUS])
for l,r in zip(lines,RO):
    if r['k'] not in(2,3,4,1) or r['L']<30: continue
    t=R.uniform(6,30)
    while t<r['L']-9:
        sd=1 if R.random()<.55 else -1; p,a=side(l,t,sd*(r['hw']+(.55 if r['sw'] else .9))); q=Point(p)
        if q.within(area) and bd(q)>1.7 and len(ex.query(q.buffer(8)))==0 and rdist(q)>.2 and all(np.hypot(T_[0]-p[0],T_[1]-p[1])>2.4 for T_ in []): CAR.append((*p,a+(math.pi if sd<0 else 0)+R.normal()*.03,int(R.integers(0,3)),int(R.integers(0,256))))
        t+=R.exponential(38)+6.5
tt=STRtree([Point(t[:2]) for t in TR]+[Point(t[:2]) for t in LMP]); CAR=[c for c in CAR if len(tt.query(Point(c[:2]).buffer(1.5)))==0]
for k,p in PG:
    if k!=4 or p.area<120: continue
    mr=np.array(p.minimum_rotated_rectangle.exterior.coords); e=mr[1]-mr[0]; f_=mr[2]-mr[1]; 
    if np.hypot(*e)<np.hypot(*f_): e,f_=f_,e
    L_=np.hypot(*e); e/=L_; W_=np.hypot(*f_); f_/=W_; c=(mr[0]+mr[2])/2
    for u_ in np.arange(-L_/2+2,L_/2-2,2.75):
        for v_ in((0,) if W_<11 else(-W_/2+3.2,W_/2-3.2)):
            q=c+e*u_+f_*v_
            if R.random()<.42 and p.buffer(-1.6).contains(Point(q)) and bd(Point(q))>2.6: CAR.append((*q,math.atan2(f_[1],f_[0])+(math.pi if R.random()<.5 else 0),int(R.integers(0,3)),int(R.integers(0,256))))
print('cars',len(CAR))
for q,k in foot: # paths
    if q.intersects(area) and q.length>2:
        p=beyond(q.intersection(area.buffer(60)),60)
        if p.is_empty: continue
        p=max(p.geoms,key=lambda x:x.length) if p.geom_type!='LineString' else p; p=p.simplify(.15); RO.append(dict(p=np.array(p.coords)[:,:2],k=7,hw=1.15,sw=0,ow=False,n=0,t0=False,t1=False,L=p.length))
if not NORTH: sx,sz=(40.092328-LON)*KX,-(47.422327-LAT)*KZ; hd=math.radians(147.26); i=int(np.argmin([l.distance(Point(sx,sz)) if r['k']==0 else 1e9 for l,r in zip(lines,RO)])); p=lines[i].interpolate(lines[i].project(Point(sx,sz))); print('start on',NM[RO[i]['n']],round(p.x),round(p.y),'one way',RO[i]['ow'],'dir',(RO[i]['p'][-1]-RO[i]['p'][0]).round())
PL=[]
for q,t,f,rf,n in B:
    if n and q.area>250 and(t>=20 or lm(n.lower(),'дворец','театр','музей','универмаг','администрац','корпус','дом быта','дом связи','дом офицеров')): PL.append((n,round(q.centroid.x),round(q.centroid.y),round(math.sqrt(q.area))))
# ---- pack: everything in decimetres
buf=bytearray(); M={}
def put(k,a,t):
    while len(buf)%4: buf.append(0)
    a=np.asarray(a,t).ravel(); M[k]=[len(buf),len(a),t]; buf.extend(a.tobytes())
CT='<i4' if PERS else '<i2'; q=lambda a:np.round((np.asarray(a)[...,:2]+[0,OZ])*10).astype(int)
put('h',np.round((H-H.min())*50),'<u2'); M['grid']=[NX,NZ,-2300,GZ0,20,round(float(H.min()),1)]
put('rp',np.vstack([q(r['p']) for r in RO]),CT); put('rn',[len(r['p']) for r in RO],'<u2'); put('ri',[[r['k'],round(r['hw']*20),round(r['sw']*20),r['ow']|(r['t0']<<1)|(r['t1']<<2)] for r in RO],'u1'); put('rs',[r['n'] for r in RO],'<u2')
V=[np.array(x[0].exterior.coords)[:-1] for x in B]; put('bp',np.vstack([q(v) for v in V]),CT); put('bn',[len(v) for v in V],'<u2'); put('bi',[[x[1],x[2],x[3],R.integers(0,256)] for x in B],'u1')
put('fp',np.vstack([q(f) for f in F]),CT); put('fn',[len(f) for f in F],'<u2'); put('lp',[[*q(a[:2]),round(a[2]*1000),round(a[3]*10)] for a in LMP],CT); put('tp',[q(t[:2]) for t in TR],CT); put('ti',[[t[2],min(255,round(t[3]*12))] for t in TR],'u1'); put('zb',[[*q(a[:2]),round(a[2]*1000),round(a[3]*20)] for a in ZB],CT); put('sg',[[*q(a[:2]),round(math.remainder(a[2],2*math.pi)*1000)] for a in SIG],CT); put('bs',[[*q(a[:2]),round(math.remainder(a[2],2*math.pi)*1000)] for a in BUS],CT); put('gt',q(np.array(TRI).reshape(-1,2)),CT); put('gk',TK,'u1'); put('mp',np.vstack([q(t) for t in TM]) if TM else [],CT); put('mn',[len(t) for t in TM],'<u2'); put('wi',WI,'<u2'); put('ca',[[*q(a[:2]),round(math.remainder(a[2],2*math.pi)*1000)] for a in CAR],CT); put('ck',[[a[3],a[4]] for a in CAR],'u1')
M.update(dict(shops=SHOP,names=NM,places=PL,oz=OZ,box=BX,**(dict(end=[round(v,1) for v in END]) if PERS else {})) if NORTH else dict(shops=SHOP,sobor=[701.8,401.1,.890,-.456],ermak=[622.5,318.0],names=NM,places=PL,start=[round(p.x,1),round(p.y,1)],box=BX)); json.dump({'m':M,'b':base64.b64encode(bytes(buf)).decode()},open('/home/user/gloria-y33/page/city/'+('pers' if PERS else 'north' if NORTH else 'map')+'.json','w'),ensure_ascii=False,separators=(',',':')); print('KB',len(buf)//1024,'crossings',len(ZB),'places',len(PL)); print(PL[:40])
