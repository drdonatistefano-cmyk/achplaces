import json,gzip,glob,collections,re,math,unicodedata
N=json.load(gzip.open('/home/claude/testi_uff/candidati.json.gz'));T={}
for f in glob.glob('/home/claude/testi_uff/testi-*.json.gz'): T.update(json.load(gzip.open(f)))
D={x['k'] for x in json.load(open('/home/claude/lavoro/acque/pacchi/d0-candidati.json'))} | {x['k'] for x in json.load(open('/home/claude/lavoro/acque/pacchi/d1-candidati.json'))}
P=json.load(open('/home/claude/pub/sorgenti/data/coord-luoghi.json'))
n=lambda s:re.sub(r'[^a-z0-9]+','-',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))).strip('-')
V=set('del della dei delle dell dal san santa santo sant museo chiesa basilica monumentale monumento fontana ponte cimitero convento eremo santuario casa civico madonna parco villa palazzo teatro torre oratorio pieve lago porta forte piazza riserva naturale beata vergine monte duomo abbazia archeologico maria nostra signora regionale oasi giardino giardini rocca faro parrocchiale comunale'.split())
w=lambda s:{x for x in s.split('-') if len(x)>2 and x not in V}
C=collections.defaultdict(list);G=collections.defaultdict(list)
for k,q in P.items():
    C[k.split('--')[0].rsplit('-',1)[0]].append(k);G[(round(q[0],2),round(q[1],2))].append(q)
def gia(x):
    q=x['q'];c=n(x['com'].split('/')[0]);a=w(n(x['n']))-w(c)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for p in G.get((round(round(q[0],2)+i*.01,2),round(round(q[1],2)+j*.01,2)),()):
                if 111*math.hypot(p[0]-q[0],(p[1]-q[1])*.74)<.05: return 1
    return any(a and len(a&w(k.split('--')[1]))>=max(1,len(a)*.6) for k in C[c])
from urllib.parse import urlsplit
BAD=re.compile(r'wikipedia|wikidata|facebook|tripadvisor|booking|instagram|youtube|archive\.org|pinterest|google')
O=[];cn=collections.Counter()
for k,tt in T.items():
    x=N.get(k)
    if not x or k in D or not x.get('istat') or x.get('chiuso') or gia(x): continue
    a=w(n(x['n'])) or set(n(x['n']).split('-'));best=[]
    for u,t,b in tt:
        if not u.startswith('https://') or BAD.search(u) or len(b)<350: continue
        B=n(t+' '+b);z=set(B.split('-'))
        if len(a&z)<max(1,len(a)*.6): continue
        s=sum(y in n(t) for y in a)*3+len(re.findall(r'secol|costruit|affresc|edificat|roman|medieval|ospita|sentier|specie|collezion|grott|metri|acqu|1[0-9]{3}',b,re.I))
        b=re.sub(r'\s+',' ',b);i=min([b.lower().find(y) for y in a if b.lower().find(y)>=0] or [0]);best.append((s,u,t,b[max(0,i-200):][:2600]))
    if best:
        best.sort(reverse=True);s,u,t,b=best[0]
        if s>=2: O.append({'k':k,'n':x['n'],'com':x['com'],'istat':x['istat'],'q':[round(v,5) for v in x['q']],'p':'o','img':x['img'],'cc':x['cat'],'tipo':x['k'][0],'s':s,'sl':x['sl'],'fonti':[{'u':u,'titolo':t,'x':b}]});cn[x['k'][0]]+=1
json.dump(O,open('/home/claude/lavoro/nono/g6.json','w'),ensure_ascii=False);print(len(O),cn.most_common())
