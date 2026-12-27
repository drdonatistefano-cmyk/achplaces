#!/usr/bin/env python3
"""27/12/2026 (Stefano 16:54: «Punti sulla mappa: circa 2.700 luoghi … qualsiasi cosa ma risolvi»): il punto dei luoghi che non
ne hanno uno, o che ne hanno uno fuori dal loro comune. Lavora solo dentro il confine del comune e in quest'ordine:
1. i nomi di OpenStreetMap (ramo «nomi-osm», sorgenti/osm/nomi_osm.py): il nome intero o un suo pezzo («Monte Autore, Monte
   Tarino e sentieri» → Monte Autore), con il tipo coerente (una chiesa solo su una chiesa) → lettera «o»;
2. le risposte della mappa (sorgenti/cerca_mappa.py --domande): stesso nome dentro il comune → «m»;
3. la frazione o la località scritta nell'indirizzo → «l»; la via o la piazza → «s»;
4. i luoghi che SONO il centro del paese (centro storico, borgo, prodotti, mercati) → «c», il centro del paese.
Ciò che resta non ha un punto: sta sul centro del comune e la mappa lo dice («senza punto preciso»).

Uso: python3 sorgenti/osm/abbina_punti.py SENZA-PUNTO.json NOMI.tsv.xz ESITI.json [--risposte r0.json …] [--domande D.json]
SENZA-PUNTO: [{id, nome, com, prov, lat, lng (centro del comune), ind, sub}, …]. Non tocca coord-luoghi.json: lo fa --scrivi
ESITI.json, che poi rifà l'elenco dei punti fuori comune."""
import collections, json, re, subprocess, sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent))
import overture_luoghi as O

norm, km = O.norm, O.km
SAC=re.compile(r'\b(chies|duomo|cattedral|basilic|pieve|oratori|santuari|cappell|abbazi|convent|monaster|collegiat|eremo|parrocchial|certosa|badia|tempio)',re.I)
TOP={'chiesa':'sacro','chiese':'sacro','chiesetta':'sacro','duomo':'sacro','cattedrale':'sacro','basilica':'sacro','pieve':'sacro','oratorio':'sacro','santuario':'sacro','cappella':'sacro','abbazia':'sacro','convento':'sacro','monastero':'sacro','collegiata':'sacro','eremo':'sacro','parrocchiale':'sacro','badia':'sacro','certosa':'sacro','castello':'cast','rocca':'cast','fortezza':'cast','forte':'cast','torre':'torre','palazzo':'pal','villa':'pal','museo':'mus','lago':'acqua','laghetto':'acqua','laghi':'acqua','fiume':'acqua','torrente':'acqua','cascata':'casc','cascate':'casc','monte':'monte','parco':'parco','giardino':'parco','grotta':'gro','grotte':'gro','ponte':'ponte','porta':'porta','spiaggia':'mare','piazza':'piazza','fontana':'font','necropoli':'arch','area':'arch','mulino':'mul','faro':'faro','cimitero':'cim','teatro':'tea','riserva':'parco','oasi':'parco','sorgente':'sorg','fonte':'font','nuraghe':'arch','bosco':'bosco','foresta':'bosco'}
GEN=O.GENERICHE|set('parrocchiale chiesetta collegiata matrice madre maggiore ex monumentale medievale medioevale romanica romano romana ruderi rovine sentiero anello percorso itinerario lungomare porto borghi frazione frazioni laghetto laghi sorgente sorgenti bosco foresta parrocchia chiese beata beato vergine belvedere panorama panoramico terme giardini pubblici spiagge spiaggia parrocchia rupestri rupestre comunale comunali villa'.split())
def forti(t): return [w for w in O.parole(t) if w not in GEN and (len(w)>=3 or w.isdigit())]
def tipo(t): return next((TOP[w] for w in norm(t).split() if w in TOP),None)
def tag_ok(ti,tag):
    if ti=='sacro': return 'worship' in tag or re.search('church|chapel|monaster|cathedral|convent|wayside|cloister|basilica|abbey',tag) is not None
    if ti=='cast': return re.search('castle|fort|ruins|citywalls|tower|manor',tag) is not None
    if ti=='torre': return re.search('tower|castle|ruins|building|man_made|historic',tag) is not None
    if re.search('amenity=(parking|post_office|restaurant|bar|cafe|pharmacy|bank|fuel|school|toilets|fast_food)|tourism=(hotel|guest|apart|chalet|camp|information|motel|hostel)|motorway_junction|bus_stop|platform',tag): return False
    if ti is None and re.search('amenity=(cafe|bar|restaurant)|^(shop|craft|office)',tag): return False
    if ti=='mus': return re.search('building|historic|museum|gallery|attraction|arts_centre|library|townhall',tag) is not None
    if ti in('pal','tea'): return re.search('building|historic|tourism|amenity',tag) is not None
    if ti in('parco','bosco'): return re.search('leisure|natural|boundary|landuse|place|historic|None',tag) is not None
    if ti in('acqua','casc','sorg','font'): return re.search('natural|water|fountain|amenity|leisure|historic|man_made',tag) is not None
    if ti=='piazza': return 'highway' in tag or 'place' in tag
    return True
def pezzi(n):
    q=re.sub(r'[«»"“”]','',n); L=[q]
    base=re.split(r'\s*[(:–—]\s*|\s+-\s+',q); L+=[base[0]]+re.findall(r'\(([^)]+)\)',q)
    for b in base:
        for z in re.split(r'\s*,\s*|\s+(?:e|ed|con|tra|fino a|verso|nel|nella|presso|sul|sulla)\s+(?:(?:il|la|lo|i|le|gli|l\'|resti del|resti della|ruderi del)\s*)?',b): L.append(z)
    return [z.strip(" ).") for z in dict.fromkeys(L) if z.strip(" ).") and len(z)>3]
def local(x):
    L=[]
    for z in re.split(r'\s*[,;(]\s*',x['ind']): L.append(re.sub(r'^(loc\.|localit[àa]|frazione|fraz\.|contrada|c\.da|borgata|presso|dintorni di|zona|valle)\s+','',z.strip(' )'),flags=re.I))
    m=re.search(r"\s(?:a|ad|di|in)\s+([A-Z][\wàèéìòù'’ -]+)$",x['nome']);
    if m: L.append(m[1])
    c=norm(x['com']); return [z for z in dict.fromkeys(L) if z and norm(z)!=c and len(z)>2 and norm(z) not in('centro storico','centro','paese') and not re.fullmatch(r'[\d /\-.a-zA-Z]{1,4}',z)]
GENL={'lungomare','porto','castello','municipio','chiesa','piazza','stazione','lungolago','villa comunale','cimitero','rocca','torre','spiaggia','parco','giardini pubblici','museo','belvedere'}
CENTRO=re.compile(r"^(il |i |la |le |lo |l')?(antico |piccolo |vecchio )?(centro\b|borgo\b|borghi più|citt[àa]\b|cuore|nucleo|quartier|rione|vie |via |vicol|caruggi|portic|paese)",re.I)


def nome_mappa(n):
    """«Chiesa di San Rocco | Comune di X» → la prima parte."""
    return re.split(r"\s+[|–—]\s+|\s*·\s*|\s+-\s+", n)[0]


COMM = re.compile(r"\b(hotel|albergo|b&b|bed|ristorante|pizzeria|trattoria|osteria|bar|caff[eè]|parcheggio|parking|casa vacanze?|apartment|appartament|"
                  r"residence|camping|agriturismo|farmacia|srl|s\.r\.l|snc|immobiliare|tabacch|supermercat|ufficio|studio|scuola|affittacamere|"
                  r"fermata|stazione di servizio|guest|suite|rooms|b & b|locanda|pub|gelateria|panificio|autofficina|holiday|house|home|villaggio turistico)\b", re.I)


def scegli_mappa(x, risposte, dentro):
    """risposte: [[domanda, [[nome, lat, lon, …], …]], …] → (lat, lon, lettera, nome trovato, domanda) o None.
    Il nome deve essere lo stesso e il punto dentro il comune; più punti lontani fra loro con lo stesso nome = nessuna scelta."""
    com, amb = x["com"], []
    sacro = SAC.search(x["nome"])
    for dom, R in risposte:
        z = re.sub(r",\s*" + re.escape(com) + r"(\s+[A-Z]{2})?$", "", dom, flags=re.I).strip()
        R = [r for r in R if dentro(r[1], r[2])]
        pezzo = any(norm(z) in (norm(p), "chiesa di " + norm(p)) for p in pezzi(x["nome"]))
        if pezzo:
            ti, fz, v = tipo(z), set(forti(z)), []
            soli = not (fz - set(forti(com)))
            for r in R:
                n = nome_mappa(r[0])
                if COMM.search(r[0]) and not COMM.search(x["nome"]) or re.match(r"(via|viale|strada|vicolo|vico)\b", norm(r[0])) and not re.match(r"(via|viale|strada|vicolo|vico)\b", norm(z)):
                    continue
                tn = tipo(n)
                if soli:   # nome di sole parole comuni («Chiesa Madre», «Torre civica»): uguale, o uguale più il nome del comune
                    a = norm(n).replace(" di " + norm(com), "").replace(" " + norm(com), "")
                    ok = ti and a == norm(z).replace(" di " + norm(com), "")
                else:
                    fn = set(forti(n)) | set(forti(r[0]))
                    ok = (O.stesso(z, n, com) or O.stesso(z, r[0], com) or fz == set(forti(n))) and (ti == tn or not ti or not tn or {ti, tn} <= {"cast", "torre", "pal"} and norm(z).split()[0] in norm(n))
                    if sacro and ti == "sacro" and tn != "sacro": ok = ok and not tn and bool(re.match(r"(san|sant|santa|santi|ss|madonna|beata)\b", norm(n)))
                if ok:
                    v.append(r)
            if v and all(km(v[0][1:3], r[1:3]) < .6 for r in v):
                return v[0][1], v[0][2], "m", v[0][0], dom
            if v:
                amb.append(v)
        else:   # la domanda è l'indirizzo: vale solo se la mappa risponde proprio con quella via, piazza o frazione
            primo = norm(re.split(r"\s*,\s*", z)[0])
            via = re.match(r"(via|viale|piazza|piazzale|corso|largo|vicolo|strada|vico|salita|lungo|contrada|localita|frazione|borgo)\b", primo)
            for r in R[:3]:
                n = norm(r[0])
                if norm(com) == n or COMM.search(r[0]):
                    continue
                if n and (n == primo or re.sub(r" \d+ ?[a-z]?$", "", n) == re.sub(r" \d+ ?[a-z]?$", "", primo)):
                    return r[1], r[2], "s" if via and via[1] not in ("contrada", "localita", "frazione", "borgo") else "l", r[0], dom
    return None


def confini(S):
    from shapely.geometry import Point, shape
    a, sys.argv = sys.argv, sys.argv[:1]   # il modulo legge la cartella dagli argomenti: qui non è per lui
    import punti_fuori_comune as PF
    sys.argv = a
    F = json.loads((PF.cartella_confini() / "limits_IT_municipalities.geojson").read_text())["features"]
    G=collections.defaultdict(list)
    for f in F:
        p=f['properties']; g=shape(f['geometry']); n=p.get('name') or p.get('comune'); 
        for x in {n}|set(n.split('/')): G[(PF.norm(x),p['prov_acr'].lower())].append(g); G[(PF.norm(x),None)].append(g)
    def _conf(x):
        sl=x['id'].split('--')[0]; n=PF.ALIAS.get(sl[:-3],PF.norm(sl[:-3])); gs=G.get((n,sl[-2:])) or G.get((n,None)) or G.get((PF.norm(x['com']),None))
        if not gs: return None
        return min(gs,key=lambda g:g.distance(Point(x['lng'],x['lat'])))
    CON = {}
    for x in S:
        CON.setdefault(x["id"].split("--")[0], None)
        if CON[x["id"].split("--")[0]] is None: CON[x["id"].split("--")[0]] = _conf(x)
    return CON


def abbina(S, CON, nomi, risposte, dubbi=None):
    import lzma
    import numpy as np
    from shapely.geometry import Point
    from shapely.prepared import prep
    N = [r.rstrip("\n").split("\t") for r in lzma.open(nomi, "rt", encoding="utf8")]
    Y=np.array([float(r[2]) for r in N]);X=np.array([float(r[3]) for r in N])
    o=np.argsort(Y); Ys=Y[o]
    def dentro(g,b=.004):
        a=g.bounds; i,j=np.searchsorted(Ys,[a[1]-b,a[3]+b]); k=o[i:j]; k=k[(X[k]>a[0]-b)&(X[k]<a[2]+b)]; q=prep(g.buffer(b)); return [int(z) for z in k if q.contains(Point(X[z],Y[z]))]
    esiti={}; cache={}; conti=collections.Counter(); amb=[]
    for x in S:
        s=x['id'].split('--')[0]; g=CON[s]
        if g is None: conti['senza confine']+=1; continue
        if s not in cache:
            cache={s:None}; I=dentro(g); D=[]
            for i in I:
                nn=[N[i][0]]+[z for z in N[i][4].split('|') if z]
                D.append((i,[norm(z) for z in nn],[set(forti(z)) for z in nn],nn))
            cache[s]=D
        D=cache[s]; loc=local(x); pl=[]      # punti della località, per scegliere fra omonimi
        for z in loc:
            nz=norm(z)
            for i,a,b,nn in D:
                if nz not in a or nz in GENL or re.search('junction|bus_stop|platform',N[i][1]): continue
                if N[i][1].startswith('highway'): pl.append((i,'s',z))
                elif re.match(r'(place|natural|landuse|boundary|railway|mountain|\?|historic|leisure|waterway|tourism=(attraction|museum|viewpoint)|amenity=(place_of|townhall)|building|aeroway|man_made=(bridge|tower|pier))',N[i][1]): pl.append((i,'l',z))
            pl.sort(key=lambda p:(loc.index(p[2]),not N[p[0]][1].startswith('place'),km((Y[p[0]],X[p[0]]),(x['lat'],x['lng'])) if p[1]=='s' else 0))
        def scegli(L):
            q=[(Y[i],X[i]) for i in L]
            if all(km(q[0],z)<.6 for z in q): return L[0]
            if pl:
                r=(Y[pl[0][0]],X[pl[0][0]]); v=sorted((km(r,z),i) for z,i in zip(q,L))
                if v[0][0]<1.5 and (len(v)==1 or v[1][0]>v[0][0]*2 or km((Y[v[0][1]],X[v[0][1]]),(Y[v[1][1]],X[v[1][1]]))<.6): return v[0][1]
            return None
        e=None
        for z in pezzi(x['nome']):
            nz=norm(z); fz=set(forti(z)); ti=tipo(z)
            if ti is None and SAC.search(x['nome']) and re.match(r'(sant|san |ss)',nz): ti='sacro'
            if not fz or not (fz-set(forti(x['com']))) : 
                # nomi fatti solo di parole comuni: solo se uguali («Chiesa Madre», «Castello»)
                L=[i for i,a,b,nn in D if nz in a and ti and tag_ok(ti,N[i][1]) and nz not in('chiesa','museo','monte','parco','torre','palazzo')]
                if L and (j:=scegli(L)) is not None: e=(j,'o','uguale-comune',z); break
                continue
            L=[i for i,a,b,nn in D if nz in a and (tag_ok(ti,N[i][1]) or ti in('piazza','porta'))]
            if not L: L=[i for i,a,b,nn in D if fz in b and ti and tag_ok(ti,N[i][1]) and any(tipo(q) in(ti,None) or ti=='sacro' and tipo(q)=='sacro' for q in nn) and not N[i][1].startswith('highway')]
            if not L: L=[i for i,a,b,nn in D if ti and tag_ok(ti,N[i][1]) and not re.search('shop|craft|highway',N[i][1]) and any(O.stesso(z,q,x['com']) for q in nn)]
            if 'rupestr' in x['nome'].lower(): L=[i for i in L if re.search('rupestr|grott|cript|cave',(N[i][0]+N[i][4]+N[i][1]).lower())]
            if ti=='mus': L=[i for i in L if re.search('muse|pinac|galler|raccolt|casa|mostra|collez|centro',(N[i][0]+N[i][4]).lower())]
            if ti in('pal','cast','torre'):
                w=next(q for q in nz.split() if q in TOP); L=[i for i in L if w in norm(N[i][0]+' '+N[i][4].replace('|',' ')).split()]
            if L:
                j=scegli(L)
                if j is not None: e=(j,'o','nome' if z==x['nome'] else 'pezzo',z); break
                amb.append((x['id'],z,len(L)))
        if e is None and x['id'] in risposte and x['sub'] not in('Enogastronomia','Artigianato'):
            q=prep(g.buffer(.004)); m=scegli_mappa(x,risposte[x['id']],lambda a,b:q.contains(Point(b,a)))
            if m and (m[2]=='m' or not pl): esiti[x['id']]=dict(lat=m[0],lng=m[1],l=m[2],come='mappa',pezzo=m[4],osm=m[3],tag=''); conti['mappa '+m[2]]+=1; continue
        if e is None and pl:
            for t in 'ls':
                v=[p for p in pl if p[1]==t]
                if v:
                    j=scegli([p[0] for p in v]) if len({p[2] for p in v})==1 else v[0][0]
                    if j is None and t=='s': j=v[0][0]
                    if j is not None: e=(j,t,'località' if t=='l' else 'via',v[0][2]); break
        if e: esiti[x['id']]=dict(lat=float(Y[e[0]]),lng=float(X[e[0]]),l=e[1],come=e[2],pezzo=e[3],osm=N[e[0]][0],tag=N[e[0]][1]); conti[e[2]]+=1; continue
        if CENTRO.match(x['nome']) or x['sub'] in('Borghi','Enogastronomia','Artigianato','Piazze e centro storico','Mercati storici'):
            v=[i for i,a,b,nn in D if norm(x['com']) in a and re.match('place=(city|town|village|hamlet|suburb)',N[i][1])]
            i=min(v,key=lambda i:km((Y[i],X[i]),(x['lat'],x['lng'])),default=None)
            esiti[x['id']]=dict(lat=float(Y[i]) if i is not None else x['lat'],lng=float(X[i]) if i is not None else x['lng'],l='c',come='centro del paese',pezzo=x['nome'],osm=N[i][0] if i is not None else '',tag=N[i][1] if i is not None else 'comune'); conti['centro']+=1; continue
        conti['restano']+=1
        if dubbi is not None:   # i risultati dentro il comune, da guardare a occhio
            q=prep(g.buffer(.004)); v={}
            for d,R in risposte.get(x['id'],[]):
                for r in R:
                    if q.contains(Point(r[2],r[1])) and not COMM.search(r[0]): v.setdefault(r[0],[r[1],r[2]])
            fz=set(forti(x['nome'])); w={}
            for i,a,b,nn in D:
                if fz&set().union(*b) and not re.search('shop|craft|office|highway=(serv|res|unc|ter|sec|pri)',N[i][1]): w.setdefault(nn[0]+' <'+N[i][1]+'>',[float(Y[i]),float(X[i])])
            dubbi[x['id']]=dict(m=[[k,*z] for k,z in v.items()][:14],o=[[k,*z] for k,z in w.items()][:10])
    return esiti, conti


def scrivi(esiti):
    p = QUI.parent / "data" / "coord-luoghi.json"
    co = json.loads(p.read_text())
    for k, e in esiti.items():
        co[k] = [round(e["lat"], 5), round(e["lng"], 5), e["l"]]
    p.write_text(json.dumps(dict(sorted(co.items())), ensure_ascii=False, separators=(",", ":")))
    subprocess.run([sys.executable, str(QUI.parent / "punti_fuori_comune.py")], check=True)
    print("punti scritti:", len(esiti))


def main(a):
    if a[0] == "--scrivi":
        return scrivi(json.loads(Path(a[1]).read_text()))
    S = json.loads(Path(a[0]).read_text())
    R = {}
    if "--risposte" in a:
        for f in a[a.index("--risposte") + 1:]:
            R.update(json.loads(Path(f).read_text()))
    dubbi = {}
    esiti, conti = abbina(S, confini(S), a[1], R, dubbi)
    print(len(S), "luoghi:", dict(conti))
    Path(a[2]).write_text(json.dumps(esiti, ensure_ascii=False, indent=0))
    Path(a[2]).with_name("dubbi.json").write_text(json.dumps(dubbi, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main(sys.argv[1:])
