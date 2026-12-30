import json,re,collections,sys
sys.path[:0]=['/home/claude/lavoro','/home/claude/lavoro/ottavo']; import acque1 as A
from filtra import ingu,dentro,NOMI
L=json.load(open('ottavo/cand0.json'))
IT=re.compile(r'\b(della|delle|degli|che|sono|nel|nella|dal|alla|anche|si trova|è)\b')
it=lambda x:len(IT.findall(x[:1500]))
EDIF=re.compile(r'santuario d[ie]l? *(s\.|san|sant|santa|madonna|costa|castel)|santuario della|santuario del ',re.I)
W=[]
for k in('nuraghi','giganti','janas','etruschi','archeo','musei'):
    for i,x in json.load(open(f'ottavo/buchi-{k}.json')).items():
        if x.get('q'): W.append((i,x))
import re as R_
G=[];C=collections.Counter()
for y in L:
    y['f']=[f for f in y['f'] if it(f[1])>=8]
    if not y['f']: C['non italiano']+=1; continue
    if EDIF.search(y['n']) and y['k']=='etr': C['santuario']+=1; continue
    n=y['n']; m=re.match(r"([^,]{3,40}), (.+)",n)
    if 'sardegnacultura' in y['f'][0][2] and m: n=m[2]; y['com0']=m[1]
    elif not y['q']: 
        f=y['f'][0][2]
        cm=[z for z in NOMI if len(z)>3 and z.replace(' ','') in re.sub(r'[^a-z]','',f.split('.')[1] if f.startswith('comune.') else '')]
        if cm: y['com0']=NOMI[max(cm,key=len)][0][0]
    if not y['q'] and y.get('com0'):   # punto da Wikidata per nome e comune
        p=A.par(n)-set('nuraghe tomba tombe giganti necropoli domus janas museo sito archeologico'.split()); c=NOMI.get(A.sl(y['com0']))
        if p and c:
            for i,x in W:
                if p<=A.par(x['n']):
                    z=dentro(x['q'])
                    if z and z[2]==c[0][2]: y['q'],y['z'],y['wd']=x['q'],z,i;break
        y['ci']=c[0] if c else None
    y['n']=n
    if y['q']:
        if ingu(n,y['q']): C['in guida (2)']+=1; continue
        for g in G:
            if g['q'] and g['z'][2]==y['z'][2] and (A.km(g['q'],y['q'])<.15 or A.par(g['n'])==A.par(n)): g['f']+=y['f']; break
        else: G.append(y)
    else: G.append(y)
print(C,collections.Counter((y['k'],bool(y['q'])) for y in G)); json.dump(G,open('ottavo/cand1.json','w'),ensure_ascii=False)
for k in('nur','etr','arc','aff'):
    print('##',k); print([(j,y['n'],y['z'][0]) for j,y in enumerate(G) if y['k']==k and y['q']])
S=[(j,y['n'],y.get('com0','')) for j,y in enumerate(G) if not y['q'] and y['k'] in('nur','etr') and re.search('sard|comune',y['f'][0][2])]; print(len(S),S[:150])
