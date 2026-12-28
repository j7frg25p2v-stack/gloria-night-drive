"""split build groups into one small file per selectable part + a manifest"""
import base64,json,glob,os,re
os.makedirs('../page/parts',exist_ok=True); M={}
def grp(n):
    m=re.match(r'([fr]_[a-z]+)',n); return m.group(1) if m else n
for g in ['body','fronts','rears','sides','aero','misc','wheels']:
    h=json.load(open(f'../assets/{g}.json')); b=open(f'../assets/{g}.bin','rb').read(); files={}
    for n,d in h.items():
        f=g if g in('body','misc','wheels') else grp(n); buf=files.setdefault(f,bytearray())
        while len(buf)%4: buf.append(0)
        L=d['v']*12+d['t']*3*(4 if d['v']>65535 else 2); M[n]={**d,'o':len(buf),'f':f}; buf+=b[d['o']:d['o']+L]
    for f,buf in files.items(): open(f'../page/parts/{f}.json','w').write('{"b64":"'+base64.b64encode(buf).decode()+'"}'); print(f,len(buf)//1024,'KB')
json.dump(M,open('../page/parts/manifest.json','w'))
