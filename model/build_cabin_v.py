"""Interior of the Lada Vesta NG after the owner's photographs. Left-hand drive: y>0 is the driver. Cabin frame = body frame shifted by OF, so the seat, the wheel and the pedals keep the driver's own coordinates"""
import build_v as BV; import build_cabin as C; from build_cabin import *; import body_v as B; import sys,json,base64,pickle,time,os
I=np.interp; OF=np.array([.145,0.,.045]); D2=np.array([0,.72,0]); DY=.36
FC=lambda y,z:.606+.12*np.maximum(.90-z,0)+.30*np.maximum(.715-z,0)+.115*(np.abs(y)/.74)**5-.010*np.exp(-((z-.86)/.05)**2)     # face of the dash
POD=[(-.2,.906),(.125,.905),(.165,.893),(.181,.870),(.178,.845),(.150,.785),(.110,.757),(-.2,.755)]; pod=lambda y,z:poly(np.abs(y),z,POD,.012)
EV=[(.515,.813),(.556,.864),(.645,.868),(.662,.795),(.553,.787)]; ev=lambda y,z:poly(np.abs(y),z,EV,.008)
HD=[(.535,.80),(.522,.925),(.425,.985),(.300,.985),(.186,.918),(.172,.80)]; hd=lambda y,z:poly(y,z,HD,.030)
SY=[-.68,-.40,-.20,-.05,.05,.15,.237]; ST=lambda y:I(y,SY,[.748,.747,.738,.729,.731,.745,.768]); SB=lambda y:I(y,SY,[.722,.706,.692,.681,.683,.697,.722])
vl=lambda y,z:np.maximum(np.abs(np.abs(y)-.1345-.10*(z-.84))-.0265,np.abs(z-.845)-.046)                                             # the two vents of the centre
def dash(p):
    x,y,z=P3(p); a=np.abs(y); top=.938-.040*ss(.86,.60,x)-.012*(a/.7)**3+.010*ss(.7,1.0,x); fc=FC(y,z); d=smaxs(.050,z-top,fc-x,.40-z); d=smax(d,a-.760,.02)
    h=smaxs(.022,hd(y,z)-.010,.548+.45*np.maximum(.93-z,0)*0-x,.78-z,x-.98,z-(.996-.06*ss(.66,.98,x))); d=smin(d,h,.035)
    cz=.792+.06*np.maximum(x-.60,0); cav=smaxs(.010,hd(y,z)+.010,cz-z,x-(.716+.30*(z-.87)),.36-x,np.abs(y-.36)-.185); d=smax(d,-cav,.005)
    d=smax(d,-smaxs(.004,pod(y,z)+.006,x-fc-.007),.003); d=smax(d,-smaxs(.003,vl(y,z),x-fc-.045),.002)
    d=smax(d,-smaxs(.003,box2(y,z,0,.8755,.0905,.0235,.004),x-fc-.045),.002); d=smax(d,-smaxs(.003,box2(y,z,0,.8130,.0905,.0265,.004),x-fc-.016),.002)
    d=smax(d,-np.maximum(np.maximum(np.abs(z-.8130+.004)-.0009,np.abs(y)-.080),x-fc-.020),.001)
    d=smax(d,-smaxs(.004,ev(y,z)+.002,x-fc-.040),.003)
    st=np.maximum(np.maximum(z-ST(y)-.003,SB(y)-.003-z),np.abs(y+.225)-.470); d=smax(d,-np.maximum(st,x-fc-.003),.002)               # groove for the carbon strip
    pn=smaxs(.004,np.abs(y)-.152,z-.670,.44-z,x-fc-.010); d=smax(d,-pn,.003)                                                            # switches and climate sit in a sunk plate
    gb=np.abs(poly(y,z,[(-.625,.500),(-.225,.490),(-.225,.665),(-.625,.690)],.014))-.0011; d=smax(d,-np.maximum(gb,x-fc-.012),.001); d=smax(d,-smaxs(.004,box2(y,z,-.425,.625,.052,.014,.004),x-fc-.018),.002)
    d=smax(d,-smaxs(.045,np.abs(y-.378)-.205,z-.655,.30-z),.016); d=np.maximum(d,B.Fbody(np.stack([x,a,z],-1)+OF)+.030)
    gr=np.maximum(np.maximum(np.abs(x-.985+.10*(a/.7)**2)-.014,a-.56),.930-z); d=smax(d,-np.maximum(gr,np.abs(((y/.014)%1)-.5)*.014-.0045),.002); return d*.86
def strip(p): x,y,z=P3(p); s=np.maximum(np.maximum(z-ST(y)+.001,SB(y)+.001-z),np.abs(y+.225)-.466); return smaxs(.0025,s,np.abs(x-FC(y,z)+.0005-.0035*np.cos(np.clip((z-(ST(y)+SB(y))/2)/.026,-1,1)*1.5)*-1.)-.0032)*.7
tube_=lambda o,dx,r:np.sqrt(o**2+dx**2+1e-12)-r
def silver(p):
    x,y,z=P3(p); fc=FC(y,z); d=tube_(np.maximum(np.abs(pod(y,z)+.0015)-.0022,0),x-fc+.0005,.0030); d=np.minimum(d,tube_(np.maximum(np.abs(ev(y,z)+.001)-.0016,0),x-fc+.0005,.0026))
    lip=.548; d=np.minimum(d,np.maximum(tube_(np.maximum(np.abs(hd(y,z)+.004)-.0020,0),x-lip-.0005,.0026),np.maximum(.853-z,np.abs(y-.36)-.4))); return d*.8
def vents(p):
    x,y,z=P3(p); fc=FC(y,z); r=9.
    for v,yc,hz in((vl(y,z),.1345,.845),(ev(y,z)+.003,.600,.827)):
        q=(((z-hz+.30*(x-fc))/.0112)+.5)%1-.5; sl=smaxs(.0009,np.abs(q)*.0112-.0012,np.abs(x-fc-.011)-.0090,v+.0006); bk=np.maximum(np.maximum(v+.0002,fc+.036-x),x-fc-.043); kn=smaxs(.0012,np.abs(np.abs(y)-yc)-.0100,np.abs(z-hz)-.0034,np.abs(x-fc+.0005)-.0035); r=np.minimum(r,np.minimum(np.minimum(sl,bk),kn))
        r=np.minimum(r,smaxs(.0008,np.abs(((y/.016)%1)-.5)*.016-.0008,np.abs(x-fc-.028)-.0040,v+.0006))
    return r*.8
def column(p):
    x,y,z=P3(p); q=p-np.array([.505,DY,.838]); c,s=np.cos(.44),np.sin(.44); u=q[...,0]*c-q[...,2]*s; v=q[...,0]*s+q[...,2]*c; w=q[...,1]
    d=smaxs(.018,np.abs(w)-.060-.030*ss(.0,.16,u)-.02*(v+.02),v-.038-.05*ss(.02,.20,u),-.054-v-.05*ss(.02,.2,u),-u+.050,u-.24); d=np.minimum(d,np.maximum(np.abs(v+.003)-.0010,d+.0012))
    for sg in(1,-1):
        a=[.565,DY+sg*.060,.856]; b=[.522,DY+sg*.178,.884]; m=[.532,DY+sg*.142,.8765]; d=smin(d,cap(p,a,b,.0060),.006); d=smin(d,cap(p,m,b,.0105,.0085),.004)
    return d*.9
# ---- roof and pillars, light grey
def trim(p):
    x,y,z=P3(p); a=np.abs(y); g=np.stack([x,a,z],-1)+OF; c=B.cabin(g); s=smax(c+.012,-(c+.050),.006); w1=np.where(x>.10,BV.fws(g)+.012,1.); dl=np.where(a>.42,poly(x+OF[0],z+OF[2],B.DLO,.03)+.006,1.); bp=np.abs(pline(x,z,[(-.325,.95),(-.365,1.40)])); dl=smax(dl,.044-bp,.02); cp=np.abs(pline(x,z,[(-1.125,.95),(-1.165,1.33)])); dl=smax(dl,.030-cp,.02); w2=np.where(x<-.95,BV.frw(g)+.014,1.)
    s=smax(s,-np.minimum(np.minimum(w1,dl),w2),.016); s=smax(s,I(x,[-2.1,-1.5,-1.0,-.3,.5,.9],[.985,1.015,1.020,.985,.935,.93])-z,.004); cut=smax(a-(.700-.045*ss(.45,.80,x)),z-1.060-.35*np.maximum(0,.62-x)*0,.030); s=smax(s,-cut,.022); s=smax(s,-smax(.815-x,a-.80,.02),.012)
    v=smaxs(.008,np.abs(c+.066)-.0090,box2(x,a,.085,.375,.080,.195,.03),1.2-z); s=np.minimum(s,v); s=smin(s,cap(np.stack([x,a,z],-1),[.155,.165,1.365],[.155,.125,1.372],.006),.004)
    k=smaxs(.014,-(c+.096),c+.03,box2(x,a,.045,0,.130,.100,.03),1.2-z); lens=np.maximum(np.maximum(np.abs(box2(x,a,.075,.062,.022,.022,.006))-.0009,-(c+.0925)),1.2-z); k=smax(k,-lens,.001)
    for xc in(-.10,-.78): s=np.minimum(s,np.where(a>.4,cap(np.stack([x,a,z],-1),[xc-.085,.545,1.330],[xc+.085,.548,1.326],.0085),9))
    return np.minimum(s,k)*.8
LED=lambda x:I(x,[-1.25,-.90,-.40,.0,.30,.55,.86],[1.030,1.024,1.008,.985,.965,.950,.945])                                                # window line climbs to the back
def door(p):
    x,y,z=P3(p); y=np.abs(y); t=LED(x); base=.748+.020*ss(.55,.90,x); d=smaxs(.018,base-y,z-t,.32-z,x-.86,-1.22-x)
    d=smin(d,smaxs(.020,.728-y,z-t,t-.070-z,x-.86,-1.22-x),.020)
    for x0,x1 in((-.315,.60),(-1.16,-.43)):
        L=x1-x0; f=(x-x0)/L; pad=smaxs(.014,.700-y,np.abs(z-.700-.012*f)-.030,x-x0-.52*L,x0+.03-x); d=smin(d,pad,.014)
        a=np.stack([x,y,z],-1); d=smin(d,cap(a,[x0+.40*L,.690,.708],[x0+.72*L,.722,.835],.0135,.0115),.012)
        lev=poly(x,z,[(x0+.74*L,.862),(x0+.78*L,.893),(x0+.98*L,.893),(x0+.95*L,.858)],.008); d=smax(d,-np.maximum(lev,.742-y-.020),.003)
        po=poly(x,z,[(x0+.12*L,.440),(x0+.80*L,.448),(x0+.86*L,.500),(x0+.80*L,.560),(x0+.12*L,.560)],.03); d=smax(d,-np.maximum(po,.742-y-.030),.008)
        sm_=np.abs(z-.655-.010*np.sin(f*3.1))-.0011; d=smax(d,-np.maximum(np.maximum(sm_,.738-y-.006),np.abs(x-(x0+x1)/2)-L*.44),.001)
    gap=np.maximum(np.abs(x+.373)-.020,.735-y-.05); return smax(d,-gap,.006)*.88
def dstrip(p):
    x,y,z=P3(p); y=np.abs(y); r=9.
    for x0,x1,z0,z1 in((-.300,.360,.905,.858),(-1.130,-.590,.925,.885)): f=np.clip((x-x0)/(x1-x0),0,1); zc=z0+(z1-z0)*f; r=np.minimum(r,smaxs(.003,np.abs(z-zc)-.0050-.0085*np.sin(np.clip(f*1.15,0,1)*np.pi)**.6,x-x1,x0-x,np.abs(y-.7455+.016*ss(.035,.075,LED(x)*0+z-LED(x)+.10))-.0050))
    return r*.7
# ---- steering wheel
Wq=lambda p:whl(p-D2)
def rim(p):
    h,v,y,r=Wq(p); d=np.sqrt((r-RW)**2+(h*.93)**2)-TW*1.03
    for an in(.03,np.pi-.03): u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); d=smin(d,smaxs(.008,np.abs(t)-.028-.022*ss(.140,.172,u),np.abs(h+.006+.12*(RW-u))-.0085,.128-u,u-RW),.012)
    for an in(-np.pi/2+.20,-np.pi/2-.20): u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); d=smin(d,smaxs(.006,np.abs(t)-.012-.014*ss(.140,.172,u),np.abs(h+.006+.12*(RW-u))-.0080,.120-u,u-RW),.010)
    return smax(d,-(np.sqrt((r-(RW-TW*.95))**2+(h-.0052)**2)-.0009),.001)
HUBP=[(-.12,.056),(.074,.055),(.090,.042),(.087,-.006),(.074,-.046),(.050,-.082),(.030,-.091),(-.12,-.092)]; PODW=[(.092,.043),(.118,.041),(.152,.014),(.150,-.018),(.094,-.028)]
def hub(p):
    h,v,y,r=Wq(p); a=np.abs(y); o=poly(a,v,HUBP,.012); s=smaxs(.018,o,-.018-.018*np.clip(-o/.05,0,1)**.6-h,h-.012); rg=np.sqrt((y/.030)**2+(v-.012)**2/.0158**2+1e-12)-1; return smax(s,-np.maximum(rg*.016,-.0372-h),.0008)
def spoke(p):       # gloss black: key pods and the two legs of the lower spoke
    h,v,y,r=Wq(p); a=np.abs(y); hc=-.020+.10*(np.maximum(a,-v)-.09); s=smaxs(.005,poly(a,v,PODW,.006),np.abs(h-hc)-.0080); g=np.minimum(np.abs(v-.012+.25*(a-.12)),9)-.0008; s=smax(s,-np.maximum(np.maximum(g,a-.146),h-hc+.0065),.0006)
    lg=poly(a,v,[(.026,-.092),(.052,-.082),(.034,-.150),(.030,-.168),(.004,-.168),(.010,-.140)],.005); return np.minimum(s,smaxs(.005,lg,np.abs(h-hc)-.0080))
def wsil(p):
    h,v,y,r=Wq(p); a=np.abs(y); hc=-.028+.10*(np.maximum(a,-v)-.09); L=[(.090,.046),(.119,.044),(.155,.0155),(.153,-.021),(.098,-.032),(.080,-.050),(.054,-.090),(.0,-.099)]; l=np.minimum.reduce([seg(a,v,*L[i],*L[i+1]) for i in range(len(L)-1)]); return smaxs(.0012,l-.0030,np.abs(h-hc)-.0040)
def seg(x,y,a,b,c,d): L=(c-a)**2+(d-b)**2; t=np.clip(((x-a)*(c-a)+(y-b)*(d-b))/L,0,1); return np.hypot(x-a-t*(c-a),y-b-t*(d-b))
# ---- seats: black sides, pale stripes, stamped zigzag in the middle
def seat(p,cx=.10):
    x,y,z=P3(p); x=x-cx; a=np.abs(y); t=.30
    cu=smaxs(.034,z-(.594+.024*ss(.0,.26,x)-.022*ss(-.02,-.20,x)),.40-z,np.abs(x-.02)-.270,a-.222); b1=smaxs(.042,np.abs(a-.208)-.052,z-(.628+.026*np.exp(-((x-.05)/.18)**2)),.42-z,np.abs(x-.01)-.252); d=smin(cu,b1,.034)
    u=(x+.255)+t*(z-.60); w=.224+.022*ss(.62,.82,z)-.075*ss(.96,1.12,z); bk=smaxs(.040,u-.044,-.085-.060*ss(.92,.74,z)-u,a-w,.52-z,z-1.105); wing=smaxs(.042,np.abs(a-.207)-.050,u-.045-.062*np.exp(-((z-.80)/.17)**2),-.055-u,.56-z,z-1.02); d=smin(d,smin(bk,wing,.034),.030)
    ug=(x+.255)+.20*(z-.60)+.004; hr=smaxs(.045,np.abs(ug)-.056,a-.132-.012*ss(1.14,1.20,z)+.03*ss(1.24,1.30,z),1.150-z,z-1.318); d=np.minimum(d,hr)
    for sg in(-1,1): d=np.minimum(d,cap(np.stack([x,y,z],-1),[-.255-.30*.47,sg*.058,1.07],[-.255-.22*.60,sg*.058,1.18],.0065))
    return d*.85
S1=lambda p:np.maximum(poly(np.abs(p[...,1]),p[...,2],[(.108,.64),(.166,.66),(.172,.80),(.165,.955),(.130,1.000),(.128,.90),(.118,.80)],.006),-((p[...,0]-.10+.255)+.30*(p[...,2]-.60))-.03)
S2=lambda p:np.maximum(poly(p[...,0]-.10,np.abs(p[...,1]),[(-.16,.105),(.10,.122),(.235,.150),(.215,.168),(.05,.166),(-.16,.160)],.006),.575-p[...,2])
S3=lambda p:np.maximum(poly(np.abs(p[...,1]),p[...,2],[(-.3,.655),(.106,.655),(.116,.80),(.126,.895),(-.3,.895)],.010),-((p[...,0]-.10+.255)+.30*(p[...,2]-.60))-.03)
S4=lambda p:np.maximum(poly(p[...,0]-.10,np.abs(p[...,1]),[(-.15,-.3),(.165,-.3),(.165,.128),(.10,.120),(-.15,.103)],.010),.575-p[...,2])
def rear(p):
    x,y,z=P3(p); rb=smin(box3(p,(-.88,0,.52),(.26,.60,.09),.06),smaxs(.07,np.abs((x+1.16)+.34*(z-.6))-.07,np.abs(y)-.585,.5-z,z-1.04),.04)
    for c in(-.33,0,.33): rb=np.minimum(smin(rb,smaxs(.04,np.abs((x+1.20)+.34*(z-.6))-.045,np.abs(y-c)-.115,1.00-z,z-1.12),.012),9)
    for c in(-.17,.17): rb=smax(rb,-(np.sqrt((y-c)**2+rb**2+1e-12)-.003),.004)
    sh=smaxs(.02,z-.965,.93-z,np.abs(x+1.66)-.42,np.abs(y)-.70); sh=np.maximum(sh,B.shell(np.stack([x,np.abs(y),z],-1)+OF)+.030); return np.minimum(rb,sh)
R1=lambda p:np.maximum(np.maximum(np.minimum(poly(np.abs(np.abs(p[...,1])-.35),p[...,2],[(.095,.66),(.140,.66),(.146,.90),(.112,.93)],.006),poly(p[...,0]+.88,np.abs(np.abs(p[...,1])-.35),[(-.14,.095),(.22,.125),(.20,.150),(-.14,.140)],.006)),.58-p[...,2]),0*p[...,0]-1)
def brakev(p): return brake(p-np.array([0,.148,0]))
def cons(p):
    x,y,z=P3(p); a=np.abs(y); X=.548-.012*ss(.02,.40,x)+.055*ss(.44,.64,x); w=.122+.018*ss(.30,.62,x)-.012*ss(.10,-.2,x); d=smaxs(.014,a-w,z-X-.004,.30-z,x-.72,-.64-x); e=np.sqrt((a-w+.010)**2+(z-X-.006)**2+1e-12)-.0100; d=smin(d,np.maximum(np.maximum(e,.0-x),x-.60),.008)
    t=smaxs(.006,a-.092,np.abs(x-.330)-.215,X-.004-z); d=smax(d,-t,.002); bo=box2(x,y,.255,.0,.066,.046,.012); d=smax(d,-np.maximum(bo,X-.045-z),.003); tr=smaxs(.010,a-.088,np.abs(x-.485)-.115,X-.030-z); d=smax(d,-tr,.004)
    for yc in(-.0,): d=smax(d,-np.maximum(np.sqrt((x+.235)**2+(y-yc)**2)-.040,X-.055-z),.004)
    sp_=smaxs(.010,poly(x,z,[(.20,.440),(.62,.470),(.60,.520),(.34,.515)],.02),w-.012-a); return smax(d,-sp_,.006)
def seams():
    fw=[1,0,0]; bk=[-1,0,0]; dn=[0,0,-1]; g=[]
    for cy in(-.36,.36):
        F=lambda p,cy=cy:seat(p-np.array([0,cy,0]))
        for s in(-1,1):
            g.append(ribbon(F,[(.30-.3*(v-.6),cy+s*u,v) for u,v in((.166,.66),(.172,.80),(.165,.955),(.130,1.000))],w=.00065,cast=bk)); g.append(ribbon(F,[(u+.10,cy+s*v,.90) for u,v in((-.15,.160),(.05,.166),(.215,.168))],w=.00065,cast=dn))
        g.append(ribbon(F,[(.30,cy+u,.895) for u in np.linspace(-.128,.128,40)],w=.00065,cast=bk)); g.append(ribbon(F,[(.265,cy+u,.90) for u in np.linspace(-.13,.13,40)],w=.00065,cast=dn)); g.append(ribbon(F,[(.30,cy+u,.775) for u in np.linspace(-.114,.114,40)],w=.00065,cast=bk))
    r=g[0]
    for q in g[1:]: r=r+q
    return r
# ---- the same cabin seen from the street: few triangles, body frame
def inside(p):
    q=p-OF; return np.minimum(np.minimum(seat(q-np.array([0,.36,0]))/.85,seat(q-np.array([0,-.36,0]))/.85),rear(q))
def dashout(p): q=p-OF; g=np.stack([p[...,0],np.abs(p[...,1]),p[...,2]],-1); d=np.minimum(np.minimum(dash(q)/.86,cons(q)),door(q)/.88); return np.maximum(np.maximum(d,B.Fbody(g)+.034),np.minimum(.415-np.hypot(np.abs(p[...,0])-1.3175,p[...,2]-.306),g[...,1]*0+9))
def steer(p): q=p-OF; return np.minimum(np.minimum(rim(q),hub(q)),np.minimum(spoke(q),column(q)))
J={'dash':(dash,(.46,-.79,.37),(1.06,.79,1.03),.0044,72000,0),'strip':(strip,(.55,-.70,.66),(.80,.26,.79),.0022,8000,0),'silver':(silver,(.53,-.68,.74),(.80,.68,1.0),.0015,26000,0),'vent':(vents,(.58,-.68,.77),(.80,.68,.91),.0018,26000,0),'col':(column,(.47,.14,.70),(.78,.58,.93),.0032,12000,0),
 'trim':(trim,(-2.12,-.80,.92),(1.20,.80,1.47),.0066,46000,0),'door':(door,(-1.25,.62,.34),(.89,.82,1.05),.0046,40000,0),'dstrip':(dstrip,(-1.16,.70,.83),(.40,.77,.96),.0022,6000,0),
 'rim':(rim,(.33,.15,.66),(.60,.57,1.06),.0028,20000,0),'hub':(hub,(.36,.22,.70),(.60,.50,1.0),.0022,14000,0),'spoke':(spoke,(.36,.18,.66),(.62,.54,1.0),.0017,12000,0),'wsil':(wsil,(.36,.18,.72),(.62,.54,.95),.0013,8000,0),
 'seat':(seat,(-.50,-.31,.38),(.44,.31,1.36),.0068,26000,1),'rear':(rear,(-2.12,-.72,.42),(-.58,.72,1.16),.0125,14000,0),'hb':(brakev,(-.08,.0,.53),(.23,.09,.77),.0024,6000,0),'cons':(cons,(-.66,-.17,.30),(.74,.17,.68),.0050,12000,0),'seam':None}
G={'interior':(inside,(-2.02,-.72,.44),(.60,.72,1.40),.016,16000),'dashb':(dashout,(-1.12,-.80,.36),(1.24,.80,1.09),.014,15000),'steer':(steer,(.45,.14,.68),(.94,.58,1.12),.0062,7000)}
D_='/tmp/claude-0/s/013309093350/scratchpad/ves/c/'; os.makedirs(D_,exist_ok=True)
def one(n):
    t=time.time(); r={}
    try:
        if n=='seam': r['c_seam']=seams()
        elif n in G: F,lo,hi,h,f=G[n]; m=C.surf(F,lo,hi,h,faces=f,sym=False,rx=0,agg=5); m.finish(); r[n]=m.part([0])
        else:
            F,lo,hi,h,f,k=J[n]; m=C.surf(F,lo,hi,h,faces=f,sym=False,rx=1,agg=4)
            for i,Q in(enumerate([lambda p:np.minimum(S1(p),S2(p)),lambda p:np.minimum(S3(p),S4(p))]) if k==1 else enumerate([R1]) if k==2 else ()): m.split(Q,0.); c=m.cen(); m.lab[Q(c)<0]=i+1
            m.finish(); r['c_'+n]=m.part([0])
            if k: r['c_'+n+'g']=m.part([1])
            if k==1: r['c_seatz']=m.part([2])
    except Exception: import traceback; return n,'ERR',traceback.format_exc()[-700:]
    pickle.dump({k:(q.V,q.N,q.T) for k,q in r.items()},open(D_+n+'.pkl','wb')); return n,{k:len(q.T) for k,q in r.items()},round(time.time()-t)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as pl:
        for r in pl.imap_unordered(one,[a for a in sys.argv[1:] if a!='pack'] or (list(J)+list(G) if 'pack' not in sys.argv else [])): print(*r,flush=True)
    Q='/home/user/gloria-y33/page/parts/'; M=json.load(open(Q+'manifest.json')); M={k:v for k,v in M.items() if v['f'] not in('vestac','vestai')}
    for fl,L in(('vestac',J),('vestai',G)):
        O=C.Out(); import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()):
            for n in L:
                if os.path.exists(D_+n+'.pkl'):
                    for k,v in pickle.load(open(D_+n+'.pkl','rb')).items(): O.add('vs_'+k,Part(*v))
        M.update({k:{**v,'f':fl} for k,v in O.h.items()}); open(Q+fl+'.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',fl,len(O.b)//1024)
    json.dump(M,open(Q+'manifest.json','w'))
