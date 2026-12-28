"""Gloria Y34 body fields, measured on the owner's photographs (six cameras solved together). metres, x forward, y half-width, z up. axles at x=+-1.4"""
from lib import *
AX=1.40; HUB=.322; RA=.350
wplan=sp((2.30,.760),(2.1,.812),(1.9,.840),(1.6,.866),(1.3,.878),(.8,.884),(0,.886),(-.8,.886),(-1.4,.883),(-1.9,.870),(-2.2,.850),(-2.45,.822),(-2.6,.79))
prof=sp((.14,-.070),(.22,-.048),(.32,-.024),(.45,-.009),(.60,0),(.70,-.001),(.80,-.009),(.88,-.026),(.95,-.050),(1.0,-.073),(1.08,-.115))
hood=sp((2.32,.700),(2.2,.758),(2.10,.806),(2.03,.836),(1.8,.888),(1.5,.934),(1.2,.970),(.95,.996),(.7,1.015),(.4,1.036),(0,1.060),(-.6,1.086),(-1.2,1.104),(-1.6,1.108),(-1.85,1.094),(-2.1,1.070),(-2.3,1.044),(-2.42,1.026),(-2.6,.985))
crown=sp((2.2,.060),(2.0,.075),(1.7,.082),(1.2,.080),(.8,.078),(.2,.078),(-1.2,.085),(-1.7,.070),(-2.4,.055))
def arch(x,z):
    r1=np.hypot(x-AX,z-HUB-.006); r2=np.hypot(x+AX,z-HUB-.030); return np.minimum(r1,r2)
def W(x,z):
    r=arch(x,z); w=wplan(x)+prof(z)
    w=w+.007*ss(.46,.362,r)*ss(.22,.34,z)
    w=w+.0045*box_mold(x,z)     # the rubbing strip pressed into the doors
    return w
def box_mold(x,z): return ss(.004,-.004,np.maximum(np.abs(z-.612-.004*x)-.020,np.abs(x+.10)-.93))
def T(x,y):
    a=np.abs(y); z=hood(x)-crown(x)*(a/.8)**2.3
    e=.40+.16*np.clip((2.10-x)/1.25,0,1.2)      # the raised middle of the hood starts at the corners of the grille
    return z+.011*ss(e+.060,e-.015,a)*ss(.72,1.05,x)*ss(2.16,2.02,x)
def bow(y,a=.16,p=3.2): return a*(np.abs(y)/.8)**p
xf=sp((.40,2.205),(.56,2.186),(.60,2.180),(.70,2.142),(.78,2.104),(.86,2.060))
def Xf(y,z): return xf(z)-bow(y,.118+.10*ss(.62,.40,z),3.3)
xr=sp((.40,-2.500),(.60,-2.508),(.72,-2.500),(.85,-2.468),(.95,-2.436),(1.02,-2.416),(1.1,-2.40))
def Xr(y,z): return xr(z)+bow(y,.098,3.4)
wcb=sp((1.05,.715),(.8,.752),(.4,.784),(-.2,.798),(-.8,.796),(-1.2,.782),(-1.6,.752),(-1.9,.705))
def Wc(x,z): t=z-.98; return wcb(x)-.39*t-.40*np.maximum(t,0)**2
ws=sp((.90,1.205),(.97,1.080),(.99,1.043),(1.05,.910),(1.15,.712),(1.25,.519),(1.34,.345),(1.42,.180))
def Xws(y,z): return ws(z)-.215*(np.abs(y)/.7)**2.2
rw=sp((.95,-2.060),(1.05,-1.900),(1.12,-1.775),(1.2,-1.625),(1.3,-1.430),(1.37,-1.275),(1.43,-1.12))
def Xrw(y,z): return rw(z)+.10*(np.abs(y)/.65)**2.2
roof=sp((.6,1.330),(.35,1.382),(.1,1.420),(-.2,1.443),(-.55,1.455),(-.85,1.446),(-1.1,1.420),(-1.35,1.375))
def Rf(x,y): return roof(x)-.052*(np.abs(y)/.6)**2.3
def cabin(p):
    x,y,z=p[...,0],np.abs(p[...,1]),smax(p[...,2],.90,.08)
    a=(y-Wc(x,z))*.93; b=(x-Xws(y,z))*.47; c=(Xrw(y,z)-x)*.46; d=z-Rf(x,y)
    s=smax(a,b,.070); s=smax(s,c,.090); return smax(s,d,.105)
def shell(p):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]
    a=y-W(x,z); b=(x-Xf(y,z))*.92; c=(Xr(y,z)-x)*.97; d=z-T(x,y)
    s=smax(a,b,.12); s=smax(s,c,.12); s=smax(s,d,np.where(x>1.9,.075-.050*ss(1.90,2.08,x),np.where(x<-2.2,.075-.045*ss(-2.2,-2.38,x),.075)))
    return smax(s,.235-z,.02)
def Fbody(p):
    x=p[...,0]; return smin(shell(p),cabin(p),.035+.090*ss(-1.0,-1.6,x))
# front bumper ---------------------------------------------------------------
xb=sp((.12,2.215),(.17,2.232),(.24,2.240),(.32,2.236),(.44,2.232),(.54,2.226),(.62,2.205))
def Xb(y,z): return xb(z)-bow(y,.190+.05*ss(.55,.40,z),3.1)
def fbase(p,zb=.165,top=.600):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; a=y-W(x,z)-.002; b=(x-Xb(y,z))*.95; s=smax(a,b,.15); t=top+.020*ss(.40,.80,y)-.0*x
    return smax(smax(smax(s,z-t,.012),zb-z,.02),1.45-x,.01)
xrb=sp((.12,-2.44),(.20,-2.478),(.30,-2.506),(.45,-2.540),(.60,-2.552),(.70,-2.540),(.76,-2.52))
def Xrb(y,z): return xrb(z)+bow(y,.100+.19*ss(.50,.27,z),3.6)
def rbase(p,zb=.185,top=.712):
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; a=y-W(x,z)-.002; b=(Xrb(y,z)-x)*.95; s=smax(a,b,.11); return smax(smax(smax(s,z-top,.014),zb-z,.02),x+1.60,.01)
DLO=[(.505,.968),(.372,1.137),(.120,1.289),(-.200,1.340),(-.560,1.352),(-.880,1.320),(-1.082,1.208),(-1.243,1.081),(-1.312,1.026),(-.31,.999)]
fdlo=lambda p:poly(p[...,0],p[...,2],DLO,.012)
cowlx=sp((0,1.058),(.2,1.054),(.40,1.034),(.55,.964),(.65,.884),(.72,.812),(.80,.72))
FWS=[(0,1.036),(.2,1.032),(.40,1.012),(.55,.942),(.65,.862),(.698,.800),(.690,.742),(.652,.40),(.606,.266),(.50,.262),(.38,.270),(.2,.286),(0,.291)]
FRW=[(0,-1.897),(.25,-1.887),(.48,-1.856),(.62,-1.800),(.700,-1.735),(.674,-1.455),(.596,-1.160),(.50,-1.132),(.34,-1.118),(0,-1.110)]
sym=lambda P:P+[(-u,v) for u,v in P[::-1][1:-1]]
def fws(p): return poly(np.abs(p[...,1]),p[...,0],[(-.7,1.036)]+FWS+[(-.7,.291)],.030)
def frw(p): return poly(np.abs(p[...,1]),p[...,0],[(-.7,-1.897)]+FRW+[(-.7,-1.110)],.040)
# outlines as points in space, dropped onto the surface: head lamp, tail lamp
HL=[(2.107,.421,.769),(2.080,.55,.788),(2.046,.682,.796),(2.010,.76,.788),(1.973,.821,.769),(2.020,.822,.710),(2.061,.810,.650),(2.115,.70,.622),(2.155,.55,.606),(2.184,.364,.598)]
TL=[(-2.401,.690,.993),(-2.345,.765,.960),(-2.284,.822,.914),(-2.340,.850,.840),(-2.391,.850,.775),(-2.460,.68,.748),(-2.517,.467,.735)]

# ---- a finer mesh along every cut: triangles near the line are halved until they are small enough
def some(f,V,T,mask):
    if mask is None: return f(V)
    i=np.unique(T[mask(V[T].mean(1))]); v=np.full(len(V),1e3)
    if len(i): v[i]=f(V[i])
    return v
FINE=[.0055]
class M34(M):
    def refine(s,f,w=.012,L=.0055,mask=None,n=5):
        for _ in range(n):
            V,T=s.V,s.T; v=some(f,V,T,mask)[T]; k=(np.abs(v).min(1)<w)|((v.max(1)>0)&(v.min(1)<0))
            if mask is not None: k&=mask(V[T].mean(1))
            if not k.any(): break
            E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); S=np.sort(E,1); K=np.tile(k,3); l=np.linalg.norm(V[S[:,0]]-V[S[:,1]],axis=1); K&=l>L
            if not K.any(): break
            key=S[:,0]*len(V)+S[:,1]; U=np.unique(key[K]); a0,b0=U//len(V),U%len(V); P=(V[a0]+V[b0])/2; P=newton(s.F,P,2) if s.F is not None else P; s.stay(P,V[a0],V[b0])
            i=np.searchsorted(U,key); i=np.minimum(i,len(U)-1); hit=U[i]==key; id_=np.where(hit,len(V)+i,-1).reshape(3,-1).T; c=(id_>=0).sum(1); keep=c==0; out=[T[keep]]; lab=[s.lab[keep]]
            for r in range(3):
                i0,i1,i2=T[:,r],T[:,(r+1)%3],T[:,(r+2)%3]; e0,e1,e2=id_[:,r],id_[:,(r+1)%3],id_[:,(r+2)%3]
                q=(c==1)&(e0>=0); out+=[np.stack([i0[q],e0[q],i2[q]],1),np.stack([e0[q],i1[q],i2[q]],1)]; lab+=[s.lab[q]]*2
                q=(c==2)&(e2<0); out+=[np.stack([e0[q],i1[q],e1[q]],1),np.stack([i0[q],e0[q],e1[q]],1),np.stack([i0[q],e1[q],i2[q]],1)]; lab+=[s.lab[q]]*3
            q=c==3; A,B,C=T[q].T; x,y,z=id_[q].T; out+=[np.stack([A,x,z],1),np.stack([x,B,y],1),np.stack([z,y,C],1),np.stack([x,y,z],1)]; lab+=[s.lab[q]]*4
            s.V=np.vstack([V,P]); s.T=np.vstack(out); s.lab=np.concatenate(lab)
        return s
    def stay(s,P,A,B):
        """new points on an edge that runs along an earlier cut stay on that cut"""
        for f,lv,mask in getattr(s,'cuts',[]):
            j=np.where(mask(P) if mask is not None else np.ones(len(P),bool))[0]
            if not len(j): continue
            j=j[np.abs(f(P[j])-lv)<1.5e-3]
            if not len(j): continue
            j=j[(np.abs(f(A[j])-lv)<4e-4)&(np.abs(f(B[j])-lv)<4e-4)]
            if not len(j): continue
            q=P[j]
            for _ in range(3): g=grad(f,q); q=q-g*((f(q)-lv)/np.maximum((g*g).sum(1),.05))[:,None]; q=newton(s.F,q,1)
            m=np.linalg.norm(q-P[j],axis=1)<.002; P[j[m]]=q[m]
    def split(s,f,lv=0.,mask=None,it=3,fine=True):
        if fine and s.F is not None: s.refine(lambda p:f(p)-lv,.002,FINE[0],mask,3)
        V,T=s.V,s.T; v=some(f,V,T,mask)-lv; v=np.where(np.abs(v)<2e-4,0,v); sg=np.sign(v)[T]; cut=(sg.max(1)>0)&(sg.min(1)<0)
        if mask is not None: cut&=mask(V[T].mean(1))
        if not cut.any(): return s
        C=T[cut]; E=np.concatenate([C[:,[0,1]],C[:,[1,2]],C[:,[2,0]]]); x=v[E[:,0]]*v[E[:,1]]<0; U,inv=np.unique(np.sort(E[x],1),axis=0,return_inverse=True); inv=inv.ravel()
        A0,B0=V[U[:,0]].copy(),V[U[:,1]].copy(); sa=np.sign(v[U[:,0]]); lo,hi=np.zeros(len(U)),np.ones(len(U))
        for _ in range(14):
            t=(lo+hi)/2; q=np.sign(f(A0+(B0-A0)*t[:,None])-lv)==sa; lo=np.where(q,t,lo); hi=np.where(q,hi,t)
        P=A0+(B0-A0)*((lo+hi)/2)[:,None]
        if s.F is not None: P=newton(s.F,P,1); s.stay(P,A0,B0); s.cuts=getattr(s,'cuts',[])+[(f,lv,mask)]
        idx=np.full(len(E),-1); idx[x]=len(V)+inv; m=len(C); eid=np.stack([idx[:m],idx[m:2*m],idx[2*m:]],1); out=[];lab=[]; L0=s.lab[cut]
        for k in range(3):
            i0,i1,i2=C[:,k],C[:,(k+1)%3],C[:,(k+2)%3]; a,b,c=eid[:,k],eid[:,(k+1)%3],eid[:,(k+2)%3]; r=(a>=0)&(c>=0)&(b<0)
            if r.any(): A,B,Cc,p,q=i0[r],i1[r],i2[r],a[r],c[r]; out+=[np.stack([A,p,q],1),np.stack([p,B,Cc],1),np.stack([p,Cc,q],1)]; lab+=[L0[r]]*3
            r=(b>=0)&(a<0)&(c<0)
            if r.any(): A,B,Cc,p=i0[r],i1[r],i2[r],b[r]; out+=[np.stack([A,B,p],1),np.stack([A,p,Cc],1)]; lab+=[L0[r]]*2
        s.V=np.vstack([V,P]); s.T=np.vstack([T[~cut]]+out); s.lab=np.concatenate([s.lab[~cut]]+lab); return s
    def finish(s):
        if getattr(s,'symm',False):      # the middle seam: every open edge there lies exactly on the mirror plane
            E=np.sort(np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]),1); u,n=np.unique(E,axis=0,return_counts=True); c=np.abs(s.V[:,1])<.0016; b=np.zeros(len(s.V),bool); b[u[n==1].ravel()]=True; c|=b&(np.abs(s.V[:,1])<.009); s.V[c,1]=0
        N=grad(s.F,s.V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; V=s.V.copy()
        for f,lv,sgn,mask,d,k in s.edge:
            m=np.ones(len(s.V),bool) if mask is None else mask(s.V); j=np.where(m)[0]; m[j]=np.abs(f(s.V[j])-lv)<6e-4 if len(j) else False
            if not m.any(): continue
            g=grad(f,s.V[m]); n=N[m]; g-=(g*n).sum(1)[:,None]*n; g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; V[m]-=n*d; n=n-sgn*k*g; N[m]=n/np.linalg.norm(n,axis=1)[:,None]
        if getattr(s,'symm',False): V[c,1]=0; N[c,1]=0; N[c]/=np.linalg.norm(N[c],axis=1)[:,None]+1e-9
        s.V0,s.V=s.V,V; s.N=N; s.N0=grad(s.F,s.V0); s.N0/=np.linalg.norm(s.N0,axis=1)[:,None]+1e-9; return s
    def plain(s,labs,off=0.):      # the same faces without the rounded edge of the neighbour
        t=s.T[np.isin(s.lab,labs)]; u,i=np.unique(t,return_inverse=True); return Part(s.V0[u]+s.N0[u]*(off-.0006),s.N0[u],i.reshape(-1,3))
_surf=surf
def surf(*a,**k):
    m=_surf(*a,**k); q=M34(m.V,m.T,m.F); q.lab=m.lab; q.symm=k.get('sym',True)
    if q.symm:          # notches along the mirror plane are filled up to it
        V,T=q.V,q.T; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); u,i,n=np.unique(np.sort(E,1),axis=0,return_inverse=True,return_counts=True); b=E[n[i.ravel()]==1]; y=np.abs(V[b,1]); b=b[(y.max(1)<.035)&(y.max(1)>1e-6)]
        if len(b):
            w=np.unique(b); far=w[np.abs(V[w,1])>1e-6]; P=V[far].copy()
            for _ in range(4): P[:,1]=0; P=newton(q.F,P,1)
            P[:,1]=0; mp=np.arange(len(V)+len(far)); mp[far]=len(V)+np.arange(len(far)); q.V=np.vstack([V,P]); A,Bb=b[:,0],b[:,1]; t=np.concatenate([np.stack([Bb,A,mp[A]],1),np.stack([Bb,mp[A],mp[Bb]],1)]); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; q.T=np.vstack([T,t]); q.lab=np.concatenate([q.lab,np.zeros(len(t),int)])
    return q
