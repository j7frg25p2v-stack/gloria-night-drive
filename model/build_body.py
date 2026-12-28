from body import *
import sys
O=Out()
def farch(p,R=RA):
    x,z=p[:,0],p[:,2]; xx=np.abs(x); r=np.hypot(xx-AX,z-HUB-np.where(x>0,.012,.004))-R; b=np.abs(xx-AX)-R; return np.where(z<HUB,b,r)
lo=lambda c:(c[:,1]>.5)
LAMPS={11:(.443,.645,.0665),12:(.611,.652,.0775)}
cowl=lambda p:p[:,0]-(1.036-.155*(np.abs(p[:,1])/.7)**2.1)
hl=lambda p:pline(p[:,0],np.abs(p[:,1]),rnd([(2.4,.700),(2.05,.728),(1.5,.745),(1.02,.752),(.80,.745)],.1))
tl=lambda p:pline(p[:,0],np.abs(p[:,1]),rnd([(-1.815,-.3),(-1.815,.0),(-1.800,.35),(-1.80,.62),(-1.92,.672),(-2.7,.672)],.09))
lid=lambda p:poly(np.abs(p[:,1]),p[:,2],[(-.7,.634),(.364,.634),(.370,.678),(.608,.876),(.672,.925),(.672,1.2),(-.7,1.2)],.016)
hp=lambda p:p[:,2]-(.7365-.020*np.clip((np.abs(p[:,1])-.35)/.4,0,1.2)**1.6-.026*ss(.455,.362,np.abs(p[:,1])))
G=.0042
def build(F=Fbody,faces=170000,h=.0085,full=True):
    m=surf(F,(-2.60,-.03,.14),(2.30,.95,1.46),h,faces=faces,agg=2)
    m.split(farch,0.,lo); m.bevel(farch,0.,1,lo,w=.004,d=.0015,k=.6); m.label(lambda c:(farch(c)<0)&lo(c),-1)
    ff=lambda p:p[:,2]-.5665; fm=lambda c:c[:,0]>AX
    m.split(ff,0.,fm); m.bevel(ff,0.,1,fm); m.label(lambda c:fm(c)&(ff(c)<0),-1)
    fr=lambda p:p[:,2]-.6065; fm2=lambda c:c[:,0]<-AX
    m.split(fr,0.,fm2); m.bevel(fr,0.,1,fm2); m.label(lambda c:fm2(c)&(fr(c)<0),-1)
    fs=lambda p:p[:,2]-.300; mid=lambda c:np.abs(c[:,0])<AX
    m.split(fs,0.,mid); m.bevel(fs,0.,1,mid); m.label(lambda c:mid(c)&(fs(c)<0),-1)
    m.region(fws,1,.004,wm); m.region(frw,2,.004,rm)
    ring=lambda p:fdlo(p)-.017
    m.split(ring,0.,gm); m.split(fdlo,0.,gm); m.bevel(ring,0.,1,gm,w=.002,d=.001); m.bevel(ring,0,-1,gm,w=.003,d=-.002,k=.6); m.bevel(fdlo,0,1,gm,w=.003,d=-.001,k=-.6)
    m.label(lambda c:gm(c)&(ring(c)<0),3); m.label(lambda c:gm(c)&(fdlo(c)<0),4)
    bp=lambda p:pline(p[:,0],p[:,2],[(-.250,.93),(-.336,1.36)])
    gg=lambda c:gm(c)&(fdlo(c)<.0)
    m.split(lambda p:bp(p)-.009,0.,gm); m.split(lambda p:bp(p)+.009,0.,gm); m.label(lambda c:gg(c)&(np.abs(bp(c))<.009),5)
    paint=[0]
    dm=lambda c:(c[:,1]>.6)&(c[:,2]<.99)&(np.abs(c[:,0])<1.42)
    fd=lambda p:pline(p[:,0],p[:,2],rnd([(.770,.24),(.835,.34),(.872,.52),(.845,.72),(.758,.92),(.720,1.02)],.12))
    m.line(fd,G,lambda c:dm(c)&(c[:,0]>.5)&(c[:,2]<.952),paint)
    md=lambda p:pline(p[:,0],p[:,2],rnd([(-.290,.24),(-.262,.33),(-.236,.55),(-.248,.80),(-.250,1.0)],.1))
    m.line(md,G,lambda c:dm(c)&(np.abs(c[:,0]+.25)<.1)&(c[:,2]<.945),paint)
    rd=lambda p:pline(p[:,0],p[:,2],rnd([(-.945,.20),(-.958,.34),(-1.040,.53),(-1.205,.640),(-1.318,.735),(-1.328,.84),(-1.250,.955),(-1.215,1.03)],.12))
    m.line(rd,G,lambda c:dm(c)&(c[:,0]<-.8)&(c[:,2]<.950),paint)
    top=lambda c:(c[:,2]>.70)&(c[:,0]>.80)&(np.abs(c[:,1])<.80)
    m.line(hp,G,lambda c:(c[:,0]>1.98)&(np.abs(c[:,1])>.369)&(c[:,2]>.68)&(np.abs(c[:,1])<.80),paint)
    m.line(hl,G,lambda c:top(c)&(c[:,2]>.71)&(cowl(c)>-.05)&(hp(c)>-.002),paint)
    cw=lambda c:(c[:,0]>.80)&(c[:,2]>.86)&(np.abs(c[:,1])<.77)
    m.line(cowl,G,cw,paint)
    m.label(lambda c:cw(c)&(cowl(c)<0)&(c[:,2]<.985)&(hl(c)*hl(np.array([[1.5,0,1.]]))>0)&(np.abs(c[:,1])<.745),6,paint)
    m.line(tl,G,lambda c:(c[:,0]<-1.6)&(c[:,2]>.945),paint)
    back=lambda c:(c[:,0]<-2.20)&(c[:,2]<.95)&(c[:,2]>.60)
    fr=lambda c:(c[:,0]>1.95)&(c[:,2]<.80)
    vl=lambda p:np.abs(p[:,1])-.372+.03*(p[:,2]-.60)
    m.line(vl,G,lambda c:fr(c)&(hp(c)<0),paint)
    gr=lambda p:poly(np.abs(p[:,1]),p[:,2],[(-.3,.576),(.328,.576),(.319,.714),(-.3,.729)],.024)
    m.region(gr,10,.002,lambda c:fr(c)&(np.abs(c[:,1])<.36))
    for nm,(cy,cz,r) in LAMPS.items():
        m.region(lambda p,cy=cy,cz=cz,r=r:np.hypot(np.abs(p[:,1])-cy,p[:,2]-cz)-r,nm,.001,lambda c:fr(c)&(c[:,1]>.372)&(c[:,1]<.695))
    m.region(lambda p:poly(np.abs(p[:,1]),p[:,2],[(.706,.583),(.806,.590),(.812,.706),(.711,.713)],.016),13,.004,lambda c:fr(c)&(c[:,1]>.697))
    m.line(lid,G,lambda c:(c[:,0]<-2.25)&(c[:,2]<.945)&(c[:,2]>.60),paint)
    m.region(lambda p:poly(np.abs(p[:,1])+np.maximum(0,p[:,0]+2.43),p[:,2],[(.386,.682),(.930,.664),(.902,.860),(.620,.872)],.010),20,.004,lambda c:(c[:,0]<-2.05)&(c[:,2]<.95)&(c[:,2]>.60))
    for cx in (-.082,-1.114):
        m.region(lambda p,cx=cx:box2(p[:,0],p[:,2],cx,.818,.118,.023,.021),30,.0015,lambda c,cx=cx:side(c)&(np.abs(c[:,0]-cx)<.17)&(np.abs(c[:,2]-.818)<.06))
    ins=hl(np.array([[1.5,0,1.]]))[0]
    m.label(lambda c:(c[:,0]>.85)&(c[:,2]>.70)&(cowl(c)>0)&(hl(c)*ins>0)&np.where(np.abs(c[:,1])>.370,hp(c)>0,c[:,2]>.70),7,paint)
    # hood nose between the lamps belongs to the hood down to the grille
    m.label(lambda c:(c[:,0]>1.95)&(vl(c)<0)&(c[:,2]>.5),7,paint)
    it=tl(np.array([[-2.2,0,1.]]))[0]
    m.label(lambda c:(c[:,0]<-1.65)&(c[:,2]>.945)&(tl(c)*it>0),8,paint); m.label(lambda c:(c[:,0]<-2.25)&(c[:,2]<=.945)&(lid(c)<0),8,paint)
    m.finish(); return m
# hood variants: extra geometry on top of the stock field
def vents(p,rows,depth=.022):
    x,y=p[...,0],np.abs(p[...,1]); d=np.full(x.shape,1.)
    for cx,cy,hx,hy,a in rows:
        u=(x-cx)*np.cos(a)+(y-cy)*np.sin(a); v=-(x-cx)*np.sin(a)+(y-cy)*np.cos(a); d=np.minimum(d,box2(u,v,0,0,hx,hy,min(hx,hy)*.7))
    return d
def Fhood_gt(p):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; b=Fbody(p); on=(x>.95)&(x<2.05)&(z>.72)
    r=[(1.66-.085*i,.235+.012*i,.021,.135,-.10) for i in range(4)]
    d=vents(p,r); lift=.010*ss(.05,-.01,d); f=b-lift; f=smax(f,-np.maximum(d,-(b+.035)),.007); return np.where(on,f,b)
def Fhood_scoop(p,nomouth=False):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; b=Fbody(p); on=(x>.95)&(x<2.1)&(z>.72)
    lift=.050*ss(.30,.20,y)*ss(1.10,1.38,x)*ss(1.83,1.77,x); f=b-lift
    if nomouth: return np.where(on,f,b)
    mouth=np.maximum(box2(y,z,0,hood(1.8)+.026,.175,.013,.012),1.70-x); f=smax(f,-np.maximum(mouth,1.62-x),.006); return np.where(on,f,b)
if __name__=='__main__':
    what=sys.argv[1]
    if what=='body':
        m=build(); P=m.part
        w=lambda c:np.abs(farch(c))<.01
        O.add('paint',P([0]).walls(.012)); O.add('hood0',P([7]).walls(.012)); O.add('trunk',P([8]).walls(.012)); O.add('cowl',P([6],-.006))
        O.add('ws',P([1],-.001)); O.add('rw',P([2],-.001)); O.add('chrome_dlo',P([3])); O.add('sg',P([4],-.004)); O.add('bpil',P([5],-.006))
        for l,n in ((10,'grille_zone'),(13,'marker'),(20,'tail'),(30,'hrec')): O.add(n,P([l]))
        for l in(11,12):
            q=P([l]); w=q.walls(.075,dir=(-1,0,0)); k=len(q.T); O.add('tube%d'%(l-10),Part(w.V,-w.N,w.T[k:]))
        # fuel flap outline, right side only
        a=np.linspace(0,2*np.pi,97)[:-1]; e=lambda t:np.sign(t)*np.abs(t)**.42; X=-1.655+.100*e(np.cos(a)); Z=.888+.083*e(np.sin(a)); V=[];N_=[]
        from scipy.optimize import brentq
        for k in(1,.972):
            for x,z in zip(-1.655+(X+1.655)*k,.888+(Z-.888)*k): y=brentq(lambda y:float(Fbody(np.array([[x,y,z]]))[0]),.3,1.1); g=grad(Fbody,np.array([[x,y,z]]))[0]; g/=np.linalg.norm(g); V.append(np.array([x,y,z])+g*.0006); N_.append(g)
        n=len(a); i=np.arange(n); j=(i+1)%n; O.add('fuel',Part(np.array(V),np.array(N_),np.concatenate([np.stack([i,j,i+n],1),np.stack([j,j+n,i+n],1)])))
        O.save('../assets/body')
    else:
        m=build({'hoodgt':Fhood_gt,'hoodscoop':Fhood_scoop}[what],faces=230000,h=.0065); q=m.part([7]); base=Fbody(q.V) if what=='hoodgt' else Fhood_scoop(q.V,True)
        d=base[q.T].mean(1); blk=(d<-.012)&(q.V[q.T].mean(1)[:,0]>1.1)&(q.V[q.T].mean(1)[:,0]<2.0)
        O.add(what,Part(q.V,q.N,q.T[~blk]).walls(.012,where=lambda c:Fbody(c)>-.008)); O.add(what+'_in',Part(q.V,q.N,q.T[blk])); O.save('../assets/'+what)
