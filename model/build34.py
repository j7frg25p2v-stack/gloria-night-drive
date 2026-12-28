"""Gloria Y34: panels, glass, lamps, bumpers, skirts, mirrors, handles. Lines are traced on the owner's photographs and dropped on the body (body34.py)."""
import sys,os,time,base64,json,pickle; from body34 import *; import body34 as B
D='/tmp/claude-0/s/013309093350/scratchpad/y34/'; G=.0044; I=np.interp; ay=lambda p:np.abs(p[...,1])
box_edge=lambda p:np.maximum(np.abs(p[...,2]-.612-.004*p[...,0])-.020,np.abs(p[...,0]+.10)-.93)
def farch(p):
    x,z=p[...,0],p[...,2]; f=x>0; R=np.where(f,.344,.357); xx=np.abs(x); cz=np.where(f,HUB+.006,HUB+.028); r=np.hypot(xx-AX,z-cz)-R; b=np.abs(xx-AX)-R; return np.where(z<cz,b,r)
lo=lambda c:c[:,1]>.5
S=lambda p:ay(p)+np.maximum(0,p[...,0]+2.40)             # round the tail: across the back, then forward along the side
ZF=lambda y:I(y,[0,.20,.35,.40,.60,.76,.80,1.],[.560,.572,.592,.596,.609,.624,.632,.638])      # seam between the front bumper and lamps, grille, wings
ZR=lambda s:I(s,[0,.20,.36,.42,.452,.64,.82,.875,.915,.945,.985,1.031,1.085,1.486,1.8],[.640,.645,.662,.700,.729,.741,.763,.790,.790,.773,.700,.563,.400,.362,.360])
HLP=[(.404,.767),(.53,.771),(.655,.787),(.735,.782),(.812,.764),(.822,.712),(.806,.640),(.714,.624),(.58,.612),(.367,.598)]
GRP=[(-.4,.786),(0,.786),(.20,.779),(.396,.767),(.360,.598),(.20,.575),(0,.565),(-.4,.565)]
TLP=[(.447,.735),(.64,.748),(.815,.769),(.868,.842),(.920,.922),(.80,.957),(.672,.981)]
LID=[(-.7,.646),(.20,.651),(.36,.668),(.418,.703),(.436,.731),(.658,.985),(.664,1.2),(-.7,1.2)]
hs=lambda p:pline(p[...,0],ay(p),rnd([(2.4,.662),(2.034,.656),(1.95,.622),(1.84,.608),(1.74,.612),(1.60,.642),(1.45,.671),(1.28,.700),(1.07,.737),(.86,.757),(.70,.766)],.06))
hf=lambda p:p[...,2]-I(ay(p),[0,.20,.40,.53,.655,.735,.812,1.],[.7905,.7835,.7715,.7755,.7915,.7865,.768,.768])
cowl=lambda p:p[...,0]-cowlx(ay(p))
tl=lambda p:pline(p[...,0],ay(p),rnd([(-1.925,-.3),(-1.925,0),(-1.905,.30),(-1.845,.55),(-1.775,.690),(-1.98,.683),(-2.206,.670),(-2.372,.659),(-2.7,.655)],.035))
lid=lambda p:poly(ay(p),p[...,2],LID,.016)
def back(p,d): V=p.V.copy(); V[:,0]-=d; N=np.tile([1.,0,0],(len(V),1))*.9+p.N*.1; return Part(V,N/np.linalg.norm(N,axis=1)[:,None],p.T)
def body():
    B.FINE[0]=.0150
    m=surf(Fbody,(-2.56,-.03,.20),(2.24,.95,1.50),.0085,faces=56000,agg=2)
    m.refine(lambda p:p[...,2]-T(p[...,0],p[...,1])+.012,.016,.0115,lambda c:((c[:,0]>1.88)&(c[:,1]<.83)&(c[:,2]>.70))|((c[:,0]<-2.30)&(c[:,1]<.76)&(c[:,2]>.95)),3)
    m.split(farch,0.,lo); m.bevel(farch,0.,1,lo,w=.004,d=.0015,k=.6); m.label(lambda c:(farch(c)<0)&lo(c),-1)
    ff=lambda p:p[...,2]-ZF(ay(p))-.0022; fm=lambda c:(c[:,0]>AX)&(c[:,2]<.75); m.split(ff,0.,fm); m.bevel(ff,0.,1,fm); m.label(lambda c:fm(c)&(ff(c)<0),-1)
    fr=lambda p:p[...,2]-ZR(S(p))-.0022; f2=lambda c:(c[:,0]<-1.62)&(c[:,2]<.90); m.split(fr,0.,f2); m.bevel(fr,0.,1,f2); m.label(lambda c:f2(c)&(fr(c)<0),-1)
    fs=lambda p:p[...,2]-.302; mid=lambda c:np.abs(c[:,0])<AX; m.split(fs,0.,mid); m.bevel(fs,0.,1,mid); m.label(lambda c:mid(c)&(fs(c)<0),-1)
    m.region(fws,1,.004,lambda c:(c[:,0]>.15)&(c[:,2]>.90)); m.region(frw,2,.004,lambda c:(c[:,0]<-.9)&(c[:,2]>1.0))
    gm=lambda c:(c[:,1]>.50)&(c[:,2]>.93)&(c[:,0]<.62)&(c[:,0]>-1.40); belt=lambda p:p[...,2]-I(p[...,0],[-1.35,-.31,.55],[1.0415,1.0135,.9835])
    inn=lambda p:np.maximum(fdlo(p)+.018,-belt(p)); m.split(fdlo,0.,gm); m.split(inn,0.,gm); m.bevel(fdlo,0,1,gm,w=.003,d=.001,k=.6); gi=lambda c:gm(c)&(fdlo(c)<0); m.split(belt,0.,lambda c:gm(c)&(fdlo(c)<.002))
    m.label(gi,3); m.label(lambda c:gi(c)&(belt(c)<0),9); m.label(lambda c:gm(c)&(inn(c)<0),4)
    bp=lambda p:pline(p[...,0],p[...,2],[(-.314,.95),(-.335,1.40)]); qt=lambda p:pline(p[...,0],p[...,2],[(-1.190,.95),(-1.010,1.27),(-.97,1.34)]); ig=lambda c:gm(c)&(inn(c)<0)
    m.split(lambda p:bp(p)-.022,0.,gm); m.split(lambda p:bp(p)+.022,0.,gm); m.label(lambda c:ig(c)&(np.abs(bp(c))<.022),5); q0=qt(np.array([[-1.3,0,1.05]]))[0]; m.split(qt,0.,gm); m.label(lambda c:ig(c)&(qt(c)*q0>0)&(c[:,0]<-.9),5)
    P=[0]; dm=lambda c:(c[:,1]>.6)&(c[:,2]<1.04)&(np.abs(c[:,0])<1.42)
    fd=lambda p:pline(p[...,0],p[...,2],rnd([(.722,.22),(.746,.30),(.792,.48),(.803,.66),(.804,.80),(.790,.92),(.765,1.0)],.12)); m.line(fd,G,lambda c:dm(c)&(c[:,0]>.55)&(c[:,2]<.940),P)
    md=lambda p:pline(p[...,0],p[...,2],rnd([(-.330,.22),(-.312,.313),(-.264,.52),(-.256,.76),(-.268,.92),(-.316,1.02)],.1)); m.line(md,G,lambda c:dm(c)&(np.abs(c[:,0]+.29)<.1)&(fdlo(c)>-.001),P)
    rd=lambda p:pline(p[...,0],p[...,2],rnd([(-.968,.20),(-.978,.34),(-1.022,.50),(-1.105,.618),(-1.225,.708),(-1.320,.742),(-1.360,.835),(-1.362,.945),(-1.318,1.030),(-1.28,1.08)],.07)); m.line(rd,G,lambda c:dm(c)&(c[:,0]<-.8)&(fdlo(c)>-.001),P)
    top=lambda c:(c[:,2]>.74)&(c[:,0]>.60)&(np.abs(c[:,1])<.80); m.line(hf,G,lambda c:(c[:,0]>1.90)&(c[:,2]>.70)&(np.abs(c[:,1])<.86)&(c[:,2]<.86),P); m.line(hs,G,lambda c:top(c)&(cowl(c)>-.05)&(hf(c)>-.002),P)
    cw=lambda c:(c[:,0]>.70)&(c[:,2]>.88)&(np.abs(c[:,1])<.79); m.line(cowl,G,cw,P); si=hs(np.array([[1.5,0,1.]]))[0]
    m.label(lambda c:cw(c)&(cowl(c)<0)&(c[:,2]<1.02)&(hs(c)*si>0)&(np.abs(c[:,1])<.738)&(c[:,0]>.70)&(fws(c)>0),6,P)
    m.line(tl,G,lambda c:(c[:,0]<-1.70)&(c[:,2]>.975),P)
    fr_=lambda c:(c[:,0]>1.88)&(c[:,2]<.80); m.region(lambda p:poly(ay(p),p[...,2],HLP,.012),11,.004,fr_); m.region(lambda p:poly(ay(p),p[...,2],GRP,.012),10,.004,lambda c:fr_(c)&(np.abs(c[:,1])<.44))
    m.line(lid,G,lambda c:(c[:,0]<-2.30)&(c[:,2]<=.985)&(c[:,2]>.60),P); m.region(lambda p:poly(S(p),p[...,2],TLP,.012),20,.004,lambda c:(c[:,0]<-2.18)&(c[:,2]<1.02)&(c[:,2]>.60))
    for cx,cz in((-.075,.866),(-1.135,.905)): m.region(lambda p,cx=cx,cz=cz:box2(p[...,0],p[...,2],cx,cz-.004,.062,.030,.029),30,.0015,lambda c,cx=cx,cz=cz:(c[:,1]>.6)&(np.abs(c[:,0]-cx)<.12)&(np.abs(c[:,2]-cz)<.06))
    m.label(lambda c:(c[:,0]>.60)&(c[:,2]>.74)&(cowl(c)>0)&(hs(c)*si>0)&(hf(c)>0),7,P)
    it=tl(np.array([[-2.2,0,1.]]))[0]; m.label(lambda c:(c[:,0]<-1.70)&(c[:,2]>.975)&(tl(c)*it>0)&(frw(c)>.0),8,P); m.label(lambda c:(c[:,0]<-2.30)&(c[:,2]<=.985)&(lid(c)<0),8,P)
    # no slivers of paint between lamp, grille, bonnet and bumper: the seam there is one dark gap
    hd=lambda c:poly(ay(c),c[...,2],HLP,.012); gd=lambda c:poly(ay(c),c[...,2],GRP,.012); m.label(lambda c:fr_(c)&(ay(c)<.815)&(hd(c)>0)&(gd(c)>0)&(hf(c)<0)&((hd(c)<.0095)|(gd(c)<.0095)),-1,[0])
    m.refine(lambda p:np.abs(box_edge(p))-.0005,.004,.0045,lambda c:(np.abs(c[:,0]+.10)<1.0)&(np.abs(c[:,2]-.612)<.05)&(c[:,1]>.6))
    m.finish(); q=m.part
    out=dict(paint=q([0]).walls(.014),hood=q([7]).walls(.014),trunk=q([8]).walls(.014),cowl=q([6],-.007),ws=q([1],-.001),rw=q([2],-.001),frame=m.plain([3]),belt=m.plain([9]),sg=m.plain([4],-.004),bpil=m.plain([5],-.002),cup=q([30],-.0),lampbox=back(q([11]),.098),lampglass=q([11],-.001),grillebox=back(q([10]),.070),tail=q([20],-.001))
    # the cup under a door handle is pressed in
    c=out['cup']; d=np.minimum.reduce([box2(c.V[:,0],c.V[:,2],cx,cz-.004,.062,.030,.029) for cx,cz in((-.075,.866),(-1.135,.905))]); k=.020*ss(0,-.024,d); c.V=c.V-c.N*k[:,None]; g=np.stack([np.zeros(len(d)),-np.ones(len(d)),np.zeros(len(d))],1); out['cup']=c
    # walls of the pockets behind lamps and grille
    for n,l in(('lampw',11),('grillew',10)): w=q([l]); k=len(w.T); W_=w.walls(.102 if n=='lampw' else .078,dir=(-1,0,0)); out[n]=Part(W_.V,-W_.N,W_.T[k:][:,::-1])
    # chrome strip along the lower edge of the boot and the lamps
    s=np.linspace(0,.80,90); zz=ZR(s)+.0035; 
    def onb(s,z): 
        p=np.stack([np.full(len(s),-2.7),s,z],1); t=np.zeros(len(s))
        for _ in range(140): p[:,0]=-2.7+t; t+=np.clip(Fbody(p),-.01,.03)*.7
        return p
    out['strip']=tube(onb(s,zz),.0048,Fbody,.0035)
    # fuel flap, right side only (kept at +y, mirrored on the page)
    a=np.linspace(0,2*np.pi,97)[:-1]; e=lambda t:np.sign(t)*np.abs(t)**.42; V=[];N=[]
    for k in(1,.970):
        X=-1.655+.095*e(np.cos(a))*k; Z=.916+.068*e(np.sin(a))*k-.012*(X+1.655)/.095; p=np.stack([X,np.full(96,1.1),Z],1); t=np.zeros(96)
        for _ in range(120): p[:,1]=1.1-t; t+=np.clip(Fbody(p),-.01,.03)*.8
        g=grad(Fbody,p); g/=np.linalg.norm(g,axis=1)[:,None]; V.append(p+g*.0007); N.append(g)
    i=np.arange(96); j=(i+1)%96; out['fuel']=Part(np.vstack(V),np.vstack(N),np.concatenate([np.stack([i,j,i+96],1),np.stack([j,j+96,i+96],1)])); return out
def tube(P,r,F=None,lift=0.,n=10,flat=1.):
    if F is not None: g=grad(F,P); g/=np.linalg.norm(g,axis=1)[:,None]; P=P+g*lift
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; u=g if F is not None else np.tile([0,0,1.],(len(P),1)); u=u-(u*t).sum(1)[:,None]*t; u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(t,u); a=np.arange(n)/n*2*np.pi
    N=(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None]); V=P[:,None]+(u[:,None]*np.cos(a)[None,:,None]*flat+v[:,None]*np.sin(a)[None,:,None])*r; T=[]
    for i in range(len(P)-1):
        for j in range(n): k=(j+1)%n; T+=[[i*n+j,i*n+k,(i+1)*n+j],[i*n+k,(i+1)*n+k,(i+1)*n+j]]
    T=np.array(T); V=V.reshape(-1,3); N=N.reshape(-1,3); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if ((f*N[T[:,0]]).sum(1)>0).mean()>.5 else T[:,::-1]; return Part(V,N,T)
def cut_arch(f,p): return smax(f,-farch(p),.006)
def front():
    B.FINE[0]=.0085
    MOUTH=[(-.4,.449),(.20,.449),(.404,.440),(.392,.324),(.20,.309),(-.4,.306)]; POD=[(.428,.450),(.662,.436),(.706,.312),(.420,.334)]; MK=[(1.914,.374),(2.020,.374),(2.030,.302),(1.938,.304)]
    zt=lambda p:ZF(ay(p))+.0; lipz=lambda p:I(p[...,0],[1.5,1.79,2.03,2.14,2.24],[.279,.279,.285,.275,.258])
    def Bf(p):
        x,y,z=p[...,0],ay(p),p[...,2]; b=fbase(p,zb=.172,top=.70)
        b=b-.0050*ss(-.0025,.0025,z-(I(x,[1.5,1.72,2.05,2.12,2.24],[.582,.578,.572,.556,.540])))*ss(.44,.50,y)-.0035*ss(-.002,.002,z-I(x,[1.5,1.72,2.05,2.12,2.24],[.602,.600,.594,.578,.562]))*ss(.44,.50,y)       # two steps under the lamps
        return b-.011*ss(.003,-.006,z-lipz(p))       # the lip stands proud
    def F(p):
        b=Bf(p); y,z,x=ay(p),p[...,2],p[...,0]; f=b
        d=poly(y,z,MOUTH,.020); f=smax(f,-np.maximum(d,-(b+.10)),.007)
        d=poly(y,z,POD,.022); dep=.018+.060*ss(.70,.60,y)*ss(.30,.36,z); f=smax(f,-np.maximum(d,-(b+dep)),.008)
        for zc,t in((.404,.0085),(.352,.0085)): f=smin(f,np.maximum(np.maximum(np.abs(z-zc)-t,y-.41),np.maximum(b+.020,-(b+.075))),.004)
        return cut_arch(f,p)
    m=surf(F,(1.44,-.03,.14),(2.30,.95,.67),.0050,faces=30000,agg=2); st1=lambda p:p[...,2]-I(p[...,0],[1.5,1.72,2.05,2.12,2.24],[.582,.578,.572,.556,.540]); st2=lambda p:p[...,2]-I(p[...,0],[1.5,1.72,2.05,2.12,2.24],[.602,.600,.594,.578,.562]); ot=lambda c:(np.abs(fbase(c,zb=.172,top=.70))<.013)&(c[:,0]>1.5); [m.split(q,d,lambda c:ot(c)&(c[:,1]>.42)) for q in(st1,st2) for d in(-.0025,.0025)]; lf=lambda p:p[...,2]-lipz(p); [m.split(lf,d,ot) for d in(-.0065,.0035)]; m.line(lf,.0024,ot); tp=lambda p:p[...,2]-zt(p); al=lambda c:c[:,0]>1.46; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1); m.region(lambda p:poly(p[...,0],p[...,2],MK,.010),50,.003,lambda c:(c[:,1]>.70)&(Bf(c)>-.012))
    c=m.cen(); b=Bf(m.V)[m.T].max(1); m.lab[(b<-.017)&(m.lab==0)&(c[:,2]>.29)&(c[:,1]<.42)]=9; m.lab[(b<-.0215)&(m.lab==0)&(c[:,2]>.29)&(c[:,1]>=.42)&(c[:,1]<.70)]=9; m.lab[(b<-.13)|(c[:,0]<1.455)]=-1; m.finish(); return dict(front=m.part([0]),front_in=m.part([9]),front_marker=m.part([50]))
def rear():
    B.FINE[0]=.0085
    lipz=lambda p:I(S(p),[0,.55,.70,.80,.95,1.1,1.49],[.335,.342,.362,.398,.402,.392,.366])
    def Br(p):
        x,y,z=p[...,0],ay(p),p[...,2]; b=rbase(p,zb=.222,top=.84); b=b-.0040*ss(-.0025,.0025,z-(.690+.010*ss(.3,.6,y)))*ss(.30,.36,y); return b-.010*ss(.003,-.006,z-lipz(p))
    def F(p):
        b=Br(p); y,z=ay(p),p[...,2]; f=b
        return cut_arch(f,p)
    m=surf(F,(-2.60,-.03,.15),(-1.62,.95,.83),.0052,faces=26000,agg=2); ot=lambda c:(np.abs(rbase(c,zb=.222,top=.84))<.011)&(c[:,0]<-1.70); lf=lambda p:p[...,2]-lipz(p); [m.split(lf,d,ot) for d in(-.0065,.0035)]; m.line(lf,.0024,ot); st=lambda p:p[...,2]-(.690+.010*ss(.3,.6,ay(p))); [m.split(st,d,lambda c:ot(c)&(c[:,1]>.32)) for d in(-.0025,.0025)]; tp=lambda p:p[...,2]-ZR(S(p)); al=lambda c:c[:,0]<-1.62; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1); c=m.cen(); b=Br(m.V)[m.T].max(1); m.lab[(b<-.017)&(m.lab==0)]=9; m.lab[(b<-.11)|(c[:,0]>-1.70)]=-1; m.finish(); return dict(rear=m.part([0]),rear_in=m.part([9]))
def side():
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; w=W(x,z)+.006+.006*ss(.30,.27,z)-.020*ss(.250,.205,z); f=smaxs(.010,y-w,.206-z,z-.301,w-.055-y); f=smax(f,-np.maximum(np.abs(z-.270)-.0018,-(y-w+.005)),.001); return cut_arch(smax(f,np.abs(x)-1.20,.01),p)
    m=surf(F,(-1.24,.70,.18),(1.24,.93,.32),.0052,faces=11000,agg=2,sym=False,rx=2); m.refine(lambda p:p[...,2]-.270,.0040,.0100,lambda c:c[:,1]>W(c[:,0],c[:,2])-.01); m.finish(); return dict(side=m.part([0]))
def mirror():
    R=np.array([[np.cos(.10),np.sin(.10),0],[-np.sin(.10),np.cos(.10),0],[0,0,1]])
    def rnd_(p): q=(p-np.array([.590,.945,1.047]))@R.T; x,y,z=q.T; e=((np.abs(x+.030)/.112)**2.3+(np.abs(y)/(.118-.012*ss(.0,.06,z)))**3.0+(np.abs(z)/(.074-.010*ss(-.02,.11,y)))**2.8)**(1/2.6)-1; return e*.062
    def sh(p): return smax(rnd_(p),-((p-np.array([.590,.945,1.047]))@R.T)[...,0]-.036,.006)
    def F(p):
        f=sh(p); q=(p-np.array([.590,.945,1.047]))@R.T; x,y,z=q.T; f=smax(f,-np.maximum(rnd_(p)+.0065,x+.020),.002); arm=box3(p,(.575,.832,.996),(.040,.060,.020),.016); return smin(f,smax(arm,-Fbody(p)-.004,.002),.014)
    m=surf(F,(.48,.74,.94),(.72,1.09,1.15),.0030,faces=10000,agg=2,sym=False,rx=2); q=(m.cen()-np.array([.590,.945,1.047]))@R.T; m.finish(); a=m.part([0])
    def Fg(p): q=(p-np.array([.590,.945,1.047]))@R.T; return np.maximum(rnd_(p)+.0085,np.abs(q[...,0]+.0265)-.002)
    g=surf(Fg,(.50,.80,.94),(.66,1.09,1.15),.0024,faces=1500,agg=4,sym=False,rx=0); g.finish()
    # the turn signal is a strip along the front of the shell
    def Fs(p): q=(p-np.array([.590,.945,1.047]))@R.T; x,y,z=q.T; return np.maximum(np.maximum(sh(p)-.0016,-(sh(p)+.004)),np.maximum(np.abs(z+.030-.10*(y-.02))-.013*ss(-.075,.05,y)-.002,np.maximum(-.062-y,-x-.02)))
    s=surf(Fs,(.50,.80,.94),(.74,1.09,1.12),.0030,faces=1600,agg=3,sym=False,rx=0); s.finish(); return dict(mirror=a,mirror_glass=g.part([0]),mirror_sig=s.part([0]))
def lipsp():
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; xe=Xr(y,np.full_like(z,1.0)); d=x-xe; top=T(x,y)+.004+.020*ss(.105,.005,d); bot=T(x,y)-.004+.012*ss(.030,-.004,d)
        return smaxs(.004,z-top,bot-z,xe-.016-x,d-.112,(y-.650-.02*ss(0,.1,d)))
    m=surf(F,(-2.50,-.02,.93),(-2.20,.70,1.08),.0036,faces=9000,agg=2); m.finish(); return dict(lipsp=m.part([0]))
def under():
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; s=np.maximum(shell(p)+.016,.215-z); s=np.maximum(s,np.where((x<-1.60)&(z<.70),rbase(p,zb=.10,top=.9)+.030,np.where((x>1.50)&(z<.62),fbase(p,zb=.10,top=.9)+.030,-1.))); s=np.maximum(s,z-.955); s=np.maximum(s,-np.maximum(np.maximum(np.abs(x+.30)-1.22,y-.74),.34-z)); r=np.hypot(np.abs(x)-AX,z-HUB)-.385; s=np.maximum(s,-np.maximum(r,.50-y))
        return np.maximum(np.maximum(s,-np.maximum(1.80-x,.555-z)),-np.maximum(x+2.30,.62-z))      # room behind lamps, grille and the lid
    m=surf(F,(-2.56,-.03,.19),(2.24,.95,.99),.016,faces=9000,agg=2); m.finish(); return dict(under=m.part([0]))
def handle():
    out=None
    for cx,cz,L in((-.075,.866,.118),(-1.135,.905,.134)):
        yy=float(W(np.array(cx),np.array(cz)))
        def F(p,cx=cx,cz=cz,L=L,yy=yy): x,y,z=p[...,0]-cx,p[...,1]-yy,p[...,2]-cz-.03*(p[...,0]-cx); b=smaxs(.006,np.abs(x)-L,np.abs(z)-.0135,np.abs(y-.016+.030*(np.abs(x)/L)**4)-.0075); return smin(b,smaxs(.004,np.abs(np.abs(x)-L+.016)-.012,np.abs(z)-.011,np.abs(y)-.016),.004)
        m=surf(F,(cx-L-.02,yy-.04,cz-.03),(cx+L+.02,yy+.05,cz+.03),.0030,faces=3400,agg=3,sym=False,rx=1); m.finish(); p=m.part([0]); out=p if out is None else out+p
    return dict(handle=out)
J=dict(body=body,front=front,rear=rear,side=side,mirror=mirror,handle=handle,lipsp=lipsp,under=under)
def one(n): t=time.time(); r=J[n](); pickle.dump({k:(p.V,p.N,p.T) for k,p in r.items()},open(D+f'p_{n}.pkl','wb')); return n,{k:len(p.T) for k,p in r.items()},round(time.time()-t)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as pl:
        for r in pl.imap_unordered(one,[a for a in sys.argv[1:] if a in J] or (list(J) if 'pack' not in sys.argv else [])): print(*r,flush=True)
    O=Out()
    for n in J:
        if os.path.exists(D+f'p_{n}.pkl'):
            for k,v in pickle.load(open(D+f'p_{n}.pkl','rb')).items(): O.add('y34_'+k,Part(*v))
    P='/home/user/gloria-y33/page/parts/'; M=json.load(open(P+'manifest.json')); M={k:v for k,v in M.items() if not (k.startswith('y34_') and v['f']=='y34')}; M.update({k:{**v,'f':'y34'} for k,v in O.h.items()}); json.dump(M,open(P+'manifest.json','w')); open(P+'y34.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
