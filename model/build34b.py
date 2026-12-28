"""Tuning parts for the Y34: the blue car of the owner's second set of photographs and the kits that can be ordered (K-Break, Aimgain, Super Made, Junction Produce), after the sellers' pictures"""
import sys; from build34 import *; import build34 as A, body34 as B; import os,json,base64,pickle,time
MK=[(1.914,.374),(2.020,.374),(2.030,.302),(1.938,.304)]; PILL=lambda p:np.sqrt((np.clip((p[...,0]-1.925)/.075,0,1)*.075+1.925-p[...,0])**2+(p[...,2]-.352+.18*(np.clip(p[...,0],1.925,2.0)-1.925))**2+1e-12)-.0235
ST=lambda p:p[...,2]-I(p[...,0],[1.5,1.72,2.05,2.12,2.24],[.582,.578,.572,.556,.540])
def fb(zb,ext=None):
    def f(p): b=fbase(p,zb=zb,top=.70); return ext(p,b) if ext else b
    return f
def fkit(name,zb,holes,slats=(),ext=None,steps=(),lines=(),mk=(MK,.010),extra=None,ywall=.72):
    B.FINE[0]=.0085; Bf=fb(zb,ext); sk=lambda c:(np.abs(Bf(c))<.013)&(c[:,0]>1.5)
    def F(p):
        b=Bf(p); y,z=ay(p),p[...,2]; f=b
        for pts,r,dep,k in holes: d=poly(y,z,pts,r) if len(pts)>1 else np.hypot(y-pts[0][0],z-pts[0][1])-pts[0][2]; f=smax(f,-np.maximum(d,-(b+dep)),k)
        for zc,t,y0,y1,d0,d1 in slats: zz=zc if not callable(zc) else zc(y); f=smin(f,np.maximum(np.maximum(np.abs(z-zz)-t,np.maximum(y-y1,y0-y)),np.maximum(b+d0,-(b+d1))),.004)
        if extra: f=extra(p,b,f)
        return cut_arch(f,p)
    m=surf(F,(1.44,-.03,min(zb-.02,.12)),(2.34,.98,.67),.0050,faces=26000,agg=2)
    for pts,r,dep,k in holes: m.refine(lambda p,pts=pts,r=r:poly(ay(p),p[...,2],pts,r) if len(pts)>1 else np.hypot(ay(p)-pts[0][0],p[...,2]-pts[0][1])-pts[0][2],.0075,.0042,lambda c:(np.abs(Bf(c))<.020)&(c[:,0]>1.5),5)
    for zc,t,y0,y1,d0,d1 in slats: m.refine(lambda p,zc=zc,t=t:np.abs(p[...,2]-(zc(ay(p)) if callable(zc) else zc))-t,.0032,.0050,lambda c,y1=y1:(c[:,1]<y1+.01)&(c[:,0]>1.7)&(Bf(c)>-.045),4)
    for q,dl in steps: [m.split(q,d,lambda c:sk(c)) for d in dl]
    for q,mask in lines: m.line(q,.0024,lambda c:sk(c)&mask(c))
    tp=lambda p:p[...,2]-ZF(ay(p)); al=lambda c:c[:,0]>1.46; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1)
    m.region((mk if callable(mk) else lambda p:poly(p[...,0],p[...,2],*mk)),50,.003,lambda c:(c[:,1]>.68)&(Bf(c)>-.012))
    b=Bf(m.V)[m.T].max(1); c=m.cen(); m.lab[(b<-.017)&(m.lab==0)&(c[:,2]>zb+.028)&(c[:,1]<ywall)]=9; m.lab[(b<-.13)|(c[:,0]<1.455)]=-1; m.finish(); return {name:m.part([0]),name+'_in':m.part([9]),name+'_mk':m.part([50])}
def blade(z0,z1,out,k=.016,sharp=.008):
    def f(p,b): z=p[...,2]; o=out(p) if callable(out) else out; return smin(b,smaxs(sharp,b-o,z0-z,z-z1),k)
    return f
# ---- fronts
def f_br():         # the blue car: slot with slats and square fog lamps, lip with openings
    def ext(p,b):
        z,y=p[...,2],ay(p); b=b-.0045*ss(-.0025,.0025,ST(p))*ss(.50,.56,y); lz=.288+.016*ss(.55,.80,y); return b-.013*ss(.004,-.007,z-lz)
    lz=lambda p:p[...,2]-(.288+.016*ss(.55,.80,ay(p)))
    return fkit('f_br',.165,[([(-.4,.432),(.492,.440),(.492,.340),(-.4,.334)],.008,.055,.004),([(.503,.444),(.715,.458),(.722,.362),(.503,.336)],.008,.020,.004),([(-.4,.268),(.46,.268),(.505,.238),(.47,.206),(-.4,.203)],.018,.060,.008),([(.545,.272),(.690,.282),(.700,.240),(.550,.222)],.014,.040,.006)],ext=ext,steps=[(lambda p:np.where(ay(p)>.45,ST(p),1.),(-.0025,.0025)),(lz,(-.007,.004))],lines=[(lz,lambda c:c[:,1]<9)],mk=PILL)
def f_kb():
    band=lambda p:np.maximum(np.maximum(p[...,2]-(I(p[...,0],[1.5,2.05,2.24],[.580,.572,.556])),I(p[...,0],[1.5,2.05,2.24],[.508,.500,.484])-p[...,2]),.47-ay(p))
    def ext(p,b): z=p[...,2]; b=b-.0065*ss(.003,-.003,band(p)); return b-.010*ss(.330,.235,z)
    return fkit('f_kb',.140,[([(-.4,.418),(.395,.408),(.350,.352),(.292,.306),(-.4,.304)],.012,.060,.007),([(.424,.408),(.548,.412),(.548,.322),(.398,.312)],.010,.034,.006),([(.612,.366,.056)],0,.020,.010),([(.612,.366,.043)],0,.052,.003)],slats=[(lambda y:.337+.018*ss(.35,.55,y),.0050,0,.565,-.001,.030),(lambda y:.374+.008*ss(.35,.55,y),.0050,0,.565,-.001,.030)],ext=ext,steps=[(band,(-.003,.003))])
def f_ag():
    lz=lambda p:p[...,2]-(.262+.040*ss(.45,.82,ay(p)))
    def ext(p,b): z,y=p[...,2],ay(p); b=b-.0045*ss(-.0025,.0025,ST(p))*ss(.50,.56,y); q=lz(p); return b+.012*np.exp(-((q-.020)/.024)**2)-.022*ss(.004,-.020,q)
    return fkit('f_ag',.142,[([(-.4,.402),(.432,.400),(.470,.378),(.418,.318),(-.4,.312)],.012,.055,.006),([(.492,.398),(.545,.398),(.545,.340),(.470,.332)],.008,.028,.005),([(.578,.402),(.700,.406),(.718,.372),(.690,.342),(.590,.340)],.012,.016,.004)],slats=[(.358,.0045,0,.44,.018,.05)],ext=ext,steps=[(lambda p:np.where(ay(p)>.45,ST(p),1.),(-.0025,.0025)),(lz,(.004,-.020))])
def f_sm():
    def ext(p,b): z,y=p[...,2],ay(p); return b-.012*ss(.44,.25,z)-.008*ss(.55,.80,y)*ss(.40,.25,z)
    return fkit('f_sm',.138,[([(-.4,.424),(.352,.418),(.338,.314),(-.4,.310)],.010,.065,.006),([(.402,.432),(.560,.422),(.668,.318),(.432,.316)],.016,.055,.007),([(.415,.258),(.655,.264),(.668,.216),(.440,.208)],.010,.014,.005)],slats=[(.366,.0085,0,.345,.004,.04)],ext=ext)
def f_jp():
    lz=lambda p:p[...,2]-(.300+.012*ss(.4,.8,ay(p)))
    def ext(p,b): z,y=p[...,2],ay(p); q=lz(p); return b+.010*np.exp(-((q+.030)/.030)**2)-(.016+.020*ss(.35,.80,y))*ss(-.020,-.110,q)
    return fkit('f_jp',.128,[([(-.4,.408),(.500,.404),(.470,.346),(-.4,.342)],.012,.050,.006),([(.572,.402),(.705,.408),(.712,.352),(.572,.344)],.010,.018,.004)],slats=[(.376,.0045,0,.49,.016,.05)],ext=ext,steps=[(lz,(-.020,))])
# ---- rears
def rkit(name,zb,ext=None,cuts=(),lines=(),steps=(),faces=30000,full=False):
    B.FINE[0]=.0085
    def Br(p): b=rbase(p,zb=.10,top=.84); b=ext(p,b) if ext else b; return smax(b,(zb(p) if callable(zb) else zb)-p[...,2],.016)
    sk=lambda c:(np.abs(Br(c))<.011)&(c[:,0]<-1.70)
    def F(p):
        b=Br(p); f=b
        for q,dep in cuts: f=smax(f,-np.maximum(q(p),-(b+dep)),.007)
        return cut_arch(f,p)
    m=surf(F,(-2.66,-.98 if full else -.03,.11),(-1.62,.98,.83),.0056 if full else .0052,faces=int(faces*(1.7 if full else 1)),agg=2,sym=not full)
    for q,dep in cuts: m.refine(q,.0075,.0048,lambda c:(np.abs(Br(c))<.020)&(c[:,0]<-1.70),5)
    for q,dl in steps: [m.split(q,d,sk) for d in dl]
    for q in lines: m.line(q,.0024,sk)
    tp=lambda p:p[...,2]-ZR(S(p)); al=lambda c:c[:,0]<-1.62; m.split(tp,0.,al); m.bevel(tp,0.,-1,al); m.label(lambda c:tp(c)>0,-1)
    b=Br(m.V)[m.T].max(1); c=m.cen(); m.lab[(b<-.017)&(m.lab==0)]=9; m.lab[(b<-.11)|(c[:,0]>-1.70)]=-1; m.finish(); return {name:m.part([0]),name+'_in':m.part([9])}
def r_kb():
    band=lambda p:np.maximum(p[...,2]-.672,.598-p[...,2]); ln=lambda p:np.where(S(p)>.60,p[...,2]-.300,1.)
    ext=lambda p,b:b-.0060*ss(.003,-.003,band(p))*ss(.30,.36,ay(p))-.009*ss(.40,.24,p[...,2])
    return rkit('r_kb',lambda p:.172+.088*ss(.70,.52,S(p)),ext,lines=[ln],steps=[(band,(-.003,.003))])
def r_ag():
    lz=lambda p:p[...,2]-.338; ext=lambda p,b:b-.012*ss(.003,-.007,lz(p))-.004*ss(-.0025,.0025,p[...,2]-.690)*ss(.30,.36,ay(p))
    return rkit('r_ag',.205,ext,cuts=[(lambda p:np.maximum(np.hypot((p[...,1]-.505)/2.0,p[...,2]-.228)-.062,p[...,0]+2.2),.10)],lines=[lz],steps=[(lz,(-.007,.003))],full=True)
def r_sm():
    cr=lambda p:p[...,2]-(.470-.050*ss(.35,.80,ay(p))); ext=lambda p,b:b-.016*ss(.012,-.012,cr(p))+.026*ss(-.012,-.055,cr(p))*ss(.72,.62,ay(p))-.012*ss(.26,.18,p[...,2])
    return rkit('r_sm',.158,ext,cuts=[(lambda p:np.maximum(poly(p[...,1],p[...,2],[(.385,.292),(.600,.292),(.640,.130),(.350,.130)],.03),p[...,0]+2.2),.10)],steps=[(cr,(.012,-.012,-.055))],full=True)
def r_jp():
    lz=lambda p:p[...,2]-(.352+.010*ss(.6,1.4,S(p))); ext=lambda p,b:b-.010*ss(.004,-.006,lz(p))+.012*np.exp(-((lz(p)+.050)/.030)**2)-.026*ss(-.040,-.150,lz(p))
    return rkit('r_jp',.150,ext,cuts=[(lambda p:np.maximum(np.hypot((p[...,1]-.500)/1.25,p[...,2]-.190)-.066,p[...,0]+2.2),.10)],lines=[lz],steps=[(lz,(-.006,.004))],full=True)
# ---- sills
def skit(name,prof_,z0,z1,x=1.20,line=None,faces=11000,extra=None):
    B.FINE[0]=.0090
    def F(p):
        X,y,z=p[...,0],ay(p),p[...,2]; w=W(X,z)+prof_(X,z); f=smaxs(.008,y-w,z0-z,z-z1,W(X,z)-.050-y); f=extra(p,f,w) if extra else f; return cut_arch(smax(f,np.abs(X)-x,.010),p)
    m=surf(F,(-1.24,.70,z0-.03),(1.24,1.0,z1+.02),.0050,faces=faces,agg=2,sym=False,rx=2)
    if line: m.line(line,.0024,lambda c:c[:,1]>W(c[:,0],c[:,2])+prof_(c[:,0],c[:,2])-.006)
    m.finish(); return {name:m.part([0])}
s_kb=lambda:skit('s_kb',lambda x,z:.004+.026*ss(.312,.262,z)-.006*ss(.215,.165,z),.150,.318)
s_ag=lambda:skit('s_ag',lambda x,z:.006+.012*ss(.300,.262,z)-.010*ss(.215,.165,z),.158,.318,line=lambda p:p[...,2]-.268)
s_sm=lambda:skit('s_sm',lambda x,z:.004+.034*ss(.330,.235,z)*(1-.55*np.exp(-((x+.80)/.16)**2)),.142,.330)
s_jp=lambda:skit('s_jp',lambda x,z:.005+.010*ss(.326,.318,z)+.022*ss(.270,.200,z),.134,.336,line=lambda p:p[...,2]-.300)
# ---- top parts
def wkb():          # K-Break: a taller lip that grows out of the lid
    def F(p): x,y,z=p[...,0],ay(p),p[...,2]; xe=Xr(y,np.full_like(z,1.0)); d=x-xe; top=T(x,y)+.004+.046*ss(.150,-.012,d)**1.4; bot=T(x,y)-.004+.026*ss(.030,-.022,d); return smaxs(.004,z-top,bot-z,xe-.034-x,d-.158,y-.648+.03*ss(.02,.14,d))
    m=surf(F,(-2.52,-.02,.93),(-2.18,.70,1.12),.0036,faces=9000,agg=2); m.finish(); return dict(w_kb=m.part([0]))
def wjp():          # Junction Produce: a low wing with feet at the ends
    def F(p):
        x,y,z=p[...,0],ay(p),p[...,2]; xe=Xr(y,np.full_like(z,1.0)); d=x-xe; zc=1.050+.004*(y/.6)**2+.030*ss(.10,-.04,d); w=smaxs(.004,np.abs(z-zc)-.0065-.004*ss(-.03,.05,d),xe-.045-x,d-.110,y-.655); ft=smaxs(.006,np.abs(y-.600)-.020,np.abs(d-.030)-.055,z-zc,T(x,y)-.004-z); return smin(w,ft,.014)
    m=surf(F,(-2.54,-.02,.93),(-2.22,.72,1.13),.0036,faces=9000,agg=2); m.finish(); return dict(w_jp=m.part([0]))
def rfw():          # visor over the top of the rear window
    def F(p): x,y,z=p[...,0],ay(p),p[...,2]; q=Fbody(p)-.011-.020*ss(-1.16,-1.27,x); e=poly(y,x,[(-.7,-1.055),(.50,-1.060),(.575,-1.100),(.590,-1.245),(.50,-1.268),(-.7,-1.285)],.03); return np.maximum(smaxs(.003,np.abs(q)-.0048,e),.9-z)
    m=surf(F,(-1.34,-.02,1.24),(-1.02,.66,1.50),.0040,faces=8000,agg=2); m.finish(); return dict(rfw=m.part([0]))
def hds():          # strip along the rear edge of the bonnet
    def F(p): x,y,z=p[...,0],ay(p),p[...,2]; d=x-cowlx(y); q=Fbody(p)-.006-.010*ss(.050,-.012,d); return np.maximum(smaxs(.003,np.abs(q)-.0050,d-.085,-.016-d,y-.660),.85-z)
    m=surf(F,(.80,-.02,.90),(1.18,.70,1.04),.0040,faces=8000,agg=2); m.finish(); return dict(hds=m.part([0]))
# ---- chrome wheel of the blue car: eight wide spokes with a rib down the middle
def wheel8():
    import build_wheels as BW; pol,loc=BW.pol,BW.loc; n=8; P=2*np.pi/n
    def f8(p):
        r,a,y=pol(p); face=-.010+.004*ss(.06,.20,r); s=smaxs(.004,r-.2165,y-face,face-.020-y)
        for k in(-1,0): u,v=loc(r,a,(k+.5)*P); d=poly(u,np.abs(v),[(.124,-.05),(.124,.004),(.196,.049),(.2035,.040),(.2045,-.05)],.009); s=smax(s,-np.maximum(d,-9),.006)
        for k in(-1,0,1): u,v=loc(r,a,k*P); s=smin(s,smaxs(.0009,np.abs(v)-.0017,y-face-.0032,face-.01-y,.066-u,u-.206),.0014)
        ring=smaxs(.003,.2050-r,r-.2165,y+.004,-.034-y); return smin(s,ring,.004)
    def hub8(p):
        r,a,y=pol(p); f=smaxs(.002,r-.0665,y+.0085,-.03-y)
        for k in(-1,0,1): u,v=loc(r,a,(k+.5)*2*np.pi/5); f=smax(f,-np.maximum(np.hypot(u-.0500,v)-.0108,-.030-y),.002)
        return smin(f,smaxs(.003,r-.0275,y+.0040,-.02-y),.001)
    out={}
    for nm,F,k,rm,fc in(('w_leg',f8,8,.2195,12000),('w_legh',hub8,5,.0690,4200)):
        an=np.pi/k; hw=rm*np.sin(an)+.010; m=surf(F,(-hw,-.050,-.01),(hw,.008,rm),.0019,faces=fc,agg=2,sym=False,rx=3); nx,nz=np.cos(an),np.sin(an); a=lambda p:p[:,0]*nx-p[:,2]*nz; b=lambda p:-p[:,0]*nx-p[:,2]*nz
        F_=m.F; m.F=None; m.split(a,0.,it=0,fine=False); m.split(b,0.,it=0,fine=False); m.F=F_; c=m.cen(); m.lab[(a(c)>0)|(b(c)>0)|(c[:,2]<0)]=-1; m.lab[c[:,1]<-.044]=-1; m.finish(); out[nm]=m.part([0])
    return out
JB=dict(f_br=f_br,f_kb=f_kb,f_ag=f_ag,f_sm=f_sm,f_jp=f_jp,r_kb=r_kb,r_ag=r_ag,r_sm=r_sm,r_jp=r_jp,s_kb=s_kb,s_ag=s_ag,s_sm=s_sm,s_jp=s_jp,w_kb=wkb,w_jp=wjp,rfw=rfw,hds=hds,leg=wheel8)
FILE=lambda n:'y34_'+n if n[:2] in('f_','r_','s_') else 'y34x'
def oneb(n): t=time.time(); r=JB[n](); pickle.dump({k:(p.V,p.N,p.T) for k,p in r.items()},open(D+f'b_{n}.pkl','wb')); return n,{k:len(p.T) for k,p in r.items()},round(time.time()-t)
if __name__=='__main__':
    from multiprocessing import Pool; import contextlib,io
    with Pool(4) as pl:
        for r in pl.imap_unordered(oneb,sys.argv[1:] or list(JB)): print(*r,flush=True)
    Q='/home/user/gloria-y33/page/parts/'; M=json.load(open(Q+'manifest.json')); G={}
    for n in JB:
        if os.path.exists(D+f'b_{n}.pkl'): G.setdefault(FILE(n),[]).append(n)
    for f,L in G.items():
        O=Out()
        with contextlib.redirect_stdout(io.StringIO()):
            for n in L:
                for k,v in pickle.load(open(D+f'b_{n}.pkl','rb')).items():
                    if len(v[2]): O.add('y34_'+k,Part(*v))
                    else: M.pop('y34_'+k,None)
        M.update({k:{**v,'f':f} for k,v in O.h.items()}); open(Q+f+'.json','w').write('{"b64":"'+base64.b64encode(bytes(O.b)).decode()+'"}'); print(f,len(O.b)*4//3//1024,'KB')
    json.dump(M,open(Q+'manifest.json','w'))
