"""Interior of the Gloria Y34 after the owner's photographs: one wide hood over dials and screen, a tapering centre stack, airbag wheel, leather seats"""
import build_cabin as C; from build_cabin import *; import body34 as B; import sys,json,base64,pickle,time
I=np.interp
SF=lambda z:.566+.30*np.maximum(.872-z,0)+.55*np.maximum(.645-z,0)            # face of the centre stack
SW=lambda z:I(z,[.50,.56,.62,.70,.80,.862],[.112,.114,.122,.144,.160,.166])
XH=lambda y:.548+.30*(y+.215)**2                                                    # front lip of the hood
def HZ(x,y): t=np.abs(y+.215)/.43; return 1.020-.092*t**4-.045*ss(.64,.92,x)
def face34(y,z): a=np.abs(y); return .602+.10*np.maximum(.90-z,0)+.20*np.maximum(.79-z,0)+.50*np.maximum(.66-z,0)+.115*(a/.74)**5-.016*np.exp(-((z-.845)/.05)**2)
VL=lambda y,z:np.maximum(np.abs(np.abs(y)-.0985)-.0515,np.abs(z-.8235)-.0295)
VR=lambda y,z:np.maximum(np.abs(y+.678)-.036,np.abs(z-.865)-.0255)
def dash34(p):
    x,y,z=P3(p); a=np.abs(y); top=.950-.045*ss(.82,.60,x)-.014*(a/.7)**3; fc=face34(y,z); d=smaxs(.045,z-top,fc-x,.40-z); d=smax(d,a-.765,.02)
    gh=np.maximum(poly(y,z,[(.33,.656),(.45,.658),(.45,.680),(.33,.678)],.009),x-fc-.012); d=smax(d,-np.maximum(gh,.2-y),.003)
    pk=smaxs(.006,box2(y,z,.455,.752,.205,.016,.010),x-fc-.035); d=smax(d,-pk,.005)                                                     # the open pocket under the marble strip
    hz=HZ(x,y); h=smaxs(.022,z-hz,XH(y)-x,np.abs(y+.215)-.435,.80-z,x-.95); d=smin(d,h,.026)
    cz=.792+.086*ss(-.185,-.120,y)+.06*np.maximum(x-.60,0); cav=smaxs(.014,z-(hz-.024),cz-z,np.abs(y+.215)-.405,x-(.735+.30*(z-.90)),.30-x); d=smax(d,-cav,.005)
    s=SF(z); st=smaxs(.012,s-x,a-SW(z),z-.874,.40-z); d=smin(d,st,.006); lip=smaxs(.003,np.abs(a-SW(z)+.004)-.004,s-.004-x,x-s-.02,z-.868,.50-z); d=smin(d,lip,.003)
    d=smax(d,-smaxs(.004,VL(y,z),x-s-.040),.002); d=smax(d,-smaxs(.003,a-.026,np.abs(z-.8235)-.0295,x-s-.006),.002)
    d=smax(d,-smaxs(.003,a-SW(z)+.011,z-.784,.650-z,x-s-.0040),.0012); d=smax(d,-smaxs(.003,a-SW(z)+.010,z-.638,.566-z,x-s-.0030),.0012)
    d=smax(d,-smaxs(.004,VR(y,z),x-fc-.036),.003)
    d=smax(d,-smaxs(.045,np.abs(y+.378)-.205,z-.655,.30-z),.016); return d*.86
def stackm(p):      # marble: the plate under the radio and the thin strip in front of the passenger
    x,y,z=P3(p); a=np.abs(y); s=SF(z); q=smaxs(.0015,a-SW(z)+.0108,z-.6372,.5668-z,np.abs(x-s-.0022)-.0012); t=smaxs(.0025,box2(y,z,.455,.786,.225,.0085,.006),np.abs(x-face34(y,z)+.0005)-.0022); return np.minimum(q,t)*.8
def vents34(p):
    x,y,z=P3(p); s=SF(z); v=VL(y,z); fr=np.sqrt((np.maximum(v,-.004)-.0010)**2+(x-s+.0008)**2+1e-12)-.0030; q=(((z-.8235+.25*(x-s))/.0098)+.5)%1-.5; sl=smaxs(.0009,np.abs(q)*.0098-.0011,np.abs(x-s-.011)-.0085,v+.0006); b=np.maximum(np.maximum(v+.0002,s+.034-x),x-s-.040)
    kn=smaxs(.0012,np.abs(np.abs(y)-.0985)-.0095,np.abs(z-.8230)-.0030,np.abs(x-s-.0005)-.0035); wh=np.maximum(np.sqrt((z-.8235)**2+(x-s-.010)**2)-.0135,np.abs(np.abs(y)-.0365)-.0030); u=np.minimum(np.minimum(np.minimum(fr,sl),np.minimum(b,kn)),wh)
    f2=face34(y,z); v2=VR(y,z); q2=(((z-.865+.25*(x-f2))/.0098)+.5)%1-.5; w=np.minimum(np.minimum(np.sqrt((np.maximum(v2,-.004)-.001)**2+(x-f2+.0008)**2+1e-12)-.003,smaxs(.0009,np.abs(q2)*.0098-.0011,np.abs(x-f2-.011)-.0085,v2+.0006)),np.maximum(np.maximum(v2+.0002,f2+.030-x),x-f2-.036)); return np.where(y>-.4,u,w)*.8
def trim34(p):
    x,y,z=P3(p); a=np.abs(y); c=B.cabin(p); s=smax(c+.010,-(c+.048),.006); q=np.stack([x,a,z],-1); w1=np.where(x>.10,B.fws(q)+.012,1.); dl=np.where(a>.42,poly(x,z,B.DLO,.03)+.006,1.); bp=np.abs(pline(x,z,[(-.300,.95),(-.335,1.40)])); dl=smax(dl,.042-bp,.02); w2=np.where(x<-.95,B.frw(q)+.014,1.)
    s=smax(s,-np.minimum(np.minimum(w1,dl),w2),.016); s=smax(s,.962-.02*ss(.70,.85,x)-z,.004)
    v=smaxs(.008,np.abs(c+.062)-.0085,box2(x,a,.120,.345,.085,.205,.03),1.2-z); s=np.minimum(s,v); s=smin(s,cap(np.stack([x,a,z],-1),[.205,.135,1.318],[.205,.10,1.328],.006),.004)
    k=smaxs(.014,-(c+.092),c+.03,box2(x,a,.075,0,.125,.082,.02),1.2-z); lens=np.maximum(np.maximum(np.abs(box2(x,a,.045,.045,.030,.026,.006))-.0009,-(c+.0885)),1.2-z); k=smax(k,-lens,.001)
    tw=(p-np.array([0,0,0])); return np.minimum(s,k)*.8
def door34(p):
    x,y,z=P3(p); z=z-.040; y=np.abs(y); base=.752+.020*ss(.55,.90,x); d=smaxs(.018,base-y,z-.950,.32-z,x-.86,-1.22-x)
    led=smaxs(.018,.738-y,z-.951,.888-z); d=smin(d,np.maximum(led,np.maximum(x-.86,-1.22-x)),.016)
    pad=poly(x,z,[(-.62,.735),(.40,.742),(.58,.800),(.50,.856),(.10,.872),(-.62,.876)],.03); d=smin(d,smaxs(.010,pad,.744-y,y-.80),.010)       # soft panel with the handle
    d=smin(d,smaxs(.022,.668+.045*ss(.10,.50,x)-y,np.abs(z-.7005+.02*ss(.0,.5,x))-.030,x-.52,-.60-x),.016)                                     # arm rest runs into the switch pod
    lev=box2(x,z,.395,.830,.066,.021,.018); d=smax(d,-np.maximum(lev,.744-y-.020),.004); d=smax(d,-np.maximum(np.abs(poly(x,z,[(-.62,.735),(.40,.742),(.58,.800),(.50,.856),(.10,.872),(-.62,.876)],.03)+.0)-.0011,.742-y-.004),.001)
    po=poly(x,z,[(-.10,.440),(.52,.448),(.60,.490),(.56,.555),(.10,.570),(-.10,.560)],.03); d=smax(d,-np.maximum(po,.742-y-.030),.008); return d*.88
def dmarb(p): x,y,z=P3(p); z=z-.040; y=np.abs(y); return smaxs(.0015,poly(x,z,[(-.50,.8745),(.30,.8725),(.42,.8805),(.30,.8875),(-.50,.8885)],.003),np.abs(y-.7505)-.0035)
# wheel
def rim34(p):
    h,v,y,r=whl(p); d=np.sqrt((r-RW)**2+(h*.92)**2)-TW*1.02
    for an,w in((-.10,.030),(np.pi+.10,.030),(-np.pi/2+.80,.026),(-np.pi/2-.80,.026)):
        u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); d=smin(d,smaxs(.008,np.abs(t)-w-.022*ss(.135,.170,u),np.abs(h+.006+.12*(RW-u))-.0085,.110-u,u-RW),.014)
    return d
def hub34(p):       # the airbag cover: a soft shield with two broad arms and two lower ones
    h,v,y,r=whl(p); a=np.abs(y); o=poly(a,v,[(-.12,.047),(.050,.046),(.098,.034),(.132,.018),(.132,-.038),(.090,-.040),(.074,-.060),(.052,-.094),(-.12,-.098)],.022); dome=-.020-.020*np.clip(-o/.05,0,1)**.6-.0*r; s=smaxs(.024,o,dome-h,h-.012)
    lo=1e9
    for an in(-np.pi/2+.80,-np.pi/2-.80): u=y*np.cos(an)+v*np.sin(an); t=-y*np.sin(an)+v*np.cos(an); lo=np.minimum(lo,smaxs(.008,np.abs(t)-.024-.006*ss(.10,.05,u),np.abs(h+.018-.10*(u-.09))-.009,.03-u,u-.150))
    s=smin(s,lo,.010); sm_=np.maximum(np.abs(poly(a,v,[(-.12,.040),(.046,.039),(.080,.030),(.080,-.028),(.060,-.052),(.044,-.082),(-.12,-.086)],.020))-.0011,h-.0); return smax(s,-np.maximum(sm_,-(s+.0022)),.0008)
def keys34(p): h,v,y,r=whl(p); q=poly(y,v,[(.090,.012),(.118,.006),(.126,-.032),(.108,-.052),(.090,-.036)],.008); g=np.abs(np.abs(v+.016)-.012)-.0008; d=smaxs(.0025,q,-h-.0425+.0,h+.02); d=smaxs(.0020,q,-.0405-h,h+.020); return smax(d,-np.maximum(g,-(h+.0385)*-1.),.0006)
def seat34(p,cx=.10):
    x,y,z=P3(p); x=x-cx; a=np.abs(y); t=.30; pl=lambda s,w:.0035*np.abs(np.sin(s*np.pi/w))**.55
    cu=smaxs(.034,z-(.592+.022*ss(.0,.26,x)-.022*ss(-.02,-.20,x)),.40-z,np.abs(x-.02)-.268,a-.222); cu=cu-.0030*np.sin(x*72+.6*np.sin(y*21))*ss(.13,.10,a)*ss(.20,.12,np.abs(x-.03))*.5
    b1=smaxs(.040,np.abs(a-.208)-.050,z-(.625+.030*np.exp(-((x-.07)/.18)**2)),.42-z,np.abs(x-.01)-.250); d=smin(cu,b1,.030)
    u=(x+.255)+t*(z-.60); w=.222+.026*ss(.62,.82,z)-.060*ss(.96,1.10,z); bk=smaxs(.042,u-.046,-.100-u,a-w,.52-z,z-1.090); wing=smaxs(.042,np.abs(a-.205)-.050,u-.045-.060*np.exp(-((z-.80)/.17)**2),-.055-u,.56-z,z-1.02); d=smin(d,smin(bk,wing,.034),.030)
    d=d-.0035*np.sin(y*95+.8*np.sin(z*17))*ss(.135,.10,a)*ss(.07,.02,np.abs(u-.03))*ss(.67,.72,z)*ss(1.02,.97,z)*.5
    ug=(x+.255)+.22*(z-.60)-.012; hr=smaxs(.040,np.abs(ug)-.052,a-.135-.010*ss(1.12,1.18,z),1.125-z,z-1.268); d=smin(d,hr,.006)
    for sg in(-1,1): d=np.minimum(d,cap(np.stack([x,y,z],-1),[-.255-.30*.45-.0,sg*.055,1.05],[-.255-.24*.58,sg*.055,1.16],.0065))
    return d*.85
def arm34(p):
    x,y,z=P3(p); d=smaxs(.034,np.abs(x+.215)-.215,np.abs(y)-.108,z-.728+.02*ss(-.05,.02,x),.50-z); d=smax(d,-(np.sqrt((z-.655)**2+d**2+1e-12)-.0030),.003); return smax(d,-(np.sqrt((np.abs(np.abs(y)-.090)-.0)**2+np.minimum(d,0)**2+np.maximum(.70-z,0)**2+1e-12)-.0016),.003)
CX=lambda x:.548-.012*ss(.02,.40,x)+.040*ss(.44,.62,x)
def cons34(p):
    x,y,z=P3(p); a=np.abs(y); w=.128+.012*ss(.36,.62,x)-.006*ss(.10,-.2,x); d=smaxs(.014,a-w,z-CX(x)-.004,.30-z,x-.72,-.64-x); e=np.sqrt((a-w+.010)**2+(z-CX(x)-.006)**2+1e-12)-.0100; d=smin(d,np.maximum(np.maximum(e,.0-x),x-.60),.008)
    t=smaxs(.005,a-w+.020,np.abs(x-.300)-.270,CX(x)-.002-z); d=smax(d,-t,.002); bo=box2(x,y,.255,.0,.066,.046,.012); return smax(d,-np.maximum(bo,CX(x)-.045-z),.003)
def cmarb(p): x,y,z=P3(p); a=np.abs(y); w=.128+.012*ss(.36,.62,x); f=smaxs(.0015,a-w+.0215,np.abs(x-.300)-.2685,np.abs(z-CX(x)-.0005)-.0022); f=smax(f,-np.maximum(box2(x,y,.255,0,.060,.042,.010),-.2),.001); return smax(f,-np.maximum(np.abs(x-.085)-.0009,CX(x)-z),.0005)
def boot34(p):
    x,y,z=P3(p); k=np.clip((z-.545)/.100,0,1); sq=(np.abs(x-.255+.004*k)**3.5+(np.abs(y)*1.36)**3.5+1e-12)**(1/3.5); r=.070-.054*k**.62; th=np.arctan2(y,x-.255); f=sq-r-.0030*np.cos(8*th)*(1-k)*ss(0,.25,k)-.0022*np.sin(z*210+2*th)*(1-k*.4); return smaxs(.004,f,z-.655,.540-z)*.6
def knob34(p):      # leather, longer than it is wide, leaning back
    q=p-np.array([.236,0,.735]); c,s=np.cos(.16),np.sin(.16); u=q[...,0]*c+q[...,2]*s; w=-q[...,0]*s+q[...,2]*c; y=q[...,1]; k=np.clip((w+.070)/.125,0,1); rx=.0145+.010*np.sin(k*np.pi*.62)**1.3; ry=.0155+.007*np.sin(k*np.pi*.58)**1.2; f=(np.sqrt((u/rx)**2+(y/ry)**2+1e-9)-1)*.016; d=smaxs(.014,f,w-.055,-.074-w); return smax(d,-(np.sqrt(np.minimum(d,0)**2+(np.abs(y))**2+np.maximum(-u,0)**2+1e-12)-.0011),.0008)*.8
def seams34():
    dn=[0,0,-1]; fw=[1,0,0]; bk=[-1,0,0]; g=[ribbon(dash34,[(.45,u,v) for u,v in rpoly([(.215,.500),(.600,.515),(.615,.690),(.210,.696)],.025)],close=True,cast=fw)]
    for cy in(-.36,.36):
        F=lambda p,cy=cy:seat34(p-np.array([0,cy,0])); g.append(ribbon(F,[(.30-.3*(v-.6),cy+u,v) for u,v in rpoly([(-.132,.650),(.132,.650),(.150,.80),(.146,1.02),(-.146,1.02),(-.150,.80)],.012)],w=.0013,close=True,cast=bk)); g.append(ribbon(F,[(u+.10,v+cy,.90) for u,v in rpoly([(-.12,-.135),(.262,-.148),(.262,.148),(-.12,.135)],.012)],w=.0013,close=True,cast=dn))
        for zz in(.905,.800): g.append(ribbon(F,[(.30,cy+u,zz) for u in np.linspace(-.146,.146,44)],w=.0011,cast=bk))
        g.append(ribbon(F,[(.10,cy+u,.90) for u in np.linspace(-.142,.142,44)],w=.0011,cast=dn))
    r=g[0]
    for q in g[1:]: r=r+q
    return r
J={'dash':(dash34,(.46,-.79,.37),(1.06,.79,1.05),.0044,64000),'marb':(stackm,(.55,-.14,.55),(.75,.71,.81),.0018,6000),'vent':(vents34,(.55,-.72,.785),(.78,.17,.90),.0017,22000),'trim':(trim34,(-1.95,-.82,.94),(1.10,.82,1.47),.0062,46000),'door':(door34,(-1.25,.62,.34),(.89,.82,1.01),.0046,36000),'dmarb':(dmarb,(-.53,.740,.905),(.45,.760,.935),.0024,3000),
 'rim':(rim34,(.33,-.57,.66),(.60,-.15,1.06),.0028,20000),'hub':(hub34,(.36,-.54,.68),(.60,-.18,1.0),.0025,18000),'keys':(keys34,(.38,-.30,.75),(.60,-.20,.95),.0014,3000),'seat':(seat34,(-.50,-.31,.38),(.44,.31,1.30),.0068,24000),'arm':(arm34,(-.45,-.13,.49),(.04,.13,.76),.0052,7000),'cons':(cons34,(-.66,-.17,.44),(.74,.17,.65),.0050,11000),'cmarb':(cmarb,(.02,-.14,.52),(.59,.14,.60),.0024,6000),'boot':(boot34,(.16,-.085,.53),(.35,.085,.67),.0032,7000),'knob':(knob34,(.19,-.04,.64),(.30,.04,.81),.0016,6000),'seam':None}
D_='/tmp/claude-0/s/013309093350/scratchpad/y34/'
def one(n):
    if n=='seam': P=seams34()
    else: F,lo,hi,h,f=J[n]; m=C.surf(F,lo,hi,h,faces=f,sym=False,rx=1,agg=4); m.finish(); P=m.part([0])
    pickle.dump((P.V,P.N,P.T),open(D_+f'c_{n}.pkl','wb')); return n,len(P.T)
if __name__=='__main__':
    from multiprocessing import Pool; t=time.time()
    with Pool(4) as pl:
        for r in pl.imap_unordered(one,sys.argv[1:] or list(J)): print('ok',*r,round(time.time()-t),flush=True)
    O=C.Out(); import os,contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):
        for n in J:
            if os.path.exists(D_+f'c_{n}.pkl'): O.add('y34_c_'+n,Part(*pickle.load(open(D_+f'c_{n}.pkl','rb'))))
    Q='/home/user/gloria-y33/page/parts/'; M=json.load(open(Q+'manifest.json')); M={k:v for k,v in M.items() if not k.startswith('y34_c_')}; M.update({k:{**v,'f':'y34c'} for k,v in O.h.items()}); json.dump(M,open(Q+'manifest.json','w')); open(Q+'y34c.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print('KB',len(O.b)//1024)
