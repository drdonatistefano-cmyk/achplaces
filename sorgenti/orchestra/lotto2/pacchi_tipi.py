"""Pacchetti da scrivere per sottocategoria: solo dove la pagina ufficiale parla davvero di quel luogo (nome e comune nel testo), i tipi più scarsi prima."""
import sys;sys.path.insert(0,'/home/claude/nono')
from pool import *
import glob
N=json.load(gzip.open('/home/claude/testi_uff/candidati.json.gz'));T={}
for f in glob.glob('/home/claude/testi_uff/testi-*.json.gz'): T.update(json.load(gzip.open(f)))
R=json.load(open('/home/claude/testi_uff/buoni.json'));P=collections.defaultdict(list)
NO=re.compile(r'chius[oa] (al pubblico|definitiv)|non (è )?visitabile|demolit',re.I)
for k in R:
    x=N[k];w=forti(x['n']) or set(nn(x['n']).split());cm=nn(x['com'].split('/')[0]);best=[]
    if not x['istat']: continue
    for u,t,b in T[k]:
        q=set(nn(t+' '+b).split());ti=set(nn(t).split())
        if not u.startswith('https://') or not w<=q or not(set(cm.split())<=q or cm.replace(' ','') in u) or NO.search(b[:3000]): continue
        i=nn(b);m=min((i.find(z) for z in w if z in i),default=0);s=sum(z in ti for z in w)*3+len(re.findall(r'secol|costruit|affresc|edificat|roman|medieval|ospita|sentier|specie|collezion',b,re.I))
        if len(b)>450 and s>=4: best.append((s,u,t,b))
    if best:
        best.sort(reverse=True)
        for c in x['k'][:1]: P[c].append((best[0][0]+min(x['sl'],8),{'k':k,'n':x['n'],'com':x['com'],'istat':x['istat'],'q':[round(v,5) for v in x['q']],'p':'o','img':x['img'],'cc':x['cat'],'tipo':c,'fonti':[{'u':u,'titolo':t,'x':b[:2600]} for _,u,t,b in best[:2]]}))
O={}
for c in sorted(P,key=lambda c:have[c]): O[c]=[a for _,a in sorted(P[c],key=lambda z:-z[0])]
json.dump(O,open('/home/claude/testi_uff/pacchi.json','w'),ensure_ascii=False)
print(sum(map(len,O.values())));print({c:len(v) for c,v in O.items()})
