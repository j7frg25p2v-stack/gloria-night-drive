"""Lada Vesta NG: panels, glass, lamps, bumpers, mirrors, handles. Lines are traced on the owner's photographs and dropped on the body (body_v.py)."""
import sys,os,time,base64,json,pickle; from body_v import *; import body34 as B; from build34 import tube,back
D='/tmp/claude-0/s/013309093350/scratchpad/ves/'; G=.0040; I=np.interp; ay=lambda p:np.abs(p[...,1])
def farch(p):
    x,z=p[...,0],p[...,2]; f=x>0; R=np.where(f,.345,.348); xx=np.abs(x); cz=np.where(f,.352,.322); r=np.hypot(xx-AX,z-cz)-R; b=np.abs(xx-AX)-R; return np.where(z<cz,b,r)
lo=lambda c:c[:,1]>.5
SF=lambda p:ay(p)+np.maximum(0,1.95-p[...,0])          # across the nose, then back along the side
SR=lambda p:ay(p)+np.maximum(0,p[...,0]+2.03)          # across the tail, then forward along the side
ZF=lambda s:I(s,[0,.30,.412,.417,.499,.566,.65,.766,.865,.935,1.065,1.203,1.305,1.6],[.766,.769,.772,.771,.667,.689,.713,.726,.720,.703,.689,.650,.602,.59])
ZR=lambda s:I(s,[0,.30,.460,.486,.506,.520,.532,.545,.701,.78,.87,.92,1.02,1.12,1.32,1.40,1.8],[.659,.657,.655,.664,.700,.770,.818,.832,.821,.821,.827,.818,.795,.762,.672,.60,.59])
HLP=[(.417,.772),(.52,.812),(.661,.828),(.746,.840),(.90,.853),(.985,.857),(1.018,.803),(1.030,.760),(1.000,.719),(.935,.704),(.865,.721),(.766,.727),(.65,.714),(.566,.690),(.499,.668)]
TLP=[(1.030,.968),(.924,1.001),(.76,1.000),(.641,.995),(.566,.985),(.468,.967),(.373,.956),(.322,.952),(.338,.905),(.375,.872),(.437,.849),(.526,.838),(.70,.826),(.80,.826),(.87,.832),(.915,.846),(.970,.885)]
LID=[(-.7,.664),(.30,.662),(.462,.660),(.489,.669),(.510,.702),(.524,.772),(.536,.832),(.552,.905),(.566,.985),(.573,1.03),(.571,1.2),(-.7,1.2)]
hs=lambda p:pline(p[...,0],ay(p),rnd([(2.2,.700),(1.75,.700),(1.656,.712),(1.437,.747),(1.25,.780),(1.12,.799),(1.045,.790),(.995,.752),(.935,.695)],.04))
hf=lambda p:p[...,2]-I(SF(p),[0,.30,.417,.52,.661,.746,.90,.99,1.2],[.7705,.7735,.776,.8155,.8315,.8435,.8565,.8605,.86])
cowlx=sp((0,1.303),(.30,1.276),(.54,1.130),(.66,1.010),(.72,.945),(.80,.84)); cowl=lambda p:p[...,0]-cowlx(ay(p))
FWS=[(0,1.275),(.291,1.243),(.539,1.095),(.668,.955),(.694,.885),(.692,.62),(.671,.499),(.625,.363),(.588,.268),(.50,.292),(.425,.332),(.214,.388),(0,.401)]
FRW=[(0,-1.752),(.269,-1.719),(.466,-1.662),(.590,-1.608),(.603,-1.414),(.590,-1.145),(.552,-.955),(.447,-.884),(.205,-.913),(0,-.924)]
def fws(p): return poly(ay(p),p[...,0],[(-.7,1.275)]+FWS+[(-.7,.401)],.022)
def frw(p): return poly(ay(p),p[...,0],[(-.7,-1.752)]+FRW+[(-.7,-.924)],.024)
tl=lambda p:pline(p[...,0],ay(p),rnd([(-1.785,-.3),(-1.785,0),(-1.752,.27),(-1.690,.47),(-1.632,.603),(-1.80,.603),(-2.07,.573),(-2.4,.571)],.03))
lid=lambda p:poly(ay(p),p[...,2],LID,.014)
HD=((.040,.909,.121,-.078),(-.989,.987,.123,-.02))
def body():
    B.FINE[0]=.0130
    m=surf(Fbody,(-2.24,-.03,.23),(2.20,.95,1.52),.0085,faces=62000,agg=2)
    m.refine(lambda p:p[...,2]-T(p[...,0],p[...,1])+.012,.016,.011,lambda c:((c[:,0]>1.80)&(c[:,1]<.83)&(c[:,2]>.70))|((c[:,0]<-1.95)&(c[:,1]<.76)&(c[:,2]>.98)),3)
    for Q in(XF,XR): m.refine(lambda p,Q=Q:poly(p[...,0],p[...,2],Q,.02),.022,.010,lambda c:(c[:,1]>.7)&(c[:,2]>.5)&(np.abs(c[:,0])<1.6),2); [m.split(lambda p,Q=Q,o=o:poly(p[...,0],p[...,2],Q,.02)-o,0.,lambda c:(c[:,1]>.7)&(c[:,2]>.56)&(np.abs(c[:,0])<1.0)) for o in(.015,-.004,-.024)]
    m.split(farch,0.,lo); m.bevel(farch,0.,1,lo,w=.004,d=.0015,k=.6); m.label(lambda c:(farch(c)<0)&lo(c),-1)
    ff=lambda p:p[...,2]-ZF(SF(p))-.0020; fm=lambda c:(c[:,0]>AX)&(c[:,2]<.80); m.split(ff,0.,fm); m.bevel(ff,0.,1,fm); m.label(lambda c:fm(c)&(ff(c)<0),-1)
    fr=lambda p:p[...,2]-ZR(SR(p))-.0020; f2=lambda c:(c[:,0]<-1.50)&(c[:,2]<.90); m.split(fr,0.,f2); m.bevel(fr,0.,1,f2); m.label(lambda c:f2(c)&(fr(c)<0),-1)
    fs=lambda p:p[...,2]-.312; mid=lambda c:np.abs(c[:,0])<AX; m.split(fs,0.,mid); m.bevel(fs,0.,1,mid); m.label(lambda c:mid(c)&(fs(c)<0),-1)
    m.region(fws,1,.004,lambda c:(c[:,0]>.15)&(c[:,2]>.95)); m.region(frw,2,.004,lambda c:(c[:,0]<-.8)&(c[:,2]>1.05))
    # side windows: a black frame, the glass a little deeper
    gm=lambda c:(c[:,1]>.48)&(c[:,2]>.94)&(c[:,0]<.75)&(c[:,0]>-1.46); m.split(fdlo,0.,gm); m.bevel(fdlo,0,1,gm,w=.003,d=.001,k=.6); gi=lambda c:gm(c)&(fdlo(c)<0); m.label(gi,3)
    GF=[(.560,1.018),(.473,.992),(.249,1.010),(-.092,1.037),(-.1395,1.389),(.071,1.343),(.286,1.257),(.452,1.147)]; GR=[(-.254,1.056),(-.985,1.081),(-1.000,1.212),(-.922,1.336),(-.703,1.374),(-.291,1.3985)]; GQ=[(-1.206,1.092),(-1.318,1.103),(-1.378,1.139),(-1.300,1.200),(-1.180,1.262),(-1.101,1.246)]
    for Q in(GF,GR,GQ): g=lambda p,Q=Q:poly(p[...,0],p[...,2],Q,.012); m.split(g,0.,gm); m.label(lambda c,g=g:gm(c)&(g(c)<0),4)
    P=[0,3]; dm=lambda c:(c[:,1]>.6)&(c[:,2]<1.08)&(np.abs(c[:,0])<1.35)
    fd=lambda p:pline(p[...,0],p[...,2],rnd([(.700,1.06),(.790,1.01),(.877,.907),(.907,.797),(.916,.643),(.903,.468),(.880,.375),(.850,.330),(.80,.3165),(-.30,.3165)],.03)); m.line(fd,G,lambda c:dm(c)&(c[:,0]>-.10)&(fdlo(c)>-.001),P)
    md=lambda p:pline(p[...,0],p[...,2],rnd([(-.195,1.10),(-.190,1.051),(-.170,.914),(-.155,.703),(-.151,.20)],.08)); m.line(md,G,lambda c:dm(c)&(np.abs(c[:,0]+.17)<.08)&(fdlo(c)>-.001)&(c[:,2]>.316),P)
    rd=lambda p:pline(p[...,0],p[...,2],rnd([(-.10,.3165),(-.58,.3165),(-.690,.336),(-.770,.402),(-.936,.586),(-1.099,.736),(-1.190,.860),(-1.229,.952),(-1.213,1.043),(-1.150,1.10)],.05)); m.line(rd,G,lambda c:dm(c)&(c[:,0]<-.12)&(fdlo(c)>-.001),P)
    P=[0]; si=hs(np.array([[1.5,0,1.]]))[0]; top_=lambda c:(c[:,2]>.76)&(c[:,0]>.88)&(np.abs(c[:,1])<.83)
    m.line(hf,G,lambda c:(c[:,0]>1.60)&(c[:,2]>.74)&(c[:,2]<.90)&(SF(c)<1.02),P); m.line(hs,G,lambda c:top_(c)&(cowl(c)>-.02)&(hf(c)>-.002)&(c[:,0]<1.70),P)
    cw=lambda c:(c[:,0]>.85)&(c[:,2]>.90)&(np.abs(c[:,1])<.76); m.line(cowl,G,cw,P); m.label(lambda c:cw(c)&(cowl(c)<0)&(c[:,2]<1.06)&(hs(c)*si>0)&(fws(c)>0)&(ay(c)<.70),6,P)
    fr_=lambda c:(c[:,0]>1.60)&(c[:,2]<.88)&(c[:,1]>.35); m.region(lambda p:poly(SF(p),p[...,2],HLP,.010),11,.004,fr_)
    m.line(tl,G,lambda c:(c[:,0]<-1.60)&(c[:,2]>1.04),P); m.line(lid,G,lambda c:(c[:,0]<-1.95)&(c[:,2]<=1.045)&(c[:,2]>.64),P)
    ta=lambda p:poly(SR(p),p[...,2],TLP,.010); tm=lambda c:(c[:,0]<-1.80)&(c[:,2]<1.03)&(c[:,2]>.82)&(c[:,1]>.30); m.split(ta,0.,tm); m.bevel(ta,0.,1,tm,w=.003,d=.001,k=.6)
    m.label(lambda c:(c[:,0]>.88)&(c[:,2]>.76)&(cowl(c)>0)&(hs(c)*si>0)&(hf(c)>0),7,P)
    it=tl(np.array([[-1.9,0,1.1]]))[0]; m.label(lambda c:(c[:,0]<-1.60)&(c[:,2]>1.045)&(tl(c)*it>0)&(frw(c)>.0),8,P); m.label(lambda c:(c[:,0]<-1.95)&(c[:,2]<=1.045)&(lid(c)<0),8,P)
    m.label(lambda c:tm(c)&(ta(c)<0)&(lid(c)>0),20,P); m.label(lambda c:tm(c)&(ta(c)<0)&(lid(c)<=0),21,[8])
    hd=lambda c:poly(SF(c),c[...,2],HLP,.010); m.label(lambda c:fr_(c)&(hd(c)>0)&(hd(c)<.0085)&((hf(c)<0)|(ff(c)<.006))&(SF(c)<.99),-1,[0])
    for cx,cz,L,k in HD: m.region(lambda p,cx=cx,cz=cz:box2(p[...,0],p[...,2],cx+.03,cz-.004,.055,.026,.024),30,.0015,lambda c,cx=cx,cz=cz:(c[:,1]>.6)&(np.abs(c[:,0]-cx)<.15)&(np.abs(c[:,2]-cz)<.05))
    m.finish(); q=m.part
    out=dict(paint=q([0]).walls(.014),hood=q([7]).walls(.014),trunk=q([8]).walls(.014),cowl=q([6],-.006),ws=q([1],-.001),rw=q([2],-.001),frame=m.plain([3]),sg=m.plain([4],-.003),cup=q([30],-.0),lampbox=deep(q([11])),lampglass=q([11],-.001),tail=q([20],-.0005),tail_in=q([21],-.0005))
    c=out['cup']; d=np.minimum.reduce([box2(c.V[:,0],c.V[:,2],cx+.03,cz-.004,.055,.026,.024) for cx,cz,_,_ in HD]); k=.018*ss(0,-.022,d); c.V=c.V-c.N*k[:,None]; out['cup']=c
    w=q([11]); k=len(w.T); W_=w.walls(.090,dir=(-1,0,0)); out['lampw']=Part(W_.V,-W_.N,W_.T[k:][:,::-1])
    # fuel flap on the right side (kept at +y, mirrored on the page)
    a=np.linspace(0,2*np.pi,97)[:-1]; e=lambda t:np.sign(t)*np.abs(t)**.40; V=[];N=[]
    for k in(1,.968):
        X=-1.560+.080*e(np.cos(a))*k; Z=.905+.072*e(np.sin(a))*k; p=np.stack([X,np.full(96,1.1),Z],1); t=np.zeros(96)
        for _ in range(120): p[:,1]=1.1-t; t+=np.clip(Fbody(p),-.01,.03)*.8
        g=grad(Fbody,p); g/=np.linalg.norm(g,axis=1)[:,None]; V.append(p+g*.0007); N.append(g)
    i=np.arange(96); j=(i+1)%96; out['fuel']=Part(np.vstack(V),np.vstack(N),np.concatenate([np.stack([i,j,i+96],1),np.stack([j,j+96,i+96],1)])); return out
def deep(p): V=p.V-p.N*.050; V[:,0]-=.045; return Part(V,p.N,p.T)
def rim_(m,B_):       # the edge at the wheel arch is a narrow even lip, nothing behind it
    n=lambda c:np.abs(farch(c))<.014; m.split(lambda p:B_(p)+.015,0.,n); m.label(lambda c:n(c)&(B_(c)<-.015),-1)
def cut_arch(f,p): return smax(f,-farch(p),.006)
BOOM=[(.715,.747),(.589,.709),(.507,.665),(.411,.627),(.342,.584),(.328,.559),(.340,.540),(.406,.470),(.486,.394),(.538,.384),(.742,.379),(.757,.398),(.754,.419),(.545,.440),(.499,.451),(.458,.497),(.414,.499),(.361,.557),(.376,.576),(.440,.610),(.528,.641),(.611,.683),(.700,.722)]
CP=[(-.5,.603),(.300,.605),(.341,.610),(.411,.624),(.342,.582),(.326,.559),(.338,.540),(.406,.469),(.470,.406),(.42,.386),(.323,.385),(-.5,.389)]
MC=[(-.5,.470),(.275,.468),(.355,.457),(.448,.400),(.415,.393),(-.5,.398)]
GRL=[(-.5,.764),(.30,.767),(.409,.769),(.491,.667),(.411,.630),(.341,.614),(.300,.609),(-.5,.606)]
POD=[(.415,.496),(.500,.521),(.583,.544),(.685,.557),(.748,.546),(.790,.480),(.790,.395),(.757,.398),(.755,.420),(.545,.440),(.499,.451),(.458,.497)]
PM=[(.553,.504),(.651,.519),(.742,.511),(.750,.436),(.62,.456)]
LIPP=[(-.5,.382),(.324,.377),(.408,.373),(.511,.319),(.565,.311),(.70,.334),(.80,.362),(.805,.338),(.72,.308),(.568,.279),(.493,.290),(.410,.345),(.324,.359),(-.5,.366)]
BLK=[(-.5,.3885),(.323,.3845),(.42,.3855),(.470,.4055),(.486,.392),(.538,.382),(.745,.377),(.790,.395),(.81,.36),(.70,.335),(.565,.312),(.511,.320),(.408,.374),(.324,.378),(-.5,.383)]
def front():
    B.FINE[0]=.0070; pg=lambda p,Q,r=.006:poly(ay(p),p[...,2],Q,r); zb=lambda p:I(ay(p),[0,.33,.50,.58,.75,.86],[.303,.300,.268,.258,.262,.280])
    def Bf(p):
        b=fbase(p,zb=.20,tp=.90); b=smax(b,zb(p)-p[...,2],.016); st=lambda Q,r=.0035:ss(r*.5,-r*.5,pg(p,Q))
        b=b-.0065*st(BOOM)-.008*st(LIPP,.005)+.005*st(BLK)+.0045*st(CP)+.006*st(POD); return b
    def F(p):
        b=Bf(p); f=b
        for Q,d in((GRL,.045),(MC,.035),(PM,.022)): q=pg(p,Q); f=smax(f,-np.maximum(q,-(b+d)),.004)
        y,z=ay(p),p[...,2]; below=np.maximum(z-(.352-.066*ss(.40,.50,y)),y-.50); f=smax(f,-np.maximum(np.maximum(below,.312-.03*ss(.40,.5,y)-z),-(b+.030)),.004)     # the slot under the lip
        return cut_arch(f,p)
    m=surf(F,(1.40,-.03,.19),(2.24,.95,.80),.0048,faces=46000,agg=2); ot=lambda c:(Bf(c)>-.012)&(c[:,0]>1.45)
    for Q in(GRL,MC,PM):
        for o in(.0032,-.0004): m.split(lambda p,Q=Q,o=o:pg(p,Q)-o,0.,lambda c:(Bf(c)>-.016)&(c[:,0]>1.45))
    for o in(.0019,-.0019): m.split(lambda p,o=o:pg(p,BOOM)-o,0.,lambda c:(Bf(c)>-.012)&(c[:,0]>1.45)); m.split(lambda p,o=o:pg(p,LIPP)-o*1.4,0.,lambda c:(Bf(c)>-.012)&(c[:,0]>1.45))
    for Q,l in((CP,41),(POD,42),(BLK,42),(BOOM,40),(LIPP,0)): m.split(lambda p,Q=Q:pg(p,Q),0.,ot); m.label(lambda c,Q=Q:ot(c)&(pg(c,Q)<0),l)
    c=m.cen(); b=Bf(m.V)[m.T].max(1); m.lab[(b<-.0125)&(c[:,0]>1.5)]=43; m.lab[(b<-.0125)&(np.minimum(pg(c,PM),np.minimum(pg(c,GRL),pg(c,MC)))>.004)&(c[:,0]>1.5)]=42
    lw=lambda c:c[:,2]<I(ay(c),[0,.324,.41,.493,.568,.72,.81],[.3665,.3595,.3455,.2905,.2795,.3085,.338]); m.label(lambda c:lw(c)&(c[:,0]>1.62),42,[0])
    tp=lambda p:p[...,2]-ZF(SF(p)); al=lambda c:c[:,0]>AX; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1); rim_(m,Bf); c=m.cen(); b=Bf(m.V)[m.T].max(1); m.lab[(b<-.15)|(c[:,0]<1.415)]=-1; m.finish(); q=m.part
    return dict(front=q([0]),front_ch=q([40]),front_gl=q([41]),front_in=q([42]),front_mesh=q([43]))
EX=[(.655,.430),(.625,.476),(.588,.486),(.435,.500),(.404,.479),(.460,.446)]
def rear():
    B.FINE[0]=.0070; pg=lambda p,Q,r=.006:poly(ay(p),p[...,2],Q,r); zb=lambda p:I(ay(p),[0,.45,.60,.70,.86],[.378,.364,.350,.330,.268])
    BAND=[(-.5,.540),(.30,.533),(.550,.518),(.612,.501),(.662,.462),(.705,.421),(.690,.412),(.562,.417),(.421,.423),(.376,.458),(-.5,.467)]; FOG=[(-.5,.464),(.145,.463),(.122,.436),(-.5,.434)]
    def Br(p):
        b=rbase(p,zb=.20,tp=.95); b=smax(b,zb(p)-p[...,2],.016); st=lambda Q,r=.0035:ss(r*.5,-r*.5,pg(p,Q)); b=b+.0055*st(BAND)-.0075*st(EX)-.004*st(FOG); z,y=p[...,2],ay(p)
        return b-.0045*ss(.003,-.003,z-.578-.05*ss(.45,.75,y))*ss(-1.75,-1.9,p[...,0])       # a step across the bumper
    def F(p): b=Br(p); q=pg(p,EX)+.0115; return cut_arch(smax(b,-np.maximum(q,-(b+.028)),.003),p)
    m=surf(F,(-2.27,-.03,.19),(-1.48,.95,.88),.0050,faces=36000,agg=2); ot=lambda c:(Br(c)>-.010)&(c[:,0]<-1.60)
    sf=lambda p:p[...,2]-.578-.05*ss(.45,.75,ay(p)); [m.split(lambda p,o=o:sf(p)-o,0.,lambda c:(Br(c)>-.012)&(c[:,0]<-1.72)) for o in(-.003,.003)]
    for o in(.0,-.0083,-.0119): m.split(lambda p,o=o:pg(p,EX)-o,0.,lambda c:(Br(c)>-.016)&(c[:,0]<-1.60))
    for Q,l in((BAND,42),(FOG,44),(EX,40)): m.split(lambda p,Q=Q:pg(p,Q),0.,ot); m.label(lambda c,Q=Q:ot(c)&(pg(c,Q)<0),l)
    c=m.cen(); b=Br(m.V)[m.T].max(1); m.lab[(b<-.0115)&(pg(c,EX)<0)&(c[:,0]<-1.6)]=43
    tp=lambda p:p[...,2]-ZR(SR(p)); al=lambda c:c[:,0]<-1.50; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1); rim_(m,Br); c=m.cen(); b=Br(m.V)[m.T].max(1); m.lab[(b<-.10)|(c[:,0]>-1.512)]=-1; m.finish(); q=m.part
    return dict(rear=q([0]),rear_ch=q([40]),rear_in=q([42]),rear_mesh=q([43]),rear_fog=q([44]))
def side():
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; w=W(x,z)-.003+.004*ss(.31,.27,z)-.030*ss(.262,.205,z); f=smaxs(.010,y-w,.218-z,z-.311,w-.055-y); return cut_arch(smax(f,np.abs(x)-1.10,.01),p)
    m=surf(F,(-1.14,.70,.19),(1.14,.93,.33),.0052,faces=9000,agg=2,sym=False,rx=2); m.finish(); return dict(side=m.part([0]))
def mirror():
    C=np.array([.650,.935,1.066])
    def rn(p): q=p-C; x,y,z=q[...,0],q[...,1],q[...,2]; e=((np.abs(x+.018-.06*np.maximum(y,0))/(.078-.014*ss(-.02,.11,y)))**2.7+(np.abs(y)/.108)**4.2+(np.abs(z-.004+.03*np.maximum(y,0))/(.080-.020*ss(-.03,.12,y)))**3.2)**(1/3.)-1; return e*.058
    def sh(p): return smax(rn(p),-(p[...,0]-C[0])-.034,.006)
    def F(p):
        f=sh(p); x=p[...,0]-C[0]; f=smax(f,-np.maximum(rn(p)+.0065,x+.018),.002); arm=smin(box3(p,(.655,.828,1.006),(.034,.050,.018),.014),box3(p,(.700,.800,.985),(.060,.028,.030),.02),.02); return smin(f,smax(arm,-Fbody(p)-.004,.002),.012)
    m=surf(F,(.54,.74,.92),(.80,1.07,1.16),.0028,faces=11000,agg=2,sym=False,rx=2); lw=lambda p:p[...,2]-(1.034+.05*(p[...,1]-.935)+.02*(p[...,0]-.65)); m.line(lw,.0022,lambda c:c[:,1]>.835); m.label(lambda c:(lw(c)<0)|(c[:,1]<.836),42); m.finish()
    def Fg(p): return np.maximum(rn(p)+.0085,np.abs(p[...,0]-C[0]+.0245)-.002)
    g=surf(Fg,(.55,.80,.96),(.72,1.07,1.16),.0024,faces=1500,agg=4,sym=False,rx=0); g.finish()
    def Fs(p): x,y,z=p[...,0]-C[0],p[...,1]-C[1],p[...,2]-C[2]; return np.maximum(np.maximum(sh(p)-.0016,-(sh(p)+.004)),np.maximum(np.abs(z+.0225-.05*y)-.0085*ss(-.02,.06,y)-.0015,np.maximum(.000-y,-x-.03)))
    s=surf(Fs,(.55,.86,.98),(.80,1.07,1.12),.0026,faces=1400,agg=3,sym=False,rx=0); s.finish(); return dict(mirror=m.part([0]),mirror_low=m.part([42]),mirror_glass=g.part([0]),mirror_sig=s.part([0]))
def under():
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; s=np.maximum(shell(p)+.016,.240-z); s=np.maximum(s,np.where((x<-1.45)&(z<.86),rbase(p,zb=.10,tp=.95)+.040,np.where((x>1.42)&(z<.80),fbase(p,zb=.10,tp=.90)+.066,-1.))); s=np.maximum(s,z-.985); s=np.maximum(s,np.where((x>1.45)&(z>.60),shell(p)+.150,-1)); s=np.maximum(s,np.where(x<-1.55,.40-z,-1)); s=np.maximum(s,-np.maximum(np.maximum(np.abs(x+.25)-1.12,y-.73),.36-z)); r=np.hypot(np.abs(x)-AX,z-HUB)-.372; s=np.maximum(s,-np.maximum(r,.50-y))
        return np.maximum(s,np.where((x<-1.72)&(z>.80),shell(p)+.035,-1))
    m=surf(F,(-2.22,-.03,.22),(2.18,.95,1.02),.014,faces=11000,agg=2); m.finish(); return dict(under=m.part([0]))
def handle():
    out=None
    for cx,cz,L,k in HD:
        yy=float(W(np.array(cx),np.array(cz)))
        def F(p,cx=cx,cz=cz,L=L,yy=yy,k=k): x,y,z=p[...,0]-cx,p[...,1]-yy,p[...,2]-cz-k*(p[...,0]-cx); h=.0155-.004*ss(.02,.12,np.abs(x)); b=smaxs(.007,np.abs(x)-L,np.abs(z)-h,np.abs(y-.020+.036*(np.abs(x)/L)**4)-.0085); return smin(b,smaxs(.004,np.abs(np.abs(x)-L+.018)-.013,np.abs(z)-.011,np.abs(y)-.018),.004)
        m=surf(F,(cx-L-.02,yy-.04,cz-.035),(cx+L+.02,yy+.06,cz+.035),.0030,faces=3400,agg=3,sym=False,rx=1); m.finish(); p=m.part([0]); out=p if out is None else out+p
    return dict(handle=out)
def fin():     # the shark's fin on the roof
    def F(p):
        x,y,z=p[...,0]+.985,ay(p),p[...,2]; zr=Rf(p[...,0],p[...,1]); h=z-zr; t=np.clip((x+.095)/.19,0,1); hh=.064*(1-t)**1.7*ss(-.100,-.082,x)+.005; w=.033*np.clip(1-h/.066,0,1)**1.5*np.sqrt(np.clip(1-(x/.105)**2,0,1))+.0025
        return smaxs(.004,h-hh,-.004-h,y-w,np.abs(x)-.105)
    m=surf(F,(-1.10,-.02,1.36),(-.86,.05,1.56),.0022,faces=3000,agg=3); m.finish(); return dict(fin=m.part([0]))
# ---- insides of the head lamps: two light guides, the window with reflectors, the bright band that goes on from the chrome, the ribbed corner
def plin(s,z,P): 
    d=np.full(np.shape(s),9.)
    for (a,b),(c,e) in zip(P,P[1:]): L=(c-a)**2+(e-b)**2; t=np.clip(((s-a)*(c-a)+(z-b)*(e-b))/L,0,1); d=np.minimum(d,np.hypot(s-a-t*(c-a),z-b-t*(e-b)))
    return d
def lamps():
    sol=lambda off,t,g:(lambda p:np.maximum(np.abs(Fbody(p)+off)-t,g(SF(p),p[...,2]))); r=lambda P,w:(lambda s,z:plin(s,z,P)-w); q=lambda P,k=.004:(lambda s,z:poly(s,z,P,k))
    A=dict(l_g1=sol(.016,.004,r([(.447,.766),(.548,.795),(.70,.811),(.815,.819)],.0036)),l_g2=sol(.018,.005,r([(.434,.745),(.545,.778),(.732,.7995),(.925,.812)],.0050)),
      l_drl=sol(.014,.005,q([(.502,.667),(.592,.6955),(.70,.715),(.80,.733),(.803,.746),(.70,.731),(.592,.710),(.497,.679)])),l_win=sol(.052,.0065,q([(.432,.733),(.545,.768),(.732,.790),(.90,.801),(.905,.785),(.806,.753),(.60,.727),(.50,.688)])),
      l_out=sol(.026,.0065,q([(.655,.7135),(.766,.7285),(.865,.724),(.930,.712),(.992,.728),(1.020,.765),(1.008,.800),(.955,.796),(.885,.782),(.838,.757),(.79,.742)])))
    out={}
    for n,F in A.items(): m=surf(F,(1.60,.40,.64),(2.12,.84,.88),.0032,faces=2600,agg=3,sym=False,rx=0); m.finish(); out[n]=m.part([0])
    return out
B1=[(.095,.719),(.226,.7185),(.317,.7205),(.36,.7295),(.398,.741)]; B2=[(.095,.656),(.227,.6555),(.335,.667),(.39,.683),(.444,.7025)]
def grille():
    out={}; X_=lambda p:p[...,0]-Xb(p[...,1],p[...,2])
    def bars(w,x0,x1): return lambda p:np.maximum(np.minimum(plin(ay(p),p[...,2],B1),plin(ay(p),p[...,2],B2))-w,np.maximum(X_(p)-x1,x0-X_(p)))
    def rail(P,r,lift,flat):
        P=np.array(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,d[-1],60); y,z=sp(*zip(d,P[:,0]))(t),sp(*zip(d,P[:,1]))(t); return tube(np.stack([Xb(y,z),y,z],1),r,lambda p:p[...,0]-Xb(p[...,1],p[...,2]),lift,12,flat)
    a,b=[rail(B,.0042,.0010,.9) for B in(B1,B2)]; out['g_ch']=a+b; a,b=[rail(B,.0105,-.0170,1.7) for B in(B1,B2)]; out['g_bar']=a+b
    ell=lambda p,a,b:(np.hypot(p[...,1]/a,(p[...,2]-.691)/b)-1)*b
    def ring(p): x=X_(p); d=ell(p,.108,.0475); return smax(np.abs(d+.0055)-.0058,np.maximum(x-.0165+.9*np.abs(d+.0055)*.8,-.010-x),.0015)
    m=surf(ring,(2.12,-.116,.635),(2.20,.116,.747),.0016,faces=7000,agg=3,sym=False,rx=1); m.finish(); out['e_ring']=m.part([0])
    m=surf(lambda p:np.maximum(ell(p,.113,.0525),np.maximum(X_(p)-.0042,-.045-X_(p))),(2.08,-.12,.63),(2.20,.12,.75),.0030,faces=1600,agg=3,sym=False,rx=0); m.finish(); out['e_back']=m.part([0])
    SAIL=[(-.0256,.0330),(.0310,.0345),(.0385,.0190),(.0150,-.0020),(-.0107,-.0135),(-.0430,-.0100)]; HULL=[(-.0555,-.0215),(-.0060,-.0215),(.0190,-.0060),(.0510,-.0030),(.0515,-.0100),(.0360,-.0175),(.0440,-.0330),(.0300,-.0375),(-.0500,-.0345)]
    def ship(p):
        x,u,w=X_(p),p[...,1],p[...,2]-.691; a=poly(u,w,SAIL,.004); k=np.minimum(np.abs(poly(u,w,[(-.022,.040),(-.038,-.02),(-.030,-.02),(-.016,.040)],.0)),9); a=smax(a,-(np.abs(w-.52*u-.002+4.*u*u)-.0010),.001); a=smax(a,-(np.abs(w-.52*u+.0065+3.*u*u)-.0010),.001); d=smin(a,poly(u,w,HULL,.003),.0005); return smax(d,np.maximum(x-.0140+.45*np.maximum(d+.006,0),.0-x),.0014)
    m=surf(ship,(2.13,-.064,.645),(2.20,.064,.735),.0013,faces=6500,agg=3,sym=False,rx=0); m.finish(); out['e_ship']=m.part([0]); return out
def letters():
    H=.0395; t=.0078; w=.034
    def L(u,v): return np.minimum(box2(u,v,-w/2+t/2,0,t/2,H/2),box2(u,v,0,-H/2+t/2,w/2,t/2))
    def A(u,v): k=np.abs(u)-(.0215-.0215*(v+H/2)/H*.80); return np.maximum(np.maximum(np.maximum(k*.9,-(k+t*1.05)*.9),np.abs(v)-H/2),-9) if 0 else np.minimum(np.maximum(np.abs(k*.9+t*.45)-t*.47,np.abs(v)-H/2),np.maximum(np.maximum(np.abs(v+.0085)-t*.42,k),-9))
    def Dd(u,v): o=smax(np.maximum(-w/2-u,np.abs(v)-H/2),norm(np.maximum(u,0),np.maximum(np.abs(v)-H/2+.0175,0))-.0175,.001); return np.maximum(o,-(o+t))
    C=[(.193,L),(.066,A),(-.066,Dd),(-.195,A)]
    def F(p): u=lambda c:-(p[...,1]-c); f=np.minimum.reduce([g(u(c),p[...,2]-.9985) for c,g in C]); return smax(f,np.abs(Fbody(p)-.0012)-.0030,.0008)
    m=surf(F,(-2.20,-.225,.972),(-2.04,.225,1.025),.0016,faces=9000,agg=3,sym=False,rx=0); m.finish(); return dict(letters=m.part([0]))
def cover():       # the 15 inch wheel cover: five pairs of broad blades, a narrow window inside a pair, a wide one between the pairs
    r_=lambda p:(np.hypot(p[...,0],p[...,2]),np.arctan2(p[...,0],p[...,2]),p[...,1]); face=sp((.0,-.006),(.05,-.009),(.10,-.0105),(.15,-.006),(.19,-.0015),(.21,-.004))
    def F(p):
        r,a,y=r_(p); fc=face(r); web=smaxs(.003,y-fc+.0115-.006*ss(.165,.19,r),fc-.018-y,r-.206); f=web
        for c in(-1,1):
            da=a-c*np.radians(18.2); u,v=r*np.cos(da),r*np.sin(da); vv=v*c; w=I(u,[.03,.06,.12,.17,.20],[.016,.0205,.0315,.0415,.0475]); s=smaxs(.0030,np.abs(v)-w*.5-.0045,y-fc+.0012-.055*vv+.35*np.maximum(np.abs(v)-w*.42,0),fc-.018-y,.030-u,r-.2015); f=smin(f,s,.0028)
        u,v=r*np.cos(a),r*np.sin(a); hw=I(u,[.10,.13,.165],[.0050,.0090,.0125]); f=smax(f,-smaxs(.004,np.abs(v)-hw*.95,.104-u,u-.163),.003)
        for c in(-1,1):
            da=a-c*np.radians(36); u,v=r*np.cos(da),r*np.sin(da); hw=I(u,[.09,.13,.172],[.0085,.0235,.0335]); f=smax(f,-smaxs(.007,np.abs(v)-hw*.93,.092-u,r-.1745),.0032)
        f=smin(f,smaxs(.0025,np.abs(r-.1985)-.0085,y-fc-.0002,fc-.02-y),.004); return smin(f,smaxs(.003,r-.0455,y+.0035+1.2*r*r,-.03-y),.004)
    an=np.radians(36); m=surf(F,(-.128,-.034,-.01),(.128,.006,.210),.0017,faces=17000,agg=2,sym=False,rx=2); nx,nz=np.cos(an),np.sin(an); a=lambda p:p[:,0]*nx-p[:,2]*nz; b=lambda p:-p[:,0]*nx-p[:,2]*nz
    f_=m.F; m.F=None; m.split(a,0.,it=0); m.split(b,0.,it=0); m.F=f_; c=m.cen(); m.lab[(a(c)>0)|(b(c)>0)|(c[:,2]<0)]=-1; m.lab[c[:,1]<-.0275]=-1; m.finish(); return dict(w_cap=m.part([0]))
def alloy():       # K&K KC1026, 6.5x16 4x100: five pairs of spokes, each pair a letter U with a bright face, deep dark valleys between them
    r_=lambda p:(np.hypot(p[...,0],p[...,2]),np.arctan2(p[...,0],p[...,2]),p[...,1]); face=sp((.0,-.030),(.05,-.028),(.10,-.018),(.16,-.007),(.20,-.003),(.215,-.003))
    def F(p):
        r,a,y=r_(p); fc=face(r); f=1e9
        for c in(-1,1):
            da=a-c*np.radians(13.5); u,v=r*np.cos(da),r*np.sin(da); vv=v*c; w=I(u,[.05,.09,.14,.19,.21],[.012,.0125,.0145,.0205,.026]); s=smaxs(.0022,np.abs(v)-w,y-fc+.16*np.maximum(vv-.002,0),fc-.034-y,.035-u,r-.2045); f=smin(f,s,.003) if c==1 else s
        u,v=r*np.cos(a),r*np.sin(a); f=smin(f,smaxs(.003,np.abs(v)-.022,np.abs(u-.072)-.014,y-fc+.0045,fc-.034-y),.004)      # the bottom of the U
        for c in(-1,1):
            da=a-c*np.radians(36); u,v=r*np.cos(da),r*np.sin(da); f=smin(f,smaxs(.003,np.abs(v)-.0150-.10*(u-.06),y-fc+.017,fc-.036-y,.03-u,u-.100),.005); f=smin(f,smaxs(.002,np.abs(v)-.012,np.abs(r-.190)-.013,y-fc+.012,fc-.034-y),.003)
        f=smin(f,smaxs(.003,r-.062,y+.029,-.070-y),.008); f=smax(f,-smaxs(.002,r-.0285,-.040-y),.002)
        return smin(f,smaxs(.0025,.1985-r,r-.2095,y+.0035,-.040-y),.004)
    m=surf(F,(-.13,-.074,-.01),(.13,.006,.215),.0019,faces=17000,agg=2,sym=False,rx=2); an=np.radians(36); nx,nz=np.cos(an),np.sin(an); a=lambda p:p[:,0]*nx-p[:,2]*nz; b=lambda p:-p[:,0]*nx-p[:,2]*nz; f_=m.F; m.F=None; m.split(a,0.,it=0); m.split(b,0.,it=0)
    fr=lambda p:np.hypot(p[:,0],p[:,2]); g=lambda p:p[:,1]-face(fr(p))+.0045; m.split(g,0.,it=0); m.F=f_; c=m.cen(); m.lab[:]=0; n=m.fn() if hasattr(m,'fn') else None
    m.lab[(g(c)>0)&(fr(c)>.062)]=1; m.lab[(a(c)>0)|(b(c)>0)|(c[:,2]<0)]=-1; m.finish(); return dict(w_kc=m.part([0]),w_kcf=m.part([1]))
def lip():         # boot lip after the ones sold for the NG saloon: starts flat at the ends, rises to the middle
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; b=Fbody(p); h=.009+.021*ss(-2.000,-2.115,x)*ss(.625,.50,y); return smaxs(.0030,b-h,-(b+.003),x+1.985+.06*(y/.6)**4,1.071-.020*(y/.6)**2-z,y-.632)
    m=surf(F,(-2.22,-.02,.99),(-1.95,.66,1.13),.0032,faces=6000,agg=3); m.finish(); return dict(lip=m.part([0]))
J=dict(alloy=alloy,lip=lip,body=body,lamps=lamps,grille=grille,letters=letters,cover=cover,front=front,rear=rear,side=side,mirror=mirror,handle=handle,under=under,fin=fin)
def one(n):
    t=time.time()
    try: r=J[n]()
    except Exception as e: import traceback; return n,'ERR',traceback.format_exc()[-600:]
    pickle.dump({k:(p.V,p.N,p.T) for k,p in r.items()},open(D+f'p_{n}.pkl','wb')); return n,{k:len(p.T) for k,p in r.items()},round(time.time()-t)
def pack():
    O=Out()
    for n in J:
        if os.path.exists(D+f'p_{n}.pkl'):
            for k,v in pickle.load(open(D+f'p_{n}.pkl','rb')).items(): O.add('vs_'+k,Part(*v))
    P='/home/user/gloria-y33/page/parts/'; M=json.load(open(P+'manifest.json')); M={k:v for k,v in M.items() if v['f']!='vesta'}; M.update({k:{**v,'f':'vesta'} for k,v in O.h.items()}); json.dump(M,open(P+'manifest.json','w')); open(P+'vesta.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
if __name__=='__main__':
    from multiprocessing import Pool
    a=[q for q in sys.argv[1:] if q in J] or (list(J) if 'pack' not in sys.argv else [])
    with Pool(4) as pl:
        for r in pl.imap_unordered(one,a): print(*r,flush=True)
    pack()
