"""Siti etruschi/archeologici noti (Wikidata) che mancano: cercati per nome in tutte le pagine ufficiali lette."""
import json,sys,gzip,glob,collections,re,os
from multiprocessing import Pool
sys.path[:0]=['/home/claude/lavoro','/home/claude/lavoro/ottavo']; import acque1 as A
from filtra import dentro
REG=set('VT RM RI LT FR SI GR AR FI PI LI LU PT PO MS PG TR BO MO RE PR PC FE RA FC RN MN CR BS BG MI PV LO CO VA VR RO PD VI TV VE PU AN MC FM AP SA CE NA'.split())
GEN=set('necropoli tomba tombe etrusca etrusco etrusche etruschi tumulo area archeologica sito archeologico santuario tempio villa romana antica antico citta mura resti scavi parco museo zona insediamento domus terme romane monte poggio della casa castello strada via ponte ager comprendente'.split())
W={}
for k in('etruschi','archeo'):
    for i,x in json.load(open(f'ottavo/buchi-{k}.json')).items():
        if not x.get('q') or i in W or len(x['n'])>70 or re.match(r'Q\d',x['n']): continue
        if re.search(r'nurag|domus de janas|giganti',x['n'],re.I): continue
        z=dentro(x['q'])
        if not z or (z[1] not in REG and k!='etruschi'): continue
        w={y for y in A.sl(re.sub(r'\(.*?\)','',x['n'])).split() if y not in GEN and len(y)>3}
        if not w: continue
        W[i]={'n':x['n'],'q':x['q'],'z':z,'w':w,'img':x['img'],'cat':x['cat'],'cn':A.sl(z[0].split('/')[0]),'fr':A.sl(x['n'])}
IDX=collections.defaultdict(list)
for i,x in W.items(): IDX[max(x['w'],key=len)].append(i)
SEG=re.compile(r'etrusc|tomb|necropol|tumul|secol|sec\.|a\.C|scav|affresc|romana|tempio|camera|tufo|dromos|corredo',re.I)
def leggi(fn):
    o=[]
    try:
        for l in gzip.open(fn,'rt',encoding='utf-8'):
            try: p=json.loads(l)
            except Exception: continue   # muto: riga rotta
            x=p.get('x') or ''; u=p.get('u') or ''
            if len(x)<350 or not u.startswith('https://') or re.search(r'notizi|/news|/event|bando|trasparen|avvis|delib',u,re.I): continue
            b=' '+A.sl((p.get('t') or '')+' '+x)+' '; ws=set(b.split())
            for z in ws&IDX.keys():
                for i in IDX[z]:
                    y=W[i]
                    if not y['w']<=ws or not(' '+y['cn']+' ' in b or y['cn'].replace(' ','') in u): continue
                    fr=' '+y['fr']+' '; c=b.count(fr)
                    if not c: continue
                    m=re.search(re.escape(max(y['w'],key=len)),x,re.I); j=max(0,m.start()-300) if m else 0; t=x[j:j+2600]; s=len({q.lower() for q in SEG.findall(t)})
                    if s>=3: o.append((i,u,(p.get('t') or '')[:120],t,s+c*2))
    except Exception: pass   # muto: archivio troncato
    return o
if __name__=='__main__':
    D='/home/claude/ristoranti-archivio/contatti/letture/portali/';L='/home/claude/lavoro/'
    F=glob.glob(D+'*/*.gz')+glob.glob(L+'terzo/letture/**/*.gz',recursive=True)+glob.glob(L+'acque/letture/**/*.gz',recursive=True)+glob.glob(L+'settimo/siti/*.gz'); T=collections.defaultdict(list); print(len(W))
    with Pool(2) as Z:
        for r in Z.imap_unordered(leggi,F,chunksize=20):
            for i,u,t,x,s in r: T[i].append((s,u,t,x))
    O={}
    for i,v in T.items(): v.sort(reverse=True); y=dict(W[i]); y['w']=sorted(y['w']); y['f']=v[:3]; O[i]=y
    json.dump(O,open('ottavo/etr.json','w'),ensure_ascii=False); print(len(O),collections.Counter(y['z'][1] for y in O.values()).most_common())
    print([(i,y['n'],y['z'][0],bool(y['img']),y['f'][0][0]) for i,y in sorted(O.items(),key=lambda a:(a[1]['z'][1]!='VT',a[1]['z'][1]))])
