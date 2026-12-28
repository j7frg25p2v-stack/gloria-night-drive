"""Loops of the Vesta's engine: a plain four, evenly fired, one pipe with a big silencer. Same model as the V6 (firing order, pipes, gas noise; silencer response: engine-sim by Ange Yaghi, MIT)."""
import os,sys,json,base64,subprocess,numpy as np
S='/tmp/claude-0/s/013309093350/scratchpad/snd'; os.chdir(S); sys.path.insert(0,S); from synth import *
r=np.random.default_rng(11)
def engine4(rpm,load,dur=2.0):
    Tc=120/rpm; nc=max(6,round(dur/Tc)); n=int(round(nc*Tc*SR)); Tc=n/SR/nc; bank=np.zeros(n); nz=np.zeros(n); intake=np.zeros(n); mech=np.zeros(n); cyl=1+r.normal(0,.030,4); dl=np.array([0,.00035,.00022,.00048])
    f=rpm/6200; amp=.18+.82*load; t1=.0026/(1+1.3*f)*(1+.25*load); t0=.00020+.00025*(1-load); jit=.045+.065*(1-load)*(1-.6*f); L=int(min(.040,Tc*.62)*SR); u=np.arange(L)/SR
    for c in range(nc):
        for k in range(4):
            a=amp*cyl[k]*(1+r.normal(0,jit)); ts=(c+k/4)*Tc+dl[k]+r.normal(0,Tc*.0010*(1.6-load)); i0=int(ts*SR); w=u+(-(ts*SR-i0)+1)/SR; q=a*(1-np.exp(-w/t0))*np.exp(-w/t1); h=Tc*.25; q+=a*.18*np.where(w<h,np.sin(np.pi*np.clip(w/h,0,1))**2,0); idx=(i0+np.arange(L))%n; bank[idx]+=q; nz[idx]+=np.abs(q)**1.15*r.standard_normal(L)
            s0=int((ts-Tc*.30)*SR); H=int(Tc*.26*SR); v=np.sin(np.pi*np.arange(H)/H)**1.4; intake[(s0+np.arange(H))%n]+=-v*(.25+.75*load)*cyl[k]
            for m in(.06,.19,.31): s=int((ts+Tc*m+r.normal(0,.0002))*SR); K=int(.004*SR); mech[(s+np.arange(K))%n]+=r.normal(1,.3)*np.exp(-np.arange(K)/SR/.0006)*r.standard_normal(K)
    x=bank-bank.mean(); y=cf(x+nz*(.42+.45*load)*(.7+.8*f),chain(lp(2300*(.5+.7*load),1),hp(24,1))); q=np.fft.rfftfreq(n,1/SR); X=np.fft.rfft(y)/(1+.44*np.exp(-2j*np.pi*q*.0142)*lp(800,1)(q))/(1+.55*np.exp(-2j*np.pi*q*.0262)*lp(380,1)(q)); ex=np.fft.irfft(X,n); d=np.gradient(ex)*SR/900; src=.45*ex/ex.std()+.55*d/d.std()
    y=.85*ccv(src,irA)+.30*ccv(src,irB)+.20*ccv(src,irC); y=cf(y,chain(hp(34,2),pk(120,1.1,3),pk(290,1.3,3.5),pk(620,1.2,2.5+1.5*load),lp(2600+3600*load*(.4+.6*f),1),lp(8000,2))); y/=y.std()
    I=np.gradient(intake); I=cf(I/I.std()+.35*r.standard_normal(n)*np.clip(-intake,0,None)/max(1e-6,np.abs(intake).max()),chain(hp(90,1),pk(410,1.6,8),pk(930,2,5),lp(1700+1500*f,2))); I/=I.std()+1e-9; me=cf(mech,chain(hp(1000,2),pk(3600,1.4,6),lp(8000,2))); me/=me.std(); y=y+I*(.26+.46*load)*(.40+.65*f)+me*(.17*(1-.5*load))*(.7+.6*f)
    C=np.array([44,88,177,354,707,1414,2828,5657,11314.]); T_=np.array([-20,-7.5,-5,-4.5,-7,-10.5,-15.5,-23,-34.])*load+np.array([-18,-6,-4.2,-5.5,-10.5,-14.5,-18,-26,-37.])*(1-load); y/=y.std()
    for _ in range(8):
        P=np.abs(np.fft.rfft(y))**2; v=np.array([P[(q>=c/1.4142)&(q<c*1.4142)].sum() for c in C]); v=10*np.log10(v/v.sum()+1e-12); G=np.clip(T_-v,-9,12); lo_=C<rpm/30*.75; G[lo_]=np.minimum(G[lo_],0); y=cf(y,lambda f:10**(np.interp(np.log(np.maximum(f,20)),np.log(C),G)*.6/20))
    y/=y.std(); y=np.tanh(y*.24*(1+.7*load)); return y/np.sqrt((y*y).mean())
O={}; b=0
for q in RP:
    for l,L in(('off',0.),('on',1.)):
        y=engine4(q,L)*.16; p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','flac','-sample_fmt','s16','-compression_level','12','-f','flac','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stdout; O[f'{l}_{q}']=base64.b64encode(p).decode(); b+=len(p)
json.dump(O,open('/home/user/gloria-y33/page/snd/i4.json','w'),separators=(',',':')); print(len(O),'loops',b//1024,'KB')
