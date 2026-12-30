"""Settimo giro (Stefano 29/12/2026 21:01 «batti frazione per frazione ogni angolo nascosto d'Italia»): ogni luogo noto con punto e foto libera che la
guida non ha, cercato in tutte le pagine ufficiali già lette (titolo o corpo della pagina), col brano che ne parla."""
import json,sys,gzip,glob,collections,re,os
from multiprocessing import Pool
sys.path[:0]=['/home/claude/lavoro','/home/claude/lavoro/quarto']; os.chdir('/home/claude/lavoro/quarto')
import acque1 as A
from abbina4 import CF
os.chdir('/home/claude/lavoro'); from castelli2 import stesso
D='/home/claude/ristoranti-archivio/contatti/letture/portali/'; Q='/home/claude/lavoro/settimo/'
P={f['properties']['com_istat_code']:f['properties'] for f in json.load(open('comuni.geojson'))['features']}
VIL={'frazione','borgata','villaggio','borgo','borgo abbandonato','citta fantasma','centro storico'}
SEG=re.compile(r'secol|sec\.|\b1[0-9]{3}\b|costruit|edificat|affresc|medieval|romanic|gotic|barocc|rinasciment|torre|castell|portale|dipint|nobil|restaur|epoca|architett|mura\b|feud|leggend|tradizion|grott|cascat|sentier|panoram|bosc|nuragic|etrusc|roman[oaie]\b|preistor|eremit|frantoi|mulin|borgo|vicol|antic',re.I)
GEN=set('chiesa santuario palazzo museo civico parco lago torre castello villa ponte san santa santo della delle dello degli del di dei la il monte piazza fontana parrocchiale madonna maria comunale centro storico archeologico naturale riserva area sito casa convento monastero necropoli nuraghe grotta cascata spiaggia isola'.split())
def carica():
    E={}
    for f in('quarto/wikidata.json','settimo/wd7.json'):
        for k,v in json.load(open(f)).items():
            if k in E: E[k]['tipi']=list(dict.fromkeys(E[k]['tipi']+v['tipi'])); E[k]['img']=E[k]['img'] or v['img']; E[k]['cat']=E[k]['cat'] or v['cat']
            else: E[k]=dict(v)
    return E
def indice():
    f=Q+'noti.json'
    if os.path.exists(f): return json.load(open(f))
    E=carica(); WDG=set(); C=collections.Counter(); N={}
    for g in glob.glob('/home/claude/pub/sorgenti/data/spec-*.txt'): WDG|=set(re.findall(r'\bQ\d{3,}\b',open(g).read()))
    for k,v in E.items():
        if not(v['img'] or v['cat']): C['senza foto']+=1; continue
        if re.search(r'(?i)cimitero|stolperstein|pietra d|hotel|stadio|stazione|cinema|centrale|autodromo|aeroporto|ospedale|condominio|grattacielo|monumento ai caduti|lapide|parrocchia\b|via crucis|edicola',v['n']) or v['tipi'][0] in('cimitero monumentale','sacrario','monumento') and v['sl']<1: C['tipo inutile']+=1; continue
        c=CF.dentro(*v['q'])
        if not c: C['fuori Italia']+=1; continue
        if k in WDG or stesso(v['n'],v['q'],c[0]): C['in guida']+=1; continue
        vil=bool(set(v['tipi'])&VIL)
        if vil and A.sl(v['n'])==A.sl(c[0]): C['è il capoluogo']+=1; continue
        N[k]={'n':v['n'],'q':v['q'],'t':v['tipi'],'com':c[0],'istat':c[2] if len(c)>2 else '','pv':c[1],'img':v['img'],'cat':v['cat'],'sl':v['sl'],'wp':v['wp'],'vil':vil,'u':v.get('u','')}
    print(C,len(N),collections.Counter(x['t'][0] for x in N.values()).most_common(50)); json.dump(N,open(f,'w'),ensure_ascii=False); return N
N=indice(); IDX=collections.defaultdict(list)
for k,x in N.items():
    fr=A.sl(re.sub(r'\(.*?\)','',x['n'])); w=[z for z in fr.split() if z not in GEN and len(z)>2] or [z for z in fr.split() if len(z)>3]
    if not w or len(fr)<5: continue
    IDX[max(w,key=len)].append((k,fr,set(w),A.sl(x['com'].split('/')[0])))
NOU=re.compile(r'notizi|/news|novita|/event|bando|bandi|trasparen|avvis|ordinanz|comunicat|concors|gara|appalt|delib|privacy|cookie',re.I)
def leggi(fn):
    o=[]
    try: H=gzip.open(fn,'rt',encoding='utf-8')
    except Exception: return o   # muto: archivio illeggibile
    try:
        for l in H:
            try: p=json.loads(l)
            except Exception: continue   # muto: riga rotta
            x=p.get('x') or ''; u=p.get('u') or ''
            if len(x)<350 or not u.startswith('https://') or NOU.search(u): continue
            ti=A.sl(re.split(r'\s[|–—-]\s',p.get('t') or '')[0]); b=A.sl(x); ws=set(b.split())|set(ti.split()); BT=' '+ti+' '+b+' '; T_=' '+ti+' '; B_=' '+b+' '; US=None
            for z in ws&IDX.keys():
                for k,fr,w,cn in IDX[z]:
                    if not w<=ws or not (' '+cn+' ' in BT or ' '+cn+' ' in (US:=US or ' '+A.sl(u)+' ') or cn.replace(' ','') in u): continue
                    v=N[k]['vil']; nt=(' '+fr+' ' in T_) or (w<=set(ti.split()) and len(ti.split())<=len(fr.split())+4)
                    if v and nt and len(ti.split())>len(fr.split())+3: nt=False
                    c=B_.count(' '+fr+' ')
                    if not nt and c<(4 if v else 2): continue
                    m=re.search(re.escape(max(w,key=len))[:14],x,re.I); i=0 if nt or not m or len(x)<3200 else max(0,m.start()-250); t=x[i:i+3200]; s=len({y.lower() for y in SEG.findall(t)})
                    if s<4: continue
                    o.append((k,u,(p.get('t') or '')[:140],t,s+(8 if nt else 0)+min(c,4)))
    except Exception: pass   # muto: archivio troncato
    return o
if __name__=='__main__':
    F=glob.glob(D+'portali/*.gz')+glob.glob(D+'comuni/*.gz')+glob.glob('/home/claude/lavoro/terzo/letture/*.gz')+glob.glob('/home/claude/lavoro/acque/letture/*.gz')+glob.glob(Q+'siti/*.gz'); T=collections.defaultdict(dict); print(len(F),len(IDX))
    with Pool(os.cpu_count()) as Z:
        for nn,r in enumerate(Z.imap_unordered(leggi,F,chunksize=6)):
            if nn%500==0: print(nn,len(T),flush=True)
            for k,u,t,x,s in r:
                T[k][u]=(s,t,x)
                if len(T[k])>8: del T[k][min(T[k],key=lambda y:T[k][y][0])]
    json.dump(T,open(Q+'trovati.json','w'),ensure_ascii=False); print('luoghi con testo',len(T),collections.Counter(N[k]['t'][0] for k in T).most_common(50)); B=[max(v.values())[0] for v in T.values()]; print({s:sum(b>=s for b in B) for s in(8,12,15,18,22)})
