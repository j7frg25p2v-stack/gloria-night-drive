"""Yermak in bronze for the square: MakeHuman figure (CC0) in a long coat, the crown in the right hand, the banner in the left"""
import numpy as np,json,base64,sys
sys.argv=['x']; exec(open('/home/user/gloria-y33/model/build_driver.py').read().split("if __name__=='__main__':")[0])
V,F,G,bones,J,W=load(); C=lambda p:np.asarray(p)[...,[2,0,1]]; U=C(V); jn=lambda b,e='head':C(J[bones[b][e]]); T={}
def aim(b,d,prev,roll=None):
    j=jn(b); a0=unit(jn(b,'tail')-j); d=unit(np.array(d,float)); R=Rt.align_vectors([d],[prev[0]@a0])[0].as_matrix()@prev[0]; p=prev[0]@j+prev[1]; T[b]=(R,p-R@j); return T[b]
I=(np.eye(3),np.zeros(3)); T['root']=I
for s,k in(('L',1),('R',-1)):
    t=aim('upperleg01.'+s,(.10 if s=='R' else -.02,k*.12,-1),I); T['upperleg02.'+s]=t; t=aim('lowerleg01.'+s,(-.02,k*.05,-1),t); T['lowerleg02.'+s]=t; T['foot.'+s]=(np.eye(3),t[0]@jn('foot.'+s)+t[1]-jn('foot.'+s))
t=aim('upperarm01.R',(.62,-.60,.10),I); T['upperarm02.R']=t; t=aim('lowerarm01.R',(.86,-.18,.42),t); T['lowerarm02.R']=t; T['wrist.R']=t
t=aim('upperarm01.L',(.10,.55,-.85),I); T['upperarm02.L']=t; t=aim('lowerarm01.L',(.72,.36,.30),t); T['lowerarm02.L']=t; T['wrist.L']=t
def tr(b):
    while b not in T: b=bones[b]['parent'] or 'root'
    return T[b]
o=np.zeros_like(U); w=np.zeros(len(U))
for b,l in W.items():
    l=np.array(l,float).reshape(-1,2)
    if len(l): R,t=tr(b); i=l[:,0].astype(int); o[i]+=l[:,1:]*(U[i]@R.T+t); w[i]+=l[:,1]
P=np.where((w<.5)[:,None],U,o/np.maximum(w,1e-9)[:,None]); Q=np.array([(list(q)+[q[-1]])[:4] for q in F]); m=np.array([g=='body' for g in G]); f=Q[m]; u=np.unique(f); ix=-np.ones(len(P),int); ix[u]=np.arange(len(u)); p=P[u]; f=ix[f]; z0=p[:,2].min(); n=smooth_normals(p,f); hh=p[:,2]-z0; H=hh.max(); body=(hh/H>.50)&(hh/H<.86)&(np.hypot(p[:,0],p[:,1])<.34); p=p+n*np.where(body,.035,np.where(hh/H<.5,.022,.006))[:,None]; p[:,2]-=z0
VV=[p]; FF=[f]; nv=len(p)
def rev(c,pr,n=20,sx=1.,sy=1.):
    global nv
    a=np.linspace(0,2*np.pi,n,endpoint=False); v=np.vstack([np.c_[c[0]+np.cos(a)*r*sx,c[1]+np.sin(a)*r*sy,np.full(n,c[2]+z)] for r,z in pr]); q=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(pr)-1) for j in range(n)]; VV.append(v); FF.append(np.array(q)+nv); nv+=len(v)
c=p[(hh/H>.45)&(hh/H<.55)&(np.abs(p[:,1])<.25)].mean(0); rev([c[0]-.01,c[1],0],[(.215,H*.60),(.235,H*.50),(.275,H*.40),(.315,H*.30),(.335,H*.255),(.30,H*.255)],28,.80,1.05) # the coat
hd=p[hh/H>.93]; hc=hd.mean(0); rev([hc[0]-.005,hc[1],H*.925],[(.118,0),(.122,.05),(.105,.12),(.055,.19),(.012,.25)],20) # helmet
R,t=T['wrist.R']; hr=R@jn('finger3-1.R')+t; hr[2]-=z0; rev([hr[0]+.03,hr[1],hr[2]+.02],[(.075,0),(.095,.05),(.095,.09),(.04,.17),(.01,.20)],16)
R,t=T['wrist.L']; hl=R@jn('finger3-1.L')+t; hl[2]-=z0; rev([hl[0]+.02,hl[1]+.01,-.25],[(.018,0),(.018,3.0),(.035,3.05),(.004,3.3)],8)
b=[]; nb=9
for i in range(nb+1):
    y=i/nb
    for j in range(3): b.append([hl[0]-.02-.10*j-.05*np.sin(y*5+j),hl[1]+.02+.05*np.sin(y*7+j*1.5),2.95-1.35*y-.10*j])
VV.append(np.array(b)); FF.append(np.array([[i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j] for i in range(nb) for j in range(2)])+nv); A=np.vstack(VV); B=np.vstack(FF); N=smooth_normals(A,B); tri=np.vstack([B[:,:3],B[:,[0,2,3]]]); tri=tri[(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2])]
a=np.hstack([np.round(A*8000).astype('<i2'),np.round(N*32000).astype('<i2')]).tobytes()+tri.astype('<u2').tobytes(); json.dump({'v':len(A),'t':len(tri),'b':base64.b64encode(a).decode()},open('/home/user/gloria-y33/page/city/statue.json','w')); print(len(A),len(tri),'height',A[:,2].max().round(2),len(a)//1024,'KB'); json.dump({'m':{'s':{'p':A.round(4).ravel().tolist(),'i':tri.ravel().tolist(),'c':0x5b6a5e}},'v':[{'e':[5,-2.,1.6],'t':[0,0,1.4],'f':38},{'e':[1.5,-5.,1.6],'t':[0,0,1.4],'f':38}]},open('/tmp/claude-0/s/013309093350/scratchpad/mh/st.json','w'))
