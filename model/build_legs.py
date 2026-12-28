"""Legs of the driver as one mesh with ready poses: gas, brake, clutch, each at rest and pressed. The page mixes them by how far a pedal is pressed (morph targets)."""
import json,base64,numpy as np,build_driver as D
from build_driver import *
V,F,G,bones,J,W=load(); O,sh=body(V,F,G,bones,J,W)
D0=np.array([-.175,-.36,-.101]); UP=.050
# the exact shift of the body to the eye point
import io,contextlib
k=.955; HEEL=np.array([-.045,-.083]); BALL=np.array([.140,-.088]); R2=lambda t:np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
rad=np.deg2rad
def by_heel(x,z,t): a=np.array([x,z])-R2(rad(t))@HEEL; return a,a+R2(rad(t))@BALL
def by_ball(x,z,t): a=np.array([x,z])-R2(rad(t))@BALL; return a,np.array([x,z])
YG,YB,YC,YL_=-.505,-.375,-.245,-.195
def gas(t): return by_heel(.672,.333,t)
def ped(q): return by_ball(.790+.058*q,.462-.032*q,46-7*q)
A3=lambda a,y:[a[0],y,a[1]]
g0,cg0=gas(43); g1,cg1=gas(27); b0,cb0=ped(0); b1,cb1=ped(1); r0,_=by_heel(.700,.333,44)
R_g0=(A3(g0,YG+.004),43,-7,.30); R_g1=(A3(g1,YG+.004),27,-7,.30); R_b0=(A3(b0,YB-.012),46,-3,.16); R_b1=(A3(b1,YB-.012),39,-3,.13)
mid=(np.array(R_g0[0])+np.array(R_b0[0]))/2+[-.030,0,.030]; R_l=(mid.tolist(),50,-6,.26)
L_r=(A3(r0,YL_),44,7,.22); L_c0=(A3(b0,YC+.008),46,3,.20); L_c1=(A3(b1,YC+.008),39,3,.16); L_b0=(A3(b0,YB+.016),46,4,.10); L_b1=(A3(b1,YB+.016),39,4,.08)
P0=lambda R,L:body(V,F,G,bones,J,W,dict(R=R,L=L,d=D0,up=UP))
base=P0(R_g0,L_r); poses=dict(g1=P0(R_g1,L_r),b0=P0(R_b0,L_r),b1=P0(R_b1,L_r),li=P0(R_l,L_r),c0=P0(R_g0,L_c0),c1=P0(R_g0,L_c1),lb0=P0(R_g0,L_b0),lb1=P0(R_g0,L_b1))
# the same faces as in body()
hw=np.zeros((len(V),6)); grp={0:('head','jaw','neck03','eye','oculi','orbic','oris','risor','levator','temporal','special','tongue'),1:('neck01','neck02'),2:('spine','clavicle','shoulder','upperarm','breast'),3:('root','pelvis','upperleg','lowerleg'),4:('foot','toe'),5:('lowerarm','wrist','meta','finger')}
for b,l in W.items():
    for q,n in grp.items():
        if b.startswith(n):
            l=np.array(l,float).reshape(-1,2)
            if len(l): hw[l[:,0].astype(int),q]+=l[:,1]
            break
lab=hw.argmax(1); fl=np.array([np.bincount(lab[q],minlength=6).argmax() for q in F]); gb=np.array([g=='body' for g in G]); Q=np.array([(list(q)+[q[-1]])[:4] for q in F])
def relax(p,f_,n,l=.5):
    e4=np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]); se,cn=np.unique(np.sort(e4,1),axis=0,return_counts=True); E=se[se[:,0]!=se[:,1]]; c=np.bincount(E.ravel(),minlength=len(p)); bd=np.zeros(len(p),bool); bd[se[cn==1].ravel()]=True
    for _ in range(n): a=np.zeros_like(p); np.add.at(a,E[:,0],p[E[:,1]]); np.add.at(a,E[:,1],p[E[:,0]]); q=p+l*(a/np.maximum(c,1)[:,None]-p); p=np.where(bd[:,None],p,q)
    return p
def folds(p,sc,seed):
    r=np.random.default_rng(seed); h=np.zeros(len(p))
    for i in range(7): d_=unit(r.normal(size=3)*[1,.6,1.4]); a=p@d_*sc*r.uniform(.7,1.8)+1.3*np.sin(p@unit(r.normal(size=3))*sc*.5+i)+r.uniform(0,6); h+=(1-np.abs(np.sin(a)))**2.2*r.uniform(.5,1)
    return h/7-.22
def cloth(m,rx,off,sub,fold):
    f_=Q[m]; u=np.unique(f_); ix=-np.ones(len(V),int); ix[u]=np.arange(len(u)); f0=ix[f_]; h=None; out=[]
    for P in[base]+list(poses.values()):
        p=relax(P[u],f0,rx); n=smooth_normals(p,f0); p=p+n*off; f1=f0
        if sub: (p,),f1=catmull([p],f0)
        if fold:
            n=smooth_normals(p,f1); h=folds(p,30,5)*.011 if h is None else h; p=p+n*h[:,None]
        out.append(p)
    return out,f1
# sneakers: one last for both feet, carried by the ankle of every pose
def shoe():
    ss_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); NS,NA=40,28; U=np.r_[0,np.linspace(.004,.996,NS-2)**1.0,1]; pts=[];col=[]
    for u in U:
        x=-.078+.296*u; ca=np.sqrt(max(0,1-(max(0,.13-u)/.13)**2))*np.sqrt(max(0,1-(max(0,u-.80)/.20)**2.2)); w=(.0335+.0125*ss_(.35,.70,u)-.006*ss_(.80,1.,u))*max(ca,.02); top=np.interp(u,[0,.10,.30,.40,.55,.72,.86,1],[.006,.022,.030,.022,-.010,-.034,-.046,-.060]); bot=-.090+.010*ss_(.78,1.,u)+.003*ss_(.10,.0,u); mid=-.066; 
        for j in range(NA):
            a=2*np.pi*j/NA; c,s_=np.cos(a),np.sin(a); e=.62 if s_<0 else .85; y=w*np.sign(c)*abs(c)**(.70 if s_<0 else .92); z=mid+(top-mid)*max(ca,.25)*abs(s_)**e if s_>=0 else mid-(mid-bot)*abs(s_)**.45
            if s_>=0: y*=1-.30*ss_(.35,1,s_)*(1-ss_(.75,1,u)*.4)
            y+=.004*ss_(.4,.8,u); sole=z<-.0665; foxing=abs(z+.0675)<.0016
            if sole: y*=1.05; k_=(196,193,185)
            elif u>.86 and z<-.045: k_=(150,150,150)
            elif .40<u<.76 and s_>.90: k_=(176,174,168) if int(u*46)%2 else (52,54,60)
            else: k_=(58,62,72)
            if foxing: k_=(120,30,30)
            pts.append([x,y,z]); col.append(k_)
    F_=[[i*NA+j,(i+1)*NA+j,(i+1)*NA+(j+1)%NA,i*NA+(j+1)%NA] for i in range(NS-1) for j in range(NA)]; return np.array(pts),np.array(F_)[:,::-1],np.array(col)
SP,SF,SC=shoe()
def shoes_at(R,L):
    o=[]
    for (a,th,yw,_),m in((R,1),(L,-1)): M_=Rt.from_euler('z',yw,degrees=True).as_matrix()@lean(th); o.append((SP*[1,m,1])@M_.T+np.array(a))
    return np.vstack(o)
lean=lambda a:Rt.from_euler('y',-a,degrees=True).as_matrix()
SX=[shoes_at(*q) for q in((R_g0,L_r),(R_g1,L_r),(R_b0,L_r),(R_b1,L_r),(R_l,L_r),(R_g0,L_c0),(R_g0,L_c1),(R_g0,L_b0),(R_g0,L_b1))]; SF2=np.vstack([SF,SF[:,::-1]+len(SP)])
b=bytearray(); H={}
def put(a):
    while len(b)%4: b.append(0)
    o=len(b); b.extend(a.tobytes()); return o
for name,(m,rx,off,sub,fold) in dict(jeans=(gb&(fl==3),5,.012,True,True),shoes=(gb&(fl==4),7,.012,False,False)).items():
    X,f1=(SX,SF2) if name=='shoes' else cloth(m,rx,off,sub,fold); o=np.argsort(X[0][:,1]>DY,kind='stable'); inv=np.empty(len(o),int); inv[o]=np.arange(len(o)); X=[x[o] for x in X]; f1=inv[f1]; nR=int((X[0][:,1]<=DY).sum()); tri=np.vstack([f1[:,:3],f1[:,[0,2,3]]]); tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
    lo=X[0].min(0); sc=(X[0]-lo).max(); N=[smooth_normals(x,f1) for x in X]; h=dict(v=len(o),t=len(tri),lo=lo.round(6).tolist(),s=round(float(sc),6),r=nR,p=put(np.round((X[0]-lo)/sc*65535).astype('<u2')),n=put(np.round(N[0]*127).astype('i1')),i=put(tri.astype('<u2')),m=[])
    for j,(q,x) in enumerate(zip(poses,X[1:])):
        a,e=(0,nR) if j<4 else (nR,len(o)); d=x-X[0]; oth=np.abs(np.r_[d[:a],d[e:]]).max(); h['m'].append([q,a,e-a,put(np.round(d[a:e]*2e4).astype('<i2')),put(np.round((N[j+1]-N[0])[a:e]*63).astype('i1'))]); print(name,q,'moves up to',np.abs(d).max().round(3),'other leg',oth.round(4))
    if name=='shoes': h['c']=put(np.vstack([SC,SC])[o].astype('u1'))
    H[name]=h; print(name,h['v'],h['t'],'min',X[0].min(0).round(3),'max',X[0].max(0).round(3))
meta=dict(gas=[cg0.round(4).tolist(),cg1.round(4).tolist(),43,27,YG],brake=[cb0.round(4).tolist(),cb1.round(4).tolist(),46,39,YB],clutch=[cb0.round(4).tolist(),cb1.round(4).tolist(),46,39,YC])
json.dump(dict(h=H,meta=meta,b=base64.b64encode(bytes(b)).decode()),open('/home/user/gloria-y33/page/parts/legs.json','w'),separators=(',',':')); print(len(b)//1024,'KB',meta)
