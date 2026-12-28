"""Sounds from the Mirli (Soundbox) library, Mirli Sound Licence v1: free inside games, not to be handed out as a pack. Loops are periodic with spare ends, so mp3 padding does not click;
levels are matched to the loops they replace. Sources are listed in S; raw/*.mp3 come from the library by their id."""
import subprocess,json,base64,io,os,numpy as np
R='/tmp/claude-0/s/013309093350/scratchpad/snd2/'; O='/home/user/gloria-y33/page/snd/'; SR=44100
def load(p,ch=1,src=None): 
    r=subprocess.run(['ffmpeg','-v','error']+(['-i',p] if src is None else ['-i','-'])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,input=src); return np.frombuffer(r.stdout,'f4').reshape(-1,ch).astype(float)
raw=lambda i,ch=1:load(R+f'raw/{i}.mp3',ch)
rms=lambda x:float(np.sqrt((x**2).mean()))
def filt(x,lo=None,hi=None):
    from scipy.signal import butter,sosfiltfilt
    if lo: x=sosfiltfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfiltfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def loop(x,xf): # the end runs into the beginning at equal power
    n=int(xf*SR); a=np.sin(np.linspace(0,np.pi/2,n))[:,None]; y=x[n:].copy(); y[-n:]=y[-n:]*a[::-1]+x[:n]*a; return y
def level(x,w=.12): # even out slow swells of a joined loop
    n=int(w*SR); e=np.sqrt(np.convolve(np.r_[x[-n:,0],x[:,0],x[:n,0]]**2,np.hanning(n)/np.hanning(n).sum(),'same')[n:-n]+1e-7); return x*(np.median(e)/np.maximum(e,np.median(e)*.25))[:,None]**.75
def mp3(x,kb): return base64.b64encode(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-','-codec:a','libmp3lame','-b:a',f'{kb}k','-write_xing','0','-f','mp3','-'],input=x.astype('f4').tobytes(),capture_output=True).stdout).decode()
def pad(x): n=int(.3*SR); return np.vstack([x[-n:],x,x[:n]])  # periodic ends
old={k:load('',1,base64.b64decode(v)) for k,v in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/pack_v1.json')).items() if k in('squeal','wind','fire','crackle','crash','glass','plast','roll','on_800')}
W={}; info=[]
def L(k,x,ref,kb,peak=.97): x=x*(ref/rms(x)); m=np.abs(x).max(); x=np.tanh(x/peak)*peak if m>peak else x; W[k]=[mp3(pad(x),kb),round(len(x)/SR,5)]; info.append((k,'loop',round(len(x)/SR,2),round(rms(x),3),round(float(np.abs(x).max()),2),len(W[k][0])//1024))
def one(k,x,ref=None,cut=None,pre=.004,kb=96,drive=0):
    if drive: x=np.tanh(x/np.abs(x).max()*drive)
    e=np.abs(x[:,0]); s=max(0,np.argmax(e>e.max()*.12)-int(pre*SR)); x=x[s:]; x=x[:int(cut*SR)] if cut else x; n=int(min(.25,len(x)/SR*.3)*SR); x=x.copy(); x[-n:]*=np.linspace(1,0,n)[:,None]**1.5; x*=(ref or .95)/np.abs(x).max(); W[k]=[mp3(x,kb),0]; info.append((k,'shot',round(len(x)/SR,2),round(rms(x),3),round(float(np.abs(x).max()),2),len(W[k][0])//1024))
# tyres: five takes of one long skid, their steady middles joined
seg=[raw(f'os-vehicles-002-v{i}')[int(.62*SR):int(2.02*SR)] for i in range(1,6)]; n=int(.30*SR); a=np.sin(np.linspace(0,np.pi/2,n))[:,None]; y=seg[0]
for s in seg[1:]: s=s*(rms(seg[0])/rms(s)); y=np.vstack([y[:-n],y[-n:]*a[::-1]+s[:n]*a,s[n:]])
L('squeal',level(loop(filt(y,180),.30)),rms(old['squeal']),96)
L('wind',loop(filt(raw('tx-wind-024')[SR*3:SR*15],60),2.),rms(old['wind']),64)
L('fire',loop(filt(raw('tx-fire-012')[SR*8:SR*22],45),2.)*1.0+.55*(lambda q:q*(.10/rms(q)))(loop(filt(raw('tx-fire-018')[SR*8:SR*22],45),2.)),rms(old['fire']),80)
L('crackle',loop(filt(raw('tx-fire-000')[SR*4:SR*18],350),1.5),rms(old['crackle']),96)
L('cabin',loop(filt(raw('tx-vehicles-000')[SR*5:SR*17],28),2.),.16,64)
for i,v in enumerate(('002-v1','002-v3','002-v5','010-v2')): one(f'crash.{i}',raw('os-destruction-'+v),np.abs(old['crash']).max(),2.4,drive=3.2)
for i,v in enumerate((1,3,4)): one(f'glass.{i}',filt(raw(f'os-windows-010-v{v}'),90),np.abs(old['glass']).max(),1.3,drive=2.2)
for i,v in enumerate((1,3)): one(f'plast.{i}',filt(raw(f'os-plastic-000-v{v}'),120),np.abs(old['plast']).max(),.9,drive=2)
# the horn: two discs like on a real car, 410 and 514 Hz, each a loop of its own (Soundbox, Stable Audio 3.0 SFX, seed 100)
def tone(k,rate,kb=80):
    x=load(os.path.dirname(os.path.abspath(__file__))+'/horn.wav')[:,0]; x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x); w=441; e=np.array([np.sqrt((x[i:i+w]**2).mean()) for i in range(0,len(x)-w,w)]); on=e>.5*np.percentile(e,95); b=c=t=0
    for i,v in enumerate(on):
        c=c+1 if v else 0
        if c>b: b,t=c,i-c+1
    y=filt(x[(t+8)*w:(t+b-8)*w][:,None],200)[:,0]; n=int(.12*SR); best=(-1,0)
    for L_ in range(int(1.1*SR),len(y)-n,3): c=float((y[:n]*y[L_:L_+n]).sum()/np.sqrt((y[:n]**2).sum()*(y[L_:L_+n]**2).sum())); best=max(best,(c,L_))
    c,L_=best; f=np.linspace(0,1,n); z=y[:L_+n].copy(); z[:n]=z[:n]*f+z[L_:L_+n]*(1-f); z=z[:L_][:,None]; print(k,'joint',round(c,3)); L(k,level(z,.05),.19,kb)
tone('horna',1.); tone('hornb',514/410)
one('start',filt(raw('os-vehicles-010-v1'),30),.95,1.9,.001); one('hb',filt(raw('os-mechanical-010-v1'),90),.9,.9)
json.dump(W,open(O+'world.json','w'),separators=(',',':')); json.dump({k:v for k,v in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/pack_v1.json')).items() if k not in('squeal','wind','fire','crackle','crash','glass','plast')},open(O+'pack.json','w'))
def amb(k,i,a,b,ref,lo=70,mix=None):
    x=filt(raw(i,2)[int(a*SR):int(b*SR)],lo); x=x*(ref/rms(x))
    if mix: y=filt(raw(mix[0],2)[int(a*SR):int(b*SR)],lo); x=x+y*(mix[1]/rms(y))
    x=loop(x,3.); m=np.abs(x).max(); x=x*min(1,.95/m); json.dump([mp3(pad(x),80),round(len(x)/SR,5)],open(O+f'amb_{k}.json','w')); info.append(('amb_'+k,'amb',round(len(x)/SR,1),round(rms(x),3),round(float(np.abs(x).max()),2),os.path.getsize(O+f'amb_{k}.json')//1024))
amb('city','amb-town-0008',40,79,.072); amb('cityn','amb-town-0004',30,69,.08); amb('wood','amb-forest-0040',20,59,.07,90,('tx-wind-000',.03)) if len(raw('tx-wind-000'))>59*SR else amb('wood','amb-forest-0040',20,59,.075,90); amb('woodn','tx-nature-002',1,41,.05,120); amb('snow','tx-wind-000',1,41,.08,60)
for i in info: print(*i)
print('old rms',{k:round(rms(v),3) for k,v in old.items()}); print('world.json',os.path.getsize(O+'world.json')//1024,'KB')
