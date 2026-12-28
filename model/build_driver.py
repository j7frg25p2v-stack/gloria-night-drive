"""The driver: MakeHuman base mesh (CC0), dressed and seated; the hand is closed round the rim by solving the finger joints."""
import json,numpy as np,sys,base64
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Rt
D='/tmp/claude-0/s/013309093350/scratchpad/mh/'; TW,RW=.0168,.1735
def load():
    V=[];F=[];G=[];g=''
    for l in open(D+'base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l[2:].strip()
        elif l.startswith('f '): F.append([int(q.split('/')[0])-1 for q in l.split()[1:]]); G.append(g)
    V=np.array(V)
    for t in('caucasian-male-young.target','universal-male-young-averagemuscle-averageweight.target'):
        for l in open(D+t):
            q=l.split()
            if len(q)==4 and q[0].isdigit(): V[int(q[0])]+=[float(x) for x in q[1:]]
    sk=json.load(open(D+'default.mhskel')); J={k:V[i].mean(0) for k,i in sk['joints'].items()}; W=json.load(open(D+'default_weights.mhw'))['weights']
    b=[i for i,g in enumerate(G) if g=='body']; h=V[np.unique(np.concatenate([F[i] for i in b]))]; s=1.79/(h[:,1].max()-h[:,1].min()); V=V*s; J={k:v*s for k,v in J.items()}
    return V,F,G,sk['bones'],J,W
unit=lambda v:v/np.linalg.norm(v)
def rot(ax,a): return Rt.from_rotvec(unit(ax)*a).as_matrix()
def smooth_normals(V,F):
    N=np.zeros_like(V)
    for q in(F[:,[0,1,2]],F[:,[0,2,3]]): c=np.cross(V[q[:,1]]-V[q[:,0]],V[q[:,2]]-V[q[:,0]]); [np.add.at(N,q[:,k],c) for k in range(3)]
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def catmull(Vs,F): # one level, several shapes share the topology; triangles are given as quads with a repeated corner
    n=len(Vs[0]); tri=F[:,2]==F[:,3]; E={}; fe=np.empty((len(F),4),int); ef=[]
    for i,q in enumerate(F):
        for k in range(4):
            a,b=q[k],q[(k+1)%4]
            if a==b: fe[i,k]=-1; continue
            e=(min(a,b),max(a,b)); j=E.setdefault(e,len(E)); fe[i,k]=j
            if j==len(ef): ef.append([])
            ef[j].append(i)
    ed=np.array(list(E)); m=len(ed); out=[]
    two=np.array([len(x)==2 for x in ef]); f2=np.array([x if len(x)==2 else [x[0],x[0]] for x in ef])
    for V in Vs:
        fp=np.where(tri[:,None],V[F[:,:3]].mean(1),V[F].mean(1)); mid=V[ed].mean(1); ep=np.where(two[:,None],(V[ed].sum(1)+fp[f2].sum(1))/4,mid)
        Q=np.zeros((n,3));R=np.zeros((n,3));cf=np.zeros(n);ce=np.zeros(n);bd=np.zeros(n,bool);B=np.zeros((n,3));cb=np.zeros(n)
        for k in range(4): w=~(tri&(k==3)); np.add.at(Q,F[w,k],fp[w]); np.add.at(cf,F[w,k],1)
        for k in(0,1): np.add.at(R,ed[:,k],mid); np.add.at(ce,ed[:,k],1); o=~two; np.add.at(B,ed[o,k],mid[o]); np.add.at(cb,ed[o,k],1); bd[ed[o,k]]=True
        c=np.maximum(cf,1)[:,None]; vp=(Q/c+2*R/np.maximum(ce,1)[:,None]+(c-3)*V)/c; vp[bd]=(B[bd]/np.maximum(cb[bd],1)[:,None]+V[bd])/2; out.append(np.vstack([vp,ep,fp]))
    G=[]
    for i,q in enumerate(F):
        K=3 if tri[i] else 4; es=[fe[i,k] for k in range(4) if fe[i,k]>=0]
        for k in range(K): G.append([q[k],n+es[k],n+m+i,n+es[k-1]])
    return out,np.array(G)
def hand(V,F,G,bones,J,W,side='R'):
    jn=lambda b,e='head':J[bones[b][e]]; P={k:jn(k+'.'+side) for k in['wrist']+[f'finger{f}-{j}' for f in range(1,6) for j in(1,2,3)]}; T_={f:jn(f'finger{f}-3.{side}','tail') for f in range(1,6)}
    mcp=np.mean([P[f'finger{f}-1'] for f in(2,3,4,5)],0); X=unit(mcp-P['wrist']); S=P['finger2-1']-P['finger5-1']; S=unit(S-X*(S@X)); N=np.cross(S,X) # palm
    # frame of the rim: 0 = outward, 1 = along the rim (up), 2 = towards the driver
    x=unit(np.array([.10,.30,-.95])); s=np.array([0,1.,0]); s=unit(s-x*(s@x)); R0=np.column_stack([x,s,np.cross(s,x)])@np.column_stack([X,S,N]).T; org=np.array([TW+.0150,-.004,.007])
    H=lambda p:(p-mcp)@R0.T+org; Np=R0@N
    ring=lambda p:np.sqrt((np.hypot(p[...,0]+RW,p[...,1])-RW)**2+p[...,2]**2) # distance to the axis of the rim
    M={} # bone -> (R, t) acting on points already moved by H
    def chain(f,ang,lift=0): # returns joints and transforms for flexions ang, abduction ang[3]
        p=[H(P[f'finger{f}-{j}']) for j in(1,2,3)]+[H(T_[f])]; d=unit(p[1]-p[0]); ax=unit(np.cross(d,Np)); R=np.eye(3); q=[p[0]]; O=[]
        for j in range(3):
            R=R@rot(ax,ang[j]) if j else rot(Np,ang[3])@rot(ax,ang[0]); O.append((R.copy(),q[-1]-R@p[j])); q.append(q[-1]+R@(p[j+1]-p[j]))
        return np.array(q),O
    rad={0:.0092,1:.0084,2:.0074}
    def cost(a,f):
        q,_=chain(f,a); c=0
        for j in range(3):
            for u in(.35,.65,.95): e=ring(q[j]*(1-u)+q[j+1]*u)-TW-rad[j]*(1.0 if f<5 else .88); c+=(e*e*(6 if e<0 else 1.))*1e6*(1 if j or u>.5 else .3)
        return c+2.*(a[2]-.62*a[1])**2+6*a[3]**2+.4*max(0,.2-a[0])**2
    res={}
    for f in(2,3,4,5):
        b=min((minimize(cost,[a0,a1,.6,0],args=(f,),bounds=[(0,1.7),(.1,1.95),(.05,1.4),(-.16,.16)]) for a0 in(.5,1.0,1.4) for a1 in(.8,1.3)),key=lambda r:r.fun); res[f]=b.x; print('finger',f,np.degrees(b.x).round(),'cost',round(b.fun,1))
    pt=[H(P[f'finger1-{j}']) for j in(1,2,3)]+[H(T_[1])]
    def thumb(a):
        R=Rt.from_rotvec(a[:3]).as_matrix(); q=[pt[0]]; O=[]; d=unit(pt[2]-pt[1]); ax=unit(np.cross(d,Np-d*(d@Np)+1e-9)); 
        for j in range(3):
            if j: R=R@rot(ax,a[2+j])
            O.append((R.copy(),q[-1]-R@pt[j])); q.append(q[-1]+R@(pt[j+1]-pt[j]))
        return np.array(q),O
    def tc(a,open_=False):
        q,_=thumb(a); c=0
        for j,u in((0,.8),(1,.3),(1,.7),(2,.2),(2,.6),(2,.95)): e=ring(q[j]*(1-u)+q[j+1]*u)-TW-(.0105,.0098,.0085)[j]; c+=e*e*(8 if e<0 else (1. if j else .15))*1e6
        g=np.array([(TW+.0085)*np.cos(1.95),.050,(TW+.0085)*np.sin(1.95)]); return c+((q[3]-g)**2).sum()*2.5e5+1.2*(a[:3]@a[:3])+1.*a[3]**2+1.*a[4]**2
    b=min((minimize(tc,np.array(z),bounds=[(-1.3,1.3)]*3+[(-.15,1.1),(-.25,1.2)]) for z in([0,0,0,.2,.2],[.4,0,.3,.3,.3],[-.4,.3,0,.3,.3],[0,-.5,.4,.3,.2],[.3,.5,-.4,.2,.2])),key=lambda r:r.fun); print('thumb',np.degrees(b.x).round(),'cost',round(b.fun,1)); res[1]=b.x
    # weights of this hand
    own=['wrist','lowerarm02','lowerarm01']+[f'metacarpal{i}' for i in(1,2,3,4)]+[f'finger{f}-{j}' for f in range(1,6) for j in(1,2,3)]; w={}; tot=np.zeros(len(V))
    for b_ in own: q=np.zeros(len(V)); a=np.array(W.get(b_+'.'+side,[]),float).reshape(-1,2); q[a[:,0].astype(int)]=a[:,1]; w[b_]=q; tot+=q
    dist=(V-P['wrist'])@X; keep=(tot>.5)&(dist>-.050); fs=[i for i,g in enumerate(G) if g=='body' and all(keep[v] for v in F[i])]; Fh=np.array([(list(F[i])+[F[i][-1]])[:4] for i in fs]); u=np.unique(Fh); ix=-np.ones(len(V),int); ix[u]=np.arange(len(u)); Fh=ix[Fh]
    def pose(k,ofs):
        A={f'finger{f}-{j+1}':O for f in(2,3,4,5) for j,O in enumerate(chain(f,np.r_[res[f][:3]*k+(1-k)*np.array([.28,.30,.18]),res[f][3]*k+(1-k)*(3.4-f)*.05])[1])}; A.update({f'finger1-{j+1}':O for j,O in enumerate(thumb(res[1]*k+(1-k)*np.array([.05,-.15,.10,.05,.05]))[1])}); p=H(V[u]); o=np.zeros_like(p); t=np.zeros(len(u))
        for b_,q in w.items():
            q=q[u]; R,tr=A.get(b_,(np.eye(3),np.zeros(3))); o+=q[:,None]*(p@R.T+tr); t+=q
        return o/t[:,None]+ofs
    A,B=pose(1.,np.zeros(3)),pose(.12,np.array([.020,.0,.022])); print('hand',len(u),'verts; deepest into the rim mm',round((ring(A)-TW).min()*1000,1)); (A,B),F2=catmull([A,B],Fh)
    wr=H(P['wrist']); tips={f:chain(f,res[f])[0][3] for f in(2,3,4,5)}; tips[1]=thumb(res[1])[0][3]; kn=[chain(f,res[f])[0][j] for f in(2,3,4,5) for j in(0,1,2)]; return A,B,F2,wr,R0@X,tips,np.array(kn)
DY=-.36; EYE=np.array([-.165,DY,1.168])
def body(V,F,G,bones,J,W,pose=None):
    k=.955; C=lambda p:np.asarray(p)[...,[2,0,1]]*k; jn=lambda b,e='head':C(J[bones[b][e]]); mid=lambda a,b:(a+b)/2
    U=C(V); hip=mid(jn('upperleg01.L'),jn('upperleg01.R')); T={} # bone -> (R,t)
    lean=lambda a:Rt.from_euler('y',-a,degrees=True).as_matrix() # leans the trunk back
    def put(b,R,at): T[b]=(R,at-R@jn(b)); return lambda p:R@p+T[b][1]
    Hp=np.array([.075,0,.625]); f=put('root',lean(27),Hp+lean(27)@(jn('root')-hip)); prev=f
    for b,a in(('spine05',27),('spine04',26),('spine03',23),('spine02',19),('spine01',15),('neck01',4),('neck02',-3),('neck03',-6),('head',-3)): prev=put(b,lean(a),prev(jn(b))); T[b+'_f']=prev
    par=lambda b:bones[b]['parent']
    for sd,s in(('L',1),('R',-1)):
        if pose: # both joints of the leg are solved from the ankle; the hips sit on the cushion
            hj=f(jn('upperleg01.'+sd))+[0,0,pose['up']]; kn=jn('lowerleg01.'+sd); an=jn('foot.'+sd); a_,th,yw,out=pose[sd]; a_=np.array(a_)-pose['d']; l1,l2=np.linalg.norm(kn-jn('upperleg01.'+sd)),np.linalg.norm(an-kn); D_=a_-hj; m=np.linalg.norm(D_); u_=D_/m; m=min(m,l1+l2-.002); q=(l1*l1-l2*l2+m*m)/(2*m); hh=np.sqrt(max(l1*l1-q*q,0)); po=unit(np.array([0,s*out,1.])-u_*(np.array([0,s*out,1.])@u_)); K=hj+u_*q+po*hh
            R=Rt.align_vectors([unit(K-hj),po],[unit(kn-jn('upperleg01.'+sd)),[1.,0,0]],weights=[1,.03])[0].as_matrix(); g=put('upperleg01.'+sd,R,hj); T['upperleg02.'+sd]=T['upperleg01.'+sd]; e1=unit(hj+u_*m-K); R2=Rt.align_vectors([e1,po],[unit(an-kn),[1.,0,0]],weights=[1,.03])[0].as_matrix(); g2=put('lowerleg01.'+sd,R2,g(kn)); T['lowerleg02.'+sd]=T['lowerleg01.'+sd]; put('foot.'+sd,Rt.from_euler('z',yw,degrees=True).as_matrix()@lean(th),g2(an)); up=jn('upperarm01.'+sd); fs=T['spine01_f']; q0=unit(jn('lowerarm01.'+sd)-up); q1=unit(np.array([.55,s*.42,-.70])); put('upperarm01.'+sd,Rt.align_vectors([q1],[q0])[0].as_matrix(),fs(up)); T['upperarm02.'+sd]=T['upperarm01.'+sd]; T['sh.'+sd]=fs(up); continue
        hj=f(jn('upperleg01.'+sd)); kn=jn('lowerleg01.'+sd); an=jn('foot.'+sd); d0=unit(kn-jn('upperleg01.'+sd)); d1=unit(np.array([.93,s*.17,-.045])); R=Rt.align_vectors([d1,[0,s*.2,1.]],[d0,[1.,0,0]],weights=[1,.02])[0].as_matrix(); g=put('upperleg01.'+sd,R,hj); T['upperleg02.'+sd]=T['upperleg01.'+sd]
        e0=unit(an-kn); e1=unit(np.array([.80,-s*.10,-.60])); R2=Rt.align_vectors([e1,[1.,0,.8]],[e0,[1.,0,0]],weights=[1,.05])[0].as_matrix(); g2=put('lowerleg01.'+sd,R2,g(kn)); T['lowerleg02.'+sd]=T['lowerleg01.'+sd]; put('foot.'+sd,lean(28),g2(an))
        # arms come later as sleeves: here only a stub that hangs forward
        up=jn('upperarm01.'+sd); fs=T['spine01_f']; q0=unit(jn('lowerarm01.'+sd)-up); q1=unit(np.array([.55,s*.42,-.70])); g=put('upperarm01.'+sd,Rt.align_vectors([q1],[q0])[0].as_matrix(),fs(up)); T['upperarm02.'+sd]=T['upperarm01.'+sd]; T['sh.'+sd]=fs(up)
    def tr(b):
        while b not in T: b=par(b) or 'root'
        return T[b]
    o=np.zeros_like(U); w=np.zeros(len(U))
    for b,l in W.items():
        l=np.array(l,float).reshape(-1,2)
        if not len(l): continue
        R,t=tr(b); i=l[:,0].astype(int); o[i]+=l[:,1:]*(U[i]@R.T+t); w[i]+=l[:,1]
    R,t=T['head']; z=w<.5; P=np.where(z[:,None],U@R.T+t,o/np.maximum(w,1e-9)[:,None]); J2=lambda p:C(p)@R.T+t
    ey=np.mean([P[np.unique(np.concatenate([F[i] for i,g in enumerate(G) if g==f'helper-{a}-eye']))].mean(0) for a in 'lr'],0); d=EYE+[.012,0,.004]-ey-[0,0,0]; P=P+d
    if pose: return P
    print('moved to the eye point by',d.round(3),'hip at',(Hp+d).round(3)); sh={a:T['sh.'+a]+d for a in 'LR'}; print('shoulders',{a:v.round(3).tolist() for a,v in sh.items()})
    hw=np.zeros((len(V),6)); grp={0:('head','jaw','neck03','eye','oculi','orbic','oris','risor','levator','temporal','special','tongue'),1:('neck01','neck02'),2:('spine','clavicle','shoulder','upperarm','breast'),3:('root','pelvis','upperleg','lowerleg'),4:('foot','toe'),5:('lowerarm','wrist','meta','finger')}
    for b,l in W.items():
        for q,n in grp.items():
            if b.startswith(n):
                l=np.array(l,float).reshape(-1,2)
                if len(l): hw[l[:,0].astype(int),q]+=l[:,1]
                break
    lab=hw.argmax(1); fl=np.array([np.bincount(lab[q],minlength=6).argmax() for q in F]); gb=np.array([g=='body' for g in G]); Q=np.array([(list(q)+[q[-1]])[:4] for q in F])
    def cut(m): f_=Q[m]; u=np.unique(f_); ix=-np.ones(len(P),int); ix[u]=np.arange(len(u)); return P[u],ix[f_],u
    def relax(p,f_,n,l=.5):
        E=np.unique(np.sort(np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]),1),axis=0); E=E[E[:,0]!=E[:,1]]; c=np.bincount(E.ravel(),minlength=len(p)); e4=np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]); se,cn=np.unique(np.sort(e4,1),axis=0,return_counts=True); bd=np.zeros(len(p),bool); bd[se[cn==1].ravel()]=True
        for _ in range(n): a=np.zeros_like(p); np.add.at(a,E[:,0],p[E[:,1]]); np.add.at(a,E[:,1],p[E[:,0]]); q=p+l*(a/np.maximum(c,1)[:,None]-p); p=np.where(bd[:,None],p,q)
        return p
    def folds(p,sc,seed): # soft ridges of cloth
        r=np.random.default_rng(seed); h=np.zeros(len(p))
        for i in range(7): d_=unit(r.normal(size=3)*[1,.6,1.4]); a=p@d_*sc*r.uniform(.7,1.8)+1.3*np.sin(p@unit(r.normal(size=3))*sc*.5+i)+r.uniform(0,6); h+=(1-np.abs(np.sin(a)))**2.2*r.uniform(.5,1)
        return h/7-.22
    O={}
    # jacket: trunk without arms below the shoulder
    up=np.minimum(np.linalg.norm(P-sh['L'],axis=1),np.linalg.norm(P-sh['R'],axis=1)); aL=(P-sh['L'])@unit(np.array([.55,.42,-.70]))>.035; aR=(P-sh['R'])@unit(np.array([.55,-.42,-.70]))>.035; wa=np.zeros(len(V)); [np.add.at(wa,np.array(l,float).reshape(-1,2)[:,0].astype(int),np.array(l,float).reshape(-1,2)[:,1]) for b,l in W.items() if b.startswith(('upperarm','lowerarm','wrist','meta','finger')) and len(l)]; arm=((aL&(P[:,1]>DY))|(aR&(P[:,1]<DY)))&(wa>.55)
    p,f_,u=cut(gb&((fl==2)|((fl==3)&(P[Q].mean(1)[:,2]>Hp[2]+d[2]-.01)&(P[Q].mean(1)[:,0]<Hp[0]+d[0]+.075)))&~arm[Q].any(1)); p=relax(p,f_,7); n=smooth_normals(p,f_); p=p+n*.020; (p,),f_=catmull([p],f_); n=smooth_normals(p,f_); p=p+n*(folds(p,26,3)*.016)[:,None]; O['jacket']=(p,f_,None)
    p,f_,u=cut(gb&(fl==3)); p=relax(p,f_,5); n=smooth_normals(p,f_); p=p+n*.012; (p,),f_=catmull([p],f_); n=smooth_normals(p,f_); p=p+n*(folds(p,30,5)*.012)[:,None]; O['jeans']=(p,f_,None)
    p,f_,u=cut(gb&(fl==4)); p=relax(p,f_,9); n=smooth_normals(p,f_); O['shoes']=(p+n*.012,f_,None)
    # head
    p,f_,u=cut(gb&((fl==0)|(fl==1))); el=P[np.unique(np.concatenate([F[i] for i,g in enumerate(G) if g=='helper-l-eye']))].mean(0); er=el*[1,-1,1]+[0,2*DY,0]; col=np.tile([206,161,137.],(len(p),1)); mo=J2(np.mean([J[bones[b]['head']] for b in('oris03.L','oris03.R','oris05','oris01')],0))+d; w=lambda q,c:np.exp(-(((q-c[0])/c[1])**2).sum(-1))
    lo=1/(1+np.exp((p[:,2]-(mo[2]+.022))/.006))*(1/(1+np.exp(-(p[:,2]-(mo[2]-.075))/.012)))*(1/(1+np.exp(-(p[:,0]-(mo[0]-.095))/.012))); col=col*(1-lo[:,None]*np.array([.16,.13,.10])); lp=np.exp(-((p-mo)/[.03,.024,.0075]**np.ones(3))**2@np.ones(3)); col=col*(1-lp[:,None])+np.array([172,104,96.])*lp[:,None]
    for e in(el,er):
        s=np.sign(e[1]-DY); q=p-e-np.array([.012,s*.004,.024]); b=np.exp(-(q[:,1]/.019)**4-((q[:,2]+np.abs(q[:,1])*.10)/.0042)**2)*(q[:,0]>-.02); col=col*(1-.85*b[:,None])+np.array([52,38,30.])*.85*b[:,None]
    nz=np.exp(-(((p-(mo+[.018,0,.034]))/[.02,.02,.014])**2).sum(1)); col*=1-nz[:,None]*np.array([-.02,.08,.08]); O['head']=(p,f_,col)
    hd=T['head'][0]; sk=mo+np.array([-.075,0,.115]); 
    ez=(el[2]+er[2])/2; ex=(el[0]+er[0])/2; q=P[Q].mean(1); back=np.clip((ex-.012-q[:,0])/.15,0,1.2); line=ez+.060-.012*np.cos((q[:,1]-DY)*22)-.095*np.clip(back-.42,0,1)/.6-.018*np.clip(back,0,.42)/.42; ear=(np.abs(np.abs(q[:,1]-DY)-.076)<.017)&(np.abs(q[:,0]-(ex-.092))<.026)&(q[:,2]<ez+.022)
    p,f_,u=cut(gb&(fl==0)&(q[:,2]>line)&~ear); n=smooth_normals(p,f_); p=relax(p,f_,2); (p,),f_=catmull([p],f_); n=smooth_normals(p,f_); e4=np.sort(np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]),1); se,cn=np.unique(e4,axis=0,return_counts=True); bd=np.zeros(len(p)); bd[se[cn==1].ravel()]=1
    for _ in range(5): a=np.zeros(len(p)); np.maximum.at(a,se[:,0],bd[se[:,1]]*.80); np.maximum.at(a,se[:,1],bd[se[:,0]]*.80); bd=np.maximum(bd,a)
    p=p+n*((.0135*(1-bd**1.5)-.0015)*(1+.55*folds(p*[1,1,.6],150,8)))[:,None]; (p,),f_=catmull([p],f_); O['hair']=(p,f_,None)
    p,f_,u=cut(np.array([g in('helper-l-eye','helper-r-eye') for g in G])); (p,),f_=catmull([p],f_); q=np.minimum(np.linalg.norm(p-(el+[.0125,0,0]),axis=1),np.linalg.norm(p-(er+[.0125,0,0]),axis=1)); col=np.where((q<.0062)[:,None],[62,46,34.],[205,200,196.]); col=np.where((q<.0028)[:,None],[6,6,7.],col); O['eyes']=(p,f_,col)
    return O,sh
def pack(O,A,B,Fh,handcol,meta):
    b=bytearray(); H={}
    def add(n,V,F,col=None,V2=None):
        tri=np.vstack([F[:,:3],F[:,[0,2,3]]]); tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]; h={'v':len(V),'t':len(tri)}; lo=np.minimum(V.min(0),V2.min(0) if V2 is not None else 9); sc=max((V-lo).max(),(V2-lo).max() if V2 is not None else 0); h['lo']=lo.round(6).tolist(); h['s']=round(float(sc),6)
        def put(k,a):
            while len(b)%4: b.append(0)
            h[k]=len(b); b.extend(a.tobytes())
        for k,v in(('p',V),('q',V2)):
            if v is not None: put(k,np.round((v-lo)/sc*65535).astype(np.uint16)); put('n' if k=='p' else 'm',np.round(smooth_normals(v,F)*127).astype(np.int8))
        if col is not None: put('c',np.clip(col,0,255).astype(np.uint8))
        put('i',tri.astype(np.uint16)); H[n]=h; print(n,len(V),'v',len(tri),'t')
    add('hand',A,Fh,handcol,B)
    for n,(p,f_,c) in O.items(): add(n,p,f_,c)
    json.dump({'h':H,'meta':meta,'b':base64.b64encode(bytes(b)).decode()},open('/home/user/gloria-y33/page/parts/driver.json','w'),separators=(',',':')); print('KB',len(b)//1024)
if __name__=='__main__':
    V,F,G,bones,J,W=load(); A,B,Fh,wr,fx,tips,kn=hand(V,F,G,bones,J,W); tp=np.array([tips[i] for i in range(1,6)]); np.savez(D+'hand.npz',A=A,B=B,F=Fh,wr=wr,fx=fx,tips=tp,kn=kn)
    # skin: warmer at the knuckles and the finger tips, paler nails
    n=smooth_normals(A,Fh); c=np.tile([208,163,139.],(len(A),1)); red=np.zeros(len(A))
    for k in kn: red=np.maximum(red,.8*np.exp(-(np.linalg.norm(A-k,axis=1)/.0125)**2))
    for k in tp: red=np.maximum(red,.75*np.exp(-(np.linalg.norm(A-k,axis=1)/.013)**2))
    c+=red[:,None]*np.array([6,-22,-20.]); r_=np.random.default_rng(2); vn=np.zeros(len(A))
    for i in range(6): d_=unit(r_.normal(size=3)); vn+=np.sin(A@d_*r_.uniform(90,260)+r_.uniform(0,6))
    c*=1+vn[:,None]*np.array([.006,.011,.010]); O,sh=body(V,F,G,bones,J,W); pack(O,A,B,Fh,c,{'wr':wr.round(4).tolist(),'fx':fx.round(4).tolist(),'sh':[sh['R'].round(4).tolist(),sh['L'].round(4).tolist()]})
    f=lambda v:[round(float(x),5) for x in v.ravel()]; tri=lambda q:np.vstack([q[:,:3],q[:,[0,2,3]]]).ravel().tolist(); CO=dict(jacket=0x3a404c,jeans=0x2c3a52,shoes=0x222222,head=0xc99a80,hair=0x2a211c,eyes=0xdddddd)
    json.dump({'m':{k:{'p':f(p),'i':tri(q),'c':CO[k]} for k,(p,q,_) in O.items()},'v':[{'e':[1.9,-1.5,1.35],'t':[.12,-.36,.85],'f':34},{'e':[.25,-2.4,1.05],'t':[.25,-.36,.80],'f':34},{'e':[.55,-.62,1.24],'t':[-.17,-.36,1.12],'f':34}]},open(D+'body.json','w'))
