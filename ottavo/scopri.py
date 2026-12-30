"""Ottavo giro (Stefano 30/12/2026 09:42): pagine ufficiali già lette il cui TITOLO è un sito archeologico, etrusco, nuragico o un museo che la guida non ha."""
import json,sys,gzip,glob,collections,re,os
from multiprocessing import Pool
sys.path[:0]=['/home/claude/lavoro']; import acque1 as A
TI=[('nur',r'nuragh|nuragic|nuraxi|domus de janas|tomb[ae] (dei|di) giganti|pozzo sacro|fonte sacra|menhir|dolmen|prenuragic|betil|megalit|ipoge'),('etr',r'etrusc|necropol|tomb[ae]\b|tumul|ipoge|rupestr|vie cave|via cava|santuario di|acropoli|oppidum|villanovian'),('arc',r'archeolog|scavi|area sacra|anfiteatro|terme romane|villa romana|domus\b|foro romano'),('mus',r'\bmuse[oi]\b|musée|museum|pinacoteca|gipsoteca|gliptoteca|antiquarium|casa museo|ecomuseo|galleria (civica|d.arte|nazionale)|lapidari|quadreria|collezion'),('aff',r'affresch')]
TI=[(k,re.compile(r,re.I)) for k,r in TI]
NO=re.compile(r'notizi|/news|novita|/event|bando|bandi|trasparen|avvis|ordinanz|comunicat|concors|gara|appalt|delib|privacy|cookie|modul|tariff|servizi-?o?/|biblioteca|regolament|prenota|orari|laborator|didattic|visita-guidat|mostra|mostre',re.I)
NT=re.compile(r'apertur|chius|inaugur|mostra|mostre|notte|giornat|orari|bando|avviso|laborator|visite guidate|concert|convegno|incontro|202\d|domenic|progetto|servizi|prenota|biglie|contatti|regolament|bibliotec|news|laboratori|lavori|restaur|finanzi|pnrr|determin|affidament',re.I)
def leggi(fn):
    o=[]
    try:
        for l in gzip.open(fn,'rt',encoding='utf-8'):
            try: p=json.loads(l)
            except Exception: continue   # muto: riga rotta
            x=p.get('x') or ''; u=p.get('u') or ''; t=p.get('t') or ''
            if len(x)<450 or not u.startswith('https://') or NO.search(u): continue
            ti=re.split(r'\s[|–—]\s|\s-\s',t)[0].strip()
            if not 5<len(ti)<90 or NT.search(ti): continue
            for k,r in TI:
                if r.search(ti): o.append((k,ti,u,p.get('q'),x[:3200],os.path.basename(fn))); break
    except Exception: pass   # muto: archivio troncato
    return o
if __name__=='__main__':
    D='/home/claude/ristoranti-archivio/contatti/letture/portali/';L='/home/claude/lavoro/'
    F=glob.glob(D+'portali/*.gz')+glob.glob(D+'comuni/*.gz')+glob.glob(L+'terzo/letture/**/*.gz',recursive=True)+glob.glob(L+'acque/letture/**/*.gz',recursive=True)+glob.glob(L+'settimo/siti/*.gz'); print(len(F)); S={}
    with Pool(2) as Z:
        for r in Z.imap_unordered(leggi,F,chunksize=20):
            for y in r: S.setdefault(y[2],y)
    S=list(S.values()); print(len(S),collections.Counter(y[0] for y in S)); json.dump(S,open(L+'ottavo/scoperte.json','w'),ensure_ascii=False)
    print(collections.Counter(y[5] for y in S).most_common(25)); print('col punto',sum(bool(y[3]) for y in S))
