"""shop signs: no private persons, no junk, quotes closed. Run after build_city.py"""
import json,re
p='/home/user/gloria-y33/page/city/map.json'; d=json.load(open(p)); S=[]
for q in d['m']['shops']:
    n=re.sub(r'\s+',' ',q[0]).strip()
    if n in('Аверичева Валентина','отдел','пл. Левски','ВОДКА'): continue
    n=re.sub(r'\s*346\d{3}$','',n); n=re.sub(r'"([^"]*)$',r'«\1»',n) if n.count('"')==1 else re.sub(r'"([^"]*)"',r'«\1»',n)
    if n.count('«')>n.count('»'): n+='»'
    S.append([n,*q[1:]])
print(len(d['m']['shops']),'->',len(S),[s[0] for s in S if '«' in s[0]]); d['m']['shops']=S; json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
