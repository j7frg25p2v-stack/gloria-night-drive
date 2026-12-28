"""Cars at the kerb: five bodies typical of the town, carved as fields like the Gloria. The mesh is light, everything small (gaps, lamps, grilles, glass) is baked
into three pictures per car: colour, material (paint, gloss, shade) and the direction of the surface."""
import sys,os,json,base64,numpy as np; from lib import *; from multiprocessing import Pool
W0='/tmp/claude-0/s/013309093350/scratchpad/cars/'; OUT='/home/user/gloria-y33/page/city/'
PX=1024; SIDE=(0,0,1024,360); TOP=(0,360,1024,200); FR=(0,560,340,384); RE=(342,560,340,384); WH=(684,560,340,340); LX=(-2.30,2.30); ZH=1.617; YT=.899; YF=.93; ZF=1.70
def spec(k):
    S=dict(hub=.29,ra=.325,wy=.60,bot=.20,kf=.10,kr=.10,kt=.05,kc=.06,crown=.03,bf=.05,br=.04,rail=False,clad=0,flare=.010)
    if k==0: S.update(name='classic',ax=(1.212,-1.212),L=(2.065,-2.085),plan=sp((2.0,.770),(1.5,.798),(.5,.808),(-.6,.808),(-1.5,.798),(-2.05,.768)),prof=sp((.15,-.050),(.30,-.022),(.50,-.004),(.66,0),(.80,-.004),(.88,-.018),(.97,-.05)),
        top=sp((2.05,.845),(1.6,.880),(1.1,.915),(.7,.940),(-.8,.945),(-1.35,.945),(-1.8,.925),(-2.08,.900)),xf=sp((.2,1.93),(.5,1.950),(.8,1.955),(.95,1.93)),xr=sp((.2,-1.93),(.5,-1.975),(.8,-1.985),(.95,-1.97)),
        ws=sp((.92,.90),(1.15,.60),(1.38,.30),(1.45,.21)),rw=sp((.92,-1.50),(1.15,-1.24),(1.38,-1.00),(1.45,-.93)),roof=sp((.5,1.385),(.2,1.415),(-.3,1.430),(-.8,1.418),(-1.1,1.390)),wc=sp((1.,.725),(.5,.752),(-.7,.752),(-1.6,.715)),tum=.30,
        kf=.07,kr=.07,kt=.035,kc=.05,bf=.035,br=.03,crown=.018,bump=[(1,.40,.545,.085,.79),(-1,.40,.545,.085,.79)],
        glass=[[(.70,.955),(.31,1.315),(-.235,1.335),(-.235,.955)],[(-.300,.955),(-.300,1.335),(-.86,1.315),(-1.04,1.09),(-1.08,.955)]],ff=[(0,.945),(.655,.958),(.555,1.335),(0,1.362)],rf=[(0,.985),(.610,.998),(.515,1.325),(0,1.345)],
        doors=[[(.80,.27),(.80,.935),(.36,1.35),(-.265,1.365),(-.265,.27)],[(-.265,.27),(-.265,1.365),(-.885,1.345),(-1.115,1.07),(-1.13,.94),(-.90,.60),(-.80,.27)]],hood=1.0,trunk=-1.40,hand=[(-.12,.835),(-.93,.835)],mold=[(.505,.545)],
        lamp=[(.43,.655),(.715,.655),(.715,.805),(.43,.805)],turn=[(.725,.655),(.785,.655),(.785,.80),(.725,.80)],grille=[(0,.640),(.415,.640),(.415,.815),(0,.815)],gr='v',tail=[(.36,.605),(.755,.605),(.755,.795),(.36,.795)],tsp=[.50,.60],plate=(.47,.70),mir=(.66,.985),rim='steel')
    if k==1: S.update(name='ten',ax=(1.245,-1.247),L=(2.115,-2.155),plan=sp((2.05,.755),(1.7,.800),(1.2,.828),(.3,.838),(-.7,.838),(-1.5,.822),(-2.1,.765)),prof=sp((.15,-.055),(.30,-.022),(.48,-.003),(.62,0),(.80,-.010),(.92,-.034),(1.05,-.08)),
        top=sp((2.1,.690),(1.9,.742),(1.5,.820),(1.1,.890),(.8,.935),(-.8,.985),(-1.5,1.020),(-1.9,1.015),(-2.15,.985)),xf=sp((.2,2.055),(.42,2.095),(.60,2.075),(.75,2.01)),xr=sp((.2,-2.06),(.45,-2.135),(.75,-2.125),(1.02,-2.055)),
        ws=sp((.90,1.13),(1.05,.85),(1.2,.60),(1.38,.27),(1.44,.14)),rw=sp((.98,-1.72),(1.15,-1.40),(1.36,-1.02),(1.44,-.85)),roof=sp((.5,1.345),(.1,1.400),(-.4,1.415),(-.9,1.385),(-1.2,1.330)),wc=sp((1.1,.70),(.6,.758),(-.7,.768),(-1.7,.70)),tum=.34,
        kf=.16,kr=.14,kt=.09,kc=.085,bf=.11,br=.07,glass=[[(.80,.965),(.60,1.085),(.20,1.300),(-.255,1.330),(-.255,.975)],[(-.330,.975),(-.330,1.330),(-.83,1.305),(-1.17,1.085),(-1.20,.995)]],ff=[(0,.945),(.660,.985),(.560,1.315),(0,1.345)],rf=[(0,1.055),(.585,1.075),(.515,1.300),(0,1.325)],
        doors=[[(.90,.28),(.90,.90),(.80,.945),(.21,1.335),(-.293,1.362),(-.293,.28)],[(-.293,.28),(-.293,1.362),(-.85,1.338),(-1.235,1.09),(-1.265,.98),(-1.0,.66),(-.88,.28)]],hood=1.12,trunk=-1.66,hand=[(-.13,.86),(-1.02,.875)],mold=[(.50,.56)],
        lamp=[(.335,.625),(.70,.640),(.735,.690),(.70,.735),(.345,.725)],turn=[(.735,.640),(.795,.650),(.795,.70),(.745,.70)],grille=[(0,.655),(.320,.655),(.330,.715),(0,.715)],gr='h',low=[(0,.265),(.50,.265),(.55,.36),(0,.36)],tail=[(.0,.815),(.72,.820),(.75,.900),(.70,.945),(.0,.935)],tsp=[.42,.60],plate=(.45,.62),mir=(.72,1.015),rim='alloy',seam=.60)
    if k==2: S.update(name='modern',ax=(1.300,-1.270),hub=.305,ra=.345,L=(2.185,-2.185),plan=sp((2.15,.735),(1.85,.800),(1.35,.838),(.4,.846),(-.7,.848),(-1.5,.838),(-2.15,.765)),prof=sp((.15,-.060),(.28,-.024),(.45,-.006),(.60,-.004),(.76,0),(.90,-.018),(1.0,-.045),(1.12,-.10)),
        top=sp((2.18,.700),(2.0,.775),(1.6,.880),(1.2,.965),(.9,1.005),(-.8,1.035),(-1.5,1.085),(-1.9,1.095),(-2.18,1.065)),xf=sp((.2,2.115),(.42,2.175),(.60,2.155),(.78,2.055)),xr=sp((.2,-2.09),(.45,-2.170),(.80,-2.150),(1.09,-2.075)),
        ws=sp((.96,1.27),(1.1,.98),(1.25,.68),(1.40,.33),(1.48,.12)),rw=sp((1.05,-1.80),(1.2,-1.46),(1.38,-1.03),(1.48,-.76)),roof=sp((.6,1.375),(.2,1.440),(-.35,1.468),(-.9,1.435),(-1.25,1.375)),wc=sp((1.2,.70),(.6,.768),(-.7,.780),(-1.8,.70)),tum=.36,
        kf=.20,kr=.17,kt=.10,kc=.10,bf=.17,br=.10,flare=.016,glass=[[(.965,1.020),(.70,1.150),(.22,1.355),(-.265,1.385),(-.265,1.035)],[(-.345,1.038),(-.345,1.385),(-.82,1.362),(-1.24,1.165),(-1.30,1.085)]],ff=[(0,.985),(.690,1.035),(.560,1.370),(0,1.400)],rf=[(0,1.125),(.575,1.150),(.515,1.345),(0,1.375)],
        doors=[[(.98,.29),(1.01,.70),(1.0,.985),(.24,1.392),(-.305,1.418),(-.305,.29)],[(-.305,.29),(-.305,1.418),(-.84,1.395),(-1.31,1.17),(-1.365,1.07),(-1.02,.70),(-.90,.29)]],hood=1.24,trunk=-1.76,hand=[(-.14,.905),(-1.05,.925)],mold=[],
        lamp=[(.445,.665),(.735,.720),(.795,.810),(.76,.835),(.52,.765)],lampx=1.66,turn=None,grille=[(0,.655),(.40,.665),(.44,.725),(0,.735)],gr='h',low=[(0,.270),(.45,.270),(.56,.40),(.52,.50),(0,.50)],fog=(.655,.395,.050),tail=[(.44,.850),(.80,.830),(.79,.965),(.70,1.000),(.44,.965)],tailx=-1.86,tsp=[.56],plate=(.41,.76),mir=(.86,1.075),rim='alloy2',seam=.60)
    if k==3: S.update(name='hatch',ax=(1.262,-1.198),L=(2.030,-2.030),plan=sp((2.0,.752),(1.6,.790),(1.1,.812),(.2,.820),(-.7,.820),(-1.5,.808),(-2.0,.762)),prof=sp((.15,-.050),(.30,-.022),(.48,-.004),(.64,0),(.80,-.006),(.90,-.022),(1.0,-.055)),
        top=sp((2.02,.690),(1.8,.735),(1.4,.800),(1.0,.865),(.75,.915),(-.8,.950),(-1.5,.965),(-2.02,.955)),xf=sp((.2,1.955),(.45,1.990),(.62,1.985),(.74,1.93)),xr=sp((.2,-1.94),(.45,-2.005),(.75,-2.000),(.98,-1.93)),
        ws=sp((.88,1.05),(1.05,.77),(1.2,.54),(1.36,.28),(1.42,.17)),rw=sp((.92,-1.96),(1.05,-1.76),(1.2,-1.52),(1.34,-1.27),(1.42,-1.10)),roof=sp((.5,1.325),(.15,1.375),(-.3,1.395),(-.9,1.380),(-1.4,1.335)),wc=sp((1.,.715),(.5,.752),(-.7,.760),(-1.9,.715)),tum=.32,
        kf=.10,kr=.09,kt=.055,kc=.06,bf=.06,br=.045,glass=[[(.735,.935),(.52,1.085),(.22,1.270),(-.265,1.300),(-.265,.945)],[(-.335,.945),(-.335,1.300),(-.80,1.290),(-1.03,1.10),(-1.06,.955)],[(-1.13,.965),(-1.10,1.09),(-.90,1.275),(-1.10,1.255),(-1.42,1.02),(-1.42,.985)]],ff=[(0,.915),(.660,.945),(.560,1.300),(0,1.330)],rf=[(0,1.005),(.600,1.015),(.525,1.285),(0,1.305)],
        doors=[[(.84,.27),(.84,.905),(.23,1.310),(-.30,1.335),(-.30,.27)],[(-.30,.27),(-.30,1.335),(-.83,1.322),(-1.085,1.10),(-1.11,.93),(-.93,.62),(-.83,.27)]],hood=1.08,trunk=None,hand=[(-.12,.825),(-.93,.83)],mold=[(.47,.545)],
        lamp=[(.36,.590),(.715,.590),(.715,.690),(.375,.690)],turn=[(.725,.592),(.785,.592),(.785,.685),(.725,.685)],grille=[(0,.600),(.340,.600),(.350,.680),(0,.680)],gr='h',low=[(0,.275),(.52,.275),(.55,.36),(0,.36)],tail=[(.43,.655),(.765,.655),(.765,.830),(.43,.830)],tsp=[.56,.66],plate=(.43,.755),mir=(.68,.975),rim='steel',seam=.565,dark=True)
    if k==4: S.update(name='suv',ax=(1.345,-1.330),hub=.345,ra=.395,wy=.64,bot=.26,L=(2.150,-2.160),plan=sp((2.1,.790),(1.75,.850),(1.3,.878),(.3,.885),(-.7,.885),(-1.5,.878),(-2.1,.820)),prof=sp((.2,-.055),(.34,-.022),(.55,-.004),(.74,0),(.92,-.006),(1.04,-.026),(1.15,-.07)),
        top=sp((2.14,.955),(1.95,1.000),(1.5,1.055),(1.1,1.095),(.8,1.115),(-.8,1.125),(-1.6,1.135),(-2.14,1.120)),xf=sp((.25,2.050),(.50,2.130),(.80,2.120),(1.0,2.060)),xr=sp((.25,-2.050),(.50,-2.135),(.90,-2.110),(1.14,-2.055)),
        ws=sp((1.08,1.13),(1.25,.86),(1.42,.60),(1.58,.33),(1.66,.17)),rw=sp((1.10,-2.05),(1.3,-1.95),(1.5,-1.80),(1.60,-1.68),(1.66,-1.58)),roof=sp((.6,1.545),(.2,1.600),(-.4,1.625),(-1.2,1.610),(-1.75,1.560)),wc=sp((1.1,.760),(.5,.808),(-.9,.815),(-2.0,.775)),tum=.30,
        kf=.16,kr=.13,kt=.08,kc=.08,bf=.10,br=.07,flare=.028,clad=.45,rail=True,glass=[[(.87,1.135),(.62,1.310),(.30,1.490),(-.245,1.515),(-.245,1.145)],[(-.320,1.145),(-.320,1.515),(-.98,1.505),(-1.07,1.30),(-1.07,1.155)],[(-1.16,1.175),(-1.16,1.485),(-1.50,1.445),(-1.66,1.24),(-1.64,1.195)]],ff=[(0,1.115),(.730,1.140),(.620,1.505),(0,1.535)],rf=[(0,1.190),(.655,1.200),(.600,1.500),(0,1.525)],
        doors=[[(.93,.36),(.95,1.09),(.29,1.530),(-.283,1.552),(-.283,.36)],[(-.283,.36),(-.283,1.552),(-1.01,1.542),(-1.115,1.32),(-1.14,1.11),(-1.0,.78),(-.86,.36)]],hood=1.16,trunk=None,hand=[(-.12,1.010),(-.96,1.015)],mold=[],
        lamp=[(.47,.800),(.80,.830),(.82,.940),(.76,.965),(.47,.930)],lampx=1.80,turn=None,grille=[(0,.785),(.44,.800),(.445,.915),(0,.925)],gr='bar',low=[(0,.380),(.56,.380),(.60,.52),(0,.52)],fog=(.69,.50,.048),tail=[(.665,.830),(.850,.830),(.845,1.10),(.665,1.09)],tailx=-1.93,tsp=[],plate=(.46,.86),mir=(.80,1.215),rim='alloy2',seam=.70)
    return S
def fields(S):
    ax0,ax1=S['ax']; hz=S['hub']; ra=S['ra']
    arch=lambda x,z:np.minimum(np.hypot(x-ax0,z-hz-.008),np.hypot(x-ax1,z-hz-.004))
    def Wd(x,z): r=arch(x,z); return S['plan'](x)+S['prof'](z)+S['flare']*ss(ra+.10,ra+.012,r)*ss(.20,.34,z)
    def F(p):
        x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; top=S['top'](x)-S['crown']*(y/.8)**2.4; xf=S['xf'](z)-S['bf']*(y/.75)**2.6; xr=S['xr'](z)+S['br']*(y/.75)**2.6
        s=smax(y-Wd(x,z),(x-xf)*.98,S['kf']); s=smax(s,xr-x,S['kr']); s=smax(s,z-top,S['kt']); s=smax(s,S['bot']-z,.03)
        zz=smax(z,.86,.06); zb=S['glass'][0][0][1]-.03; t=zz-zb; wc=S['wc'](x)-S['tum']*t-.2*np.maximum(t,0)**2
        a=(y-wc)*.95; b=(x-S['ws'](zz)+.13*(y/.7)**2.1)*.52; c=(S['rw'](zz)+.10*(y/.7)**2.1-x)*(.55 if S['trunk'] else .80); d=z-S['roof'](x)+.045*(y/.6)**2.2
        q=smax(smax(smax(a,b,S['kc']),c,S['kc']),d,S['kc']*1.2); q=smax(q,.60-z,.05); s=smin(s,q,.035)
        for sg,z0,z1,out,hw in S.get('bump',[]): # separate bumper bars
            xb=(S['xf'](.5) if sg>0 else -S['xr'](.5))+out-.05*(y/.75)**2.6; bb=smax(smax(np.abs(z-(z0+z1)/2)-(z1-z0)/2,x*sg-xb,.03),xb-.17-x*sg,.02); bb=smax(bb,y-hw,.05); s=smin(s,bb,.004)
        w=np.maximum(arch(x,z)-ra,0); hole=np.where(y>S['wy']-.17,arch(x,z)-ra,1.); s=smax(s,-np.maximum(arch(x,z)-ra,(S['wy']-.19)-y),.010)
        mx,mz=S['mir']; my=np.interp(mz,[.9,1.3],[.83,.90])+(.06 if S['name']!='suv' else .09); m=norm((x-mx)/.060,(y-my)/.098,(z-mz)/.066); m=(m-1)*.055; arm=box3(np.stack([x,y,z],-1),(mx+.01,my-.12,mz-.045),(.028,.07,.012),.01); s=smin(s,np.minimum(m,arm),.012)
        if S['rail']: r=np.maximum(np.hypot(y-.585-.0*x,z-S['roof'](x)-.012)-.017,np.abs(x+.55)-1.05); s=smin(s,r,.012)
        return s
    return F,arch
glassy=lambda S,p:np.minimum.reduce([poly(p[...,0],p[...,2],g,.018) for g in S['glass']])
def cls(S,F,arch,p,n):
    """colour, paint, gloss, shade and the height of small things at points of the surface"""
    x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; sh=x.shape; C=np.full(sh+(3,),.80); P=np.ones(sh); G=np.full(sh,.62); A=np.ones(sh); H=np.zeros(sh); sd=n[...,1]*np.sign(p[...,1]+1e-9)>.45; fr=n[...,0]>.30; rr=n[...,0]<-.30; up=n[...,2]>.6
    def put(m,c,g,paint=0.):
        m=np.clip(m,0,1); C[:]=C*(1-m[...,None])+np.array(c)*m[...,None] if np.ndim(c)==1 else C*(1-m[...,None])+c*m[...,None]; P[:]=P*(1-m)+paint*m; G[:]=G*(1-m)+g*m
    e=lambda d,w=.004:np.clip(.5-d/w,0,1)
    def groove(d,m,w=.0042,dep=.0032,dark=.66): k=np.exp(-(d/w)**2)*m; H[:]-=dep*k; A[:]*=1-dark*k
    BL=(.030,.031,.033)
    # belts of plastic
    put(e(z-S['bot']-.055)*(~up),BL,.12)
    if S['clad']: put(e(np.minimum(z-S['clad'],arch(x,z)-S['ra']-.062))*(~up),(.045,.046,.048),.15); H+=0
    for z0,z1 in S['mold']:
        m=box2(z,x,(z0+z1)/2,0,(z1-z0)/2,1.9,.01); m=np.maximum(m,S['ra']+.02-arch(x,z)); H+=.009*e(m,.012)*sd; put(e(m)*sd,BL,.18)
    for q in S.get('bump',[]):
        m=(z>q[1]-.012)&(z<q[2]+.012)&((x*q[0])>np.abs(S['L'][0 if q[0]>0 else 1])-.20); put(m*1.,BL,.20); put(m*e(np.abs(z-(q[1]+q[2])/2)-.010),(.52,.53,.54),.95)
    if S.get('seam'): # the bumper is a part of its own
        for sg in(1,-1): xe=S['ax'][0 if sg>0 else 1]; groove(z-S['seam']-.05*(sg<0),((x-xe)*sg>S['ra']*.9)*1.*(z>.3)*(sg*n[...,0]>-.2))
    # doors, bonnet, boot, flap
    for d in S['doors']: groove(poly(x,z,d,.03),sd*(glassy(S,p)>.012)*1.)
    hx=S['hood']; inh=lambda:y-(.66+.02*(2.-x)); m=np.maximum(inh(),hx-.10-x+.04*(y/.7)**2); m=np.maximum(m,-9); groove(m,((x>hx-.2)&(z>S['top'](x)-.10)&(z<S['top'](x)+.05)&~sd)*1.,.005,.006)
    if S['trunk']: tx=S['trunk']; m=np.maximum(y-.62,x-tx-.03*(y/.7)**2); groove(m,((x<tx+.15)&((z>S['top'](x)-.10)|rr)&~sd&(z>.60))*1.,.005,.006)
    else: m=np.maximum(np.maximum(y-.675,.585+.02-z),z-1.62); groove(m,(rr&(z>.55))*1.,.005,.006)
    fx=S['ax'][1]-.02; groove(np.hypot(x-fx,z-S['hand'][1][1]+.02)-.070,sd*(p[...,1]<0)*1.,.0036,.004,.5)
    # door handles
    for hx_,hz in S['hand']:
        q=box2(x,z,hx_,hz,.075,.018,.012); H+=(.012*e(q,.010)-.006*np.exp(-((x-hx_)/.05)**2-((z-hz+.024)/.012)**2))*sd; A*=1-.45*np.exp(-((x-hx_)/.06)**2-((z-hz+.026)/.012)**2)*sd; put(e(q)*sd,BL,.3,paint=0. if S['name'] in('classic','hatch') else .92)
    # glass with rubber round it
    gl=glassy(S,p); put(e(gl-.016)*sd,(.020,.021,.022),.25); H+=(-.004*e(gl+.002,.006))*sd; put(e(gl)*sd,(.016,.019,.022),1.)
    bz=S['glass'][0]; pil=box2(x,z,(S['glass'][0][-1][0]+S['glass'][1][0][0])/2,1.16,.045,.30,.0); put(e(pil)*sd*(z>bz[0][1]-.005)*(z<bz[-2][1]+.03),(.022,.023,.024),.35)
    wm=(x>-.1)&(z>S['ff'][0][1]-.06)&(n[...,0]>.18)&~sd; ws=poly(y,z,[(-.5,S['ff'][0][1])]+S['ff']+[(-.5,S['ff'][-1][1])],.035); put(e(ws-.022)*wm,(.020,.021,.022),.3); put(e(ws)*wm,(.015,.018,.021),1.)
    rm=(x<-.4)&(z>S['rf'][0][1]-.06)&(n[...,0]<-.18)&~sd; ws=poly(y,z,[(-.5,S['rf'][0][1])]+S['rf']+[(-.5,S['rf'][-1][1])],.035); put(e(ws-.020)*rm,(.020,.021,.022),.3); put(e(ws)*rm,(.015,.018,.021),1.); 
    ln=np.abs(((z-S['rf'][0][1])/.032)%1-.5); put(e((.47-ln)*.032,.004)*(ws<-.03)*rm*.55,(.10,.07,.05),.9)
    # wipers
    for y0,a in((.05,.52),(-.52,.50)): 
        yy=p[...,1]; q=box2(yy,z,y0+a/2-.02,S['ff'][0][1]+.020+.03*np.clip((yy-y0)/a,0,1),a/2,.006,.003); put(e(q)*wm,(.012,.012,.012),.1); H+=.008*e(q,.008)*wm
    # nose
    nose=(x>S['L'][0]-.55)&(z<S['top'](S['L'][0]-.3)+.12)
    def lamp(pt,xl): return np.maximum(poly(y,z,pt,.014),xl-x)
    g=S['grille']; q=poly(y,z,[(-.5,g[0][1])]+g+[(-.5,g[-1][1])],.012); on=e(q)*fr*nose; put(e(q-.010)*fr*nose,(.60,.61,.62),.95) if S['gr']!='h' or S['name']=='modern' else None; H-=.012*e(q+.004,.008)*fr*nose; put(on,(.012,.012,.013),.15); st={'v':.028,'h':.024,'bar':.052}[S['gr']]; u=(y if S['gr']=='v' else z); b=np.abs((u/st)%1-.5)*st; put(e(st*.24-b,.004)*on*e(q+.006),(.055,.056,.058) if S['gr']!='bar' else (.55,.56,.57),.5 if S['gr']!='bar' else .95)
    if S.get('low'): g=S['low']; q=poly(y,z,[(-.6,g[0][1])]+g+[(-.6,g[-1][1])],.02); on=e(q)*fr; H-=.014*e(q+.004,.01)*fr; put(on,(.012,.012,.013),.12); b=np.abs((z/.030)%1-.5)*.030; put(e(.008-b,.004)*on,(.040,.041,.043),.3)
    if S.get('fog'): fy,fz,r=S['fog']; q=np.hypot(y-fy,z-fz)-r; put(e(q-.030)*fr,(.018,.018,.019),.2); H-=.008*e(q-.028,.01)*fr; put(e(q)*fr,(.50,.52,.54),1.); put(e(np.abs(q+.018)-.004)*fr,(.75,.77,.79),1.)
    L=S['lamp']; q=lamp(L,S.get('lampx',S['L'][0]-.42)); vis=(n[...,0]>.05)|(x>S.get('lampx',9)); on=e(q)*vis*nose; groove(q,vis*nose*1.,.0045,.005,.7); cy,cz=np.mean([a[0] for a in L]),np.mean([a[1] for a in L]); rad=min(.066,(max(a[1] for a in L)-min(a[1] for a in L))*.40)
    base=.34+.22*np.sin(y*190)*.5+.10*ss(cz-.05,cz+.05,z); put(on,np.stack([base,base*1.02,base*1.05],-1),1.); put(e(q+.012)*on*.0,(1,1,1),1.)
    for c in((cy-.085,cz),(cy+.085,cz+.0)) if S['name']!='classic' else ((cy,cz),):
        r=np.hypot(y-c[0],(z-c[1])*1.); put(e(r-rad)*on,(.10,.105,.11),1.); put(e(np.abs(r-rad*.80)-.0055)*on,(.82,.84,.86),1.); put(e(r-rad*.42)*on,(.70,.73,.77),1.)
    if S['name']=='classic': b=np.abs((y/.020)%1-.5)*.020; put(e(.0025-b,.003)*on*.35,(.75,.77,.80),1.)
    if S.get('turn'): q=poly(y,z,S['turn'],.008); q=np.maximum(q,S['L'][0]-.40-x); on=e(q)*nose*((n[...,0]>-.1)); groove(q,nose*(n[...,0]>-.1)*1.,.004,.004,.6); put(on,(.62,.23,.035),.95)
    elif S['name'] in('modern','suv'): put(e(poly(y,z,[(L[1][0]-.05,L[1][1]),(L[2][0]+.02,L[2][1]-.03),(L[2][0]-.02,L[2][1]),(L[1][0]-.09,L[1][1]+.03)],.004))*e(lamp(L,S['lampx'])+.012)*vis*nose,(.60,.25,.05),.95)
    pz,rz=S['plate']; 
    for zz,m in((pz-(.0 if S['name']!='classic' else -.02),fr&nose),(rz,rr)):
        q=box2(p[...,1],z,0,zz,.262,.058,.012); H+=.006*e(q,.008)*m; put(e(q-.007)*m,(.03,.03,.032),.3); put(e(q)*m,(.66,.66,.65),.45); put(e(np.abs(q+.010)-.0022)*m,(.06,.06,.06),.4); v=p[...,1]; t=box2(np.abs(((v+.02)/.052)%1-.5)*.052,z,.0,zz,.013,.030,.004); put(e(t)*(np.abs(v+.05)<.17)*m,(.07,.07,.075),.4)
    # tail
    T=S['tail']; q=np.maximum(poly(y,z,T,.014) if T[0][0]>.05 else poly(y,z,[(-.5,T[0][1])]+T+[(-.5,T[-1][1])],.014),x-S.get('tailx',S['L'][1]+.30)); vis=(n[...,0]<-.05)|(x<S.get('tailx',-9)); on=e(q)*vis*(x<-1.2); groove(q,vis*(x<-1.2)*1.,.0045,.005,.7); b=.75+.25*np.sin(z*330)*np.sin(y*330); red=np.stack([.36*b,.012*b,.014*b],-1); put(on,red,.95)
    ts=S['tsp']; 
    if len(ts)>0: put(on*e(np.maximum(ts[0]-y,y-(ts[1] if len(ts)>1 else 9))+.004)*e(np.abs(z-np.mean([a[1] for a in T]))-.030)*(1. if len(ts)<2 else 1.),np.stack([.55*b,.56*b,.56*b],-1) if len(ts)<2 else np.stack([.50*b,.50*b,.50*b],-1),.95)
    if len(ts)>1: put(on*e(ts[1]+.004-y)*e(q+.004),np.stack([.56*b,.20*b,.03*b],-1),.95)
    if S['name']=='ten': put(on*e(y-.30),(.10,.012,.013),.6)
    if S['name']=='suv': put(on*e(np.abs(z-.90)-.022),(.55,.20,.03),.95); put(on*e(np.abs(z-.955)-.020),(.55,.56,.56),.95)
    # mirrors, rails, wells, underside
    mx,mz=S['mir']; far=y>np.interp(mz,[.9,1.3],[.83,.90])-.045; mr=far&(np.abs(x-mx)<.09)&(np.abs(z-mz)<.10); 
    if S['name'] in('classic','hatch'): put(mr*1.,BL,.25)
    put((mr&(n[...,0]<-.75))*1.,(.10,.11,.12),1.)
    if S['rail']: put(((np.abs(y-.585)<.035)&(z>S['roof'](x)+.004)&(np.abs(x+.55)<1.07))*1.,(.05,.05,.052),.4)
    put(((y<S['wy']+.10)&(arch(x,z)<S['ra']+.004))*1.,(.008,.008,.008),.0); put((n[...,2]<-.55)&(z<S['bot']+.12),(.008,.008,.008),0.)
    A*=.50+.50*ss(S['bot']-.05,S['bot']+.42,z)*1.; A*=1-.35*np.exp(-np.maximum(arch(x,z)-S['ra'],0)/.02)*(z<S['ra']+S['hub']+.03)
    if S.get('dark'): pass
    return C,P,G,A,H
def grad2(F,p,e=1.6e-3):
    g=np.empty(p.shape)
    for i in range(3): d=np.zeros(3); d[i]=e; g[...,i]=(F(p+d)-F(p-d))/(2*e)
    return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
def bake(k):
    S=spec(k); F,arch=fields(S); A1=np.zeros((PX,PX,3)); A2=np.zeros((PX,PX,3)); A2[...,1]=.1; A3=np.full((PX,PX,3),.5)
    def view(R,org,du,dv,dr,axes):
        x0,y0,w,h=R; u=(np.arange(w)+.5)/w; v=(np.arange(h)+.5)/h; U,V=np.meshgrid(u,v); p=np.array(org)+U[...,None]*np.array(du)+V[...,None]*np.array(dv); d=np.array(dr,float); t=np.zeros(U.shape); 
        for _ in range(52): t=np.minimum(t+np.maximum(F(p+t[...,None]*d),-.02)*.82,3.)
        q=p+t[...,None]*d; ok=np.abs(F(q))<.012; n=grad2(F,q); C,P,G,A,H=cls(S,F,arch,q,n)
        # small relief: its slope along the picture bends the normal
        su=np.linalg.norm(du)/w; sv=np.linalg.norm(dv)/h; hu=np.gradient(H,axis=1)/su; hv=np.gradient(H,axis=0)/sv; n=n-np.clip(hu,-1.4,1.4)[...,None]*np.array(du)/np.linalg.norm(du)-np.clip(hv,-1.4,1.4)[...,None]*np.array(dv)/np.linalg.norm(dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        # beyond the outline: the nearest seen point, so that the edges do not bleed
        from scipy.ndimage import distance_transform_edt as edt; ix=edt(~ok,return_distances=False,return_indices=True); g=lambda a:a[ix[0],ix[1]]
        s=(slice(y0,y0+h),slice(x0,x0+w)); A1[s]=g(C); A2[s]=np.stack([g(P),g(G),g(A)],-1); nn=g(n); A3[s]=np.stack([nn[...,axes[0]]*.5+.5,nn[...,axes[1]]*.5+.5,np.full(U.shape,.5)],-1)
    lx=LX[1]-LX[0]; view(SIDE,(LX[0],1.25,ZH),(lx,0,0),(0,0,-ZH),(0,-1,0),(0,2)); view(TOP,(LX[0],YT,1.9),(lx,0,0),(0,-YT,0),(0,0,-1),(0,1)); view(FR,(2.6,-YF,ZF),(0,2*YF,0),(0,0,-ZF),(-1,0,0),(1,2)); view(RE,(-2.6,-YF,ZF),(0,2*YF,0),(0,0,-ZF),(1,0,0),(1,2))
    # the wheel, seen from outside
    x0,y0,w,h=WH; U,V=np.meshgrid((np.arange(w)+.5)/w*2-1,(np.arange(h)+.5)/h*2-1); r=np.hypot(U,V)*1.02; a=np.arctan2(V,U); rm=.66 if S['name']!='suv' else .68; e=lambda d,w_=.012:np.clip(.5-d/w_,0,1); C=np.full((h,w,3),.022); G=np.full((h,w),.10); Hh=-.05*np.clip((r-.80)/.2,0,1)**2; mix=lambda m,c,g:(C.__setitem__(slice(None),C*(1-m[...,None])+np.array(c)*m[...,None]),G.__setitem__(slice(None),G*(1-m)+g*m))
    mix(e(np.abs(r-.90)-.004)*.5,(.05,.05,.05),.1); al=(.50,.51,.52)
    if S['rim']=='steel': mix(e(r-rm),(.25,.255,.26),.55); s_=e(np.abs(r-.46)-.035)*e(.24-np.abs(((a/(2*np.pi/12))%1)-.5)*.9,.05); mix(s_,(.015,.015,.016),0.); Hh+=.05*np.cos(np.clip((r-.30)/.36,-1,1)*np.pi)*(r<rm); mix(e(r-.16),(.12,.12,.125),.5)
    else:
        mix(e(r-rm),(.03,.03,.032),.2); n_=5 if S['rim']=='alloy2' else 8; t_=np.abs(((a/(2*np.pi/n_))%1)-.5)*2*np.pi/n_; wd=(.105+.05*r) if n_==5 else (.060+.03*r); sp_=e(t_*r-wd,.016)*(r<rm-.02); mix(sp_,al,.8); Hh+=.03*np.clip(1-t_*r/wd,0,1)*sp_; mix(e(np.abs(r-rm+.035)-.032),al,.85); mix(e(r-.17),al,.8); mix(e(r-.085),(.10,.10,.105),.6)
    for i in range(4 if S['rim']!='alloy2' else 5): b=i*2*np.pi/(4 if S['rim']!='alloy2' else 5)+.4; mix(e(np.hypot(U-.115*np.cos(b),V-.115*np.sin(b))-.018),(.03,.03,.03),.3)
    gx=np.gradient(Hh,axis=1)*w/2*1.0; gy=np.gradient(Hh,axis=0)*h/2; nx,ny=-np.clip(gx,-1,1)*.8,np.clip(gy,-1,1)*.8; s=(slice(y0,y0+h),slice(x0,x0+w)); A1[s]=C; A2[s]=np.stack([np.zeros((h,w)),G,np.clip(1-.5*np.exp(-((r-rm)/.03)**2),0,1)],-1); A3[s]=np.stack([nx*.5+.5,ny*.5+.5,np.full((h,w),.5)],-1)
    np.savez_compressed(W0+f'b{k}.npz',a=(np.clip(A1,0,1)*255).astype('u1') if False else (np.where(A1<=.0031308,A1*12.92,1.055*np.maximum(A1,1e-9)**(1/2.4)-.055).clip(0,1)*255).round().astype('u1'),b=(A2.clip(0,1)*255).round().astype('u1'),c=(A3.clip(0,1)*255).round().astype('u1')); return k
def mesh(k):
    S=spec(k); F,arch=fields(S); out=[]
    for faces in(1900,330):
        m=surf(F,(-2.30,-.21,.10),(2.30,1.06,1.75),.020 if faces>500 else .026,faces=int(faces*2.0),agg=4 if faces>500 else 6,it=4,rx=3 if faces>500 else 0); V,T=m.V,m.T; u=np.unique(T); r=-np.ones(len(V),int); r[u]=np.arange(len(u)); V=V[u]; T=r[T]
        # drop what nobody sees: the floor inside
        c=V[T].mean(1); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ln=np.linalg.norm(fn,axis=1); fn/=ln[:,None]+1e-12; keep=(ln>1e-9)&~((fn[:,2]<-.8)&(c[:,2]<S['bot']+.06)); T=T[keep]; fn=fn[keep]; N=grad(F,V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        # which picture each face takes
        gn=grad(F,V[T].mean(1)); gn/=np.linalg.norm(gn,axis=1)[:,None]+1e-9; a=np.abs(gn)*np.array([1.05,1.12,1.0]); f=np.where((a[:,1]>=a[:,0])&(a[:,1]>=a[:,2]),0,np.where(a[:,2]>=a[:,0],1,np.where(gn[:,0]>0,2,3))); f[(gn[:,2]<-.5)]=np.where(a[(gn[:,2]<-.5),1]>a[(gn[:,2]<-.5),0],0,2)
        P,NN,UV,FC,I=[],[],[],[],[]; b=0
        for q in range(4):
            t=T[f==q]
            if not len(t): continue
            u,i=np.unique(t,return_inverse=True); i=i.reshape(-1,3)
            for sg in(1,-1):
                v=V[u]*[1,sg,1]; n=N[u]*[1,sg,1]; x,y,z=v.T
                if q==0: R=SIDE; uv=np.stack([(x-LX[0])/(LX[1]-LX[0]),1-z/ZH],1)
                if q==1: R=TOP; uv=np.stack([(x-LX[0])/(LX[1]-LX[0]),1-np.abs(y)/YT],1)
                if q==2: R=FR; uv=np.stack([(y+YF)/(2*YF),1-z/ZF],1)
                if q==3: R=RE; uv=np.stack([(y+YF)/(2*YF),1-z/ZF],1)
                uv=(np.array(R[:2])+uv.clip(.003,.997)*np.array(R[2:]))/PX; P.append(v); NN.append(n); UV.append(uv); FC.append(np.full(len(v),q*2+(sg<0))); I.append((i if sg>0 else i[:,::-1])+b); b+=len(v)
        P=np.vstack(P); NN=np.vstack(NN); UV=np.vstack(UV); FC=np.concatenate(FC); I=np.vstack(I)
        # wheels
        R_=S['hub']; sN=20 if faces>500 else 10
        for ax in S['ax']:
            for sg in(1,-1):
                a=np.arange(sN)/sN*2*np.pi; yo=S['plan'](ax)-.022; yi=yo-.19; c,s_=np.cos(a),np.sin(a); x0,y0,w,h=WH
                rg=[(R_*.965,yo),(R_,yo-.022),(R_,yi)]; uvw=[.965,1.,.97]
                v=np.vstack([[ax,sg*(yo-.028),R_]]+[np.stack([ax+c*r_,np.full(sN,sg*yy),R_+s_*r_],1) for r_,yy in rg[:1]]); uv=np.vstack([[.5,.5]]+[np.stack([.5+c*sg*0+c*.5*q_/1.02,.5-s_*.5*q_/1.02],1) for q_ in uvw[:1]]); P=np.vstack([P,v]); NN=np.vstack([NN,np.tile([0,sg,0],(len(v),1))]); UV=np.vstack([UV,(np.array([x0,y0])+uv*[w,h])/PX]); FC=np.concatenate([FC,np.full(len(v),8+(sg<0))]); j=np.arange(sN); t=np.stack([np.zeros(sN,int),1+j,1+(j+1)%sN],1); I=np.vstack([I,(t if sg<0 else t[:,::-1])+b]); b+=len(v)
                v=np.vstack([np.stack([ax+c*r_,np.full(sN,sg*yy),R_+s_*r_],1) for r_,yy in rg]); n=np.vstack([np.stack([c,np.full(sN,sg*.5 if q_==0 else 0),s_],1) for q_ in range(3)]); uv=np.tile([(x0+w*.5)/PX,(y0+h*.012+2)/PX],(3*sN,1)); P=np.vstack([P,v]); NN=np.vstack([NN,n]); UV=np.vstack([UV,uv]); FC=np.concatenate([FC,np.full(3*sN,10+(sg<0))]); t=np.vstack([np.vstack([np.stack([q_*sN+j,q_*sN+(j+1)%sN,(q_+1)*sN+j],1),np.stack([q_*sN+(j+1)%sN,(q_+1)*sN+(j+1)%sN,(q_+1)*sN+j],1)]) for q_ in range(2)]); I=np.vstack([I,t+b]); b+=3*sN
        out.append((P,NN,UV,FC,I)); 
    return S['name'],S['L'],float(S['plan'](0.)),out
def pack():
    """all cars in one: city/cars.json (two levels each) and three pictures with a layer per car; small pictures for phones"""
    import pickle,glob; from PIL import Image; B={}; [B.update(pickle.load(open(f,'rb'))) for f in sorted(glob.glob(W0+'mesh_*.pkl'))]; b=bytearray(); H=[]
    for k in range(5):
        name,L,hw,lod=B[k]; h=dict(n=name,l=[round(max(L[0],-L[1]),3),round(hw,3)],g=[])
        for P,N,UV,FC,I in lod:
            q=np.zeros((len(P),16),'u1'); p=np.stack([P[:,0],P[:,2],-P[:,1]],1); q[:,:6]=np.round(p*12000).astype('<i2').view('u1').reshape(-1,6); n=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9); q[:,6:9]=np.round(np.stack([n[:,0],n[:,2],-n[:,1]],1)*127).astype('i1').view('u1'); q[:,9]=FC; q[:,12:16]=np.round(np.stack([UV[:,0],1-UV[:,1]],1).clip(0,1)*65535).astype('<u2').view('u1').reshape(-1,4)
            A,inv=np.unique(q,axis=0,return_inverse=True); T=inv.ravel()[I]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; u,f=np.unique(T.ravel(),return_index=True); o=u[np.argsort(f)]; r=np.empty(len(A),int); r[o]=np.arange(len(o)); A=A[o]; T=r[T]
            while len(b)%4: b.append(0)
            h['g'].append([len(b),len(A),len(T)]); b+=A.tobytes()+T.astype('<u2').tobytes()
        H.append(h); print(name,h['l'],h['g'])
    json.dump(dict(m=H,b=base64.b64encode(bytes(b)).decode()),open(OUT+'cars.json','w'))
    Z=[np.load(W0+f'b{k}.npz') for k in range(5)]; col=np.vstack([(np.where(True,z['a'],0)) for z in Z]).astype(float)/255; lin=np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4); m=np.vstack([z['b'] for z in Z]); lin=np.maximum(lin-.80*m[...,0:1]/255.,0)*m[...,2:3]/255.; col=np.where(lin<=.0031308,lin*12.92,1.055*np.maximum(lin,1e-9)**(1/2.4)-.055)
    m=m.copy(); m[...,0]=(m[...,0].astype(float)*m[...,2]/255).round(); m[...,2]=0; n=np.vstack([z['c'] for z in Z])
    for f,a,q in(('cars_c',(col*255).round().astype('u1'),84),('cars_n',n,88),('cars_m',m,80)):
        im=Image.fromarray(a); im.save(OUT+f+'.webp',quality=q,method=6); im.resize((512,2560),Image.LANCZOS).save(OUT+f+'_s.webp',quality=q-2,method=6)
    for f in('cars.json','cars_c.webp','cars_n.webp','cars_m.webp','cars_c_s.webp','cars_n_s.webp','cars_m_s.webp'): print(f,os.path.getsize(OUT+f)//1024,'KB')
if __name__=='__main__':
    if 'pack' in sys.argv: pack(); sys.exit()
    ks=[int(a) for a in sys.argv[1:] if a.isdigit()] or list(range(5))
    with Pool(4) as p: A=p.map_async(bake,ks); B=p.map(mesh,ks,chunksize=1); A.get()
    import pickle; [pickle.dump({k:b},open(W0+f'mesh_{k}.pkl','wb')) for k,b in zip(ks,B)]; print([(b[0],len(b[3][0][4]),len(b[3][1][4])) for b in B])
