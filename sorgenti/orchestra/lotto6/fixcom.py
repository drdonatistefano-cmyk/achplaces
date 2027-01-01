import json,sys,re,math
sys.path[:0]=['/home/claude/lavoro/acque','/home/claude/lavoro']
import os;os.chdir('/home/claude/lavoro/acque')
import controlla as K
O=json.load(open('/home/claude/lavoro/nono/g6.json'));src=open('/tmp/ricava.py').read().split("from urllib.parse")[0];exec(src)
R=[]
for x in O:
    q=x['q'];d=None
    for r in(0,.005,.012,.025,.04):
        for i,j in((0,0),(r,0),(-r,0),(0,r),(0,-r),(r,r),(-r,-r),(r,-r),(-r,r)):
            d=K.CF.dentro(q[0]+i*.8,q[1]+j)
            if d: break
        if d: break
    if not d: continue
    x['com'],x['pv'],x['istat']=d[0],d[1],d[2]
    if gia(x): continue
    g=K.A.gia(x['n'],q)
    if g: continue
    x['i']=len(R);R.append(x)
json.dump(R,open('pacchi/g1-candidati.json','w'),ensure_ascii=False)
import collections;print(len(R),collections.Counter(x['tipo'] for x in R).most_common())
g=collections.defaultdict(list)
for x in R: g[x['tipo']].append(f"{x['i']} {x['n']} ({x['com']})")
for t in g:
    if t not in('mon|Ville','mon|Castelli','sacro|Santuari','sacro|Oratori','mon|Teatri','arch|Altro','musei|Pittura','arch|Romani','mon|Torri','sacro|Conventi','mon|Fortezze','musei|Archeologici'): print('##',t);print('; '.join(g[t]))
