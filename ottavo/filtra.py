import json,sys,re,collections,math
sys.path[:0]=['/home/claude/lavoro']; import acque1 as A
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
FE=json.load(open('/home/claude/lavoro/comuni.geojson'))['features']; GEO=[shape(f['geometry']) for f in FE]; TR=STRtree(GEO)
def dentro(q):
    p=Point(q[1],q[0])
    for i in TR.query(p):
        if GEO[i].contains(p): z=FE[i]['properties']; return z['name'],z['prov_acr'],z['com_istat_code']
NOMI={}
for f in FE:
    z=f['properties']
    for n in z['name'].split('/'): NOMI.setdefault(A.sl(n),[]).append((z['name'],z['prov_acr'],z['com_istat_code'],z['reg_name']))
import os
SITI={}
for r in open('/home/claude/ristoranti-archivio/contatti/letture/portali/comuni-siti.csv',encoding='utf8'):
    SITI[r.strip()]=1
GEN=set('nuraghe nuraghi nuragico nuragica complesso villaggio tomba tombe giganti domus janas necropoli museo musei civico civica archeologico archeologica sito area pozzo sacro santuario parco nazionale comunale etnografico storico storica arte centro raccolta collezione antiquarium diocesano san santa pinacoteca galleria etrusco etrusca etrusche etruschi romana romano castello palazzo villa casa della citta'.split())
def ingu(n,q):
    a=A.par(n)-GEN; s=A.sl(n)
    for d,g in A.vicini(q,4):
        b=A.par(g[1])-GEN
        if d<.1 : return g[1]
        if a and b and (a<=b or b<=a) and d<3: return g[1]
        if a and b and len(a&b)/len(a|b)>=.5: return g[1]
        if a and any(w in A.sl(g[0]+' '+str(g[5])) for w in a if len(w)>5) and d<.8: return g[1]
        if not a and d<1 and A.par(n)&A.par(g[1])&{'museo','necropoli','nuraghe'}: return g[1]
    r=A.gia(n,q); return r
if __name__=='__main__':
    S=json.load(open('ottavo/scoperte.json')); C=collections.Counter(); O={}
    W=[]
    for k in('nuraghi','giganti','janas','etruschi','archeo','musei'):
        for i,x in json.load(open(f'ottavo/buchi-{k}.json')).items():
            if x.get('q'): W.append((i,x))
    IW=collections.defaultdict(list)
    for i,x in W: IW[int(x['q'][0]*10),int(x['q'][1]*10)].append((i,x))
    for k,t,u,q,x,f in S:
        if isinstance(q,str): q=[float(z) for z in re.findall(r'[-\d.]+',q)[:2]]
        if not q or not(35<q[0]<47.2 and 6<q[1]<19): C[k,'senza punto']+=1; q=None
        z=dentro(q) if q else None
        if q and not z: C[k,'fuori']+=1; continue
        g=ingu(t,q) if q else None
        if g: C[k,'in guida']+=1; continue
        ky=(A.sl(t),z[2] if z else f); C[k,'manca' if q else 'da localizzare']+=1
        O.setdefault(ky,{'k':k,'n':t,'q':q,'z':z,'f':[]})['f'].append((u,x,f))
    print(sorted(C.items())); L=list(O.values()); print(len(L)); json.dump(L,open('ottavo/cand0.json','w'),ensure_ascii=False)
    for k in('nur','etr','arc','mus'):
        P=[y for y in L if y['k']==k and y['q']]; print('##',k,len(P),collections.Counter(y['z'][1] for y in P).most_common(12)); print([(y['n'],y['z'][0],y['f'][0][2][:18]) for y in P[::max(1,len(P)//45)]])
