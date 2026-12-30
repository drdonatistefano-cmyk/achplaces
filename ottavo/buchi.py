import json,sys,re,collections
sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
WDG=set(); import glob
for g in glob.glob('/home/claude/pub/sorgenti/data/spec-*.txt'): WDG|=set(re.findall(r'\bQ\d{3,}\b',open(g).read()))
print('guida',len(A.G),A.G[0])
T=json.load(open('../settimo/trovati.json')); 
def pt(c):
    m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',c or ''); return [float(m[2]),float(m[1])] if m else None
GEN=set('nuraghe nuraghi nuragico complesso villaggio tomba tombe giganti domus janas necropoli museo civico archeologico sito area pozzo sacro santuario'.split())
def ingu(n,q):
    a=A.par(n)-GEN
    for d,g in A.vicini(q,3):
        b=A.par(g[1])-GEN
        if d<.12: return g[1]
        if a and b and (a&b) and d<2.5: return g[1]
    return A.gia(n,q)
R={}
for k in sys.argv[1:]:
    D=json.load(open(f'wd-{k}.json')); C=collections.Counter(); o={}
    for i,x in D.items():
        if x['chiuso']: C['chiuso/abolito']+=1; continue
        q=pt(x['c'])
        if not q: C['senza punto']+=1; o[i]=x; continue
        if i in WDG or ingu(x['n'],q): C['in guida']+=1; continue
        C['MANCA']+=1; C['manca con foto']+=bool(x['img'] or x['cat']); C['manca con sito']+=bool(x['sito']); C['manca con testo già letto']+=i in T
        x['q']=q; o[i]=x
    print(k,len(D),dict(C)); json.dump(o,open(f'buchi-{k}.json','w'),ensure_ascii=False)
