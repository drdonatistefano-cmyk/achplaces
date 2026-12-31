"""Prima di montare: per ogni scheda nuova i luoghi della guida a meno di 130 m e quelli dello stesso comune con una parola in comune.
Uso: python3 doppioni.py zona [zona…]   (31/12/2026: controlla.py ne lasciava passare 10 su 86, nomi diversi per lo stesso luogo)"""
import json,re,sys,math,collections,unicodedata
P=json.load(open('/home/claude/pub/sorgenti/data/coord-luoghi.json'));S0=[json.loads(l) for z in sys.argv[1:] for l in open(f'/home/claude/lavoro/acque/schede/{z}.jsonl')]
n=lambda s:re.sub(r'[^a-z0-9]+','-',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))).strip('-')
V=set('del della dei delle dell san santa santo sant museo chiesa basilica monumentale monumento fontana fonte ponte cimitero convento eremo santuario casa civico madonna parco villa palazzo'.split())
w=lambda s:{x for x in s.split('-') if len(x)>2 and x not in V}
C=collections.defaultdict(list)
for k in P: C[k.split('--')[0].rsplit('-',1)[0]].append(k)
for s in S0:
    c=n(s['com']);pid=n(s['nome'])[:40]
    v=[k for k,q in P.items() if 111*math.hypot(q[0]-s['q'][0],(q[1]-s['q'][1])*.74)<.13];m=[k for k in C[c] if w(k.split('--')[1])&(w(n(s['nome']))-w(c))]
    r=[k.split('--')[1] for k in dict.fromkeys(v+m) if not k.split('--')[1].startswith(pid[:38])]
    if r: print(s['nome'],'|',s['com'],'→',r[:7])
