"""vicini.py: per ogni candidato non usato i luoghi della guida a meno di 250 m o con parole in comune nello stesso comune; scrive liberi.json"""
import json,re,math,collections,unicodedata,glob
P=json.load(open('/home/claude/pub/sorgenti/data/coord-luoghi.json'));L=json.load(open('/home/claude/lavoro/acque/pacchi/g1-candidati.json'))
n=lambda s:re.sub(r'[^a-z0-9]+','-',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))).strip('-')
V=set('del della dei delle dell degli san santa santo sant museo museale chiesa basilica civico comunale monumentale monumento fontana ponte cimitero convento eremo santuario casa riserva naturale orientata regionale parco villa palazzo teatro torre duomo osservatorio astronomico castello oratorio monte maria madonna storico statale nazionale citta centro pinacoteca'.split())
w=lambda s:{x for x in n(s).split('-') if len(x)>2 and x not in V}
G=collections.defaultdict(list);C=collections.defaultdict(list)
for k,q in P.items(): G[(round(q[0]*100),round(q[1]*100))].append((k,q));C[k.split('--')[0].rsplit('-',1)[0]].append(k)
u=set()
for f in glob.glob('[jkl].txt'): u|={int(l.split('|')[0]) for l in open(f) if l.split('|')[0].isdigit()}
R={}
for i,x in enumerate(L):
    if i in u: continue
    a,b=round(x['q'][0]*100),round(x['q'][1]*100);v=[]
    for da in(-1,0,1):
        for db in(-1,0,1):
            for k,q in G[(a+da,b+db)]:
                d=111*math.hypot(q[0]-x['q'][0],(q[1]-x['q'][1])*.74)
                if d<.25: v.append((round(d*1000),k.split('--')[1][:38]))
    c=n(x['com'].split('/')[0]);m=[k.split('--')[1][:38] for k in C[c] if w(k.split('--')[1])&(w(x['n'])-w(c))]
    R[i]=(sorted(v)[:4],m[:4])
json.dump(R,open('liberi.json','w'))
