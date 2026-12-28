"""Bolt-on parts. Each is a field built from the same body surface, so it always sits flush."""
from body import *
import sys
from multiprocessing import Pool
def S(p): # arc-like coordinate: across the front, then back along the side
    return np.abs(p[...,1])+np.maximum(0,2.13-p[...,0])
def Sr(p): return np.abs(p[...,1])+np.maximum(0,p[...,0]+2.43)
def carve(F,base,h,depth,k=.006): return smax(F,-np.maximum(h,-(base+depth)),k)
def cut_arch(F,p,R=RA+.004,front=True,k=.006):
    x,z=p[...,0],p[...,2]; r=np.where(z<HUB,np.abs(np.abs(x)-AX)-R,np.hypot(np.abs(x)-AX,z-HUB-(.012 if front else .004))-R)
    return smax(F,-r,k)
def bumper(name,spec,front=True):
    base=(lambda p:fbase(p,**spec.get('b',{}))) if front else (lambda p:rbase(p,**spec.get('b',{})))
    ext=spec.get('ext'); sc=S if front else Sr
    def B(p): 
        b=base(p); return smax(ext(p,b),spec['b'].get('zb',.185)-p[...,2],.016) if ext else b
    def F(p):
        b=B(p); f=b; s,z=sc(p),p[...,2]
        for pts,r,dep,_ in spec['holes']: f=carve(f,b,poly(s,z,pts,r),dep)
        for fn in spec.get('slats',[]): f=smin(f,fn(p,b,s,z),.003)
        return cut_arch(f,p,front=front,k=spec.get('k',.006))
    lo,hi=((1.44,-.03,.05),(2.42,.98,.60)) if front else ((-2.72,-.03,.05),(-1.44,.98,.64))
    full=spec.get('full'); full_=spec.get('cut')
    if full:
        F0=F; lo=(lo[0],-.98,lo[2]); F=lambda p:smax(F0(p),-np.maximum(np.hypot((p[...,1]-full_[0])/full_[2],p[...,2]-full_[1])-full_[3],p[...,0]+2.2),.010)
    m=surf(F,lo,hi,.0060 if 'k' in spec else .0068,faces=int(spec.get('n',84000)*(1.6 if full else 1)),agg=2,sym=not full); out={}
    V=m.V; lens=spec.get('lens',[])
    for i,(pts,r,l) in enumerate(lens): m.region(lambda p,pts=pts,r=r:poly(sc(p),p[...,2],pts,r),50+i,.003,lambda c:B(c)>-.012)
    c=m.cen(); b=B(c); g=grad(B,c); 
    m.lab[(b<-.018)&(m.lab==0)]=9; m.lab[b<-.125]=-1
    # drop hidden back faces
    hid=(c[:,0]<1.46) if front else (c[:,0]>-1.46)
    m.finish(); out[name]=m.part([0])
    if (m.lab==9).any(): out[name+'_in']=m.part([9])
    for i,(pts,r,l) in enumerate(lens): out[f'{name}_{l}']=(out.get(f'{name}_{l}')+m.part([50+i])) if f'{name}_{l}' in out else m.part([50+i])
    # mesh inserts set back inside the openings
    ins=[(pts,r,l) for pts,r,dep,l in spec['holes'] if l]
    for off,l in {({'mesh':.052,'fogs':.004}.get(l,.014),l) for _,_,l in ins}:
        G=lambda p:B(p)+off
        n=surf(G,lo,hi,.016,faces=9000,agg=2)
        for i,(pts,r,ll) in enumerate(ins):
            if ll!=l: continue
            f=lambda p,pts=pts,r=r:poly(sc(p),p[...,2],pts,r)-.004
            fm=(lambda c:c[:,0]>1.6) if front else (lambda c:c[:,0]<-1.6)
            n.split(f,0.,fm); n.label(lambda c:fm(c)&(f(c)<0),70)
        n.finish(); out[f'{name}_{l}']=n.part([70])
    return out
slat=lambda zc,y0,y1,t=.006,d0=.012,d1=.06:(lambda p,b,s,z:np.maximum(np.maximum(np.abs(z-zc)-t,np.maximum(y0-s,s-y1)),np.maximum(b+d0,-(b+d1))))
vbar=lambda sc,z0,z1,t=.008,d0=.010,d1=.06:(lambda p,b,s,z:np.maximum(np.maximum(np.abs(s-sc)-t,np.maximum(z0-z,z-z1)),np.maximum(b+d0,-(b+d1))))
R=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
FOG=[(.405,.292),(1.00,.302),(1.00,.378),(.405,.386)]
GT_FRONT=dict(b=dict(),holes=[
   (FOG,.012,.030,'fog'),([(.425,.212),(.735,.212),(.715,.262),(.425,.262)],.012,.06,None),
   ([(-.4,.238),(.255,.238),(.318,.392),(-.4,.392)],.018,.07,None)],
   slats=[slat(.282,0,.29,.0095,.010),slat(.332,0,.31,.0095,.010)])
def lipext(z0,z1,out,k=.02,sharp=.012,x0=1.55):
    """a blade that follows the bumper outline: out metres proud between z0..z1"""
    def f(p,b):
        z=p[...,2]; blade=np.maximum(b-out,np.maximum(z0-z,z-z1)); return smin(b,smaxs(sharp,b-out,z0-z,z-z1),k)
    return f
def flat(b,z,zl,out=.004,w=.006): return b-out*ss(zl+w,zl-w,z)      # lower skirt sits a touch proud below line zl
def ell(s,z,cs,cz,a,b): return (norm((s-cs)/a,(z-cz)/b)-1)*min(a,b)
# K-BREAK Complete (early Gran Turismo): belt moulding, small round fogs, finned duct, slatted centre, plain deep skirt
KBM=[(.378,.413),(.432,.398),(1.085,.398),(1.150,.466),(1.150,.474),(.424,.474)]
def ext_kb(p,b): # measured on the maker's photo: moulding, pocketed round fog, slatted duct, three-bar mouth, plain skirt
    s,z=S(p),p[...,2]; b=b-.010*ss(.41,.22,z); m=poly(s,z,KBM,.010); b=b-.009*ss(.004,-.006,m)
    b=b+.012*ss(.010,-.030,poly(s,z,[(.480,.248),(.735,.252),(.735,.368),(.480,.368)],.03)); return flat(b,z,.226,.005)
KBO=[(-.5,.250),(.468,.250),(.440,.275),(.368,.346),(-.5,.350)]
KB=dict(b=dict(zb=.140),ext=ext_kb,holes=[(KBO,.012,.075,'mesh'),([(.596,.262),(.606,.338),(.512,.346),(.548,.268)],.008,.045,None),([(.660+.047*np.cos(t),.311+.047*np.sin(t)) for t in np.linspace(0,2*np.pi,25)[:-1]],0,.030,None)],
   slats=[slat(.275,0,.46,.0050,.004,.05),slat(.308,0,.42,.0050,.004,.05),vbar(.300,.25,.35,.0045,.012,.05),slat(.288,.515,.61,.0042,.002,.03),slat(.308,.515,.61,.0042,.002,.03),slat(.327,.515,.61,.0042,.002,.03)])
def ext_eu(p,b): # measured on the owner's photos of the real part
    s,z=S(p),p[...,2]; b=b-.006*ss(.46,.32,z)-.004*ss(.27,.20,z); b=b+.014*ss(.010,-.034,poly(s,z,[(-.8,.300),(.560,.300),(.600,.330),(.560,.412),(-.8,.418)],.03)); return flat(b,z,.284,.005)
EU=dict(b=dict(zb=.192),ext=ext_eu,holes=[([(-.5,.369),(.436,.366),(.420,.394),(-.5,.398)],.008,.07,'mesh'),([(-.5,.312),(.392,.312),(.412,.346),(-.5,.350)],.010,.07,'mesh'),
   ([(.489,.316),(.506,.314),(.548,.345),(.556,.386),(.522,.388),(.512,.350)],.006,.045,None),([(.604,.318),(.700,.322),(.752,.356),(.756,.394),(.650,.388),(.606,.360)],.016,.014,'fogs')])
def ext_jp(p,b): # factory upper half, concave flared spoiler underneath
    s,z=S(p),p[...,2]; z0=.268+.165*ss(.92,1.40,s)+.010*ss(.30,.05,s); t=np.clip((z0-z)/(z0-.150),0,1.25); up=.004*ss(z0+.011,z0-.011,z)
    return b-up-(.040+.016*ss(.7,1.2,s))*t**2.2
JP=dict(k=.016,n=100000,b=dict(zb=.150),ext=ext_jp,holes=[(FOG,.012,.030,'fog'),([(-.4,.272),(.268,.272),(.318,.392),(-.4,.392)],.018,.07,None)],slats=[slat(.306,0,.29,.0095,.010),slat(.348,0,.31,.0095,.010)])
# rear
def ext_rgt(p,b): return b
RGT=dict(b=dict(zb=.262),holes=[])
RKM=[(-3.,.456),(1.450,.450),(1.530,.514),(1.525,.522),(-3.,.532)]
def ext_rkb(p,b):
    s,z=Sr(p),p[...,2]; b=b-.008*ss(.44,.25,z); b=b-.009*ss(.004,-.006,poly(s,z,RKM,.008)); return flat(b,z,.322,.005)
RKB=dict(b=dict(zb=.205),ext=ext_rkb,holes=[([(-.7,-.1),(.690,-.1),(.590,.214),(.520,.254),(.440,.262),(-.7,.262)],.045,.20,None)],full=1,cut=(.470,.225,1.22,.078))
def ext_reu(p,b):
    s,z=Sr(p),p[...,2]; b=b-.006*ss(.48,.27,z); return flat(b,z,.302-.004*ss(.9,1.4,s),.005)
REU=dict(b=dict(zb=.232),ext=ext_reu,holes=[([(.455,-.1),(.575,-.1),(.575,.262),(.455,.262)],.050,.16,None)])
def ext_rjp(p,b):
    s,z=Sr(p),p[...,2]; z0=.345-.030*ss(.95,.45,s)+.075*ss(1.0,1.42,s); t=np.clip((z0-z)/(z0-.150),0,1.2); return b-.005*ss(z0+.011,z0-.011,z)-(.030+.016*ss(.6,1.1,s))*t**2.2
RJP=dict(k=.016,b=dict(zb=.158),ext=ext_rjp,holes=[],full=1,cut=(.480,.215,1.12,.088))
def simple(name,F,lo,hi,h,faces,sym=True,**k):
    m=surf(F,lo,hi,h,faces=faces,agg=2,sym=sym,**k); m.finish(); return {name:m.part([0])}
def sill(name,fn,faces=26000,top=.34):
    def F(p):
        return cut_arch(fn(p),p,R=RA+.004)
    return simple(name,F,(-1.12,.60,.04),(1.12,1.0,top),.0062,faces,sym=False)
def sk0(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; a=y-W(x,np.maximum(z,.27))+.004+.10*np.maximum(.245-z,0); return smaxs(.012,a,z-.2965,.186-z,.70-y)
def sk_us(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; w=W(x,.30); a=y-w-.016*ss(.300,.245,z)-.004*ss(.20,.16,z); return smaxs(.012,a,z-.302,.168-z,.70-y)
def sk_kb(p): # leaning face with a crisp foot
    x,y,z=p[...,0],p[...,1],p[...,2]; w=W(x,.30); t=np.clip((.298-z)/.14,0,1); a=y-w-.004-.026*t**1.5-.004*ss(.176,.168,z); return smaxs(.008,a,z-.303,.148-z,.70-y)
def sk_eu(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; w=W(x,.30); a=y-w-.014*ss(.306,.240,z)-.004*ss(.225,.217,z); return smaxs(.012,a,z-.303,.208+.006*ss(.3,-.9,x)-z,.70-y)
def sk_jp(p): # deep step, low door panels and the two swooping fins
    x,y,z=p[...,0],p[...,1],p[...,2]; w=W(x,np.maximum(z,.30)); edge=.330+.0*x-.060*ss(.55,.98,x)-.055*ss(-.80,-1.02,x); o=.012*ss(edge+.008,edge-.010,z)+.024*np.clip((edge-z)/.17,0,1)**1.8
    for xf in(-.300,.760):
        h=np.clip((z-.27)/.235,0,1); c=xf+.030*h**2; wd=.016+.050*(1-h)**1.4; o=o+.017*(1-h**2)*ss(wd+.030,wd-.020,np.abs(x-c+wd*.6))*ss(.50,.42,z)*ss(.18,.30,z)
    f=smaxs(.007,y-w-o,z-.505,.132-z,w-.02-y); f=smax(f,-(o-.0022),.003); return smaxs(.006,f,-(np.maximum(np.abs(x+.262)-.0028,.298-z)),-(np.maximum(np.abs(z-.298)-.0028,w-.004-y)))
def blade(p): # carbon splitter blades below any skirt
    x,y,z=p[...,0],p[...,1],p[...,2]; w=W(x,.30); up=.055*ss(-.80,-1.02,x)*ss(w+.05,w+.085,y); return smaxs(.004,y-w-.088,z-.140-up,.132-z,.68-y)
def lip(name,out,z0,z1,b0=.0,front=True):
    def F(p):
        b=fbase(p,zb=0.) if front else rbase(p,zb=0.); z,y=p[...,2],np.abs(p[...,1])
        o=out*ss(1.50,1.75,np.abs(p[...,0])); lipz=z0+.0
        a=smaxs(.007,b-o-.012*ss(z0+.03,z0,z),lipz-z,z-z1,-(b+.05)); return cut_arch(a,p,front=front)
    return simple(name,F,(1.44,-.03,.05),(2.42,1.0,.26),.0062,30000) if front else simple(name,F,(-2.75,-.03,.05),(-1.44,1.0,.30),.0062,30000)
def splitter(p):
    b=fbase(p,zb=0.); z=p[...,2]; o=.062+.0*z; return cut_arch(smaxs(.004,b-o,.100-z,z-.109,-(b+.25)),p)
def flare(p):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; sg=p[...,0]; dz=np.where(sg>0,.012,.004)
    r=np.hypot(x-AX,np.maximum(z-HUB-dz,0)); w=W(p[...,0],z); Rr=RA-.006
    prof_=.052*ss(Rr+.105,Rr+.02,r); a=y-w-prof_-.0045
    return smaxs(.008,a,Rr-r,r-Rr-.112,w-.012-y,.225-z)
def duck(p): # K-Break style lip: a thin raised edge that ends flush with the lid
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; b=shell(p); X=x-.085*(y/.8)**2.6; e=ss(.690,.600,y); h=(.004+.027*ss(-2.350,-2.492,X))*(.25+.75*e)
    top=z-T(x,y)-h; back=-2.522-X+.30*(z-.965); return smaxs(.005,top,back,X+2.375,y-.692,T(x,y)-.034-z,-(b+.010))
def wing_jp(p): # low wing that follows the lid edge, ends rolled down onto it
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; zc=1.040-.012*(y/.7)**2-.075*ss(.655,.800,y); cx=-2.455+.085*(y/.8)**2.6; u=x-cx
    t=.0135*np.sqrt(np.clip(1-(u/.092)**2,0,1))+.0015; w=smaxs(.008,np.abs(z-zc+.13*u)-t,np.abs(u)-.090,y-.800)
    leg=smaxs(.012,np.abs(y-.700)-.050,np.abs(u-.005)-.062,.90-z,z-zc+.13*u); return smin(w,leg,.022)
def roofjp(p): return roofvisor(p)
def hoodsp(p): # strip along the hood's trailing edge that hides the wipers
    y=np.abs(p[...,1]); b=Fbody(p); c=p[...,0]-(1.082-.155*(y/.7)**2.1); h=.004+.020*ss(.075,-.030,c); return smaxs(.004,b-h,-(b+.012),c-.080,-.045-c,y-.700)
def wing_gt(p):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; u=-(x+2.36); c=.27; v=z-1.300-.20*(u-.05)*np.where(u>0,1,1)*ss(-.1,.2,u)
    q=np.clip((u+.10)/c,0,1); t=.6*.075*(1.4845*np.sqrt(q+1e-6)-.63*q-1.758*q**2+1.4215*q**3-.5075*q**4)*1.6+.0012
    w=smaxs(.002,np.abs(v+.018*np.sin(np.pi*q))-t*.5,-(u+.10),u+.10-c,y-.76); g=smaxs(.002,np.abs(u-.165)-.003,np.abs(v-.018)-.022,y-.755)
    ep=smaxs(.012,np.abs(y-.764)-.0035,np.abs(u-.03)-.165,np.abs(z-1.315)-.075); return np.minimum(np.minimum(w,g),ep)
def wing_gt_legs(p):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; u=-(x+2.36); 
    leg=smaxs(.006,np.abs(y-.42)-.0045,np.abs(u+.05-.18*(z-1.13))-.055+.10*(z-1.13),.968-z,z-1.302); ft=smaxs(.005,np.abs(y-.42)-.028,np.abs(u+.055)-.075,z-T(x,y)-.010,-(shell(p)+.004)); return smin(leg,ft,.012)
def roofvisor(p):
    y=np.abs(p[...,1]); x,z=p[...,0],p[...,2]; b=cabin(p); s=z
    return smaxs(.005,b-.012-.030*ss(1.31,1.26,z)*1.0,-(b-.002-.0*z),x+1.125,1.262-z,y-.575-.55*(1.36-z)*0-.12*np.maximum(0,1.36-z))
def doorvisor(p): # vetrovik
    x,y,z=p[...,0],p[...,1],p[...,2]; q=p[...,[0,2]]; f=poly(x,z,DLO,.022)+.004; b=cabin(p)
    band=np.maximum(f,-(f+.058)); return smaxs(.004,band,b-.015,-(b-.0095),.0-y+.4,1.085-z-.0*x, x-.50,-1.16-x)
def mirror(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; cx,cy,cz=.655,.985,1.000
    u=(x-cx)-.12*(y-cy); a=np.abs((y-cy)/.120)**3+np.abs((z-cz-.0)/.070)**2.8; f=(a+np.abs(np.maximum(u,0)/.088)**2.2)**(1/2.6)-1; f=smax(f*.055,-(u+.030),.012)
    st=smaxs(.012,np.abs(z-.958+.08*(y-.87))-.022,np.abs(x-.672)-.050,y-.93,.76-y); return smin(f,st,.03)
def mglass(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; cx,cy,cz=.655,.985,1.000; u=(x-cx)-.12*(y-cy); a=(np.abs((y-cy)/.112)**3+np.abs((z-cz)/.062)**2.8)**(1/2.8)-1
    return smaxs(.002,a*.06,np.abs(u+.0315)-.002)
def handle(p): # long chrome pull with a bezel
    f=1e9
    for cx in(-.082,-1.114):
        x,y,z=p[...,0]-cx,p[...,1],p[...,2]-.818; w=W(p[...,0],.818)-.0005*0
        rim=smaxs(.002,np.abs(box2(x,z,0,0,.117,.022,.0205))-.0036,np.abs(y-w)-.004)
        q=np.clip(np.abs(x+.012)/.092,0,1); bar=smaxs(.006,box2(x,z,-.012,.002,.092,.0095,.009),y-w-.014-.006*(1-q**2),w+.001+.008*(1-q**4)-y); feet=smaxs(.005,np.abs(np.abs(x+.012)-.084)-.011,np.abs(z-.002)-.0085,y-w-.012,w-.012-y)
        key=smaxs(.002,norm(x-.098,z)-.0095,y-w-.004,w-.010-y); f=np.minimum(np.minimum(np.minimum(rim,smin(bar,feet,.006)),key),f)
    return f
def under(p):
    """dark inner shell: closes panel gaps, wheel wells and floor"""
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; s=np.maximum(shell(p)+.013,.20-z); s=np.maximum(s,z-.952-.0*x)
    s=np.maximum(s,-np.maximum(np.maximum(np.abs(x+.30)-1.22,y-.74),.34-z)); r=np.hypot(np.abs(x)-AX,z-HUB)-.385
    s=np.maximum(s,-np.maximum(r,.50-y)); s=np.maximum(s,-np.maximum(np.maximum(1.99+.0*y-x,.560-z),z-.722)); return np.maximum(s,-np.maximum(x+2.36,np.abs(z-.775)-.14))
def seat(cx,cy,w=.25):
    def f(p):
        x,y,z=p[...,0]-cx,p[...,1]-cy,p[...,2]
        cu=box3(np.stack([x,y,z],-1),(.02,0,.52),(.26,w,.085),.06); t=.32; u=(x+.27)+t*(z-.60); ba=smaxs(.09,np.abs(u)-.065,np.abs(y)-w+.10*np.maximum(z-.95,0),.50-z,z-1.115)
        hr=smaxs(.05,np.abs(u-.01)-.045,np.abs(y)-.125,1.135-z,z-1.285); po=np.maximum(np.abs(u)-.012,np.maximum(np.abs(np.abs(y)-.05)-.008,np.abs(z-1.12)-.05))
        bol=.018*np.exp(-((np.abs(y)-w+.05)/.03)**2); return smin(smin(smin(cu-bol,ba-bol,.04),hr,.01),po,.006)
    return f
def interior(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; f=np.minimum(seat(.10,.36)(p),seat(.10,-.36)(p))
    rb=smin(box3(p,(-.88,0,.52),(.26,.62,.09),.06),smaxs(.09,np.abs((x+1.16)+.34*(z-.6))-.07,np.abs(y)-.60,.5-z,z-1.07),.04)
    for c in(-.33,.33): rb=smin(rb,smaxs(.05,np.abs((x+1.18)+.34*(z-.6))-.045,np.abs(y-c)-.12,1.05-z,z-1.15),.02)
    f=np.minimum(f,rb); d=smaxs(.05,z-.915+.10*(x-.75)**2+.02*np.abs(y),.55-z,.60-x,x-1.02-.0*y,np.abs(y)-.72); hood_=smaxs(.04,np.abs(y+.36)-.17,z-.965,.86-z,np.abs(x-.70)-.10); d=smin(d,hood_,.03)
    con=smaxs(.04,np.abs(y)-.11,z-.62-.10*(x>.4),.3-z,np.abs(x-.15)-.55); f=np.minimum(f,smin(d,con,.05))
    sh=smaxs(.02,z-.965,.93-z,np.abs(x+1.42)-.17,np.abs(y)-.62); return np.minimum(f,sh)
def cabinset():
    m=surf(interior,(-1.65,-.8,.28),(1.05,.8,1.32),.013,faces=34000,sym=False,rx=2); c=m.cen(); m.lab[(c[:,0]>.56)|((np.abs(c[:,1])<.115)&(c[:,0]>-.42)&(c[:,2]<.75))|((c[:,0]<-1.2)&(np.abs(c[:,2]-.95)<.03)&(c[:,0]<-1.32))]=1; m.finish(); return {'interior':m.part([0]),'dashb':m.part([1])}
def steering(p):
    c=np.array([.47,-.36,.865]); a=np.array([-.90,0,.42]); a/=np.linalg.norm(a); q=p-c; h=q@a; r=np.sqrt(np.maximum((q*q).sum(-1)-h*h,1e-9)); t=np.hypot(r-.178,h)-.0155
    y=q[...,1]; hub=np.maximum(r-.075,np.abs(h+.02)-.025); v=q@np.cross(a,[0,1,0]); sp_=np.minimum(np.maximum(np.maximum(np.abs(v)-.022,r-.175),np.abs(h+.01)-.010),np.maximum(np.maximum(np.abs(y)-.022,r-.175),np.maximum(np.abs(h+.01)-.010,v)))
    return smin(smin(t,hub,.02),sp_,.02)
def caliper(p): # wheel-local: x,z in wheel plane, y axial(out); sits at +x side
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.hypot(x,z); a=np.arctan2(z,x)
    b=smaxs(.012,.105-r,r-.176,(np.abs(a)-.50)*.14,np.abs(y)-.052); b=smax(b,-np.maximum(np.maximum(r-.168,np.abs(y)-.017),-r),.004)
    for q in(-.24,.24): b=smax(b,-smaxs(.004,np.hypot(x-.138*np.cos(q),z-.138*np.sin(q))-.017,.047-np.abs(y)),.004)
    return b
def one(j):
    n,fn=j; return n,fn()
J={}
J['fronts']=[('f_gt',lambda:bumper('f_gt',GT_FRONT)),('f_kb',lambda:bumper('f_kb',KB)),('f_eu',lambda:bumper('f_eu',EU)),('f_jp',lambda:bumper('f_jp',JP))]
J['rears']=[('r_gt',lambda:bumper('r_gt',RGT,False)),('r_kb',lambda:bumper('r_kb',RKB,False)),('r_eu',lambda:bumper('r_eu',REU,False)),('r_jp',lambda:bumper('r_jp',RJP,False))]
J['sides']=[('s_gt',lambda:sill('s_gt',sk0,12000)),('s_kb',lambda:sill('s_kb',sk_kb)),('s_jp',lambda:sill('s_jp',sk_jp,44000,.52)),('s_us',lambda:sill('s_us',sk_us)),('s_eu',lambda:sill('s_eu',sk_eu)),
  ('blade',lambda:simple('blade',blade,(-1.05,.66,.11),(1.03,1.05,.23),.0045,14000,sym=False)),
  ('flip',lambda:lip('flip',.030,.142,.212)),('rlip',lambda:lip('rlip',.024,.205,.285,front=False)),
  ('flare',lambda:simple('flare',flare,(-1.90,.72,.2),(1.90,1.02,.80),.0065,36000,sym=False))]
J['aero']=[('duck',lambda:simple('duck',duck,(-2.60,-.03,.88),(-2.30,.76,1.04),.0034,24000)),('wing_jp',lambda:simple('wing_jp',wing_jp,(-2.62,-.03,.88),(-2.28,.84,1.09),.0045,30000)),('hoodsp',lambda:simple('hoodsp',hoodsp,(.75,-.03,.84),(1.20,.74,1.02),.0045,20000)),
  ('wing_gt',lambda:simple('wing_gt',wing_gt,(-2.60,-.03,1.2),(-2.2,.80,1.42),.0032,40000,rx=2)),('wing_gt_legs',lambda:simple('wing_gt_legs',wing_gt_legs,(-2.5,.36,.93),(-2.2,.48,1.33),.003,14000,sym=False)),
  ('roofvisor',lambda:simple('roofvisor',roofvisor,(-1.46,-.03,1.2),(-1.08,.75,1.43),.0045,20000))]
J['misc']=[('mirror',lambda:simple('mirror',mirror,(.54,.74,.88),(.80,1.15,1.09),.005,9000,sym=False)),('mirror_glass',lambda:simple('mirror_glass',mglass,(.57,.84,.88),(.70,1.14,1.09),.003,3000,sym=False,rx=0)),
  ('handle',lambda:simple('handle',handle,(-1.26,.80,.78),(.06,.93,.86),.0025,26000,sym=False,rx=0)),('under',lambda:simple('under',under,(-2.6,-.03,.15),(2.3,.95,.99),.016,26000,rx=0)),
  ('interior',lambda:cabinset()),('steering',lambda:simple('steering',steering,(.3,-.6,.6),(.66,-.12,1.1),.006,7000,sym=False)),
  ('caliper',lambda:simple('caliper',caliper,(.05,-.07,-.12),(.2,.07,.12),.003,9000,sym=False))]
if __name__=='__main__':
    g=sys.argv[1]; O=Out()
    for n,fn in [q for q in J[g] if len(sys.argv)<3 or q[0] in sys.argv[2:]]:
        try:
            for k,p in fn().items(): O.add(k,p)
        except Exception as e: print('FAIL',n,repr(e)); import traceback; traceback.print_exc(limit=-2)
    O.save('../assets/'+g)
