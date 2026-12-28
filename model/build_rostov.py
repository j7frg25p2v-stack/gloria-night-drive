"""Rostov-on-Don, Aksay and the road from Novocherkassk: the same world and the same recipe as build_city.py, cut into tiles that are loaded round the car.
usage: build_rostov.py roads | tiles [i_j ...] | pack      data: Overture Maps (OpenStreetMap contributors, Microsoft footprints, ODbL), Terrain Tiles"""
import sys,os,json,base64,math,collections,pickle,re,time,numpy as np,shapely
D='/tmp/claude-0/s/013309093350/scratchpad/wide/'; sys.path.insert(0,D); os.chdir(D); OUTD='/tmp/claude-0/s/013309093350/scratchpad/wide/out/'
from prepr import tab,nm,LON,LAT,KX,KZ,TX0,TY0,Z
from scipy.ndimage import gaussian_filter,map_coordinates
from shapely import STRtree,LineString,Point,Polygon,box
import shapely.ops
RECT=box(-49000,-17500,14000,37500); TS=2560; MODE=sys.argv[1] if len(sys.argv)>1 else ''
HW=dict(motorway=(5.7,9.),trunk=(5.3,7.8),primary=(4.6,7.0),secondary=(4.1,5.8),tertiary=(3.7,4.5),residential=(2.9,3.2),unclassified=(3.0,3.3),service=(2.1,2.4),living_street=(2.4,2.6),pedestrian=(3.,3.),track=(1.9,2.),unknown=(2.2,2.4)); SW=dict(primary=3.2,secondary=3.0,tertiary=2.4,residential=1.5,unclassified=1.0,living_street=1.4,pedestrian=.6); KIND=dict(motorway=0,trunk=0,primary=0,secondary=1,tertiary=2,residential=3,unclassified=3,living_street=4,service=4,pedestrian=5,track=6,unknown=4)
def relief(x,z):    # metres above the sea, smoothed as in the town
    lon=np.asarray(x)/KX+LON; lat=-np.asarray(z)/KZ+LAT; tx=(lon+180)/360*2**Z*256-TX0*256-.5; ty=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*2**Z*256-TY0*256-.5; return map_coordinates(DEM(),[ty,tx],order=1,mode='nearest')
_d=[None]
def DEM():
    if _d[0] is None:
        f=D+'dem_s.npy'
        if not os.path.exists(f):
            a=np.load(D+'dem.npy'); 
            for _ in range(60):
                b=a<-15
                if not b.any(): break
                m=(~b).astype(np.float32); s=gaussian_filter(np.where(b,0,a),2); w=gaussian_filter(m,2); a=np.where(b&(w>.02),s/np.maximum(w,.02),a); a=np.where(a<-15,np.where(w>.02,a,-999),a)
            a=np.maximum(a,-1.); np.save(f,gaussian_filter(a,6.5))
        _d[0]=np.load(f,mmap_mode='r')
    return _d[0]
def mil(): lu,lg=tab('land_use'); return shapely.unary_union([q for q,c,t_ in zip(lg,lu['class'].to_pylist(),lu['subtype'].to_pylist()) if 'milit' in f'{c}{t_}' and q.geom_type in('Polygon','MultiPolygon')])
def old():      # what the page has already as three files of its own: the town, its north, the road to Persianovsky and the village
    f=D+'old_area.pkl'
    if not os.path.exists(f):
        ROUTE=pickle.load(open(D+'../pers/route.pkl','rb'))[0]; a=LineString(ROUTE).buffer(330).union(box(450,-11780,1720,-10900)).intersection(box(-500,-12000,1900,-4780)).difference(mil().buffer(6)); a=max(getattr(a,'geoms',[a]),key=lambda q:q.area); pickle.dump(shapely.unary_union([box(-1950,-1550,1950,1750),box(-1000,-4780,1550,-1550),a]).buffer(0),open(f,'wb'))
    return pickle.load(open(f,'rb'))
OLD=old() if MODE else None
OLDR=[q for q in pickle.load(open(D+'old_roads.pkl','rb'))]
def area(): MIL=mil().buffer(6); return RECT.difference(OLD).difference(MIL).buffer(0),MIL
def oneway(a): return any((q.get('access_type')=='denied') and ((q.get('when') or {}).get('heading') in('backward','forward')) and not (q.get('when') or {}).get('mode') for q in (a or []))
if MODE=='roads':
    t0=time.time(); AREA,MIL=area(); shapely.prepare(AREA); print('area km2',round(AREA.area/1e6),[round(v) for v in AREA.bounds],flush=True); OL=shapely.unary_union([LineString(q[0]) for q in OLDR if len(q[0])>1]); AB=RECT.buffer(60).difference(MIL).difference(OLD.union(OL.buffer(2.))); shapely.prepare(AB)
    s,g=tab('segment'); cls=s['class'].to_pylist(); sub=s['subtype'].to_pylist(); sc=s['subclass'].to_pylist(); names=nm(s); con=s['connectors'].to_pylist(); acc=s['access_restrictions'].to_pylist(); fl=s['road_flags'].to_pylist(); inn=AB.intersects(g) if hasattr(AB,'intersects') else [AB.intersects(q) for q in g]; inn=shapely.intersects(AB,g)
    b,bg=tab('building',['geometry','bbox']); bg=[q for q in np.asarray(bg)[shapely.intersects(shapely.box(*AREA.bounds),bg)]]; bt=STRtree(bg); print('houses round',len(bg),round(time.time()-t0),flush=True)
    deg=collections.Counter(); roads=[]; foot=[]; rail=[]
    for i,q in enumerate(g):
        if not inn[i]: continue
        if sub[i]=='rail': rail.append((q,cls[i])); continue
        if sub[i]!='road': continue
        k=cls[i]
        if k in('footway','path','steps','cycleway','bridleway'): foot.append((q,sc[i])); continue
        if k not in HW: continue
        for c in con[i] or []: deg[c['connector_id']]+=1 if c['at']<1e-6 or c['at']>1-1e-6 else 2
        roads.append((i,q,k))
    print('roads',len(roads),'paths',len(foot),round(time.time()-t0),flush=True); RO=[]; NM=['']; nid={'':0}
    for i,q,k in roads:
        ow=oneway(acc[i]); lk=sc[i]=='link'; hw=2.7 if lk and ow else HW[k][0 if ow else 1]; n=names[i] or ''; nid.setdefault(n,len(nid)); big=k in('motorway','trunk')
        if not big:
            near=bt.query(q.buffer(hw+1),predicate='intersects')
            if len(near): dmin=np.percentile([q.distance(bg[j]) for j in near],8); kk=KIND[k]; hw=max(min(hw,dmin-.5),min(hw,(3.0,3.0,2.9,2.4,2.1)[min(kk,4)] if ow else (3.8,3.6,3.3,2.7,2.1)[min(kk,4)]))
        at=sorted({0.,1.}|{c['at'] for c in con[i] or [] if deg[c['connector_id']]>=3}); node={c['at']:deg[c['connector_id']] for c in con[i] or []}; Ln=q.length; BR=[f.get('between') or [0,1] for f in (fl[i] or []) if 'is_bridge' in (f.get('values') or [])]; TU=any('is_tunnel' in (f.get('values') or []) for f in (fl[i] or []))
        # long streets are cut every quarter of a kilometre, so that a piece belongs to one tile
        cuts=[]
        for a,z in zip(at,at[1:]):
            m=max(1,int(np.ceil((z-a)*Ln/260))); 
            for w in range(m): cuts.append((a+(z-a)*w/m,a+(z-a)*(w+1)/m,w==0 and node.get(a,0)>=3,w==m-1 and node.get(z,0)>=3))
        for a,z,j0,j1 in cuts:
            p=shapely.ops.substring(q,a*Ln,z*Ln)
            if p.geom_type!='LineString' or p.length<1: continue
            if not AB.contains(p):
                p=p.intersection(AB); p=max(p.geoms,key=lambda x:x.length) if p.geom_type in('MultiLineString','GeometryCollection') and len(p.geoms) else p
                if p.geom_type!='LineString' or p.length<1: continue
            p=p.simplify(.20); mid=(a+z)/2; RO.append(dict(p=np.round(np.array(p.coords)[:,:2],1),k=KIND[k],hw=hw,sw=0 if big or lk else SW.get(k,0),ow=ow,n=nid[n],t0=j0,t1=j1,L=p.length,br=any(u-1e-6<=mid<=v+1e-6 for u,v in BR) and not TU,c=k))
    NM=[a for a,_ in sorted(nid.items(),key=lambda t:t[1])]; print('pieces',len(RO),'names',len(NM),'km',round(sum(r['L'] for r in RO)/1000),'bridges',sum(r['br'] for r in RO),round(time.time()-t0),flush=True)
    # ---- the ends that meet the streets of the old files are put exactly on them: on an end where there is one, else on the line, and the page makes a crossing there
    from scipy.spatial import cKDTree
    O=[q[0] for q in OLDR if q[1]<=4 and len(q[0])>1]; ot=cKDTree(np.vstack([[p[0],p[-1]] for p in O])); oe=np.vstack([[p[0],p[-1]] for p in O]); ol=[LineString(p) for p in O]; os_=STRtree(ol); BO=OLD.union(OL.buffer(2.)).boundary; shapely.prepare(BO); JN=[]; sn=0
    for r in RO:
        if r['k']>4: continue
        for e in(0,-1):
            p=Point(r['p'][e])
            if BO.distance(p)>1.: continue
            d,i=ot.query(r['p'][e]); j=os_.nearest(p); dd=ol[j].distance(p)
            if d<8: r['p'][e]=oe[i]; sn+=1
            elif dd<6: q=ol[j].interpolate(ol[j].project(p)); r['p'][e]=np.round([q.x,q.y],1); JN.append(r['p'][e].tolist())
        r['L']=float(np.hypot(*np.diff(r['p'],axis=0).T).sum())
    print('joined',sn,'on a line',len(JN)); RO=[r for r in RO if r['L']>.5]
    pickle.dump(dict(JN=JN,RO=RO,NM=NM,foot=[(q,k) for q,k in foot],rail=rail,AREA=AREA,MIL=MIL),open('roads.pkl','wb'))
def lm(t,*a): return any(w in t for w in a)
def put_(buf,M,k,a,t):
    while len(buf)%4: buf.append(0)
    a=np.asarray(a,t).ravel(); M[k]=[len(buf),len(a),t]; buf.extend(a.tobytes())
if MODE in('tiles','pack','decks'):
    G=pickle.load(open('roads.pkl','rb')); RO,NM,FOOT,RAIL,AREA,MIL=(G[k] for k in('RO','NM','foot','rail','AREA','MIL'))
    if MODE=='tiles': RO=RO+[dict(p=np.asarray(p,float),k=k,hw=float(hw),sw=0,ow=False,n=0,t0=0,t1=0,L=float(np.hypot(*np.diff(np.asarray(p,float),axis=0).T).sum()),br=False,c='old',old=1) for p,k,hw,_,_ in OLDR if len(p)>1]      # the streets of the old files: nothing new may stand on them
    lines=np.array([LineString(r['p']) for r in RO]); rt=STRtree(lines); MID=np.array([r['p'][len(r['p'])//2] if len(r['p'])>2 else r['p'].mean(0) for r in RO]); TID=np.floor(MID/TS).astype(int)
    CORES=[(Point(-27900,21500),2700),(Point(-25000,20900),1500),(Point(-17900,18600),700)]
    TILES=[(i,j) for i in range(int(AREA.bounds[0]//TS),int(AREA.bounds[2]//TS)+1) for j in range(int(AREA.bounds[1]//TS),int(AREA.bounds[3]//TS)+1) if AREA.intersection(box(i*TS,j*TS,(i+1)*TS,(j+1)*TS)).area>3000]
if MODE=='tiles':
    b,bg=tab('building'); bg=np.asarray(bg); bcl=b['class'].to_pylist(); bfl=b['num_floors'].to_pylist(); bn=nm(b); bt0=STRtree(bg); foot=np.array([q for q,_ in FOOT]); ft0=STRtree(foot); rail=np.array([q for q,_ in RAIL]); rkc=[k for _,k in RAIL]; rl0=STRtree(rail)
    GR=dict(park=1,garden=1,forest=1,cemetery=1,recreation_ground=1,village_green=3,meadow=1,grass=3,flowerbed=3,grassland=1,wood=1,scrub=1,pedestrian=2,parking=4,playground=5,pitch=5,beach=5,sand=5); LG=[]
    for tb in('land_use','land','infrastructure'):
        u,ug=tab(tb)
        for q,c in zip(ug,u['class'].to_pylist()):
            if c in GR and q.geom_type in('Polygon','MultiPolygon'): LG.append((q if q.is_valid else q.buffer(0),GR[c],c))
    lg0=STRtree([q for q,_,_ in LG]); w,wg=tab('water'); WG=[(q if q.is_valid else q.buffer(0),n) for q,n in zip(wg,nm(w)) if q.geom_type in('Polygon','MultiPolygon') and q.area>150]; wt0=STRtree([q for q,_ in WG]); inf,ig=tab('infrastructure'); ic=inf['class'].to_pylist(); ig=np.asarray(ig); it0=STRtree(ig); pt,pg=tab('place'); pg=np.asarray(pg); pn=nm(pt); pt0=STRtree(pg)
    WL={}
    def wlevel(m): # the level of a water: low part of its shore
        if m not in WL: q=WG[m][0]; c=np.vstack([np.array(p.exterior.coords) for p in getattr(q,'geoms',[q])]); WL[m]=float(np.clip(np.percentile(relief(c[:,0],c[:,1]),12),-.5,200))
        return WL[m]
    CH=[('магнит',0),('пят',0),('чижик',1),('fix price',1),('сбер',2),('втб',3),('мтс',0),('мегафон',2),('wildberries',4),('ozon',3),('сдэк',2),('почта',3),('эльдорадо',0),('связной',4),('аптека',2),('роснефть',1),('агрокомплекс',2),('стомат',3),('банк',2)]
    bad=re.compile(r'военн|воинск|в/ч|кпп|гарнизон|[^0-9A-Za-zА-Яа-яЁё №"«»\-&.\'’!+]|instagram|_|новости|news|фест|профсоюз|ппо |паспортный|муниц|росреестр|войск|памятник|арка|площад|сад |парк|школ|колледж|храм|церк|собор|общежит|корпус|университ|институт|полици|фсб|суд|прокурат|тюрьм|сизо|колони|студенч|\bип\b|адвокат|нотариус|[А-ЯЁ][а-яё]+ [А-ЯЁ]\.',re.I)
def ring(q):      # yards are joined to the outline by a cut, so that one closed line describes the house
    q=max(q.geoms,key=lambda a:a.area) if q.geom_type!='Polygon' else q; e=np.array(shapely.geometry.polygon.orient(q,1).exterior.coords)[:-1]
    for h in shapely.geometry.polygon.orient(q,1).interiors:
        c=np.array(h.coords)[:-1]; d=np.hypot(e[:,None,0]-c[None,:,0],e[:,None,1]-c[None,:,1]); i,j=np.unravel_index(d.argmin(),d.shape); c=np.vstack([c[j:],c[:j+1]]); e=np.vstack([e[:i+1],c,e[i:]])
    return e
if MODE=='decks':
    # ---- decks: bridges that really stand above the ground; the heights along a chain come from its ends
    # the second half of a twin bridge often starts later in the map than the first: its approach on a bank becomes a bridge as well
    BL_=[LineString(r['p']) for r in RO]; BT=STRtree(BL_); wet0=lambda m:False
    def twin(m,only):
        r=RO[m]; l=BL_[m]; o=[]
        for k in BT.query(l.buffer(26)):
            if k==m or not RO[k]['ow'] or RO[k]['n']!=r['n'] or not RO[k]['br'] or RO[k]['L']<60: continue
            a=r['p'][-1]-r['p'][0]; b=RO[k]['p'][-1]-RO[k]['p'][0]
            if a@b/(np.hypot(*a)*np.hypot(*b)+1e-9)<-.96: o.append(k)
        return o
    for m,r in enumerate(RO):
        if r['br'] or not r['ow'] or r['k']>2 or r['L']<30: continue
        o=twin(m,1)
        if o and sum(min(BL_[k].distance(BL_[m].interpolate(t,normalized=True)) for k in o)<26 for t in np.linspace(.05,.95,10))>=8: r['br']=True; print('twin',NM[r['n']],round(r['L']),r['p'][0].round())
    deg=collections.defaultdict(list); key=lambda p:(round(p[0]*2),round(p[1]*2))
    for m,r in enumerate(RO):
        if r['br']: deg[key(r['p'][0])].append((m,0)); deg[key(r['p'][-1])].append((m,1))
    allend=collections.Counter(); 
    for r in RO:
        if not r['br'] and r['k']<=6: allend[key(r['p'][0])]+=1; allend[key(r['p'][-1])]+=1
    g=lambda p:float(relief(np.array([p[0]]),np.array([p[1]]))[0]); hh={n:g((n[0]/2,n[1]/2)) for n in deg}; fix={n for n in deg if allend[n] or len(deg[n])==1}
    w,wg=tab('water'); WG=[q if q.is_valid else q.buffer(0) for q in wg if q.geom_type in('Polygon','MultiPolygon') and q.area>150]; wt=STRtree(WG)
    for _ in range(3000):
        d=0
        for n,L in deg.items():
            if n in fix: continue
            s=ws=0
            for m,e in L: o=key(RO[m]['p'][-1 if e==0 else 0]); c=1/max(RO[m]['L'],1); s+=hh[o]*c; ws+=c
            v=s/ws; d=max(d,abs(v-hh[n])); hh[n]=v
        if d<.002: break
    for _ in range(12):   # both halves of a twin bridge keep one level
        nw={}
        for n,L in deg.items():
            if n in fix: continue
            P_=Point(n[0]/2,n[1]/2); hs=[]
            for m,_e in L:
                if RO[m]['ow']:
                    for k in twin(m,0):
                        t=BL_[k].project(P_)
                        if .5<t<BL_[k].length-.5 and BL_[k].distance(P_)<26: a_,b_=hh[key(RO[k]['p'][0])],hh[key(RO[k]['p'][-1])]; hs.append(a_+(b_-a_)*t/BL_[k].length)
            if hs: nw[n]=(hh[n]+np.mean(hs))/2
        hh.update(nw)
    # chains that hang above the ground by more than two metres somewhere
    seen=set(); DK=[]
    for m0,r0 in enumerate(RO):
        if not r0['br'] or m0 in seen: continue
        st=[m0]; seen.add(m0); ch=[]
        while st:
            m=st.pop(); ch.append(m)
            for e in(0,-1):
                n=key(RO[m]['p'][e])
                if n in fix: continue
                for k,_ in deg[n]:
                    if k not in seen: seen.add(k); st.append(k)
        mx=0; wet=False
        for m in ch:
            p=RO[m]['p']; l=LineString(p); a,b=hh[key(p[0])],hh[key(p[-1])]
            for t in np.linspace(0,1,max(3,int(l.length/8))): q=l.interpolate(t,normalized=True); mx=max(mx,a+(b-a)*t-g((q.x,q.y)))
            wet|=len(wt.query(l,predicate='intersects'))>0
        if mx>2.0 or(wet and mx>.8):
            for m in ch: p=RO[m]['p']; DK.append((m,round(hh[key(p[0])],2),round(hh[key(p[-1])],2),1 if wet else 0))
    print('decks',len(DK),'over water',sum(d[3] for d in DK),[(NM[RO[d[0]]['n']],d[1],d[2],round(RO[d[0]]['L'])) for d in DK if d[3]][:30])
    pickle.dump(DK,open('decks.pkl','wb')); print('Ворошиловский',[(d,RO[d[0]]['p'][0].round().tolist()) for d in DK if 'Ворошиловский мост' in NM[RO[d[0]]['n']]])
if MODE in('tiles','pack'):
    DK=pickle.load(open('decks.pkl','rb')); q_={d[0] for d in DK}
    for m,r in enumerate(RO): r['br']=m in q_; r['lw']=False      # only real bridges: a flat one is an ordinary street
    for d in DK:      # a ramp that comes down to the ground: nothing may stand on it, though it counts as a bridge
        p=RO[d[0]]['p']; t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,1,9); x=np.interp(u*t[-1],t,p[:,0]); z=np.interp(u*t[-1],t,p[:,1]); cl_=d[1]+(d[2]-d[1])*u-relief(x,z); RO[d[0]]['lw']=bool(cl_.min()<3.4); w=u[cl_<7.5]; RO[d[0]]['lowg']=shapely.ops.substring(LineString(p),max(0,w.min()-.07)*t[-1],min(1,w.max()+.07)*t[-1]).buffer(RO[d[0]]['hw']+.9) if len(w) else None
STL=json.load(open('stela.json')) if os.path.exists('stela.json') else dict(st=[],sn=[],R={})
LIM=json.load(open('lim.json')) if os.path.exists('lim.json') else dict(lm=[],v=None,o=[])
def tile(q):
    i,j=q; t0=time.time(); R=np.random.default_rng(abs(i)*1000+abs(j)); T_=box(i*TS,j*TS,(i+1)*TS,(j+1)*TS); A=AREA.intersection(T_); shapely.prepare(A); TB=T_.buffer(40); X0,Z0=i*TS,j*TS; inT=lambda x,z:X0<=x<X0+TS and Z0<=z<Z0+TS
    ri=rt.query(TB,predicate='intersects'); LN=lines[ri]; rr=[RO[k] for k in ri]; rtl=STRtree(LN); mine=[k for k in range(len(ri)) if tuple(TID[ri[k]])==(i,j) and not rr[k].get('old')]
    def rdist(p):
        m=rtl.query(p.buffer(14)); return min([LN[k].distance(p)-rr[k]['hw'] for k in m if not rr[k]['br'] or rr[k]['lw']]+[p.distance(c)-r for c,r in CLR],default=14)      # and nothing stands round a stele
    CLR=[(Point(a[1],a[2]),STL['R'][a[0]]) for a in STL['st'] if T_.buffer(30).contains(Point(a[1],a[2]))]
    # the view of a stele and of a sign from the road is kept free of trees and fences
    cone=lambda x,z,a,L_,w0,w1:Polygon([(x+math.cos(a)*u-math.sin(a)*v,z+math.sin(a)*u+math.cos(a)*v) for u,v in((-2,-w0),(L_,-w1),(L_,w1),(-2,w0))]); VIEW=[cone(a[1],a[2],a[3]+t_,70,STL['R'][a[0]]*.8,STL['R'][a[0]]*.8+6) for a in STL['st'] for t_ in((0,2.0944,4.1888) if a[0]=='ros2' else(0,)) if T_.buffer(90).contains(Point(a[1],a[2]))]+[cone(a[1],a[2],a[3]+math.pi,26,1.6,2.4) for a in STL['sn'] if T_.buffer(30).contains(Point(a[1],a[2]))]+[cone(a[1],a[2],a[3]+math.pi,22,.9,1.6) for a in LIM['lm'] if T_.buffer(30).contains(Point(a[1],a[2]))]; VW=shapely.unary_union(VIEW+[c.buffer(r) for c,r in CLR]) if VIEW or CLR else Polygon(); shapely.prepare(VW)
    # ---- houses
    B=[]
    for m in bt0.query(TB,predicate='intersects'):
        q=bg[m]
        if q.area<15 or q.intersects(OLD): continue
        q=max(q.geoms,key=lambda a:a.area) if q.geom_type!='Polygon' else q; HO=[Polygon(h).simplify(.8) for h in q.interiors if Polygon(h).area>160]; q=Polygon(q.exterior).simplify(.40)
        if not q.is_valid or q.area<15: continue
        c=q.centroid; own=inT(c.x,c.y); HO=sorted([h for h in HO if h.is_valid and h.geom_type=='Polygon' and q.contains(h)],key=lambda h:-h.area)[:3]
        if not AREA.contains(c): continue
        q=shapely.geometry.polygon.orient(q,1); h=rtl.query(q); ov=max([q.intersection(LN[k].buffer(rr[k]['hw']*.8)).area for k in h if not rr[k]['br']],default=0)
        if ov>.30*q.area or(ov>8 and q.area<200): continue
        if any(rr[k].get('lowg') is not None and rr[k]['lowg'].intersects(q) for k in h): continue      # a ramp too low to pass over a house
        cut=[LN[k].buffer(rr[k]['hw']+.55) for k in h if not rr[k]['br'] and rr[k]['k']<=4 and LN[k].distance(q)<rr[k]['hw']+.1]
        if cut:       # a street through an arch or past a corner stays free
            q_=q.difference(shapely.unary_union(cut)).buffer(-.05).buffer(.05,join_style='mitre'); q_=max(q_.geoms,key=lambda a:a.area) if q_.geom_type!='Polygon' and not q_.is_empty else q_
            if q_.is_empty or q_.area<max(15,.35*q.area): continue
            q=shapely.geometry.polygon.orient(Polygon(q_.exterior).simplify(.15),1); HO=[w for w in HO if q.contains(w)]
            if not q.is_valid or any(LN[k].intersects(q) for k in h if not rr[k]['br'] and rr[k]['k']<=4): continue
        k=bcl[m] or ''; a=q.area; f=bfl[m]; n=bn[m] or ''; old=any(c.distance(o)<d for o,d in CORES); mr=q.minimum_rotated_rectangle; e=np.array(mr.exterior.coords); w_=sorted([np.hypot(*(e[1]-e[0])),np.hypot(*(e[2]-e[1]))]); asp=w_[1]/max(w_[0],1); low=n.lower(); big=a>420; u=R.random()
        if lm(low,'церк','храм','собор') and a<2600 and a>60: t=22 if a<1400 else 1
        elif k in('garage','garages') or(a<42 and not f): t=6
        elif k in('industrial','warehouse','hangar','greenhouse') or(a>2600 and not f and k==''): t=5
        elif k in('apartments','dormitory') or(f and f>=4) or(k=='residential' and big): t=3 if (f or 5)>=7 else 2
        elif k in('commercial','retail','supermarket','kiosk'): t=4
        elif k in('school','university','college','hospital','public','office','government','civic','train_station','kindergarten','museum','theatre','hotel'): t=1
        elif k in('house','detached','semidetached_house') and a<280: t=7
        elif a<190: t=7 if not(old and u<.45) else 0
        elif big and asp>3.0 and w_[0]<18 and not old: t=3 if u<.42 else 2
        elif not old and 330<a<950 and asp<1.9 and w_[0]>15 and u<.22: t=3; f=int(R.choice([9,10,12,16]))
        elif old: t=0 if u<.45 else 1
        else: t=7 if a<270 else(0 if u<.5 else 1)
        if not f: f={0:1+(R.random()<.70 if a>150 else R.random()<.3)+(a>600)*(R.random()<.5),1:2+(a>600)*(R.random()<.6)+(old and R.random()<.35),2:5,3:9,4:1+(a>500),5:1+(a>900),6:1,7:1+(R.random()<.16 and a>90),22:2}[t]
        if t==2 and a<300: f=min(f,3)
        f=int(min(25,max(1,round(f)))); rf=0
        if t in(7,0,6) or(t==1 and f<=3): rf=1 if a/max(mr.area,1)>.86 and w_[0]<19 else(2 if t!=6 else 0)
        if t==6: rf=0
        if lm(low,'арена','стадион') and a>6000: t=1; f=5
        if HO: rf=0
        B.append((q.difference(shapely.unary_union(HO)) if HO else q,t,f,rf,n,own))
    bt=STRtree([x[0] for x in B]); bd=lambda p,r=8:min([B[m][0].distance(p) for m in bt.query(p.buffer(r))],default=r)
    # ---- fences on the building line of the private quarters
    F=[]; allr=shapely.unary_union([l.buffer(r['hw']+.8) for l,r in zip(LN,rr) if not r['br']]+[r['lowg'] for r in rr if r.get('lowg') is not None]+[VW]) if len(LN) else Polygon(); shapely.prepare(allr)
    for z in mine:
        l,r=LN[z],rr[z]
        if r['k'] not in(3,4,2) or r['L']<18 or r['br']: continue
        for sd in(1,-1):
            band=l.buffer(sd*17,single_sided=True); m=[k for k in bt.query(band) if B[k][0].intersects(band)]
            if len(m)<2 or sum(B[k][1] in(7,6,0) for k in m)<.65*len(m): continue
            dd=np.percentile([l.distance(B[k][0]) for k in m],22); off=min(max(dd+.25,r['hw']+1.7),r['hw']+7.5); c=l.offset_curve(sd*off).difference(allr)
            far_=[lines[k].buffer(RO[k]['hw']+.8) for k in rt.query(c) if not RO[k]['br']]; c=c.difference(shapely.unary_union(far_)) if far_ else c     # also the streets beyond the edge of the piece
            for k in bt.query(c): c=c.difference(B[k][0].buffer(.12))
            for q in getattr(c,'geoms',[c]):
                if q.geom_type=='LineString' and q.length>2.2: F.append(np.array(q.simplify(.25).coords))
    # ---- grounds and waters
    PG=[]; W=[]; wa=[]
    for m in wt0.query(T_,predicate='intersects'):
        q=WG[m][0].intersection(T_)
        for p in getattr(q,'geoms',[q]):
            if p.geom_type=='Polygon' and p.area>60: W.append((p.simplify(.6),wlevel(m)))
    wu=shapely.unary_union([p for p,_ in W]) if W else Polygon(); shapely.prepare(wu); WNL=[(WG[m][0].intersection(T_.buffer(80)),wlevel(m)) for m in wt0.query(T_.buffer(80),predicate='intersects')]; WNEAR=[p for p,_ in WNL]
    for m in lg0.query(A,predicate='intersects'):
        q=LG[m][0].intersection(A).difference(wu) if W else LG[m][0].intersection(A)
        for p in getattr(q,'geoms',[q]):
            if p.geom_type=='Polygon' and p.area>12: PG.append((LG[m][1],p.simplify(.5),LG[m][2]))
    PG.sort(key=lambda a:a[0]); paved=shapely.unary_union([p for k,p,_ in PG if k in(2,4,5)]).difference(shapely.unary_union([p for k,p,_ in PG if k==3])) if PG else Polygon(); shapely.prepare(paved); TRI=[];TK=[]
    for k,p,_ in PG:
        if p.is_valid:
            for t_ in shapely.constrained_delaunay_triangles(p).geoms: TRI.append(np.array(t_.exterior.coords)[:3]); TK.append(k)
    WT=[];WY=[]; WE=[]
    for p,y in W:
        if not p.is_valid: p=p.buffer(0)
        for t_ in shapely.constrained_delaunay_triangles(p).geoms: WT.append(np.array(t_.exterior.coords)[:3]); WY.append(y)
        # the shore is a wall for the car, the seams between tiles are not
        for rg in [p.exterior,*p.interiors] if p.geom_type=='Polygon' else []:
            q=LineString(rg.coords).difference(T_.exterior.buffer(.6)); q=q.difference(shapely.unary_union([LN[k].buffer(rr[k]['hw']+1.5) for k in rtl.query(q)]) if len(LN) else Polygon())
            for l in getattr(q,'geoms',[q]):
                if l.geom_type=='LineString' and l.length>3: WE.append(np.array(l.simplify(1.2).coords))
    # ---- lamps and trees
    LMP=[];TR=[];WI=[]
    def tk(p,s): k=int(R.choice(5,p=p)); lo,hi=((4.6,7.6),(7.5,12.5),(7.5,12.5),(14,22),(5,11))[k]; return k,R.uniform(lo,hi)*(.85 if s else 1)
    def side(l,s_,o): p=l.interpolate(s_); q=l.interpolate(min(l.length,s_+.5)); a=l.interpolate(max(0,s_-.5)); d=np.array([q.x-a.x,q.y-a.y]); d/=np.hypot(*d)+1e-9; return np.array([p.x,p.y])+np.array([-d[1],d[0]])*o,math.atan2(d[1],d[0])
    for z in mine:
        l,r=LN[z],rr[z]
        if r['br']: continue
        if r['k']<=3 and r['L']>14 and not(r['c'] in('motorway','trunk') and r['p'][0][0]>-15500):
            st=33 if r['k']<2 else 42; n=int(r['L']/st)
            for m in range(max(1,n)):
                p,a=side(l,(m+.5)*r['L']/max(1,n),r['hw']+.65); P_=Point(p)
                if inT(*p) and rdist(P_)>.4 and bd(P_,3)>.5 and A.contains(P_) and not wu.intersects(P_):
                    if m and LMP and LMP[-1][4]==z: WI.append((len(LMP)-1,len(LMP)))
                    LMP.append((*p,a,9.4 if r['k']==0 else 8.6 if r['k']<2 else 7.4,z))
        if r['k']<=4 and r['L']>10:
            for sd in(1,-1):
                t=R.uniform(2,8)
                while t<r['L']-3:
                    if R.random()<(.50 if r['k']<3 else .26):
                        p,a=side(l,t,sd*(r['hw']+R.uniform(1.3,2.4)+(3 if r['sw']==0 and r['k']<1 else 0))); P_=Point(p)
                        if inT(*p) and rdist(P_)>.9 and bd(P_)>2.0 and A.contains(P_) and not paved.contains(P_) and not wu.contains(P_): TR.append((*p,*tk([.50,.32,.15,.01,.02] if r['k']<3 else [.30,.22,.36,.07,.05],1)))
                    t+=R.uniform(6,12)
    lt=STRtree([Point(a[:2]) for a in LMP]); TR=[t for t in TR if len(lt.query(Point(t[:2]).buffer(2.4)))==0]
    for k,p,c in PG:
        if k not in(1,3) or c in('meadow','grassland','scrub'): continue
        x0,z0,x1,z1=p.bounds; shapely.prepare(p); n=int(min(1500,(x1-x0)*(z1-z0)/(120 if c in('park','garden','forest','wood') else 300)))
        for _ in range(n):
            P_=Point(R.uniform(x0,x1),R.uniform(z0,z1))
            if p.contains(P_) and rdist(P_)>1.2 and bd(P_)>2.5 and not paved.contains(P_) and R.random()<.62: TR.append((P_.x,P_.y,*tk([.26,.34,.20,.07,.13],0)))
    n1=len(TR)
    if B:
        for m in R.permutation(len(B))[:3600]: # yards: a tree by a house
            if not B[m][5] or B[m][1] in(5,6): continue
            c=B[m][0].centroid; a=R.uniform(0,6.283); P_=Point(c.x+math.cos(a)*R.uniform(7,20),c.y+math.sin(a)*R.uniform(7,20))
            if len(TR)-n1<2200 and inT(P_.x,P_.y) and bd(P_,3)>1.7 and rdist(P_)>3 and not paved.contains(P_) and not wu.contains(P_): TR.append((P_.x,P_.y,*tk([.34,.16,.42,.05,.03],0)))
    # ---- crossings, lights, stops
    ZB=[];SIG=[];BUS=[]
    def onroad(q,mx,kk=5):
        b_=None
        for m in rtl.query(q.buffer(mx+8)):
            if rr[m]['k']>kk or rr[m]['br']: continue
            d=LN[m].distance(q)
            if d<mx+(rr[m]['hw'] if mx>3 else 0) and(b_ is None or d<b_[0]): b_=(d,m)
        return b_ and b_[1]
    def dirat(m,q): l=LN[m]; t=l.project(q); a=l.interpolate(max(0,t-.6)); c=l.interpolate(min(l.length,t+.6)); return l.interpolate(t),math.atan2(c.y-a.y,c.x-a.x)
    for m_ in it0.query(A,predicate='intersects'):
        q,c=ig[m_],ic[m_]
        if q.geom_type!='Point' or not inT(q.x,q.y): continue
        if c=='crossing':
            m=onroad(q,1.5,4)
            if m is not None and rr[m]['k']<4 and rr[m]['c'] not in('motorway','trunk') and all((q.x-z[0])**2+(q.y-z[1])**2>9 for z in ZB): p,a=dirat(m,q); ZB.append((p.x,p.y,a,rr[m]['hw']))
        if c=='traffic_signals':
            m=onroad(q,2.,4)
            if m is not None:
                hw=rr[m]['hw']+.7; l=LN[m]; t=l.project(q)
                for sd in((1,) if rr[m]['ow'] else (1,-1)):      # the post stands beside every road, drawn back from the junction if needed
                    for u in(0,-3,-6,-9,-12,-16,-20,-25):
                        if not 0<=t+u*sd<=l.length: break
                        p,a=side(l,t+u*sd,hw*sd); P_=Point(p)
                        if inT(*p) and rdist(P_)>.45 and bd(P_)>.4 and not wu.contains(P_):
                            if all((p[0]-w[0])**2+(p[1]-w[1])**2>16 for w in SIG): SIG.append((*p,a if sd>0 else a+math.pi))
                            break
        if c=='bus_stop':
            m=onroad(q,14.,4)
            if m is not None:
                p,a=dirat(m,q); s_=np.sign(-(q.x-p.x)*math.sin(a)+(q.y-p.y)*math.cos(a)) or 1; o=rr[m]['hw']+2.1; X_,Z_=p.x-math.sin(a)*o*s_,p.y+math.cos(a)*o*s_
                if bd(Point(X_,Z_))>2.2 and rdist(Point(X_,Z_))>.8: BUS.append((X_,Z_,a if s_>0 else a+math.pi))
    TM=[]
    for m in rl0.query(A,predicate='intersects'):
        if rkc[m] not in('tram','standard_gauge'): continue
        p=rail[m].intersection(T_)
        for l in getattr(p,'geoms',[p]):
            if l.geom_type=='LineString' and l.length>2: TM.append(np.array(l.simplify(.10).coords)[:,:2])
    st_=STRtree([Point(z[:2]) for z in ZB+SIG+BUS]); TR=[t for t in TR if len(st_.query(Point(t[:2]).buffer(2.2)))==0]
    # ---- names over the shops
    SHOP=[]; used=[]; seen=set()
    for m_ in pt0.query(A,predicate='intersects'):
        q=pg[m_]; n_=pn[m_]
        if not n_ or not inT(q.x,q.y) or len(SHOP)>=64: continue
        if re.search(r'росгвард|войск|воинск|гарнизон',n_ or '',re.I): continue
        n_=re.sub(r'\s*(г\. ?)?(ростов([а-я-]*)|rostov[a-z-]*|на-дону|аксай)','',n_,flags=re.I).strip(' ,.-|'); n_=re.sub(r'^(магазин|салон-магазин|кафе|бар|ресторан|салон красоты|стоматология|тц|торговый центр)\s+["«](.+?)["»]$',r'\2',n_,flags=re.I).strip('"«» ')
        if not 2<len(n_)<24 or bad.search(n_) or len(n_.split())>3: continue
        b_=None
        for m in bt.query(q.buffer(28)):
            if not B[m][5] or B[m][1] in(6,7,22,5): continue
            c_=np.array(B[m][0].exterior.coords); dq=B[m][0].distance(q)
            for a,e in zip(c_,c_[1:]):
                l=np.hypot(*(e-a))
                if l<4: continue
                nx_=np.array([(e-a)[1],-(e-a)[0]])/l; t=np.clip(((np.array([q.x,q.y])-a)@(e-a))/l,2.,l-2.); p=a+(e-a)*t/l; sc=dq*1.2+np.hypot(*(p-[q.x,q.y]))*.5+rdist(Point(p+nx_*3))*1.1
                if any((p[0]-w[0])**2+(p[1]-w[1])**2<30 for w in used): sc+=14
                if b_ is None or sc<b_[0]: b_=(sc,p,nx_,l)
        if b_ is None or b_[0]>38 or (n_.lower(),round(b_[1][0]/60),round(b_[1][1]/60)) in seen: continue
        seen.add((n_.lower(),round(b_[1][0]/60),round(b_[1][1]/60))); used.append(b_[1]); lo_=n_.lower(); k=next((v for w_,v in CH if w_ in lo_),5+int(R.integers(0,4))); SHOP.append([n_,round(float(b_[1][0]),1),round(float(b_[1][1]),1),round(math.atan2(b_[2][1],b_[2][0]),3),round(float(min(b_[3]-.6,1.2+len(n_)*.36)),1),k])
    TR=[t for t in TR if not VW.intersects(Point(t[:2]).buffer(1.6))]
    # ---- cars at the kerb
    CAR=[]; ex=STRtree([Point(z[:2]) for z in ZB+SIG+BUS])
    for z in mine:
        l,r=LN[z],rr[z]
        if r['k'] not in(1,2,3) or r['L']<30 or r['br'] or len(CAR)>1100: continue
        t=R.uniform(6,50)
        while t<r['L']-9:
            sd=1 if R.random()<.55 else -1; p,a=side(l,t,sd*(r['hw']+(.55 if r['sw'] else .9))); q=Point(p)
            if inT(*p) and A.contains(q) and bd(q)>1.7 and len(ex.query(q.buffer(8)))==0 and rdist(q)>.2 and min(rdist(Point(p[0]+math.cos(a)*w,p[1]+math.sin(a)*w)) for w in(-2.6,2.6))>.2: CAR.append((*p,a+(math.pi if sd<0 else 0)+R.normal()*.03,int(R.integers(0,256))))
            t+=R.exponential(46)+6.5
    tt=STRtree([Point(t[:2]) for t in TR]+[Point(t[:2]) for t in LMP]); CAR=[c for c in CAR if len(tt.query(Point(c[:2]).buffer(1.5)))==0]
    for k,p,_ in PG:
        if k!=4 or p.area<120 or len(CAR)>1900: continue
        mr=np.array(p.minimum_rotated_rectangle.exterior.coords); e=mr[1]-mr[0]; f_=mr[2]-mr[1]
        if np.hypot(*e)<np.hypot(*f_): e,f_=f_,e
        L_=np.hypot(*e); e=e/L_; W_=np.hypot(*f_); f_=f_/W_; c=(mr[0]+mr[2])/2; pb=p.buffer(-1.6)
        for u_ in np.arange(-L_/2+2,L_/2-2,2.75):
            for v_ in((0,) if W_<11 else(-W_/2+3.2,W_/2-3.2)):
                q=c+e*u_+f_*v_
                if R.random()<.40 and pb.contains(Point(q)) and bd(Point(q))>2.6 and rdist(Point(q))>1.1: CAR.append((*q,math.atan2(f_[1],f_[0])+(math.pi if R.random()<.5 else 0),int(R.integers(0,256))))
    PA=[]
    for m in ft0.query(A,predicate='intersects'):
        p=foot[m].intersection(T_)
        for l in getattr(p,'geoms',[p]):
            if l.geom_type=='LineString' and l.length>3: PA.append(np.array(l.simplify(.3).coords)[:,:2])
    # ---- relief, the bed of the waters is taken down
    gx=X0+np.arange(129)*20.; gz=Z0+np.arange(129)*20.; XX,ZZ=np.meshgrid(gx,gz); H=relief(XX,ZZ).astype(float)
    wet=shapely.contains_xy(shapely.unary_union([q.intersection(T_.buffer(80)) for q in WNEAR]).buffer(6),XX,ZZ) if WNEAR else np.zeros(XX.shape,bool)
    for p,y in WNL:
        c=shapely.contains_xy(p.buffer(6),XX,ZZ); H=np.where(c,np.minimum(H,y-1.6),H); c=shapely.contains_xy(p.buffer(26),XX,ZZ)&~wet; H=np.where(c,np.maximum(H,y+.5),H)
    h0=float(H.min()); buf=bytearray(); M=dict(o=[X0,Z0],h0=round(h0,2)); q=lambda a:np.round((np.asarray(a,float)[...,:2]-[X0,Z0])*10).astype(int); P=lambda k,a,t='<i2':put_(buf,M,k,a,t); own=[x for x in B if x[5]]
    P('h',np.round((H-h0)*50),'<u2'); V=[ring(x[0]) for x in own]; P('bp',np.vstack([q(v) for v in V]) if V else []); P('bn',[len(v) for v in V],'<u2'); P('bi',[[x[1],x[2],x[3],R.integers(0,256)] for x in own],'u1'); P('fp',np.vstack([q(f) for f in F]) if F else []); P('fn',[len(f) for f in F],'<u2'); an=lambda a:round(math.remainder(a,2*math.pi)*1000)
    P('lp',[[*q(a[:2]),an(a[2]),round(a[3]*10)] for a in LMP]); P('wi',WI,'<u2'); P('tp',[q(t[:2]) for t in TR]); P('ti',[[t[2],min(255,round(t[3]*12))] for t in TR],'u1'); P('zb',[[*q(a[:2]),an(a[2]),round(a[3]*20)] for a in ZB]); P('sg',[[*q(a[:2]),an(a[2])] for a in SIG]); P('bs',[[*q(a[:2]),an(a[2])] for a in BUS]); P('gt',q(np.array(TRI).reshape(-1,2)) if TRI else []); P('gk',TK,'u1'); P('wt',q(np.array(WT).reshape(-1,2)) if WT else []); P('wy',np.round(np.array(WY)*20)); P('wp',np.vstack([q(l) for l in WE]) if WE else []); P('wn',[len(l) for l in WE],'<u2')
    P('mp',np.vstack([q(t) for t in TM]) if TM else []); P('mn',[len(t) for t in TM],'<u2'); P('ca',[[*q(c[:2]),an(c[2])] for c in CAR]); P('cs',[c[3] for c in CAR],'u1'); P('pp',np.vstack([q(t) for t in PA]) if PA else []); P('pn',[len(t) for t in PA],'<u2'); M['shops']=SHOP; M['pl']=[[x[4],round(x[0].centroid.x),round(x[0].centroid.y),round(math.sqrt(x[0].area))] for x in own if x[4] and x[0].area>300 and lm(x[4].lower(),'дворец','театр','музей','универмаг','цирк','стадион','арена','вокзал','филармони','библиотека','рынок')]
    os.makedirs(OUTD,exist_ok=True); json.dump({'m':M,'b':base64.b64encode(bytes(buf)).decode()},open(f'{OUTD}{i}_{j}.json','w'),ensure_ascii=False,separators=(',',':')); return (i,j),len(own),len(F),len(LMP),len(TR),len(CAR),len(SHOP),len(W),len(buf)*4//3//1024,round(time.time()-t0)
if MODE=='tiles':
    from multiprocessing import Pool; L=[tuple(map(int,a.split('_'))) for a in sys.argv[2:]] or TILES; L.sort(key=lambda q:-len(bt0.query(box(q[0]*TS,q[1]*TS,(q[0]+1)*TS,(q[1]+1)*TS)))); print('tiles',len(L),flush=True)
    with Pool(4) as pl:
        for r in pl.imap_unordered(tile,L): print(*r,flush=True)
if MODE=='pack':
    w,wg=tab('water'); WG=[q if q.is_valid else q.buffer(0) for q in wg if q.geom_type in('Polygon','MultiPolygon') and q.area>150]
    # ---- all streets in one file, tile after tile
    order=sorted(range(len(RO)),key=lambda m:(TID[m][0],TID[m][1],m)); new={m:n for n,m in enumerate(order)}; buf=bytearray(); M={}; P=lambda k,a,t:put_(buf,M,k,a,t); first=[];dl=[]; 
    for m in order: p=np.round(RO[m]['p']*10).astype(int); first.append(p[0]); dl.append(np.diff(p,axis=0))
    big=sum(int((np.abs(d)>32000).any()) for d in dl); P('r0',first,'<i4'); P('rd',np.vstack(dl),'<i2'); P('rn',[len(RO[m]['p']) for m in order],'u1' if max(len(r['p']) for r in RO)<256 else '<u2'); P('ri',[[RO[m]['k'],round(RO[m]['hw']*20),round(RO[m]['sw']*20),RO[m]['ow']|(RO[m]['t0']<<1)|(RO[m]['t1']<<2)|((RO[m]['c'] in('motorway','trunk'))<<3)] for m in order],'u1'); P('rs',[RO[m]['n'] for m in order],'<u2')
    TI=[]; c=collections.Counter(tuple(TID[m]) for m in order); s=0
    for t in sorted(c): TI.append([int(t[0]),int(t[1]),s,c[t]]); s+=c[t]
    P('dk',[[new[d[0]],round(d[1]*50),round(d[2]*50),d[3]] for d in DK],'<i4')
    x0,z0,x1,z1=AREA.bounds; cs=160; gx=np.arange(math.floor((x0-4000)/cs),math.ceil((x1+1200)/cs)+1)*cs; gz=np.arange(math.floor((z0-2600)/cs),math.ceil((z1+3000)/cs)+1)*cs; X,ZZ=np.meshgrid(gx,gz); H=relief(X,ZZ); H=np.maximum(H,-2); P('ch',np.round((H+10)*50),'<u2'); M['cg']=[len(gx),len(gz),int(gx[0]),int(gz[0]),cs]
    # wide waters for the far view and for places without tiles
    WT=[];WY=[]
    for q in WG:
        if q.area<9000 or not q.intersects(box(*AREA.bounds).buffer(2500)): continue
        c=np.vstack([np.array(p.exterior.coords) for p in getattr(q,'geoms',[q])]); y=float(np.clip(np.percentile(relief(c[:,0],c[:,1]),12),-.5,200)); q=q.intersection(box(*AREA.bounds).buffer(3500)).simplify(6)
        for p in getattr(q,'geoms',[q]):
            if p.geom_type=='Polygon' and p.is_valid and p.area>3000:
                for t_ in shapely.constrained_delaunay_triangles(p).geoms: WT.append(np.array(t_.exterior.coords)[:3]); WY.append(y)
    P('wt',np.round(np.array(WT).reshape(-1,2)),'<i4'); P('wy',np.round(np.array(WY)*20),'<i2'); have=sorted(tuple(map(int,f[:-5].split('_'))) for f in os.listdir(OUTD) if re.match(r'-?\d+_-?\d+\.json$',f))
    # outlines of the settlements (whose street is it) and their names for the big map
    t,g=tab('division_area'); TW=[]
    for n,q,a in zip(nm(t),g,t['subtype'].to_pylist()):
        if a!='locality' or not n or re.search(r'поселение|район|округ|ДНП|СНТ',n) or not q.intersects(RECT): continue
        for p in sorted(getattr(q.simplify(35),'geoms',[q.simplify(35)]),key=lambda p:-p.area)[:4]:
            if p.geom_type=='Polygon' and p.area>4e4: TW.append([n,round(p.area/1e4),np.round(np.array(p.exterior.coords)[:-1,:2]).astype(int).ravel().tolist()])
    TW.sort(key=lambda q:q[1]); PLC=[]
    for l in open(D+'../addr/places.tsv').read().split('\n')[1:]:
        q=l.split('\t')
        if len(q)<4 or q[2] not in('city','town','village','hamlet'): continue
        x,z=(float(q[1])-LON)*KX,-(float(q[0])-LAT)*KZ
        if RECT.contains(Point(x,z)): PLC.append([q[3],round(x),round(z),dict(city=0,town=1,village=2,hamlet=3)[q[2]] if q[3]!='Кривянская' else 2])
    PLC.sort(key=lambda q:q[3]); print('towns',len(TW),'places',len(PLC))
    P('rl',[LIM['v'][m] for m in order] if LIM['v'] else [0]*len(order),'u1'); M.update(st=STL['st'],sn=STL['sn'],lm=LIM['lm'],rlo=LIM['o'],towns=TW,plc=PLC,names=NM,join=G['JN'],tiles=TI,have=[list(t) for t in have],ts=TS,box=[round(v) for v in AREA.bounds]); json.dump({'m':M,'b':base64.b64encode(bytes(buf)).decode()},open(OUTD+'all.json','w'),ensure_ascii=False,separators=(',',':')); print('KB',os.path.getsize(OUTD+'all.json')//1024,'pieces',len(order),'long steps',big,'tiles',len(have),'coarse',M['cg'],'far water tri',len(WT))
