"""Two wheel sets from the owner's photographs of the Y34. Same local frame as build_wheels.py (rim radius .2135, y=0 outer face)."""
from build_wheels import *
import json,base64
RI=.1905        # inner edge of the bolted ring
def vsxx(p):    # fifteen Y spokes: a pyramid at the hub, a neck, two thin arms; the middle sits deep
    r,a,y=pol(p); n=15; P=2*np.pi/n; f=1e9; face=sp((.04,-.040),(.075,-.036),(.105,-.028),(.15,-.016),(.19,-.010),(.215,-.009))(r); neck=.114
    for k in(-1,0,1):
        u,v=loc(r,a,k*P); av=np.abs(v)
        w=I(u,[.03,.062,.075,.090,.104,.118],[.0165,.0165,.0135,.0078,.0046,.0040]); s=smaxs(.0025,.058-r,av-w,y-(face+.004*ss(.110,.080,u)-.32*av*ss(.118,.095,u)),face-.022-y,-u,u-.120)
        t=np.clip((r-neck+.004)/(RI+.004-neck),0,1); da=a-k*P; off=(.390*P)*t**.86; vv=r*(np.abs(da)-off); s2=smaxs(.0016,np.abs(vv)-.0031,y-face,face-.015-y,neck-.006-r,r-RI-.006); f=smin(f,smin(s,s2,.006),.005) if k>-1 else smin(s,s2,.006)
    hub=smaxs(.005,r-.0700,y+.0315,-.066-y); f=smin(f,hub,.008); ring=smaxs(.002,RI-r,r-.2165,y+.0085,-.032-y); f=smin(f,ring,.005)
    for s_ in(-1.5,-.5,.5,1.5):                 # forty bolts, not a multiple of fifteen: spread evenly inside the sector (45 round the wheel)
        pass
    for j in(-1,0,1):
        u,v=loc(r,a,j*P/3); d=np.hypot(u-.2035,v); f=smin(f,smaxs(.0012,d-.0036,y+.0045,-.02-y),.0012)
    return f
def many(p):    # forty straight thin blades between a toothed ring and a big plain hub
    r,a,y=pol(p); n=40; P=2*np.pi/n; f=1e9; face=sp((.04,-.018),(.085,-.020),(.13,-.015),(.19,-.006),(.215,-.003))(r)
    for k in(-2,-1,0,1,2):
        u,v=loc(r,a,k*P); w=I(u,[.07,.12,.18,.205,.215],[.0030,.0036,.0046,.0068,.0078]); s=smaxs(.0016,np.abs(v)-w,y-face+.55*np.abs(v),face-.022-y,.06-u); f=smin(f,s,.0022) if k>-2 else s
    hub=smaxs(.005,r-.088,y+.016,-.060-y); f=smin(f,hub,.003)
    f=smin(f,smaxs(.0025,np.abs(r-.0885)-.0030,y+.012,-.04-y),.002)
    return smin(f,smaxs(.0025,.2105-r,r-.2165,y+.0015,-.030-y),.003)
def cap(p):     # the wide cap of the black wheels: a shallow dish with a round badge
    r,a,y=pol(p); d=smaxs(.004,r-.066,y+.004+.10*np.maximum(r-.045,0)*2,-.03-y); d=smax(d,-smaxs(.002,np.abs(r-.0445)-.0022,-.0075-y),.0015); return smin(d,smaxs(.003,r-.041,y-.0015+4*r*r*.4,-.02-y),.001)
D.clear(); D.update(vsxx=(vsxx,15,0),many=(many,40,0),cap=(cap,5,0)); FC=dict(vsxx=15000,many=5200,cap=2600)
def mk(n):
    F,k,_=D[n]; an=np.pi/k; rmax=.2195 if n!='cap' else .070; hw=rmax*np.sin(an)+.010; h=.0015 if n=='vsxx' else .0016
    m=surf(F,(-hw,-.068,-.01),(hw,.008,rmax),h,faces=FC[n],agg=2,sym=False,rx=3); nx,nz=np.cos(an),np.sin(an); a=lambda p:p[:,0]*nx-p[:,2]*nz; b=lambda p:-p[:,0]*nx-p[:,2]*nz
    m.F_=m.F; m.F=None; m.split(a,0.,it=0); m.split(b,0.,it=0); m.F=m.F_; c=m.cen(); m.lab[(a(c)>0)|(b(c)>0)|(c[:,2]<0)]=-1; m.lab[c[:,1]<-.060]=-1; m.finish(); return n,m.part([0])
I=np.interp
if __name__=='__main__':
    from multiprocessing import Pool
    O=Out()
    with Pool(3) as P:
        for n,p in P.imap(mk,D): O.add('y34_w_'+n,p)
    Q='/home/user/gloria-y33/page/parts/'; M=json.load(open(Q+'manifest.json')); M={k:v for k,v in M.items() if v['f']!='y34w'}; M.update({k:{**v,'f':'y34w'} for k,v in O.h.items()}); json.dump(M,open(Q+'manifest.json','w')); open(Q+'y34w.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
