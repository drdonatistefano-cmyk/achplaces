"""Code delle foto (Commons) e delle viste dall'alto per le zone date. Uso: python3 coda_foto.py zona:pacco … (dentro /tmp/lotto)"""
import json,sys,re,collections
from urllib.parse import unquote
sys.path[:0]=['sorgenti/orchestra','sorgenti/foto','sorgenti','sorgenti/scorri'];import indice as I
from actions_aeree import metri
sl=lambda s:re.sub(r'[^a-z0-9]+','-',I.norm(s)).strip('-');C=[];A=[];q=[]
for a in sys.argv[1:]:
    z,p=a.split(':');D=json.load(open(f'/home/claude/lavoro/acque/pacchi/{p}-candidati.json'))
    for l in open(f'/home/claude/lavoro/acque/schede/{z}.jsonl'):
        s=json.loads(l);x=D[int(s['k'].split('-')[1])];k=sl(s['nome'])[:50]+'-'+s['istat'];q.append((k,s,x,I.scheda_luogo(k,s['nome'],s['com'],s['pv'],None,'niente',s['q']+['o'])))
V=collections.defaultdict(list)
for l in open('/home/claude/indice/geo.tsv'):
    v=l.rstrip('\n').split('\t')
    if v[0]!='6': continue
    a,b=float(v[1]),float(v[2])
    for j,(k,s,x,h) in enumerate(q):
        if abs(a-s['q'][0])<.002 and abs(b-s['q'][1])<.0026: V[j].append((I.km(a,b,*s['q']),v[3]))
for j,(k,s,x,h) in enumerate(q):
    f=[unquote(x['img'].rsplit('/',1)[-1]).replace(' ','_')] if x.get('img') else [];g=[]
    for d,t in V[j]:
        if re.search(r'\.(jpe?g|png)$',t,re.I) and not I.BRUTTI.search(t.replace('_',' ')):
            n=len(set(h['d'])&I.parole(t))
            if n or d<.03: g.append((-n,d,t))
    f+=[t for _,_,t in sorted(g) if t not in f][:5];cc=['Category:'+x['cc'].replace(' ','_')] if x.get('cc') else []
    if f or cc: C.append({'p':k,'n':s['nome'],'com':s['com'],'xy':s['q'],'files':f[:7],'voti':[3]*len(f[:7]),'cat':cc,'no':[]})
    A.append({'p':k,'n':s['nome'],'xy':s['q'],'m':metri(s['nome'])})
print(len(q),'con candidati',len(C),'con foto propria',sum(bool(x.get('img')) for _,_,x,_ in q))
json.dump(C,open('sorgenti/orchestra/coda-indice.json','w'),ensure_ascii=False);json.dump(A,open('sorgenti/orchestra/coda-alto.json','w'),ensure_ascii=False)
