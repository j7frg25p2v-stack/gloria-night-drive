"""driver's view: dash, trim, door card, steering wheel. y<0 is the driver (right-hand drive)"""
from body import *
import sys,json,base64
DY=-.36
def P3(p): return p[...,0],p[...,1],p[...,2]
def dash(p):
    x,y,z=P3(p); a=np.abs(y)
    top=.918-.030*ss(.80,.60,x)-.012*(a/.7)**3
    face=.600+.30*np.maximum(.845-z,0)+.42*np.maximum(.66-z,0)+.115*(a/.74)**5-.012*np.exp(-((z-.79)/.05)**2)
    d=smaxs(.045,z-top,face-x,.40-z); d=smax(d,a-.765,.02)
    # passenger side: airbag lid line and the soft step under it
    step=smaxs(.02,.012-(x-face),z-.735,-y+.17); d=smax(d,-np.maximum(np.abs(z-.735)-.0022,face+.006-x)*np.where(y>.15,1,-1)-np.where(y>.15,0,9),.002)
    # centre stack
    sf=.578+.235*(.90-z); st=smaxs(.018,sf-x,np.abs(y)-.142-.02*ss(.62,.45,z),z-.905,.42-z); d=smin(d,st,.030)
    lip=smaxs(.004,sf-.0035-x,np.abs(np.abs(y)-.128)-.0035,z-.892,.52-z); d=smin(d,lip,.004)
    pan=smaxs(.002,np.abs(y)-.1205,np.abs(z-.669)-.1395,x-sf-.0015); d=smax(d,-pan,.002)
    # hood over the instruments
    yy=y-DY; hz=.982-1.15*yy**2-.35*np.abs(yy)**3-.055*ss(.62,.86,x); h=smaxs(.026,z-hz,.545+.9*yy**2-x,np.abs(yy)-.235,.80-z,x-.90); d=smin(d,h,.045)
    cav=smaxs(.016,poly(yy,z,[(-.182,.792),(.182,.792),(.196,.86),(.150,.930),(.075,.957),(0,.962),(-.075,.957),(-.150,.930),(-.196,.86)],.03),x-(.712+.30*(z-.87)),.40-x); d=smax(d,-cav,.007)
    # column shroud
    c0=np.array([.50,DY,.845]); c1=np.array([.74,DY,.735]); e=c1-c0; t=np.clip(((p-c0)@e)/(e@e),0,1); q=p-c0-t[...,None]*e; d=smin(d,np.sqrt((q*q).sum(-1))-.052-.012*t,.02)
    # vents: two in the middle, one at each end
    for cy,w,cz,hh in((-.066,.050,.848,.027),(.066,.050,.848,.027),(.655,.045,.800,.040),(-.655,.045,.800,.040)):
        f=box2(y,z,cy,cz,w,hh,.008); xf_=np.where(np.abs(cy)<.2,sf,face); d=smax(d,-np.maximum(f,x-xf_-.030),.004)
        sl=np.maximum(np.maximum(np.abs(((z-cz+.35*(x-xf_-.012))/.0135+.5)%1-.5)*.0135-.0016,np.abs(x-xf_-.014)-.011),f+.001); d=np.minimum(d,np.where((np.abs(y-cy)<w+.01)&(np.abs(z-cz)<hh+.01),sl,9))
    # slot for the defroster
    d=smax(d,-np.maximum(np.maximum(np.abs(x-.905+.10*(a/.7)**2)-.012,a-.58),.905-z),.006)
    return d*.9
def door(p):
    x,y,z=P3(p); y=np.abs(y); base=.752+.020*ss(.55,.90,x)
    ins=poly(x,z,[(-.62,.735),(.50,.735),(.66,.800),(.60,.862),(.20,.878),(-.62,.872)],.03); pu=.0045*np.cos(x*165+3*np.sin(z*21))*ss(-.004,-.03,ins)
    d=smaxs(.018,base+.013*ss(.004,-.010,ins)-pu-y,z-.945,.36-z,x-.86,-1.22-x)
    led=smaxs(.016,.742-y,z-.946,.898-z); d=smin(d,np.maximum(led,np.maximum(x-.86,-1.22-x)),.012)
    arm=smaxs(.022,.690+.02*ss(.30,.62,x)-y,np.abs(z-.690+.03*(x-.1)**2)-.030,np.abs(x-.10)-.50); d=smin(d,arm,.018)
    # pull handle runs up from the armrest
    a=np.array([.20,.695,.715]); b=np.array([.335,.742,.845]); q=np.stack([x,y,z],-1)-a; e=b-a; t=np.clip((q@e)/(e@e),0,1); r=q-t[...,None]*e; r[...,1]+=.022*np.sin(t*np.pi); d=smin(d,np.sqrt((r*r).sum(-1))-.0135,.012)
    lev=box2(x,z,.44,.853,.040,.019,.008); d=smax(d,-np.maximum(lev,.747-y-.022),.004); lv=box3(np.stack([x,y,z],-1),(.448,.752,.853),(.030,.006,.009),.005); return np.minimum(d,lv)*.92
def trim(p):
    x,y,z=P3(p); a=np.abs(y); c=cabin(p); s=smax(c+.022,-(c+.046),.006); q=np.stack([x,a,z],-1)
    w1=np.where(x>.0,fws(q)+.010,1.); dl=np.where(a>.42,poly(x,z,DLO,.03)+.004,1.); bp=np.abs(pline(x,z,[(-.250,.93),(-.336,1.36)])); dl=smax(dl,.040-bp,.02); w2=np.where(x<-.85,frw(q)+.012,1.)
    s=smax(s,-np.minimum(np.minimum(w1,dl),w2),.016); s=smax(s,.915-z,.004)
    # visors and the console between them
    v=smaxs(.008,np.abs(c+.060)-.0085,box2(x,a,.075,.345,.085,.205,.03),1.2-z); s=np.minimum(s,v)
    k=smaxs(.012,-(c+.085),c+.03,box2(x,a,.05,0,.10,.060,.02),1.2-z); return np.minimum(s,k)*.8
AXW=np.array([-.90,0,.42]); AXW/=np.linalg.norm(AXW); CW=np.array([.47,DY,.865]); UPW=np.array([.42,0,.90]); UPW/=np.linalg.norm(UPW)
def wheel(p):
    q=p-CW; h=q@AXW; v=q@UPW; y=q[...,1]; r=np.sqrt(v*v+y*y+1e-12); th=np.arctan2(v,y)
    rim=np.sqrt((r-.183)**2+(h*1.08)**2)-.0158-.0016*np.exp(-((np.abs(np.abs(th)-np.pi/2)-.95)/.16)**2)
    hub=smaxs(.022,poly(y,v,[(-.082,-.060),(.082,-.060),(.092,.028),(.070,.060),(-.070,.060),(-.092,.028)],.03),h+.004-.012+.9*(r*r),-.050-h)
    sp_=np.full(r.shape,9.)
    for an,w in((.12,.022),(np.pi-.12,.022),(-1.02,.017),(-np.pi+1.02,.017)):
        u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); sp_=np.minimum(sp_,smaxs(.008,np.abs(t)-w-.010*ss(.10,.17,u),np.abs(h+.022-.10*np.maximum(u-.08,0))-.0085,.05-u,u-.176))
    return smin(smin(rim,sp_,.010),hub,.010)
def console(p): # gear lever, handbrake, armrest box
    x,y,z=P3(p); a=np.array([.20,.0,.60]); b=np.array([.165,.0,.742]); e=b-a; q=p-a; t=np.clip((q@e)/(e@e),0,1); r=q-t[...,None]*e; d=np.sqrt((r*r).sum(-1))-.0075; k=p-np.array([.163,0,.752]); d=smin(d,np.sqrt((k*k*np.array([1.2,1.4,.75])).sum(-1))-.027,.006)
    bt=smaxs(.02,np.abs(x-.20)-.055*(1-(z-.60)*5),np.abs(y)-.045*(1-(z-.60)*5),z-.675,.58-z); d=smin(d,bt,.01)
    return np.minimum(d,smaxs(.03,np.abs(x+.20)-.17,np.abs(y)-.095,z-.735,.45-z))
class Out:
    def __init__(s): s.b=bytearray(); s.h={}
    def add(s,n,P):
        V=P.V; lo=V.min(0); sc=(V-lo).max(); q=np.round((V-lo)/sc*65535).astype(np.uint16); N=np.round(P.N/np.maximum(np.linalg.norm(P.N,axis=1,keepdims=True),1e-9)*32767).astype(np.int16)
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); a=np.empty((len(V),6),np.uint16); a[:,:3]=q; a[:,3:]=N.view(np.uint16); s.b+=a.tobytes(); s.b+=P.T.astype(np.uint32 if len(V)>65535 else np.uint16).tobytes(); s.h[n]=dict(v=len(V),t=len(P.T),lo=[round(float(i),6) for i in lo],s=round(float(sc),7),o=o,f='cabin'); print(n,len(V),len(P.T),flush=True)
JOB={'cab_dash':(dash,(.50,-.79,.37),(1.06,.79,1.01),.0052,56000),'cab_door':(door,(-1.25,.64,.34),(.89,.80,.97),.0062,22000),'cab_trim':(trim,(-1.75,-.80,.90),(1.06,.80,1.42),.0058,64000),'cab_wheel':(wheel,(.33,-.58,.66),(.60,-.14,1.06),.0036,16000),'cab_cons':(console,(-.40,-.12,.44),(.30,.12,.79),.005,7000)}
def one(n):
    F,lo,hi,h,f=JOB[n]; m=surf(F,lo,hi,h,faces=f,sym=False,rx=2,agg=4); m.finish(); return n,m.part([0])
if __name__=='__main__':
    from multiprocessing import Pool
    import pickle,os
    names=sys.argv[1:] or list(JOB); os.makedirs('../assets/cab',exist_ok=True)
    with Pool(2) as pl:
        for n,P in pl.imap_unordered(one,names): pickle.dump((P.V,P.N,P.T),open(f'../assets/cab/{n}.pkl','wb')); print('ok',n,len(P.T),flush=True)
    O=Out()
    for n in JOB:
        f=f'../assets/cab/{n}.pkl'
        if os.path.exists(f): O.add(n,Part(*pickle.load(open(f,'rb'))))
    M=json.load(open('../page/parts/manifest.json')); M={k:v for k,v in M.items() if not k.startswith('cab_')}; M.update(O.h); json.dump(M,open('../page/parts/manifest.json','w')); open('../page/parts/cabin.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
