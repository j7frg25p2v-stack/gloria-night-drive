"""driver's view after the photos of the real cabin. y<0 is the driver (right-hand drive)"""
from body import *
import sys,json,base64
DY=-.36
def P3(p): return p[...,0],p[...,1],p[...,2]
def cap(p,a,b,r0,r1=None):
    a=np.array(a,float); e=np.array(b,float)-a; q=p-a; t=np.clip((q@e)/(e@e),0,1); r=q-t[...,None]*e; r1=r0 if r1 is None else r1; return np.sqrt((r*r).sum(-1)+1e-12)-(r0+(r1-r0)*t)
sfz=lambda z:.578+.235*(.90-z)
def arch(y,z): # outline of the centre panel: straight sides, round top
    a=np.abs(y); s=a-.147-.012*ss(.60,.46,z); t=np.maximum(z-.785,0); e=(np.sqrt((a/.147)**2+(t/.122)**2+1e-12)-1)*.125; return np.where(z>.785,e,s)
VENT=lambda y,z:poly(np.abs(y),z,[(.628,.742),(.684,.750),(.690,.852),(.634,.858)],.010)
def dash(p):
    x,y,z=P3(p); a=np.abs(y); top=.918-.030*ss(.80,.60,x)-.012*(a/.7)**3
    face=.598+.24*np.maximum(.845-z,0)+.50*np.maximum(.68-z,0)+.115*(a/.74)**5-.014*np.exp(-((z-.80)/.06)**2)
    d=smaxs(.050,z-top,face-x,.40-z); d=smax(d,a-.765,.02)
    pas=ss(.17,.20,y)
    # seams: lid of the airbag, glove box, belt line of the dash
    gh=np.maximum(poly(y,z,[(.33,.662),(.45,.664),(.45,.686),(.33,.684)],.009),x-face-.012); d=smax(d,-np.maximum(gh,.2-y),.003)
    # end vents: upright, slats across
    v=VENT(y,z); d=smax(d,-np.maximum(v,x-face-.032),.004)
    # centre panel
    sf=sfz(z); o=arch(y,z); d=smin(d,smaxs(.016,sf-x,o,.40-z),.012); bead=np.sqrt((o+.006)**2+((x-sf)*.9)**2+1e-12)-.0058; d=smin(d,np.maximum(bead,.41-z),.005)
    pan=smaxs(.003,np.abs(y)-.129,z-.800,.545-z,x-sf-.0045); d=smax(d,-pan,.0015)
    bay=smaxs(.018,o+.017,.812-z,x-sf-.016); d=smax(d,-bay,.010)
    poc=smaxs(.010,np.abs(y)-.110,z-.528,.45-z,x-sf-.05); d=smax(d,-poc,.005)
    # hood over the instruments: one wide arch, a shelf runs down from the dials
    yy=y-DY; hz=.984-1.05*yy**2-6.*np.abs(yy)**4-.055*ss(.62,.88,x); h=smaxs(.024,z-hz,.532+1.0*yy**2-x,np.abs(yy)-.236,.77-z,x-.92); d=smin(d,h,.040)
    ct=.958-1.10*yy**2-7.*np.abs(yy)**4; cz=.785+.10*np.maximum(x-.60,0); cav=smaxs(.012,z-ct,cz-z,np.abs(yy)-.206,x-(.716+.30*(z-.87)),.36-x); d=smax(d,-cav,.006)
    # switch pad right of the column, defroster slot
    d=smax(d,-np.maximum(np.maximum(np.abs(x-.905+.10*(a/.7)**2)-.012,a-.58),.905-z),.006)
    # room for the driver's feet: the underside of the dash is cut away over the pedals
    d=smax(d,-smaxs(.045,np.abs(y+.378)-.205,z-.655,.30-z),.016)
    gr=np.maximum(np.maximum(np.abs(((y/.016)%1)-.5)*.016-.0016,np.abs(x-.905+.10*(a/.7)**2)-.012),np.maximum(np.abs(z-.909)-.003,a-.58)); return np.minimum(d,gr)*.88
def vface(p):
    x,y,z=P3(p); a=np.abs(y); return .598+.24*np.maximum(.845-z,0)+.115*(a/.74)**5-.014*np.exp(-((z-.80)/.06)**2)
def vent(p):
    x,y,z=P3(p); a=np.abs(y); f=vface(p); v=VENT(y,z); fr=np.sqrt((v-.0028)**2+(x-f+.0012)**2+1e-12)-.0042
    q=((z-.80+.42*(x-f-.008))/.0135+.5)%1-.5; sl=smaxs(.0010,np.abs(q)*.0135-.0013,np.abs(x-f-.0095)-.0085,v+.0008); up=smaxs(.0008,np.abs(((a-.6605)/.0145+.5)%1-.5)*.0145-.0010,np.abs(x-f-.0225)-.0035,v+.0008)
    back=np.maximum(np.maximum(v+.0002,f+.029-x),x-f-.034); kn=smaxs(.0015,np.abs(a-.6605)-.0050,np.abs(z-.8005)-.0042,np.abs(x-f-.0005)-.0040); wh=smaxs(.0012,np.abs(a-.660)-.0125,np.sqrt((z-.728)**2+(x-f-.004)**2)-.0075); return np.minimum(np.minimum(np.minimum(np.minimum(fr,sl),up),np.minimum(back,kn)),wh)*.8
def woodp(p):
    x,y,z=P3(p); k=.03*ss(.35,.62,x); a=np.abs(y)-k; return smaxs(.0022,poly(x,a,[(.225,.7215),(.560,.7215),(.592,.734),(.560,.7475),(.225,.7475)],.006),np.abs(z-.7245)-.0022)
def column(p):
    x,y,z=P3(p); q=p-np.array([.505,DY,.838]); c,s=np.cos(.44),np.sin(.44); u=q[...,0]*c-q[...,2]*s; v=q[...,0]*s+q[...,2]*c; w=q[...,1]
    d=smaxs(.018,np.abs(w)-.058-.030*ss(.0,.16,u)-.02*(v+.02),v-.036-.05*ss(.02,.20,u),-.052-v-.05*ss(.02,.2,u),-u+.052,u-.24); d=smax(d,-(np.abs(v+.004)-.0009+0*u)-np.where(np.abs(w)>.03,0,9)*0,.001) if False else d
    d=np.minimum(d,np.maximum(np.abs(v+.003)-.0010,d+.0012)) # seam between halves
    k=np.maximum(np.sqrt((u-.075)**2+(v+.012)**2)-.016,np.abs(np.abs(w)-.075)-.018); d=smin(d,np.where(w<0,k,9),.004) # ignition barrel
    for sg,dz in((1,.012),(-1,.012)):
        a=[.565,DY+sg*.060,.842+dz]; b=[.525,DY+sg*.175,.868+dz]; m=[.533,DY+sg*.150,.8625+dz]; d=smin(d,cap(p,a,b,.0058),.006); d=smin(d,cap(p,m,b,.0095,.0080),.004)
    return d*.9
INS=[(-.60,.742),(.46,.748),(.60,.792),(.55,.838),(.20,.862),(-.60,.868)]; WOOD=[(.215,.682),(.560,.690),(.590,.706),(.560,.724),(.215,.722)]
fins=lambda p:poly(p[...,0],p[...,2],INS,.022); fwood=lambda p:poly(p[...,0],p[...,2],WOOD,.008)
def door(p):
    x,y,z=P3(p); y=np.abs(y); base=.752+.020*ss(.55,.90,x); ins=poly(x,z,INS,.022); pl=(x+.0035*np.sin(z*46+x*9))/.0215; pu=(.0030*np.abs(np.sin(pl*np.pi))**.8+.0007*np.sin(x*760+3*np.sin(z*40)))*ss(-.003,-.020,ins)*(.45+.55*np.abs((z-.805)/.055)**1.5)
    d=smaxs(.018,base+.012*ss(.005,-.010,ins)-pu*1.0-y,z-.945,.36-z,x-.86,-1.22-x)
    pipe=np.sqrt((ins+.0)**2+(y-base+.001)**2+1e-12)-.0034; d=smin(d,pipe,.003)
    led=smaxs(.016,.740-y,z-.946,.893-z); d=smin(d,np.maximum(led,np.maximum(x-.86,-1.22-x)),.014)
    sh=smaxs(.012,.718+.03*ss(.35,.62,x)-y,z-.724,.672-z,x-.66,-.62-x); d=smin(d,sh,.012) # shelf with the wood
    arm=smaxs(.024,.672+.03*ss(.05,.24,x)-y,np.abs(z-.7005)-.0335,x-.215,-.56-x); d=smin(d,arm,.006)
    d=smin(d,cap(p*np.array([1,1,1])*1.0 if False else np.stack([x,y,z],-1),[.205,.690,.722],[.318,.722,.842],.0148,.0120),.014)
    lev=box2(x,z,.505,.868,.052,.020,.010); d=smax(d,-np.maximum(lev,.744-y-.018),.004)
    po=poly(x,z,[(-.10,.470),(.52,.478),(.60,.520),(.56,.585),(.10,.600),(-.10,.590)],.03); d=smax(d,-np.maximum(po,.742-y-.030),.008); lip=np.sqrt(po**2+(y-base)**2+1e-12)-.004; d=smin(d,lip,.004)
    return d*.88
def trim(p):
    x,y,z=P3(p); a=np.abs(y); c=cabin(p); s=smax(c+.009,-(c+.046),.006); q=np.stack([x,a,z],-1)
    w1=np.where(x>.0,fws(q)+.010,1.); dl=np.where(a>.42,poly(x,z,DLO,.03)+.004,1.); bp=np.abs(pline(x,z,[(-.250,.93),(-.336,1.36)])); dl=smax(dl,.040-bp,.02); w2=np.where(x<-.85,frw(q)+.012,1.)
    s=smax(s,-np.minimum(np.minimum(w1,dl),w2),.016); s=smax(s,.915+.034*ss(.58,.66,a)*ss(.80,.70,x)-z,.004)
    v=smaxs(.008,np.abs(c+.060)-.0085,box2(x,a,.075,.345,.085,.205,.03),1.2-z); s=np.minimum(s,v); s=smin(s,cap(np.stack([x,a,z],-1),[.158,.135,1.302],[.158,.10,1.312],.006),.004)
    k=smaxs(.012,-(c+.082),c+.03,box2(x,a,.05,0,.10,.066,.02),1.2-z); lens=np.maximum(np.maximum(np.abs(box2(x,a,.05,.030,.045,.022,.006))-.0009,-(c+.0785)),1.2-z); k=smax(k,-lens,.001); return np.minimum(s,k)*.8
AXW=np.array([-.90,0,.42]); AXW/=np.linalg.norm(AXW); CW=np.array([.47,DY,.865]); UPW=np.array([.42,0,.90]); UPW/=np.linalg.norm(UPW); RW,TW=.1735,.0168
def whl(p):
    q=p-CW; h=q@AXW; v=q@UPW; y=q[...,1]; r=np.sqrt(v*v+y*y+1e-12); return h,v,y,r
SPK=[(0.,1),(np.pi,1),(-np.pi/2,1)]
def rim(p):
    h,v,y,r=whl(p); th=np.arctan2(v,y); g=.0010*np.exp(-((np.abs(np.abs(th)-np.pi/2)-1.0)/.22)**2); d=np.sqrt((r-RW)**2+(h*.94)**2)-TW-g
    for an,_ in SPK: # suede runs a little way down each spoke
        u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); w=smaxs(.006,np.abs(t)-.027-.020*ss(.140,.165,u),np.abs(h+.004+.10*(RW-u))-.0068,.128-u,u-RW); d=smin(d,w,.012)
    sm_=np.sqrt((r-(RW-TW*.93))**2+(h-.0052)**2)-.0009; return smax(d,-sm_,.001)
def spokes(p):
    h,v,y,r=whl(p); d=np.full(r.shape,9.); hc=lambda u:-.052+.044*ss(.050,.165,u)
    for an,_ in SPK:
        u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); hw=.0205+.0060*ss(.05,.16,u); s=smaxs(.0014,np.abs(t)-hw,np.abs(h-hc(u))-.0021,.030-u,u-.160)
        for sg in(-1,1): s=smax(s,-poly(u,t*sg,[(.060,.0032),(.122,.0032),(.122,.0195),(.066,.0125)],.0024),.0009)
        d=np.minimum(d,s)
    hub=smaxs(.003,r-.050,np.abs(h+.052)-.0030); return np.minimum(d,hub)
def boss(p):
    h,v,y,r=whl(p); return smaxs(.004,r-.045-.012*ss(-.075,-.13,h),h+.054,-.135-h)
def seat(p,cx=.10):
    x,y,z=P3(p); x=x-cx; a=np.abs(y); t=.30
    cu=smaxs(.030,z-(.590+.020*ss(.0,.26,x)-.022*ss(-.02,-.20,x)),.40-z,np.abs(x-.02)-.262,a-.215); cu=cu-.004*np.cos(np.clip((x-.02)/.13,-1.9,1.9)*np.pi)*.0
    b1=smaxs(.040,np.abs(a-.205)-.052,z-(.640+.045*np.exp(-((x-.07)/.16)**2)),.42-z,np.abs(x-.01)-.240); d=smin(cu,b1,.022)
    u=(x+.255)+t*(z-.60); w=.215+.030*ss(.62,.86,z)-.115*ss(.98,1.13,z); bk=smaxs(.035,u-.045-.0,-.060-u,a-w,.52-z,z-1.262)
    wing=smaxs(.040,np.abs(a-.205-.012*ss(.7,.9,z))-.050,u-.045-.085*np.exp(-((z-.80)/.150)**2),-.055-u,.56-z,z-1.02); d=smin(d,smin(bk,wing,.028),.030)
    lum=np.exp(-((z-.72)/.07)**2)*.012*ss(.15,.05,a); d=d-lum*ss(.07,.0,np.abs(u-.03))
    slot=smaxs(.010,box2(a,z,0,1.128,.062,.015,.013),np.abs(u)-.2); d=smax(d,-slot,.010); fr=np.sqrt(box2(a,z,0,1.128,.066,.019,.015)**2+(u-.045)**2+1e-12)-.0042; d=smin(d,fr,.003)
    return d*.85
SC=[lambda p:np.maximum(poly(np.abs(p[...,1]),p[...,2],[(-.3,.640),(.132,.640),(.150,.80),(.138,.985),(-.3,.985)],.012),-((p[...,0]-.10+.255)+.30*(p[...,2]-.60))+.01),lambda p:np.maximum(poly(p[...,0]-.10,np.abs(p[...,1]),[(-.17,-.3),(.262,-.3),(.262,.142),(-.17,.128)],.012),.575-p[...,2])]
def rear(p):
    x,y,z=P3(p); rb=smin(box3(p,(-.88,0,.52),(.26,.62,.09),.06),smaxs(.09,np.abs((x+1.16)+.34*(z-.6))-.07,np.abs(y)-.60,.5-z,z-1.07),.04)
    for c in(-.33,.33): rb=smin(rb,smaxs(.05,np.abs((x+1.18)+.34*(z-.6))-.045,np.abs(y-c)-.12,1.05-z,z-1.15),.02)
    for c in(-.2,.2): rb=smax(rb,-(np.sqrt((y-c)**2+rb**2+1e-12)-.003),.004)
    return np.minimum(rb,smaxs(.02,z-.965,.93-z,np.abs(x+1.42)-.17,np.abs(y)-.62))
def floor(p):
    x,y,z=P3(p); a=np.abs(y); f=smin(z-.318,(.86-x)*.8+(z-.318)*.55,.10); tun=smaxs(.05,a-.150,z-.50,x-1.0); f=smin(f,tun,.05); f=smin(f,smaxs(.02,.69-a,z-.375),.03); return smaxs(.004,f,z-.62,.27-z,x-.99,-1.0-x,a-.80)*.8
def mats(p): # rubber mats
    x,y,z=P3(p); a=np.abs(y); g=z-.3255-.09*np.maximum(x-.66,0)**1.5; o=box2(x,a,.50,.415,.235,.215,.05); lip=np.abs(o+.006)-.005; ch=np.minimum(np.abs(((x/.030)%1)-.5),np.abs((((a+np.where((np.floor(x/.030)%2)>0,.022,0))/.044)%1)-.5)*1.3); pat=.0026*ss(.06,.14,ch)*ss(-.03,-.05,o); return smaxs(.002,g-pat-.006*ss(.0,-.004,lip),.312-z,o)*.7
CONX=lambda x:.545-.030*ss(.40,.60,x)
def console(p):
    x,y,z=P3(p); a=np.abs(y); d=smaxs(.012,a-.116-.022*ss(.36,.62,x),z-CONX(x),.30-z,x-.72,-.62-x)
    e=np.sqrt((a-.108-.026*ss(.36,.62,x))**2+(z-CONX(x)-.003)**2+1e-12)-.0085; d=smin(d,np.maximum(np.maximum(e,.02-x),x-.66),.006)
    tray=smaxs(.006,a-.094,np.abs(x-.285)-.215,CONX(x)-.007-z); d=smax(d,-tray,.003); bo=box2(x,y,.255,.0,.060,.050,.012); d=smax(d,-np.maximum(bo,CONX(x)-.045-z),.003)
    return d
def boot(p):
    x,y,z=P3(p); k=np.clip((z-.515)/.115,0,1); r=.054-.040*k**.7; q=np.sqrt((x-.255+.02*k)**2+(y*1.1)**2+1e-12); th=np.arctan2(y,x-.255+.02*k); f=q-r-.0035*np.cos(9*th+14*k)*(1-k)*ss(0,.2,k)-.003*np.sin(z*230); return smaxs(.004,f,z-.640,.502-z)*.6
def arm(p):
    x,y,z=P3(p); d=smaxs(.030,np.abs(x+.205)-.205,np.abs(y-.012)-.088,z-.708-.006*np.cos((x+.2)*9),.50-z); d=smax(d,-(np.sqrt((z-.640)**2+d**2+1e-12)-.0030),.003); return smax(d,-(np.sqrt((np.abs(y-.012)-.066)**2+np.minimum(d,0)**2+np.maximum(.69-z,0)**2+1e-12)-.0018),.003)
def brake(p):
    x,y,z=P3(p); a=[.015,-.103,.610]; b=[.205,-.100,.742]; g=[.075,-.102,.652]; d=cap(p,g,b,.0142,.0128); q=(p-np.array(g))@((np.array(b)-np.array(g))/np.linalg.norm(np.array(b)-np.array(g))); d=d+.0009*np.sin(q*420)*ss(.02,.03,q)*ss(.13,.12,q); return np.minimum(d,smin(cap(p,a,g,.011),cap(p,[-.03,-.104,.56],a,.016,.011),.01))
def ray(F,P,d,far=.6):
    P=np.array(P,float); d=np.array(d,float); d/=np.linalg.norm(d); t=np.zeros(len(P))
    for _ in range(90): t+=np.clip(F(P+t[:,None]*d),-.02,.03)*.8
    return P+t[:,None]*d
def ribbon(F,pts,w=.0013,off=.0004,close=False,up=None,n=None,dash=None,cast=None):
    """thin strip that follows a surface: panel gap, seam or stitching"""
    P=np.array(pts,float); P=np.vstack([P,P[:1]]) if close else P; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=n or int(L[-1]/.0045)+2; t=np.linspace(0,L[-1],m); Q=np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1)
    k=np.ones(5)/5; R=Q.copy()
    if not close: 
        for i in range(3): R[2:-2,i]=np.convolve(Q[:,i],k,'valid')
    else:
        E=np.vstack([Q[-6:-1],Q,Q[1:6]]); 
        for i in range(3): R[:,i]=np.convolve(E[:,i],k,'same')[5:-5]
    Q=ray(F,R,cast) if cast is not None else newton(F,R,12)
    if cast is not None:
        k=np.ones(5)/5; E=np.vstack([Q[-6:-1],Q,Q[1:6]]) if close else np.vstack([Q[:1]]*5+[Q]+[Q[-1:]]*5); Q=np.stack([np.convolve(E[:,i],k,'same')[5:-5] for i in range(3)],1)
    N=grad(F,Q); N/=np.linalg.norm(N,axis=1,keepdims=True); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; B=np.cross(N,T); V=[];NN=[];I=[]
    for a in range(m-1):
        if dash and (a%2): continue
        b=a+1; o=len(V); V+=[Q[a]-B[a]*w+N[a]*off,Q[a]+B[a]*w+N[a]*off,Q[b]-B[b]*w+N[b]*off,Q[b]+B[b]*w+N[b]*off]; NN+=[N[a],N[a],N[b],N[b]]; I+=[[o,o+1,o+2],[o+1,o+3,o+2],[o,o+2,o+1],[o+1,o+2,o+3]]
    return Part(np.array(V),np.array(NN),np.array(I))
def rpoly(p,r=.03,k=7):
    n=len(p); P=[np.array(q,float) for q in p]; out=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; l1=np.linalg.norm(a-b); l2=np.linalg.norm(c-b); q=min(r,l1*.45,l2*.45); s_=b+(a-b)/l1*q; e=b+(c-b)/l2*q
        for t in np.linspace(0,1,k): out.append((1-t)**2*s_+2*t*(1-t)*b+t*t*e)
    return out
def seams():
    dn=[0,0,-1]; fw=[1,0,0]
    g=[ribbon(dash,[(u,v,1.0) for u,v in rpoly([(.655,.215),(.815,.235),(.835,.560),(.665,.590)],.035)],close=True,cast=dn),
       ribbon(dash,[(.45,u,v) for u,v in rpoly([(.205,.505),(.585,.520),(.600,.700),(.200,.706)],.025)],close=True,cast=fw),
       ribbon(dash,[(.45,v,.735) for v in np.linspace(.170,.625,60)],w=.0011,cast=fw)]
    for sg in(1,-1):
        g.append(ribbon(door,[(u,sg*.45,.6985) for u in np.linspace(-.54,.19,120)],w=.0009,cast=[0,sg,0])); g.append(ribbon(trim,[(u,sg*v,1.16) for u,v in rpoly([(.010,.160),(.140,.160),(.140,.530),(.010,.530)],.02)],w=.0009,close=True,cast=[0,0,1]))
    st=[]
    for cy in(-.36,.36):
        F=lambda p,cy=cy:seat(p-np.array([0,cy,0])); bk=[-1,0,0]
        st.append(ribbon(F,[(.30-.3*(v-.6),cy+u,v) for u,v in rpoly([(-.132,.650),(.132,.650),(.150,.80),(.138,.985),(-.138,.985),(-.150,.80)],.012)],w=.0017,close=True,cast=bk)); st.append(ribbon(F,[(u+.10,v+cy,.90) for u,v in rpoly([(-.12,-.130),(.262,-.142),(.262,.142),(-.12,.130)],.012)],w=.0017,close=True,cast=dn))
        for zz in(.875,.765): st.append(ribbon(F,[(.30,cy+u,zz) for u in np.linspace(-.145,.145,44)],w=.0014,cast=bk))
        for q in(.0,.10): st.append(ribbon(F,[(.146+q,cy+u,.90) for u in np.linspace(-.138,.138,44)],w=.0012,cast=dn))
        for sg in(1,-1): st.append(ribbon(F,[(.32,cy+sg*(.205+.012*np.sin((v-.60)/.42*np.pi)),v) for v in np.linspace(.74,.99,44)],w=.0009,cast=bk))
    r=g[0]
    for q in g[1:]+st: r=r+q
    return r
def topstitch(): # light thread along the leather of the doors
    r=None
    for sg in(1,-1):
        for z0,z1 in((.7485,.7485),(.861,.861)):
            q=ribbon(door,[(u,sg*.45,z0) for u in np.linspace(-.56,.44,260)],w=.0006,off=.0006,dash=1,cast=[0,sg,0]); r=q if r is None else r+q
    return r
class Out:
    def __init__(s): s.b=bytearray(); s.h={}
    def add(s,n,P):
        V=P.V; lo=V.min(0); sc=(V-lo).max(); q=np.round((V-lo)/sc*65535).astype(np.uint16); N=np.round(P.N/np.maximum(np.linalg.norm(P.N,axis=1,keepdims=True),1e-9)*32767).astype(np.int16)
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); a=np.empty((len(V),6),np.uint16); a[:,:3]=q; a[:,3:]=N.view(np.uint16); s.b+=a.tobytes(); s.b+=P.T.astype(np.uint32 if len(V)>65535 else np.uint16).tobytes(); s.h[n]=dict(v=len(V),t=len(P.T),lo=[round(float(i),6) for i in lo],s=round(float(sc),7),o=o,f='cabin'); print(n,len(V),len(P.T),flush=True)
# name: (field, box, step, faces, {label: (region field, part name)})
J={'cab_dash':(dash,(.48,-.79,.37),(1.06,.79,1.01),.0044,86000,{}),
 'cab_col':(column,(.47,-.56,.70),(.78,-.16,.92),.0032,16000,{}),
 'cab_door':(door,(-1.25,.64,.34),(.89,.80,.97),.0044,56000,{1:(fins,'cab_ins')}),
 'cab_vent':(vent,(.55,.605,.715),(.70,.712,.872),.0016,26000,{}),'cab_wood':(woodp,(.20,.712,.717),(.61,.782,.732),.0024,3000,{}),
 'cab_trim':(trim,(-1.75,-.80,.90),(1.06,.80,1.42),.0058,56000,{}),
 'cab_rim':(rim,(.33,-.57,.66),(.60,-.15,1.06),.0026,26000,{}),
 'cab_spk':(spokes,(.36,-.57,.66),(.62,-.15,1.06),.0016,16000,{}),
 'cab_boss':(boss,(.44,-.45,.75),(.66,-.27,.94),.004,2500,{}),
 'cab_seat':(seat,(-.46,-.30,.38),(.42,.30,1.30),.0072,34000,{1:(lambda p:np.minimum(SC[0](p),SC[1](p)),'cab_conf')}),
 'cab_rear':(rear,(-1.65,-.66,.42),(-.58,.66,1.18),.013,10000,{}),
 'cab_floor':(floor,(-1.02,-.82,.26),(1.0,.82,.64),.014,9000,{}),
 'cab_mat':(mats,(.24,.18,.30),(.76,.65,.42),.0042,16000,{}),
 'cab_cons':(console,(-.64,-.17,.44),(.74,.17,.65),.0050,12000,{}),
 'cab_boot':(boot,(.17,-.075,.49),(.34,.075,.66),.0034,6000,{}),
 'cab_arm':(arm,(-.43,-.10,.49),(.02,.12,.73),.0050,9000,{}),
 'cab_hb':(brake,(-.06,-.13,.53),(.23,-.075,.77),.0030,6000,{}),'cab_seam':(None,0,0,0,0,{}),'cab_thr':(None,0,0,0,0,{})}
def one(n):
    if n=='cab_seam': return n,[(n,seams())]
    if n=='cab_thr': return n,[(n,topstitch())]
    F,lo,hi,h,f,L=J[n]; m=surf(F,lo,hi,h,faces=f,sym=False,rx=1,agg=4)
    for l,(g,_) in L.items():
        if l==1 and n=='cab_seat': m.split(g,0.); c=m.cen(); m.lab[g(c)<0]=1
        else: m.split(g,-.0004,lambda c:np.abs(c[:,1])<.765); c=m.cen(); m.lab[(g(c)<-.0004)&(m.lab==0)&(np.abs(c[:,1])<.768)&((l==1)|((np.abs(c[:,1])<.7215+.03*ss(.35,.62,c[:,0]))&(c[:,2]>.700)))]=l
    m.finish(); return n,[(n,m.part([0]))]+[(q,m.part([l])) for l,(_,q) in L.items()]
if __name__=='__main__':
    from multiprocessing import Pool
    import pickle,os,time
    names=sys.argv[1:] or list(J); os.makedirs('../assets/cab2',exist_ok=True); t=time.time()
    with Pool(4) as pl:
        for n,R in pl.imap_unordered(one,names):
            for q,P in R: pickle.dump((P.V,P.N,P.T),open(f'../assets/cab2/{q}.pkl','wb'))
            print('ok',n,[len(P.T) for _,P in R],round(time.time()-t),flush=True)
    O=Out()
    for n in J:
        for q in [n]+[v[1] for v in J[n][5].values()]:
            f=f'../assets/cab2/{q}.pkl'
            if os.path.exists(f): O.add(q,Part(*pickle.load(open(f,'rb'))))
    M=json.load(open('../page/parts/manifest.json')); M={k:v for k,v in M.items() if not k.startswith('cab_')}; M.update(O.h); json.dump(M,open('../page/parts/manifest.json','w')); open('../page/parts/cabin.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
