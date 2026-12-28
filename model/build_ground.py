"""Photo textures of the town: Poly Haven and ambientCG, all CC0. Every layer is brought to the same mean brightness, so the shader sets the tone; heights go into the shading of the joints."""
import subprocess,json,io,os,zipfile,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
W='/tmp/claude-0/s/013309093350/scratchpad/tex/'; OUT='/home/user/gloria-y33/page/city/'; os.chdir(W)
L=[('asphalt_02','p'),('concrete_pavement_02','p'),('cobblestone_floor_08','p'),('Grass001','a'),('park_dirt','p'),('red_brick','p'),('asphalt_04','p'),('plastered_wall','p'),('white_plaster_02','p')]
get=lambda u:subprocess.run(['curl','-sSL','-m','60','-A','texture-fetch',u],capture_output=True).stdout
def one(q):
    n,s=q
    if os.path.exists(n+'_c.png') and os.path.exists(n+'_n.png'): return n,json.load(open(n+'.dim'))
    if s=='p':
        f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); i=json.loads(get(f'https://api.polyhaven.com/info/{n}')); im=lambda k,r='1k':Image.open(io.BytesIO(get(f[k][r]['jpg']['url']))).convert('RGB')
        c=im('Diffuse','2k'); nn=im('nor_gl'); ao=im('AO') if 'AO' in f else None; d=(i.get('dimensions') or [2000])[0]/1000
    else:
        z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_1K-JPG.zip'))); g=lambda k:next((Image.open(io.BytesIO(z.read(m))).convert('RGB') for m in z.namelist() if k in m and m.lower().endswith('jpg')),None); c=g('_Color'); nn=g('_NormalGL'); ao=g('_AmbientOcclusion'); d=1.6
    S=(1024,1024); c=np.asarray(c.resize(S,Image.LANCZOS)).astype(float)/255
    if ao is not None: c=c*(np.asarray(ao.resize(S,Image.LANCZOS)).astype(float)/255)**.35
    Image.fromarray((c*255).astype('u1')).save(n+'_c.png'); nn.resize(S,Image.LANCZOS).save(n+'_n.png'); json.dump(d,open(n+'.dim','w')); return n,d
with ThreadPoolExecutor(6) as e: R=list(e.map(one,L))
print(R); lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055); C=[];N=[]
from scipy.ndimage import gaussian_filter
for k,(n,_) in enumerate(R):
    a=lin(np.asarray(Image.open(n+'_c.png')).astype(float)/255); 
    # large blotches out: they show the repeat from afar
    y=a@[.2126,.7152,.0722]; big=gaussian_filter(y,90,mode='wrap'); a=a*(y.mean()/np.maximum(big,1e-4))[...,None]**(.85 if k!=8 else .2); m=a.mean((0,1)); g=(m@[.2126,.7152,.0722])
    a=a/g*.30; hue=a.mean((0,1))/.30; a=a/(hue if k in(0,6,7,8) else 1 if k==5 else hue**.55); C.append(np.clip(srgb(a),0,1)); N.append(np.asarray(Image.open(n+'_n.png')).astype(float)/255); print(n,'hue',hue.round(2))
c=(np.vstack(C)*255).round().astype('u1'); nn=(np.vstack(N)*255).round().astype('u1'); Image.fromarray(c).save(OUT+'gnd_c.webp',quality=82,method=6); Image.fromarray(nn).save(OUT+'gnd_n.webp',quality=80,method=6)
for s,q in(('gnd_c',78),('gnd_n',76)): im=Image.open(OUT+s+'.webp').convert('RGB'); im.resize((512,512*len(R)),Image.LANCZOS).save(OUT+s+'_s.webp',quality=q,method=6)
for f in('gnd_c','gnd_n','gnd_c_s','gnd_n_s'): print(f,os.path.getsize(OUT+f+'.webp')//1024,'KB')
g=Image.new('RGB',(5*404,2*404)); [g.paste(Image.fromarray(c[i*1024:(i+1)*1024]).resize((400,400)),(i%5*404,i//5*404)) for i in range(len(R))]; g.save('layers.jpg',quality=88)
