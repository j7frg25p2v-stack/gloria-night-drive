"""Implicit-surface toolkit: fields -> clean meshes with exact normals, cut by 2D outlines."""
import numpy as np, fast_simplification
from scipy.interpolate import CubicSpline
from skimage.measure import marching_cubes

def sp(*pts):
    xs,ys=zip(*sorted(pts)); xs=np.array(xs,float); c=CubicSpline(xs,ys,bc_type='natural')
    lo,hi=xs[0],xs[-1]; d=c.derivative(); slo,shi,ylo,yhi=d(lo),d(hi),c(lo),c(hi)
    def f(x):
        x=np.asarray(x,float); y=c(np.clip(x,lo,hi))
        return y+np.where(x<lo,(x-lo)*slo,0)+np.where(x>hi,(x-hi)*shi,0)
    return f
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(t*6-15)+10)
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def smaxs(k,*a):
    r=a[0]
    for b in a[1:]: r=smax(r,b,k)
    return r
def norm(*a): return np.sqrt(sum(v*v for v in a)+1e-12)
def box2(u,v,cu,cv,hu,hv,r=0.):
    a=np.abs(u-cu)-hu+r; b=np.abs(v-cv)-hv+r
    return norm(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def box3(p,c,h,r=0.):
    q=[np.abs(p[...,i]-c[i])-h[i]+r for i in range(3)]
    return norm(*[np.maximum(a,0) for a in q])+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def poly(u,v,pts,r=0.):
    """signed distance to polygon, corners rounded by r"""
    pts=np.array(pts,float)
    if r>0: pts=inset(pts,r)
    d=np.full(np.shape(u),1e9); s=np.ones(np.shape(u)); n=len(pts)
    for i in range(n):
        a=pts[i]; b=pts[i-1]; e=b-a; wx=u-a[0]; wy=v-a[1]
        t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c1=v>=a[1]; c2=v<b[1]; c3=e[0]*wy>e[1]*wx
        s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)-r
def inset(p,r):
    n=len(p); area=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(n)); sg=1 if area>0 else -1; out=[]
    for i in range(n):
        a,b,c=p[i-1],p[i],p[(i+1)%n]; e=(b-a)/np.linalg.norm(b-a); f=(c-b)/np.linalg.norm(c-b)
        n1=sg*np.array([-e[1],e[0]]); n2=sg*np.array([-f[1],f[0]]); m=n1+n2; out.append(b+m*r*2/(m@m)/1.0 if m@m>1e-6 else b+n1*r)
    return np.array(out)
def pline(u,v,pts):
    """signed distance to open polyline (sign = left side)"""
    pts=np.array(pts,float); best=np.full(np.shape(u),1e9); sg=np.ones(np.shape(u))
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]; e=b-a; wx=u-a[0]; wy=v-a[1]; t=(wx*e[0]+wy*e[1])/(e@e)
        if i>0: t=np.maximum(t,0)
        if i<len(pts)-2: t=np.minimum(t,1)
        d=np.hypot(wx-e[0]*t,wy-e[1]*t); c=e[0]*wy-e[1]*wx
        m=d<best-1e-9; best=np.where(m,d,best); sg=np.where(m,np.sign(c)+(c==0),sg)
    return best*sg
def rnd(pts,r,n=6):
    """round corners of an open polyline"""
    P=np.array(pts,float); out=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; l1=np.linalg.norm(a-b); l2=np.linalg.norm(c-b); q=min(r,l1*.45,l2*.45)
        s=b+(a-b)/l1*q; e=b+(c-b)/l2*q
        for t in np.linspace(0,1,n): out.append((1-t)**2*s+2*t*(1-t)*b+t*t*e)
    return np.array(out+[P[-1]])

def grad(F,p,e=4e-4):
    g=np.empty_like(p)
    for i in range(3):
        d=np.zeros(3); d[i]=e; g[:,i]=(F(p+d)-F(p-d))/(2*e)
    return g
def newton(F,p,n=4):
    for _ in range(n):
        g=grad(F,p); f=F(p); st=f/np.maximum((g*g).sum(1),.05); p=p-np.clip(st,-.01,.01)[:,None]*g
    return p

class M:
    def __init__(s,V,T,F=None): s.V,s.T,s.F=V,T,F; s.lab=np.zeros(len(T),int); s.edge=[]
    def split(s,f,lv=0.,mask=None,it=3):
        """insert the isoline f==lv as mesh edges"""
        V,T=s.V,s.T; v=f(V)-lv; v=np.where(np.abs(v)<2e-5,0,v)
        sg=np.sign(v)[T]; cut=(sg.max(1)>0)&(sg.min(1)<0)
        if mask is not None: cut&=mask(V[T].mean(1))
        if not cut.any(): return s
        C=T[cut]; E=np.concatenate([C[:,[0,1]],C[:,[1,2]],C[:,[2,0]]]); x=v[E[:,0]]*v[E[:,1]]<0
        U,inv=np.unique(np.sort(E[x],1),axis=0,return_inverse=True); inv=inv.ravel()
        a,b=v[U[:,0]],v[U[:,1]]; t=(a/(a-b))[:,None]; P=V[U[:,0]]*(1-t)+V[U[:,1]]*t; P0=P.copy(); L=np.linalg.norm(V[U[:,0]]-V[U[:,1]],axis=1)
        for _ in range(it):
            g=grad(f,P); q=(f(P)-lv)/np.maximum((g*g).sum(1),.05); P=P-g*np.clip(q,-.004,.004)[:,None]
            if s.F is not None: P=newton(s.F,P,1)
        bad=np.linalg.norm(P-P0,axis=1)>L*.45; P[bad]=P0[bad]
        idx=np.full(len(E),-1); idx[x]=len(V)+inv; m=len(C); e01,e12,e20=idx[:m],idx[m:2*m],idx[2*m:]
        out=[];lab=[]; L0=s.lab[cut]
        eid=np.stack([e01,e12,e20],1)
        for k in range(3):   # rotate so special vertex is first
            i0,i1,i2=C[:,k],C[:,(k+1)%3],C[:,(k+2)%3]; a,b,c=eid[:,k],eid[:,(k+1)%3],eid[:,(k+2)%3]
            r=(a>=0)&(c>=0)&(b<0)   # vertex i0 isolated
            if r.any():
                A,B,Cc,p,q=i0[r],i1[r],i2[r],a[r],c[r]
                out+= [np.stack([A,p,q],1),np.stack([p,B,Cc],1),np.stack([p,Cc,q],1)]; lab+=[L0[r]]*3
            r=(b>=0)&(a<0)&(c<0)    # cut from i0 to opposite edge
            if r.any():
                A,B,Cc,p=i0[r],i1[r],i2[r],b[r]; out+=[np.stack([A,B,p],1),np.stack([A,p,Cc],1)]; lab+=[L0[r]]*2
        s.V=np.vstack([V,P]); s.T=np.vstack([T[~cut]]+out); s.lab=np.concatenate([s.lab[~cut]]+lab); return s
    def cen(s): return s.V[s.T].mean(1)
    def label(s,cond,l,only=None):
        m=cond(s.cen()); 
        if only is not None: m&=np.isin(s.lab,only)
        s.lab[m]=l; return s
    def bevel(s,f,lv,sgn,mask=None,w=.0028,d=.0016,k=.75):
        """soft panel edge on the side sgn*f > sgn*lv : call after split(lv)"""
        s.split(f,lv+sgn*w,mask); s.edge.append((f,lv,sgn,mask,d,k)); return s
    def region(s,f,l,gap=.004,mask=None,only=None,bev=True):
        """cut closed region f<0 into label l with a panel gap around it"""
        g=gap/2; s.split(f,g,mask); s.split(f,-g,mask)
        if bev: s.bevel(f,g,1,mask); s.bevel(f,-g,-1,mask)
        c=s.cen(); v=f(c); m=np.ones(len(c),bool) if mask is None else mask(c)
        if only is not None: m&=np.isin(s.lab,only)
        s.lab[m&(v<-g)]=l; s.lab[m&(np.abs(v)<g)]=-1; return s
    def line(s,f,gap=.004,mask=None,only=None):
        g=gap/2; s.split(f,g,mask); s.split(f,-g,mask); s.bevel(f,g,1,mask); s.bevel(f,-g,-1,mask)
        c=s.cen(); m=np.abs(f(c))<g
        if mask is not None: m&=mask(c)
        if only is not None: m&=np.isin(s.lab,only)
        s.lab[m]=-1; return s
    def finish(s):
        N=grad(s.F,s.V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; V=s.V.copy()
        for f,lv,sgn,mask,d,k in s.edge:
            v=f(s.V)-lv; m=np.abs(v)<4e-5
            if mask is not None: m&=mask(s.V)
            if not m.any(): continue
            g=grad(f,s.V[m]); n=N[m]; g-= (g*n).sum(1)[:,None]*n; g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
            V[m]-=n*d; n=n-sgn*k*g; N[m]=n/np.linalg.norm(n,axis=1)[:,None]
        s.V,s.N=V,N; return s
    def part(s,labs,off=0.):
        t=s.T[np.isin(s.lab,labs)]; u,i=np.unique(t,return_inverse=True); return Part(s.V[u]+s.N[u]*off,s.N[u],i.reshape(-1,3))

class Part:
    def __init__(s,V,N,T): s.V,s.N,s.T=V,N,T
    def __add__(s,o): return Part(np.vstack([s.V,o.V]),np.vstack([s.N,o.N]),np.vstack([s.T,o.T+len(s.V)]))
    def walls(s,depth,where=None,curl=.0,dir=None):
        """extrude open borders inward along -normal"""
        E=np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]); k=np.sort(E,1); u,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True)
        B=E[c[inv.ravel()]==1]; B=B[np.abs(s.V[B,1]).max(1)>3e-4]   # never wall the mirror plane
        if where is not None: B=B[where(s.V[B].mean(1))]
        if not len(B): return s
        a,b=s.V[B[:,0]],s.V[B[:,1]]; n=(s.N[B[:,0]]+s.N[B[:,1]])/2; t=b-a; o=np.cross(t,n); o/=np.linalg.norm(o,axis=1)[:,None]+1e-12
        dv=-n*depth-o*curl*depth if dir is None else np.broadcast_to(np.array(dir,float)*depth,a.shape)
        V=np.concatenate([a,b,b+dv,a+dv]); m=len(B); I=np.arange(m)
        return s+Part(V,np.concatenate([o]*4),np.concatenate([np.stack([I,I+3*m,I+2*m],1),np.stack([I,I+2*m,I+m],1)]))

def relax(F,V,T,n=6,lim=.985):
    """even out triangles inside smooth areas; creases stay put"""
    import scipy.sparse as sps
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); N=len(V)
    A=sps.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(N,N)); A.data[:]=1; deg=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]
    for _ in range(n):
        g=grad(F,V); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
        q=np.ones(N); np.minimum.at(q,e[:,0],(g[e[:,0]]*g[e[:,1]]).sum(1)); w=np.clip((q-lim)/(1-lim),0,1)[:,None]*.6
        d=A@V/deg-V; d-=(d*g).sum(1)[:,None]*g; V=newton(F,V+d*w,2)
    return V
def surf(F,lo,hi,h,faces=None,agg=3,it=5,sym=True,rx=6):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; vol=np.empty([len(a) for a in ax],np.float32)
    yy,zz=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i in range(0,len(ax[0]),24):
        xs=ax[0][i:i+24]; p=np.empty((len(xs),)+yy.shape+(3,)); p[...,0]=xs[:,None,None]; p[...,1]=yy; p[...,2]=zz; vol[i:i+24]=F(p.reshape(-1,3)).reshape(p.shape[:-1])
    V,T,_,_=marching_cubes(vol,0,spacing=(h,)*3); V+=np.array(lo); T=T[:,::-1]
    if sym: # drop centre cap (grid started slightly below y=0)
        pass
    if faces and faces<len(T): V,T=fast_simplification.simplify(V.astype(np.float32),T.astype(np.int32),target_count=faces,agg=agg); V=V.astype(float)
    V=newton(F,V.astype(float),it)
    if rx: V=relax(F,V,T,rx)
    # consistent outward orientation
    g=grad(F,V[T].mean(1)[:2000]); n=np.cross(V[T[:2000,1]]-V[T[:2000,0]],V[T[:2000,2]]-V[T[:2000,0]])
    if ((g*n).sum(1)>0).mean()<.5: T=T[:,::-1]
    m=M(V,T,F)
    if sym:
        f=lambda p:p[...,1]; m.split(f,0.); keep=m.cen()[:,1]>0; m.T,m.lab=m.T[keep],m.lab[keep]
        z=np.abs(m.V[:,1])<2e-4; m.V[z,1]=0
    return m

# ---- output: compact binary (int16 pos, int8 normals, uint32 index) + JSON header
import json
class Out:
    def __init__(s): s.h={}; s.b=bytearray()
    def add(s,name,p):
        V=p.V; lo=V.min(0); ex=max((V.max(0)-lo).max(),1e-6); q=np.round((V-lo)/ex*65535).astype('<u2'); n=np.round(np.clip(p.N,-1,1)*32767).astype('<i2')
        A=np.concatenate([q.view('u1').reshape(len(q),6),n.view('u1').reshape(len(n),6)],1)
        A,inv=np.unique(A,axis=0,return_inverse=True); T=inv.ravel()[p.T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
        # order triangles/verts for locality
        u,first=np.unique(T.ravel(),return_index=True); o=u[np.argsort(first)]; r=np.empty(len(A),int); r[o]=np.arange(len(o)); A=A[o]; T=r[T]
        while len(s.b)%4: s.b.append(0)
        off=len(s.b); s.b+=A.tobytes(); idx=T.astype('<u4' if len(A)>65535 else '<u2').tobytes(); s.b+=idx
        s.h[name]=dict(o=off,v=len(A),t=len(T),lo=[round(float(x),6) for x in lo],s=round(float(ex),7)); print(f'{name:28s} v{len(A):7d} t{len(T):7d}')
    def save(s,base):
        open(base+'.bin','wb').write(s.b); json.dump(s.h,open(base+'.json','w')); print('MB',len(s.b)/1e6)
