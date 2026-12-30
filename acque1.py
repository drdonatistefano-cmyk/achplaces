import json,re,collections,math,unicodedata,glob
sl=lambda s:re.sub(r'[^a-z0-9]+',' ',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))).strip()
V=set('di del della dei delle degli e il la lo le gli i da a al alla in sul su con per d l un una spiaggia spiagge lago laghi lido fiume torrente parco riserva naturale naturali regionale statale oasi area protetta marina wwf lipu mare baia cala cascata cascate punta orientata biotopo isola regionali costa litorale lungomare'.split())
par=lambda s:{w for w in sl(s).split() if w not in V and len(w)>2}
km=lambda a,b:math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.3*math.cos(math.radians(a[0])))
G=[]
for f in glob.glob('/home/claude/pub/viaggio/d/*.json'):
    for x in json.load(open(f))['l']: G.append((x[0],x[1],[x[3],x[4]],x[6],x[7],x[12]))
GR=collections.defaultdict(list)
for g in G: GR[(int(g[2][0]*10),int(g[2][1]*10))].append(g)
def vicini(q,r):
    k=(int(q[0]*10),int(q[1]*10))
    for a in(-1,0,1):
        for b in(-1,0,1):
            for g in GR[(k[0]+a,k[1]+b)]:
                d=km(q,g[2])
                if d<=r: yield d,g
def gia(n,q):
    p=par(n); s=sl(n)
    for d,g in vicini(q,8):
        gp=par(g[1]); gs=sl(g[1])
        if s==gs or (p and p<=gp and d<6) or (gp and gp<=p and g[3]==3 and d<3) or (p and gp and len(p&gp)/len(p|gp)>=.6 and d<5) or (g[3]==3 and p and p<=par(g[5] or '') and d<1.5): return g[0]
    return None
if __name__=='__main__':
    L=[json.loads(l) for l in open('/home/claude/ristoranti-archivio/contatti/letture/portali/nuovi.jsonl')]
    AC={'natura/Mare e spiagge','natura/Laghi e fiumi','natura/Parchi e riserve naturali','natura/Grotte e geositi',"natura/Paesaggi e zone d'interesse",'locale/Angoli nascosti'}
    RX=re.compile(r'spiagg|\bcal[ae]\b|\bbai[ae]\b|lido\b|litoral|lagh?[io]\b|laghett|fium|torrent|cascat|oasi|marin[ae] protett|gol[ae]\b|forr[ae]|pozz[ae]|stagn|lagun|foce|scoglier|faraglion|sorgent|terme|marmitt|\bdun[ae]\b|isol[aeo]|riserv|palud|zona umida|biotop|grott|arco natural|punta\b|capo\b|promontor|piscin[ae] natural|orrid|canyon|salin[ae]|valle|torbier|bosco|foresta|parco natural|parco region|parco nazion',re.I)
    C=collections.Counter(); o=[]
    for x in L:
        if x['cat'] not in AC and not (x['cat'].startswith('natura') or 'Terme' in x['cat']) or not RX.search(x['n']) and x['cat'] not in('natura/Mare e spiagge','natura/Laghi e fiumi'): continue
        if not x.get('q'): C['senza punto']+=1; continue
        t=sum(len(f['x']) for f in x['fonti']); m=max(len(f['x']) for f in x['fonti'])
        if m<350: C['poco testo']+=1; continue
        g=gia(x['n'],x['q'])
        if g: C['già in guida']+=1; continue
        o.append(x)
    # doppioni fra loro
    o.sort(key=lambda x:-sum(len(f['x']) for f in x['fonti'])); T=[]
    for x in o:
        p=par(x['n']); d=next((y for y in T if km(x['q'],y['q'])<4 and (sl(x['n'])==sl(y['n']) or p and par(y['n']) and (p<=par(y['n']) or par(y['n'])<=p))),None)
        if d: d['fonti']+=[f for f in x['fonti'] if f['u'] not in {z['u'] for z in d['fonti']}]; C['doppione']+=1
        else: T.append(x)
    print(len(T),C); print(collections.Counter(x['cat'] for x in T)); print(collections.Counter(re.sub('^www.','',f['u'].split('/')[2]) for x in T for f in x['fonti']).most_common(45)); print(collections.Counter(x['pv'] for x in T).most_common(30))
    json.dump(T,open('/home/claude/lavoro/acque-portali.json','w'),ensure_ascii=False)
    import random; random.seed(1); print([(x['n'],x['c'],x['cat'].split('/')[1][:8]) for x in random.sample(T,60)])
