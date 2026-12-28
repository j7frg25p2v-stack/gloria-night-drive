"""Facade tiles for the city, drawn as height maps with materials: colour (wall is grey, tinted per house), mask r = tintable wall, g = glass, b = height for shading; normals come from the height."""
import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
N=512; SS=2; W=N*SS; r=np.random.default_rng(5)
def fbm(f,o=5,s=0,ax=1.):
    q=np.random.default_rng(s); a=np.zeros((W,W))
    for i in range(o): n=int(f*2**i); k=q.random((max(2,int(n*ax)),max(2,n))); k=np.pad(k,((0,1),(0,1)),'wrap'); a+=np.asarray(Image.fromarray(k.astype(np.float32)).resize((W,W),Image.BICUBIC))/2**i
    a-=a.min(); return a/a.max()
class T:
    def __init__(s,w,h,seed=0): s.w,s.h=w,h; s.x,s.y=np.meshgrid((np.arange(W)+.5)/W*w,h-(np.arange(W)+.5)/W*h); s.c=np.full((W,W,3),.62); s.m=np.ones((W,W)); s.g=np.zeros((W,W)); s.z=np.zeros((W,W)); s.sd=seed
    def box(s,x0,y0,x1,y1): return (s.x>=x0)&(s.x<=x1)&(s.y>=y0)&(s.y<=y1)
    def put(s,k,c=None,z=None,add=False,m=None,g=None):
        if c is not None: s.c[k]=c if np.ndim(c)<2 else c[k]
        if z is not None: s.z[k]=s.z[k]+z if add else z
        if m is not None: s.m[k]=m
        if g is not None: s.g[k]=g
    def brick(s,k,bw=.25,bh=.075,j=.010,var=.16,mort=(.60,.58,.54),base=.60):
        row=np.floor(s.y/bh).astype(int); xo=s.x+(row%2)*bw/2; n=round(s.w/bw); col=np.floor(xo/(s.w/n)).astype(int)%n; fx=(xo%(s.w/n)); fy=s.y%bh; mo=(fx<j)|(fy<j); h=np.sin(row*127.1+col*311.7+s.sd)*43758.5453; h-=np.floor(h); v=base*(1+(h-.5)*var*2)*(.92+.16*fbm(40,3,s.sd+1)); c=np.repeat(v[...,None],3,2); c[mo]=mort; s.put(k,c); s.m[k]=np.where(mo,.25,1)[k]; s.z[k]+=np.where(mo,-.006,(h-.5)*.002)[k]
    def plaster(s,k,base=.68,rough=.05): v=base*(1-rough+2*rough*fbm(6,6,s.sd+3))*(1-.10*fbm(3,4,s.sd+4,.3)); s.put(k,np.repeat(v[...,None],3,2),m=1); s.z[k]+=(.0018*fbm(90,2,s.sd+5))[k]
    def ash(s,k,h=.62,base=.86,j=.016,vj=1.5,var=.035,col=(1.,.985,.94)): # smooth stone courses
        row=np.floor(s.y/h).astype(int); xo=s.x+(row%2)*vj/2; n=max(1,round(s.w/vj)); w=s.w/n; c_=np.floor(xo/w).astype(int)%n; q=np.sin(row*127.1+c_*311.7+s.sd)*43758.5; q-=np.floor(q); v=base*(1+(q-.5)*2*var)*(.96+.08*fbm(20,4,s.sd+2)); hj=(s.y%h)<j; vv=((xo%w)<j*.7); c=v[...,None]*np.array(col); s.put(k,c,m=0); s.z[k]+=np.where(hj,-.03,np.where(vv,-.012,0))[k]; s.c[k&hj]*=.80
    def arc(s,cx,cy,r0,r1): d=np.hypot(s.x-cx,s.y-cy); return (d<=r1)&(d>=r0)&(s.y>=cy)
    def awin(s,cx,y0,w,h,trim=.26,d=.45,col=(.90,.885,.84),orn=True,colm=True,glass=(.075,.085,.10)): # tall round-headed window with an ornamented arch on little columns
        r=w/2; ys=y0+h-r
        if trim: k=s.arc(cx,ys,r,r+trim*1.9); s.put(k,col,z=.10,add=True); k=s.arc(cx,ys,r+trim*.9,r+trim*1.35); s.put(k,(.78,.76,.70),z=-.05,add=True)
        if trim and orn: a=np.arctan2(s.y-ys,s.x-cx); k=s.arc(cx,ys,r+trim*.95,r+trim*1.85)&(np.sin(a*26)>.1); s.put(k,z=.04,add=True); s.c[k]*=1.05
        if colm and trim:
            for q in(-1,1): x=cx+q*(r+trim*.55); k=(np.abs(s.x-x)<trim*.36)&(s.y>y0)&(s.y<ys); s.put(k,col,z=.12); s.c[k]*=(.80+.24*np.cos((s.x-x)/(trim*.36)*1.3))[k][:,None]; k=(np.abs(s.x-x)<trim*.60)&(s.y>ys-trim*.75)&(s.y<ys); s.put(k,col,z=.17)
        k=((np.abs(s.x-cx)<r)&(s.y>y0)&(s.y<=ys))|s.arc(cx,ys,0,r); s.put(k,(.20,.20,.20),z=-d); k2=((np.abs(s.x-cx)<r*.90)&(s.y>y0+.12)&(s.y<=ys))|s.arc(cx,ys,0,r*.90); s.put(k2,glass,z=-d-.03,g=1 if glass[0]>.05 else 0); 
        if glass[0]>.05: b=k2&((np.abs(s.x-cx)<.035)|((s.y%.62)<.045)); s.put(b,(.16,.16,.16),z=-d,g=0)
        s.put((np.abs(s.x-cx)<r+trim*1.2)&(s.y>y0-.22)&(s.y<=y0),col,z=.14)
    def band(s,y,h,d=.12,dent=0,col=(.90,.885,.84)):
        s.put(s.box(-1,y,99,y+h),col,z=d); s.c[s.box(-1,y,99,y+h*.12)]*=.8
        if dent: k=s.box(-1,y-dent*.9,99,y)&((s.x%dent)<dent*.55); s.put(k,col,z=d*.8)
    def window(s,x0,y0,x1,y1,d=.12,fr=(.80,.80,.78),leaf=2,tr=True,fw=.055,curt=.5,arch=0,wood=False):
        cx=(x0+x1)/2; w=x1-x0; k=s.box(x0,y0,x1,y1)
        if arch: k|=(((s.x-cx)/(w/2))**2+((s.y-y1)/arch)**2<=1)&(s.y>=y1)
        s.put(k,fr,z=-d,m=0,g=0); top=y1+arch; bars=[x0+w*i/leaf for i in range(leaf+1)]; gl=k.copy()
        for i,b in enumerate(bars): gl&=~(np.abs(s.x-b)<(fw if 0<i<leaf else fw*1.2))
        gl&=(s.y>y0+fw)&(s.y<top-fw*(1 if not arch else .6))
        if tr: gl&=~(np.abs(s.y-(y0+(y1-y0)*.70))<fw*.7)
        if arch: gl&=(((s.x-cx)/(w/2-fw*1.2))**2+((s.y-y1)/(arch-fw))**2<=1)|(s.y<y1)
        s.put(gl,(.10,.115,.13),z=-d-.03,g=1); 
        if curt>0: cu=gl&((np.abs(s.x-cx)>w*(.5-.34*curt)))&(s.y>y0+fw); f=.5+.5*np.sin(s.x*95+2*np.sin(s.y*3)); v=.34+.16*f; c=np.stack([v*1.02,v*.98,v*.90],-1); s.put(cu,c,g=.72)
        s.put(s.box(x0-.05,y0-.05,x1+.05,y0),(.66,.66,.65),z=.05,m=.1); return k
    def done(s,streak=.25):
        dirt=fbm(5,5,s.sd+9,.12); low=np.clip(1-s.y/.9,0,1); s.c*=(1-streak*.45*dirt*(1-s.g))[...,None]; ao=np.clip(1+(s.z-gaussian_filter(s.z,14*SS/2,mode='wrap'))*5.5,.34,1.06)*np.clip(1+(s.z-gaussian_filter(s.z,44*SS/2,mode='wrap'))*2.4,.5,1.05); sh=np.zeros_like(s.z)
        for i in range(1,30): q=i*SS*1.2; sh=np.maximum(sh,np.roll(s.z,(int(q*.9),int(q*.5)),(0,1))-s.z-q*s.w/W*.95)
        sh=1-.42*np.clip(gaussian_filter(sh,1.5)*22,0,1); s.c*=(ao*sh)[...,None]; gy,gx=np.gradient(gaussian_filter(s.z,.8,mode='wrap')); px=s.w/W; n=np.stack([-gx/px,gy/(s.h/W),np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); d=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((N,N),Image.LANCZOS)); return d(s.c),d(np.stack([s.m,s.g,np.clip(.5+s.z*2,0,1)],-1)),d(n*.5+.5)
A=[]
white=(.80,.79,.76)
def cornice(t,y,h=.22,d=.10): t.put(t.box(0,y,t.w,y+h),z=d,add=True); t.put(t.box(0,y+h*.55,t.w,y+h),z=d*.6,add=True)
# 0 old red brick, two floors, arched window with brick trim
t=T(2.6,3.7,1); al=t.box(-1,-1,9,9); t.brick(al); t.put(t.box(.62,.72,1.98,2.78)|((((t.x-1.3)/.68)**2+((t.y-2.7)/.42)**2<=1)&(t.y>2.7)),z=.05,add=True); t.window(.78,.85,1.82,2.55,arch=.30,d=.16); [t.put(t.box(a,0,b,3.7),z=.05,add=True) for a,b in((0,.20),(2.40,2.6))]; t.put(t.box(0,3.36,2.6,3.7)&((t.x%.26)<.13),z=.05,add=True); t.put(t.box(0,3.52,2.6,3.7),z=.09,add=True); A.append(t.done(.35))
# 1 old plaster, white trim, pilaster, keystone
t=T(2.8,3.9,2); al=t.box(-1,-1,9,9); t.plaster(al); k=t.box(.70,.62,2.10,3.02); t.put(k,white,z=.05,m=.12); t.put(t.box(.60,3.02,2.20,3.20),white,z=.12,m=.1); t.put((np.abs(t.x-1.4)<.86)&(t.y>3.20)&(t.y<3.20+.34*(1-np.abs(t.x-1.4)/.86)),white,z=.07,m=.12); t.window(.88,.80,1.92,2.84,d=.10); [t.put(t.box(a,.10,b,3.55),white,z=.06,m=.14) for a,b in((0,.17),(2.63,2.8))]; t.put(t.box(0,3.55,2.8,3.70),white,z=.07,m=.12); t.put(t.box(0,3.70,2.8,3.9),white,z=.13,m=.12); A.append(t.done(.40))
# 2 stalin-era plaster
t=T(3.0,3.4,3); al=t.box(-1,-1,9,9); t.plaster(al,.70,.03); k=t.box(.62,.70,2.38,2.80); t.put(k,z=.04,add=True); t.put(k,(.76,.75,.72),m=.25); t.window(.76,.84,2.24,2.62,leaf=3,d=.12); t.put(t.box(0,3.22,3.0,3.4),(.74,.73,.70),z=.06,m=.25); A.append(t.done(.35))
# 3 five-storey silicate brick
t=T(3.0,2.8,4); al=t.box(-1,-1,9,9); t.brick(al,var=.09,base=.74,mort=(.62,.61,.58)); t.window(.72,.85,2.28,2.30,leaf=3,d=.12,fr=(.78,.78,.76)); A.append(t.done(.30))
# 4 five-storey, balcony glazed or open
t=T(3.0,2.8,5); al=t.box(-1,-1,9,9); t.brick(al,var=.09,base=.74,mort=(.62,.61,.58)); t.put(t.box(.25,.10,2.75,2.72),(.30,.30,.30),z=-.10,m=0); t.window(.45,.95,2.55,2.62,leaf=5,d=-.55,tr=True,fr=(.84,.84,.83),fw=.045,curt=.7); t.put(t.box(.25,.05,2.75,.98),(.60,.63,.66),z=.60,m=.45); rib=(t.x%.10<.05)&t.box(.25,.12,2.75,.94); t.put(rib,z=.012,add=True); t.put(t.box(.20,-.02,2.80,.10),(.55,.54,.52),z=.66,m=0); A.append(t.done(.35))
# 5 nine-storey panels
t=T(3.2,2.8,6); al=t.box(-1,-1,9,9); t.plaster(al,.74,.03); peb=fbm(150,2,71); t.c*=(.90+.20*peb)[...,None]; t.window(.75,.82,2.45,2.28,leaf=3,d=.10,fr=(.80,.80,.79)); sm=(t.x<.022)|(t.x>3.178)|(t.y<.022)|(t.y>2.778); t.put(sm,(.40,.39,.37),z=-.02,m=0); A.append(t.done(.45))
# 6 nine-storey loggia
t=T(3.2,2.8,7); al=t.box(-1,-1,9,9); t.plaster(al,.74,.03); t.put(t.box(.18,.10,3.02,2.66),(.24,.24,.25),z=-.45,m=0); t.window(.22,1.0,2.98,2.62,leaf=6,d=.02,fr=(.83,.83,.82),fw=.042,curt=.6); t.put(t.box(.18,.10,3.02,1.02),(.66,.67,.66),z=.02,m=.6); sm=(t.x<.022)|(t.x>3.178)|(t.y<.022)|(t.y>2.778); t.put(sm,(.40,.39,.37),z=-.02,m=0); A.append(t.done(.45))
# 7 private house, carved wooden trim
t=T(3.0,3.0,8); al=t.box(-1,-1,9,9); t.brick(al,var=.14,base=.62); bl=(.74,.78,.80); k=t.box(.74,.62,2.26,2.34); t.put(k,bl,z=.035,m=0); t.put(t.box(.64,2.34,2.36,2.46),bl,z=.09,m=0); sc=(np.abs(t.x-1.5)<.76)&(t.y>2.46)&(t.y<2.46+.20*(1-np.abs(t.x-1.5)/.76)+.035*np.abs(np.sin(t.x*16))); t.put(sc,bl,z=.045,m=0); t.put(t.box(.70,.52,2.30,.62)&(np.abs(np.sin(t.x*14))>.25),bl,z=.05,m=0); t.window(.90,.76,2.10,2.20,leaf=2,d=.03,fr=(.82,.83,.82),curt=.8); A.append(t.done(.35))
# 8 private house, plastered, plastic window
t=T(3.0,3.0,9); al=t.box(-1,-1,9,9); t.plaster(al,.72,.04); t.window(.80,.80,2.20,2.15,leaf=2,tr=False,d=.09,fr=(.88,.88,.88),curt=.75); t.put(t.box(0,0,3,.38),(.46,.44,.42),z=.03,m=.2); A.append(t.done(.30))
# 9 shop front
t=T(4.0,3.6,10); al=t.box(-1,-1,9,9); t.plaster(al,.66,.03); t.window(.22,.42,2.62,2.62,leaf=2,tr=False,d=.10,fr=(.30,.31,.33),fw=.05,curt=0); t.window(2.80,.06,3.78,2.62,leaf=1,tr=False,d=.14,fr=(.30,.31,.33),fw=.07,curt=0); t.put(t.box(.10,2.74,3.9,3.34),(.62,.62,.62),z=.13,m=1); t.put(t.box(0,3.42,4,3.6),z=.08,add=True); 
for i in range(3): y=.62+.55*i; q=t.box(.32,y,2.52,y+.34)&(t.g>.5); c=np.stack([fbm(24,2,90+i,.4),fbm(24,2,94+i,.4),fbm(24,2,98+i,.4)],-1); c=(c.mean(-1,keepdims=True)*.72+c*.28)*.36+.07; t.put(q,c,g=.6)
A.append(t.done(.25))
# 10 blank wall: brick
t=T(3.0,3.0,11); al=t.box(-1,-1,9,9); t.brick(al,var=.20,base=.60); A.append(t.done(.6))
# 11 garage and shed: steel gate in a brick wall
t=T(3.2,2.6,12); al=t.box(-1,-1,9,9); t.brick(al,var=.16,base=.62); k=t.box(.30,.02,2.90,2.20); v=.42+.10*fbm(8,5,44); c=np.stack([v*.72,v*.86,v*.80],-1); t.put(k,c,z=-.05,m=.35); t.put(k&((np.abs(t.x-1.6)<.012)|((t.x%.43)<.02)|(np.abs(t.y-1.15)<.018)),(.24,.26,.26),z=-.03,m=0); A.append(t.done(.7))
ALL=lambda t:t.box(-9,-9,99,99)
def cathedral(w,h,sd): t=T(w,h,sd); t.ash(ALL(t)); return t
# 12 cathedral, upper tier: tall window, 13 lower tier: small window
t=cathedral(5.6,14.,20); t.band(12.6,.5,.16,.36); t.band(13.3,.7,.26,.5); t.band(0,.35,.14); t.awin(2.8,3.0,1.35,6.4,.34); [t.put(t.box(a,.35,b,12.3),z=.10,add=True) for a,b in((0,.55),(5.05,5.6))]; 
k=t.box(0,10.6,5.6,12.6); a=(t.x%.8)-.4; t.put(k&(np.hypot(a,t.y-11.7)<.30)&(t.y>11.7),z=-.10,add=True); t.put(k&(np.abs(a)<.30)&(t.y>11.0)&(t.y<=11.7),z=-.10,add=True); A.append(t.done(.18))
t=cathedral(5.6,9.,21); t.band(8.2,.8,.22,.42); t.awin(2.8,2.6,1.05,3.7,.28); t.band(1.6,.25,.08); A.append(t.done(.20))
# 14 blind arcade under the cornice
t=cathedral(3.2,3.2,22); a=(t.x%.8)-.4; t.put((np.abs(a)<.27)&(t.y>.5)&(t.y<1.5),(.66,.64,.58),z=-.16); t.put((np.hypot(a,t.y-1.5)<.27)&(t.y>=1.5),(.66,.64,.58),z=-.16); t.band(2.2,.35,.12,.27); t.band(2.75,.45,.22); A.append(t.done(.15))
# 15 great drum: window between twin columns
t=cathedral(3.4,9.5,23); t.awin(1.7,1.1,1.20,6.2,.36,d=.6); 
for q in(.16,3.24): k=np.abs(t.x-q)<.16; t.put(k&(t.y>.9)&(t.y<5.9),(.92,.905,.86),z=.20)
t.band(0,.9,.18); t.band(8.7,.8,.24,.34); A.append(t.done(.15))
# 16 belfry: open dark arch
t=cathedral(4.2,8.6,24); t.awin(2.1,.9,1.95,6.0,.42,d=1.2,glass=(.02,.02,.025)); t.band(0,.75,.18); t.band(7.8,.8,.24,.42); A.append(t.done(.15))
# 17 small gallery under the great dome
t=cathedral(1.9,4.6,25); t.awin(.95,.7,.86,2.9,.22,d=.35,orn=False,glass=(.05,.05,.055)); t.band(0,.4,.16); t.band(3.95,.65,.22,.24); A.append(t.done(.15))
# 18 carved ring of the great arches: u along the arc, v across
t=T(2.,2.,26); t.ash(ALL(t),h=2.1,vj=.5); a=(t.x%.5)-.25; t.put((np.hypot(a,t.y-1.0)<.17),z=.07,add=True); t.put((np.hypot(a,t.y-1.0)<.08),z=-.08,add=True); [t.put(t.box(0,b,2,b+.14)&((t.x%.2)<.12),z=.06,add=True) for b in(.38,1.52)]; [t.put(t.box(0,b,2,b+.12),z=.12,add=True) for b in(0,.22,1.72,1.88)]; A.append(t.done(.1))
# 19 museum ground floor: turquoise rustic with a plain window, 20 upper floor: arched window, white trim
def rust(t,h=.42): j=(t.y%h)<.05; t.z[j]-=.05; t.c[j]*=.78
W_=(.90,.90,.90)
t=T(2.9,4.3,27); t.plaster(ALL(t),.66,.02); rust(t); k=t.box(.72,.78,2.18,3.12); t.put(k,W_,z=.06,m=0); t.put(t.box(.62,3.12,2.28,3.30),W_,z=.12,m=0); t.window(.90,.96,2.0,2.98,d=.10,fr=(.62,.55,.46),curt=.3); t.put(t.box(0,3.92,2.9,4.3),W_,z=.14,m=0); t.put(t.box(0,3.80,2.9,3.92),W_,z=.08,m=0); A.append(t.done(.15))
t=T(2.9,5.2,28); t.plaster(ALL(t),.70,.02); k=t.box(.66,.80,2.24,3.0)|t.arc(1.45,3.0,0,.79); t.put(k,W_,z=.07,m=0); t.window(.84,.96,2.06,2.95,arch=.60,d=.10,fr=(.62,.55,.46),curt=.35); [t.put(t.box(a,.30,b,4.35)&((t.y%.42)>.05),W_,z=.07,m=0) for a,b in((0,.30),(2.60,2.9))]; t.put(t.box(0,0,2.9,.30),W_,z=.10,m=0); t.put(t.box(0,4.35,2.9,4.55),W_,z=.08,m=0); t.put(t.box(0,4.62,2.9,4.80)&((t.x%.29)<.16),W_,z=.12,m=0); t.put(t.box(0,4.80,2.9,5.2),W_,z=.20,m=0); A.append(t.done(.15))
# 21 granite plinth, 22 plain stone
t=T(3.,2.7,29); t.ash(ALL(t),h=.68,base=.47,j=.03,vj=1.0,var=.12,col=(1.,.98,.95)); A.append(t.done(.3)); t=cathedral(4.,4.,30); A.append(t.done(.18))
# 23 portal: nested arches, door, mosaic
t=cathedral(11.,13.,31); cx=5.5
for i,(r0,d,c) in enumerate(((4.6,.10,.90),(4.0,-.02,.82),(3.5,-.14,.90),(3.0,-.28,.80),(2.5,-.42,.90))): k=((np.abs(t.x-cx)<r0)&(t.y<6.2))|t.arc(cx,6.2,0,r0); t.put(k,(c,c*.985,c*.94),z=d); a=np.arctan2(t.y-6.2,t.x-cx); k2=t.arc(cx,6.2,r0-.42,r0-.12)&(np.sin(a*(r0*9))>0); t.put(k2,z=.05,add=True)
t.put(((np.abs(t.x-cx)<1.9)&(t.y<6.0)),(.16,.09,.06),z=-.6); t.put((np.abs(t.x-cx)<.05)&(t.y<6.0),(.06,.04,.03)); t.put(t.arc(cx,6.2,0,1.9),(.62,.46,.14),z=-.55); t.put(t.arc(cx,6.2,0,1.9)&(np.hypot((t.x-cx)*1.5,t.y-7.0)<.8),(.16,.22,.38)); t.put(np.hypot(t.x-cx,t.y-7.35)<.30,(.50,.36,.24)); t.band(11.6,.5,.16,.4); t.band(12.3,.7,.26); A.append(t.done(.15))
# 24 three tall windows, small arch pair below
t=cathedral(10.,14.,32); [t.awin(5+q,4.4,1.25,h_,.30) for q,h_ in((-2.1,5.6),(0,7.2),(2.1,5.6))]; t.band(3.2,.5,.16,.36); t.band(13.2,.8,.26,.5); t.band(0,.3,.12); [t.put(t.box(a,.3,b,13.),z=.12,add=True) for a,b in((0,.7),(9.3,10.))]; A.append(t.done(.18))
# 25 Cossack house: painted boards, shutters open
t=T(3.,3.,33); t.plaster(ALL(t),.72,.02); j=(t.y%.17)<.018; t.z[j]-=.02; t.c[j]*=.62; k=t.box(.86,.74,2.14,2.26); t.put(k,(.86,.88,.88),z=.05,m=0); t.window(.98,.84,2.02,2.16,d=.0,fr=(.86,.88,.88),curt=.85)
for a,b in((.24,.84),(2.16,2.76)): t.put(t.box(a,.78,b,2.22),(.24,.42,.50),z=.07,m=0); t.put(t.box(a+.08,.90,b-.08,1.42)|t.box(a+.08,1.54,b-.08,2.12),(.20,.36,.43),z=.04,m=0)
t.put(t.box(.78,2.26,2.22,2.44),(.86,.88,.88),z=.10,m=0); A.append(t.done(.35))
# 26 white silicate brick with a plain window
t=T(3.,3.,34); t.brick(ALL(t),var=.06,base=.80,mort=(.66,.65,.62)); t.window(.80,.82,2.20,2.20,leaf=2,d=.10,fr=(.70,.66,.58),curt=.75); A.append(t.done(.30))
o='/home/user/gloria-y33/page/city/'
for i,n in enumerate(('fac_c','fac_m','fac_n')): a=np.vstack([q[i] for q in A]); Image.fromarray(a).save(o+n+'.webp',quality=86 if i==0 else 82,method=6)
s=Image.new('RGB',(7*300,4*300)); [s.paste(Image.fromarray(q[0]).resize((296,296)),(i%7*300,i//7*300)) for i,q in enumerate(A)]; s.save('/tmp/claude-0/s/013309093350/scratchpad/city/fac.jpg',quality=90)
import os; print(len(A),[os.path.getsize(o+n+'.webp')//1024 for n in('fac_c','fac_m','fac_n')],'KB')
