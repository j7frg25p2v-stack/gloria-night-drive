"""Wheel faces for an 18in rim (barrel radius .213). One spoke sector each; the page repeats it n times.
local frame: u radial (z up), y axial, +y = outside. y=0 is the outer face of the spoke at the rim."""
from lib import *
import sys
RB=.2135
def pol(p): 
    x,z=p[...,0],p[...,2]; return np.hypot(x,z),np.arctan2(x,z),p[...,1]
def loc(r,a,a0=0.): return r*np.cos(a-a0),r*np.sin(a-a0)
def fold(a,n): # keep mirror neighbours so fillets meet at the sector border
    return a
def five(p):
    r,a,y=pol(p); f=1e9; face=sp((.05,-.030),(.10,-.022),(.16,-.012),(.215,-.004))(r)
    for k in(-1,0,1):
        u,v=loc(r,a,k*2*np.pi/5); w=.036-.050*(u-.075)+.00*u; w=np.maximum(w,.0245); s=smaxs(.009,np.abs(v)-w,y-face+.10*np.maximum(np.abs(v)-w*.55,0)*0,face-.036-y,-u); s=smax(s,-smaxs(.006,np.abs(v)-w*.40,(face-.0045)-y,.105-u,u-.190),.004) if False else s
        s=smax(s,(y-face+(np.abs(v)-w*.52)*.55)*.88,.006); f=s if k==-1 else smin(f,s,.030)
    hub=smaxs(.008,r-.078,y+.024,-.066-y); f=smin(f,hub,.022); ring=smaxs(.004,.206-r,r-.216,y+.004,-.040-y); return smin(f,ring,.014)
def mesh_(p): # RS style cross lattice, 15 pairs
    r,a,y=pol(p); n=15; f=1e9; face=sp((.05,-.016),(.10,-.020),(.16,-.014),(.215,-.003))(r)
    for k in(-2,-1,0,1,2):
        for sg in(-1,1):
            tw=sg*(2*np.pi/n)*1.0*ss_lin((r-.070)/(.206-.070)); u,v=loc(r,a,k*2*np.pi/n+tw-sg*np.pi/n)
            w=.0062-.010*(r-.07)*.1; s=smaxs(.0035,np.abs(v)-w,y-face,face-.020-y,.05-r); f=s if (k==-2 and sg==-1) else smin(f,s,.008)
    hub=smaxs(.006,r-.080,y+.010,-.055-y); hub=smax(hub,-smaxs(.004,.036-r,r-.074,-.017-y),.004); f=smin(f,hub,.010); ring=smaxs(.003,.203-r,r-.217,y-.001,-.030-y); return smin(f,ring,.006)
def ss_lin(t): return np.clip(t,0,1)
def six(p): # TE37 style
    r,a,y=pol(p); f=1e9; face=sp((.05,-.030),(.10,-.020),(.17,-.006),(.215,-.004))(r)
    for k in(-1,0,1):
        u,v=loc(r,a,k*np.pi/3); w=sp((.05,.029),(.12,.0205),(.17,.021),(.215,.031))(u); s=smaxs(.007,np.abs(v)-w,y-face,face-.034-y,-u); s=smax(s,-smaxs(.005,np.abs(v)-w+.0085,face-.0065-y,.092-u,u-.183),.004); f=s if k==-1 else smin(f,s,.026)
    hub=smaxs(.008,r-.080,y+.022,-.066-y); f=smin(f,hub,.016); ring=smaxs(.004,.205-r,r-.216,y+.004,-.040-y); return smin(f,ring,.014)
def fin(p): # Work VS-XV: fifteen round-section spokes that dip to the centre
    r,a,y=pol(p); n=15; f=1e9; face=sp((.04,-.030),(.08,-.034),(.13,-.028),(.18,-.012),(.215,-.002))(r)
    for k in(-1,0,1):
        u,v=loc(r,a,k*2*np.pi/n); w=sp((.05,.0125),(.12,.0098),(.215,.0112))(u); s=smax(norm(v/w,(y-face+.013)/.013)*.0098-.0098,-u,.004); s=smin(s,smaxs(.003,np.abs(v)-w*.7,y-face+.012,face-.032-y,-u),.004); f=s if k==-1 else smin(f,s,.014)
    hub=smaxs(.010,r-.072,y+.030,-.066-y); f=smin(f,hub,.012); ring=smaxs(.003,.205-r,r-.216,y+.001,-.040-y); return smin(f,ring,.010)
def turb(p): # directional turbine, 20 blades
    r,a,y=pol(p); n=20; f=1e9; face=sp((.04,.004),(.09,.002),(.16,-.006),(.215,-.014))(r)
    for k in range(-2,3):
        u,v=loc(r,a,k*2*np.pi/n+1.9*(r-.09)); w=.006+.040*(r-.05); s=smaxs(.004,np.abs(v)-w*.78,y-face+.35*(v+w*.7),face-.030-y,.05-r); f=s if k==-2 else smin(f,s,.007)
    hub=smaxs(.014,r-.086,y-.004,-.05-y); f=smin(f,hub,.008); ring=smaxs(.004,.204-r,r-.216,y+.010,-.044-y); return smin(f,ring,.008)
def stock(p): # factory-look 7 twin spokes
    r,a,y=pol(p); n=7; f=1e9; face=sp((.04,-.004),(.10,-.004),(.17,-.006),(.215,-.012))(r)
    for k in(-1,0,1):
        u,v=loc(r,a,k*2*np.pi/n); w=sp((.05,.026),(.12,.027),(.215,.036))(u); s=smaxs(.008,np.abs(v)-w,y-face,face-.030-y,-u); s=smax(s,-smaxs(.007,np.abs(v)-w+.0165,face-.024-y,.100-u,u-.196),.005); f=s if k==-1 else smin(f,s,.02)
    hub=smaxs(.010,r-.076,y+.002,-.05-y); f=smin(f,hub,.018); ring=smaxs(.005,.203-r,r-.216,y+.010,-.040-y); return smin(f,ring,.012)
def lug(F,n=5,R=.0572,rad=.0135,deep=-.030):
    def g(p): # lug pockets need 5-fold symmetry, so they are cut only on 5-spoke faces; others get the hub plate
        r,a,y=pol(p); f=F(p)
        for k in(-1,0,1):
            u,v=loc(r,a,(k+.5)*2*np.pi/n); f=smax(f,-np.maximum(np.hypot(u-R,v)-rad,deep-.016-y),.003)
        return smax(f,-np.maximum(r-.0335,-.040-y),.003)
    return g
def hub(p): # five-lug centre plate used by the non 5-fold designs
    r,a,y=pol(p); f=smaxs(.004,r-.0765,y-.0005,-.03-y)
    for k in(-1,0,1):
        u,v=loc(r,a,(k+.5)*2*np.pi/5); f=smax(f,-np.maximum(np.hypot(u-.0572,v)-.0125,-.022-y),.003)
    return smax(f,-np.maximum(r-.0335,-.012-y),.003)
def bore(F,R=.0765,y0=-.030): return lambda p:smax(F(p),-np.maximum(pol(p)[0]-R,y0-p[...,1]),.003)
D={'five':(lug(five),5,-.006),'mesh':(bore(mesh_,.0745),15,0),'six':(bore(six,.0745),6,0),'fin':(bore(fin,.0685,-.052),15,0),'hub':(hub,5,0)}
def make(n):
    F,k,_=D[n]; an=np.pi/k; hw=.222*np.sin(min(an,1.5))+.012; zlo=-.01 if k>3 else -.2; rmax=.219 if n!='hub' else .080; hw*=rmax/.219
    h=.0023 if k>=12 else .0027
    m=surf(F,(-hw,-.070,zlo),(hw,.010,rmax),h,faces={'five':16000,'mesh':12000,'six':14000,'fin':9000,'turb':8000,'stock':12000,'hub':5000}[n],agg=2,sym=False,rx=3)
    nx,nz=np.cos(an),np.sin(an)
    a=lambda p:p[:,0]*nx-p[:,2]*nz; b=lambda p:-p[:,0]*nx-p[:,2]*nz
    m.F_=m.F; m.F=None; m.split(a,0.,it=0); m.split(b,0.,it=0); m.F=m.F_
    c=m.cen(); m.lab[(a(c)>0)|(b(c)>0)|(c[:,2]<0)]=-1; m.lab[(c[:,1]<-.062)]=-1; m.finish(); return n,m.part([0])
if __name__=='__main__':
    from multiprocessing import Pool
    O=Out()
    with Pool(4) as P:
        for n,p in P.imap(make,D): O.add('w_'+n,p)
    O.save('../assets/wheels')
