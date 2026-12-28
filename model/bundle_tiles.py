"""Pieces of the map outside the first hundred go to the page four to a file: neighbours are needed together anyway."""
import os,json,sys,collections
S='/tmp/claude-0/s/013309093350/scratchpad/'; O=S+'wide/out/'; P='/home/user/gloria-y33/page/city/ros/'; old={f for f in os.listdir(S+'ros_old')}
T=sorted(f for f in os.listdir(O) if f[0] in '-0123456789'); one=[f[:-5] for f in T if f in old]; G=collections.defaultdict(list)
for f in T:
    if f not in old: i,j=map(int,f[:-5].split('_')); G[(i//2,j//2)].append(f)
for f in os.listdir(P): os.remove(P+f)
for f in one: open(P+f+'.json','w').write(open(O+f+'.json').read())
for (i,j),L in G.items(): open(f'{P}b{i}_{j}.json','w').write('{'+','.join(f'"{f[:-5]}":{open(O+f).read()}' for f in L)+'}')
A=json.load(open(O+'all.json')); A['m']['one']=one; json.dump(A,open(P+'all.json','w'),ensure_ascii=False,separators=(',',':')); z=[os.path.getsize(P+f) for f in os.listdir(P)]; print('files',len(z),'bundles',len(G),'MB',round(sum(z)/1e6,1),'largest bundle KB',max(os.path.getsize(f'{P}b{i}_{j}.json') for i,j in G)//1024)
