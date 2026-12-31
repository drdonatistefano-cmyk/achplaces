import json,gzip,sys,collections,re,unicodedata,math
S='/home/claude/achplaces';sys.path.insert(0,S+'/sorgenti')
from leggi_dati import righe
m=json.load(open(S+'/manifest.json'));D=righe(json.load(open(S+'/'+m['dati'])))
CO=json.load(open(S+'/scorri/coord.json'))
have=collections.Counter()
fv=D['fv'];Z=fv['z'];idx=fv.get('i') or [v for k,v in fv.items() if k!='z'][0]
seq=idx if isinstance(idx,list) else None
if seq:
    for k in seq:
        a,b=Z[k].split('|')
        for x in b.split(','): have[a+'|'+x]+=1
print('fv chiavi',list(fv),len(seq or []))
def nn(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn');return re.sub(r'[^a-z0-9]+',' ',s).strip()
STOP=set('di del della delle dei degli dell dello d la il lo le gli i a ad e in al alla san santa santo sant s chiesa castello palazzo villa torre museo piazza parrocchiale frazione borgo civico centro storico'.split())
def forti(s): return {w for w in nn(s).split() if w not in STOP and len(w)>2}
grid=collections.defaultdict(list);percom=collections.defaultdict(list)
for c in D['c']:
    co=CO.get(c['slug'],{})
    for p in c['places']: percom[c.get('istat')].append(p[1])
    for sl,q in co.items():
        if q: grid[(round(q[0],2),round(q[1],2))].append((q[0],q[1],sl))
def vicino(q,r=60):
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b,sl in grid.get((round(q[0]+i*.01,2),round(q[1]+j*.01,2)),()):
                if math.hypot((a-q[0])*111000,(b-q[1])*79000)<r: return sl
def nota(n,ist,q):
    f=forti(n);N=nn(n)
    for g in percom.get(ist,()):
        h=forti(g)
        if nn(g)==N or (f and (f<=h or (h and h<=f))): return g
    return vicino(q)
MAP={'santuario':'sacro|Santuari','tempio':'sacro|Chiese','basilica':'sacro|Basiliche','cattedrale':'sacro|Duomi','abbazia':'sacro|Abbazie','monastero':'sacro|Conventi','cimitero monumentale':'sacro|Cimiteri','sacro monte':'sacro|Monti sacri',
'castello':'mon|Castelli','rocca':'mon|Fortezze','fortezza':'mon|Fortezze','palazzo':'mon|Palazzi','villa':'mon|Ville','torre':'mon|Torri','torre costiera':'mon|Torri','faro':'mon|Torri','porta di citta':'mon|Mura','mura':'mon|Mura','piazza':'mon|Piazze','centro storico':'mon|Centri','ponte in pietra':'mon|Ponti','acquedotto':'mon|Ponti','fontana':'mon|Fontane','monumento':'mon|Monumenti','sacrario':'mon|Memoriali','teatro':'mon|Teatri','villaggio':'mon|Borghi','frazione':'mon|Borghi','borgo':'mon|Borghi','borgata':'mon|Borghi','borgo abbandonato':'mon|Abbandonati','citta fantasma':'mon|Abbandonati',
'sito archeologico':'arch|?','necropoli':'arch|?','villa romana':'arch|Romani','rovine':'arch|?','museo':'musei|?',
'lago':'nat|Laghi','cascata':'nat|Cascate','forra':'nat|Fiumi','gola':'nat|Fiumi','sorgente':'nat|Fiumi','grotta':'nat|Grotte','ghiacciaia':'trad|Curiosità','area protetta':'nat|Riserve','riserva':'nat|Riserve','parco':'nat|Giardini','giardino':'nat|Giardini','orto botanico':'nat|Orti','isola':'nat|Spiagge','baia':'nat|Spiagge','spiaggia':'nat|Spiagge','capo':'nat|Panorami','belvedere':'nat|Panorami','sentiero':'nat|Sentieri','vulcano':'nat|Vulcani','albero monumentale':'trad|Curiosità','archeologia industriale':'trad|Curiosità','mulino':'trad|Curiosità','attrazione':'trad|Curiosità'}
def tipo(n,ts):
    l=n.lower()
    for r,k in [(r'^pieve|\bpieve\b','sacro|Pievi'),(r'\boratorio','sacro|Oratori'),(r'battister','sacro|Battisteri'),(r'sinagog','sacro|Sinagoghe'),(r'duomo|cattedral|concattedral','sacro|Duomi'),(r'basilic','sacro|Basiliche'),(r'convent|monaster|certosa','sacro|Conventi'),(r'abbazi','sacro|Abbazie'),(r'santuar','sacro|Santuari'),(r'cimiter','sacro|Cimiteri')]:
        if re.search(r,l): return k
    for t in ts:
        if t in MAP: return MAP[t]
    return '?'
