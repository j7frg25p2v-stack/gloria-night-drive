"""Grass of the town: three strips of single blades drawn here and five photographed plants (Fuji Drift, Diffusion Studio Inc., MIT), clean edges, even brightness"""
import numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import distance_transform_edt
X='/home/user/diffusionstudio/fuji-drift/assets/world/'; O='/home/user/gloria-y33/page/city/'; a=np.array(Image.open(X+'tufts.webp').convert('RGBA')).astype(float); H,W=a.shape[:2]; cw,ch=W//2,H//4; w,h=512,340; A=np.zeros((h*2,w*4,4),np.uint8); r=np.random.default_rng(5)
def even(lin,s,sat):
    ix=distance_transform_edt(~s,return_distances=False,return_indices=True); lin=lin[ix[0],ix[1]]; m=(lin*s[...,None]).sum((0,1))/s.sum(); l=m@[.3,.6,.1]; g=lin@[.3,.6,.1]; return np.clip((g[...,None]+(lin-g[...,None])*sat)*(.10/l),0,1)**(1/2.2)*255
def blades(n,hi):
    k=4; im=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(im)
    for b in range(n):
        x=r.uniform(.06,.94)*w*k; L=h*k*np.clip(r.normal(hi,.17),.22,.97); lean=r.normal(0,.22)*L; bend=r.normal(0,.20)*L; t=r.uniform(6.5,12.5); c=np.array([[92,112,46],[112,126,58],[74,98,40],[150,140,84],[126,132,66]][r.integers(5)])*r.uniform(.72,1.2); m=14; L_=[];R_=[]
        for i in range(m+1):
            f=i/m; px=x+lean*f+bend*f*f; py=h*k-L*f*(1-.10*abs(bend)/L*f); q=t*(1-f)**.62; L_.append((px-q,py)); R_.append((px+q,py))
        for i in range(m): f=i/m; d.polygon([L_[i],R_[i],R_[i+1],L_[i+1]],fill=tuple(int(np.clip(v*(.52+.62*f),0,255)) for v in c)+(255,))
        d.line([(p[0]*.5+q[0]*.5,p[1]) for p,q in zip(L_,R_)],fill=tuple(int(np.clip(v*1.22,0,255)) for v in c)+(255,),width=3)
    q=np.array(im).astype(float).reshape(h,k,w,k,4); al=q[...,3:]/255; p=((q[...,:3]/255)**2.2*al).mean((1,3)); al=al.mean((1,3)); return even(p/np.maximum(al,1e-3),al[...,0]>.3,1.),al[...,0]*255
for n,s in enumerate([(120,.60),(96,.50),(140,.68),(0,0),(1,0),(1,1),(2,0),(3,0)]):
    y,x=n//4*h,n%4*w
    if n<3: c,al=blades(*s); t=np.dstack([c,al]); al[:3]=0; q=np.dstack([c,al]).round().astype(np.uint8); A[y:y+h,x:x+w]=q; continue
    j,i=s; c=a[j*ch:(j+1)*ch,i*cw:(i+1)*cw]; al=np.clip((c[...,3]/255-.46)/.46,0,1); y1=np.where(al>.3)[0].max(); t=np.dstack([even((c[...,:3]/255)**2.2,al>.5,.92),al*255])[:y1+1]; q=np.array(Image.fromarray(t.round().astype(np.uint8),'RGBA').resize((w-8,h-4),Image.LANCZOS)); A[y+4:y+h,x+4:x+w-4]=q
im=Image.fromarray(A,'RGBA'); im.save(O+'turf.webp',quality=84,alpha_quality=90,method=6,exact=True); b=Image.new('RGB',im.size,(80,95,60)); b.paste(im,(0,0),im); b.save('/tmp/claude-0/s/013309093350/scratchpad/fuji/turf.jpg')
