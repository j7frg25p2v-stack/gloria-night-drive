"""eight sides of every tree -> one atlas; brightness of the leaves is brought to that of the old atlas, colours bleed under the edges"""
import json,sys,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter,distance_transform_edt
S='/tmp/claude-0/s/013309093350/scratchpad/fuji/'; O='/home/user/gloria-y33/page/city/'; CW,CH=1024,1366; W,H=512,682; N=6
lin=lambda c:(c/255.)**2.2; TG=[.031,.032,.038,.029,.025,.029]       # mean light of the leaves per kind
A=np.zeros((H*N,W*8,4),np.uint8); J=[]
for i in range(N):
    J.append({k:v for k,v in json.load(open(f'{S}t{i}.json')).items() if k!='n'}); c=[]
    for v in range(8):
        q=np.frombuffer(open(f'{S}t{i}_{v}.raw','rb').read(),np.uint8).reshape(CH,CW,4)[::-1].astype(float); q=q[:1364]; a=q[...,3:]/255; p=lin(q[...,:3]/np.maximum(a,1e-3))*a; f=lambda z:z.reshape(H,2,W,2,-1).mean((1,3)); c.append((f(p),f(a)))
    P=np.concatenate([x for x,_ in c],1); a=np.concatenate([x for _,x in c],1); m=(P.sum(axis=(0,1))/a.sum()); l=float(m@[.3,.6,.1]); k=TG[i]/l; print(i,'light',round(l,4),'x',round(k,2))
    for v,(p,a) in enumerate(c):
        z=np.clip(p/np.maximum(a,1e-3)*k,0,1); s=a[...,0]>.25; ix=distance_transform_edt(~s,return_distances=False,return_indices=True); z=z[ix[0],ix[1]]; rgb=np.clip(z,0,1)**(1/2.2)*255; al=np.clip(a[...,0]*1.06,0,1)*255; al[:2]=0; al[:,:2]=0; al[:,-2:]=0; A[i*H:(i+1)*H,v*W:(v+1)*W]=np.dstack([rgb,al]).round().astype(np.uint8)
im=Image.fromarray(A,'RGBA'); im.save(O+'trees.webp',quality=84,alpha_quality=88,method=6,exact=True); json.dump(J,open(O+'trees.json','w')); print(im.size,J)
b=Image.new('RGB',im.size,(150,175,205)); l_=np.array(im).astype(float); l_[...,:3]=np.clip((l_[...,:3]/255)**2.2*1.75*1.9,0,1)**(1/2.2)*255; b.paste(Image.fromarray(l_.astype(np.uint8),'RGBA'),(0,0),im); b.resize((1500,int(1500*im.size[1]/im.size[0]))).save(S+'new.jpg',quality=88)
