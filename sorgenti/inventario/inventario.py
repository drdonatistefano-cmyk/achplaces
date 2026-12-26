#!/usr/bin/env python3
"""26/12/2026 (Stefano 09:47: «Orchestra al massimo … quanti più luoghi possibile, comune per comune … storia, arte, paesi
abbandonati, borghi belli»). Strada nuova, mai fatta: l'inventario di Wikidata di OGNI comune d'Italia (codice ISTAT, P635), con punto,
foto libera (P18), categoria di Commons, voci di Wikipedia e codice del MiC, messo a confronto con la guida.
Wikidata serve solo da PISTA: una scheda nuova si scrive solo da una fonte ufficiale (sorgenti/ISTRUZIONI.md).
Esce in sorgenti/inventario/: nuovi.json (luoghi che la guida non ha, dal più noto), foto.json (luoghi della guida senza foto propria che
hanno un elemento con foto: stesso nome, o nome simile a meno di 250 metri), conti.json.
uso: inventario.py [quanti comuni, 0 = tutti] · prova: prova_inventario.py"""
import collections, glob, json, math, os, re, sys, time, unicodedata, urllib.parse, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); SORG = os.path.dirname(QUI)
UA = {'User-Agent': 'AchsPlacesGuide/0.3 (https://achplaces.com; guida turistica non commerciale)', 'Accept': 'application/sparql-results+json'}
# che cosa interessa: dal nome del tipo in Wikidata; il primo che combacia decide la famiglia
FAM = [('abbandonati', r'citt[àa] fantasma|villaggio abbandonato|insediamento abbandonato|localit[àa] abbandonata|ghost town|abandoned'),
       ('castelli', r'castell|fortezza|\brocca\b|\bforte\b|fortificazion|mura cittadine|cinta muraria|\btorre\b|torre di|cittadella|bastione|porta cittadina'),
       ('archeologia', r'archeologic|necropoli|nuraghe|domus de janas|tomba dei giganti|anfiteatro|teatro romano|villa romana|tempio (greco|romano|etrusco)|citt[àa] (antica|romana|etrusca)|acquedotto romano|ponte romano|dolmen|menhir|catacomb|terme romane|grotta preistorica|arte rupestre|castelliere|pozzo sacro|insediamento umano dell'),
       ('sacro', r'chies|santuari|abbazi|monaster|convent|cattedral|duomo|basilic|battister|\bpieve\b|oratorio|cappella|certosa|eremo|sinagog|moschea|sacro monte|chiostro|cimitero monumentale'),
       ('palazzi', r'palazz|\bvilla\b|ville venete|dimora|reggia|residenza'),
       ('musei', r'muse|pinacoteca|galleria d.arte|casa.museo|ecomuseo|parco delle sculture'),
       ('monumenti', r'teatro|monument|ponte|fontana|piazza|obelisco|arco|loggia|faro|mulino|miniera|archeologia industriale|memoriale|sacrario|portico|acquedotto|villaggio operaio'),
       ('natura', r'cascat|grott|\blago\b|riserva naturale|parco|giardin|orto botanico|gola|canyon|spiaggia|isola|monumento naturale|geosito|sorgente|belvedere'),
       ('borghi', r'\bborgo\b|centro storico|frazione|villaggio|quartiere storico|rione')]
NO = re.compile(r'stazione|scuola|liceo|istituto|ospedal|stadio|aeroport|autostrad|strada (statale|provinciale)|diocesi|parrocchia|squadra|azienda|albergo|hotel|centrale|impianto|centro commerciale|municipio|biblioteca|archivio|universit|caserma|edificio scolastico|palazzetto|parcheggio|metropolitan|tram|festival|battaglia|dipinto|scultura|affresco|pala|campo di|cratere|asteroide', re.I)
VUOTE = set('di del della dello dei degli delle da dal e ed a al alla in il lo la i gli le l d san santa santo santi ss s nuovo nuova ex comune chiesa parrocchiale parrocchia palazzo castello villa torre museo monastero convento abbazia santuario cappella oratorio pieve basilica cattedrale duomo ruderi resti borgo antico antica civico comunale nazionale beata vergine maria madonna'.split())


def norma(s):
    s = unicodedata.normalize('NFD', (s or '').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', s)).strip()


def slugify(s): return norma(s).replace(' ', '-')


def famiglia(tipi, nome=''):
    if any(re.search(FAM[0][1], t, re.I) for t in tipi): return 'abbandonati'
    buoni = [t for t in tipi if not NO.search(t)]
    if not buoni: return ''
    for f, r in FAM:
        if any(re.search(r, t, re.I) for t in buoni): return f
    return ''


def forti(s, comune=''):
    """le parole che distinguono un luogo: senza parole vuote, senza generi (chiesa, castello) e senza il nome del comune"""
    c = set(norma(comune).split()); w = [x for x in norma(s).split() if len(x) > 1]
    return set(x for x in w if x not in VUOTE and x not in c)


GEN = {'chiesa': 'sacro', 'pieve': 'sacro', 'duomo': 'sacro', 'cattedrale': 'sacro', 'basilica': 'sacro', 'santuario': 'sacro', 'abbazia': 'sacro', 'convento': 'sacro', 'monastero': 'sacro', 'collegiata': 'sacro',
       'oratorio': 'sacro', 'cappella': 'sacro', 'castello': 'castello', 'rocca': 'castello', 'fortezza': 'castello', 'torre': 'torre', 'museo': 'museo', 'pinacoteca': 'museo', 'palazzo': 'palazzo', 'villa': 'villa', 'teatro': 'teatro', 'ponte': 'ponte', 'grotta': 'grotta', 'lago': 'lago', 'cascata': 'cascata', 'necropoli': 'necropoli', 'nuraghe': 'nuraghe'}
PREP = set('di del della dello dei degli delle da dal e ed a al alla in il lo la i gli le l d dell nell sul sulla'.split())
def genere(s): return set(GEN[w] for w in norma(s).split() if w in GEN)


def km(a, b):
    r = math.pi / 180; x = (b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r); y = (b[0] - a[0]) * r; return math.hypot(x, y) * 6371


def uguali(a, b, comune='', dist=None):
    """stesso luogo? nome identico; o parole forti tutte comprese e stesso genere; o vicini (sotto 250 m) con una parola forte in comune"""
    if norma(a) == norma(b): return True
    pa, pb = (set(w for w in norma(x).split() if w not in PREP) for x in (a, b)); corto = min(pa, pb, key=len)      # «Pompei» e «Area archeologica di Pompei»
    if corto and (pa <= pb or pb <= pa) and any(w not in GEN and w not in ('centro', 'storico', 'area', 'archeologica', 'borgo', 'san', 'santa', 'santo') and len(w) > 3 for w in corto) and not (dist is not None and dist > 5): return not (genere(a) and genere(b) and not genere(a) & genere(b))
    ga, gb = genere(a), genere(b)
    if ga and gb and not ga & gb: return False
    fa, fb = forti(a, comune), forti(b, comune)
    if fa and fb: return bool((fa <= fb or fb <= fa) and (ga & gb or not ga or not gb)) or bool(dist is not None and dist < .25 and fa & fb)
    if not fa and not fb: return bool(ga & gb) and (dist is None or dist < .4)      # «Castello di X» e «Castello» nello stesso comune
    return bool(dist is not None and dist < .08 and ga & gb)


def leggi_guida(sorg=SORG, senza=None):
    P = json.load(open(os.path.join(sorg, 'data', 'coord-luoghi.json'))); G = collections.defaultdict(list); C = {}
    for f in glob.glob(os.path.join(sorg, 'data', 'spec-*.txt')):
        c = None
        for l in open(f, encoding='utf-8'):
            if l.startswith('@ '):
                p = [x.strip() for x in l[2:].split('|')]; c = p[1] if re.fullmatch(r'\d{6}', p[1]) else 'n:' + slugify(p[0]) + '-' + p[2].lower(); C[c] = (p[0], p[2], slugify(p[0]) + '-' + p[2].lower())
            elif l.startswith('- ') and c:
                p = [x.strip() for x in l[2:].split(' | ')]; pid = C[c][2] + '--' + slugify(p[0])[:40]
                nm = re.search(r'\bnome=([^;|]+)', l); G[c].append({'id': pid, 'n': p[0], 'n2': nm.group(1).strip() if nm else '', 'q': (P.get(pid) or [None])[:2] if P.get(pid) else None, 'mic': re.findall(r'DBUnico\.\d+', l)})
            elif l.startswith('scarto:') and c: G[c].append({'id': '', 'n': re.sub(r'^scarto:\s*(DBUnico\.\d+)?\s*', '', l).split('|')[0].strip(), 'n2': '', 'q': None, 'mic': re.findall(r'DBUnico\.\d+', l)})
    js = os.path.join(sorg, 'data', 'places-bologna.js')      # il capoluogo Bologna sta in un file a parte
    if os.path.exists(js):
        t = open(js, encoding='utf-8').read(); C['037006'] = ('Bologna', 'BO', 'bologna-bo')
        for n in re.findall(r'''["']?name["']?\s*:\s*["']((?:[^"'\\]|\\.|(?<=\w)'(?=\w))+)["']''', t): G['037006'].append({'id': 'bologna-bo--' + slugify(n)[:40], 'n': n, 'n2': '', 'q': None, 'mic': []})
    return G, C


def riconosci(G, CG, C):
    """le schede con il comune senza codice ISTAT nell'intestazione: il codice si ritrova dal nome e dalla provincia"""
    nomi = {slugify(c['n']) + '-' + c['pv'].lower(): i for i, c in C.items()}; soli = collections.Counter(slugify(c['n']) for c in C.values()); persi = []
    for k in [k for k in CG if k not in C]:      # senza codice, o col codice cambiato (Sardegna 2025: Cagliari 092009 in Wikidata, 118006 nella guida)
        i = nomi.get(CG[k][2]) or next((i for i, c in C.items() if slugify(c['n']) == slugify(CG[k][0]) and soli[slugify(c['n'])] == 1), None)
        if i: CG[i] = CG.pop(k); G[i] += G.pop(k, [])
        else: persi.append(k)
    return persi


def sparql(q, giri=6):
    for k in range(giri):
        try:
            r = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q}).encode(), headers=UA)
            return json.load(urllib.request.urlopen(r, timeout=90))['results']['bindings']
        except Exception as e:
            print('  sparql:', str(e)[:90], 'riprovo'); time.sleep(8 * (k + 1))
    return None


def v(b, k): return b[k]['value'] if k in b else ''


def comuni_italia():
    r = sparql('SELECT ?c ?i ?n ?q (GROUP_CONCAT(DISTINCT ?s;separator="|") AS ?pv) WHERE {?c wdt:P31 wd:Q747074; wdt:P635 ?i; rdfs:label ?n. FILTER(LANG(?n)="it") OPTIONAL{?c wdt:P625 ?q} OPTIONAL{?c wdt:P131 ?p. ?p wdt:P395 ?s} FILTER NOT EXISTS{?c wdt:P576 ?f}} GROUP BY ?c ?i ?n ?q')
    C = {}
    for b in r or []:
        if re.fullmatch(r'\d{6}', v(b, 'i')): C[v(b, 'i')] = {'w': v(b, 'c').rsplit('/', 1)[1], 'n': v(b, 'n'), 'pv': v(b, 'pv').split('|')[0]}
    return C


def blocco(ids):
    q = '''SELECT ?i ?com ?n (GROUP_CONCAT(DISTINCT ?tn;separator="|") AS ?t) (SAMPLE(?q) AS ?p) (SAMPLE(?f) AS ?foto) (SAMPLE(?k) AS ?cat) (SAMPLE(?s) AS ?link) (SAMPLE(?a) AS ?voce) (SAMPLE(?m) AS ?mic) (SAMPLE(?u) AS ?sito) (SAMPLE(?h) AS ?tut) WHERE {
 VALUES ?com {%s} ?i (wdt:P131|(wdt:P131/wdt:P131)) ?com; wdt:P625 ?q; wdt:P31 ?ti; rdfs:label ?n. FILTER(LANG(?n)="it") ?ti rdfs:label ?tn. FILTER(LANG(?tn)="it")
 ?i wikibase:sitelinks ?s. OPTIONAL{?i wdt:P18 ?f} OPTIONAL{?i wdt:P373 ?k} OPTIONAL{?a schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>} OPTIONAL{?i wdt:P5782 ?m} OPTIONAL{?i wdt:P856 ?u} OPTIONAL{?i wdt:P1435 ?h} FILTER NOT EXISTS{?i wdt:P576 ?dem. ?i wdt:P31 wd:Q16970} } GROUP BY ?i ?com ?n''' % ' '.join('wd:' + x for x in ids)
    return sparql(q, 3)


def semplice(x):
    """una frazione qualunque (solo «frazione», «località», «ex comune»): non è una meta da sola"""
    return x['f'] == 'borghi' and not any(re.search(r'\bborgo\b|centro storico|villaggio|quartiere storico|rione', t, re.I) for t in x['t'])


def abbandonati(istat):
    """i paesi abbandonati di tutta Italia: tipo «città fantasma» o la categoria di Wikipedia, anche quando stanno dentro una frazione"""
    api = 'https://it.wikipedia.org/w/api.php?'; titoli = set(); coda = []; viste = set()
    for pre in ('Città fantasma', 'Centri abitati abbandonati', 'Paesi abbandonati', 'Località disabitate'):
        try: j = json.load(urllib.request.urlopen(urllib.request.Request(api + urllib.parse.urlencode({'action': 'query', 'list': 'allcategories', 'acprefix': pre, 'aclimit': 200, 'format': 'json'}), headers=UA), timeout=60))
        except Exception as e: print('  wikipedia:', e); continue
        coda += ['Categoria:' + c['*'] for c in j['query']['allcategories'] if re.search(r"Italia|Abruzzo|Basilicata|Calabria|Campania|Emilia|Friuli|Lazio|Liguria|Lombardia|Marche|Molise|Piemonte|Puglia|Sardegna|Sicilia|Toscana|Trentino|Umbria|Aosta|Veneto|provincia|metropolitana", c['*'])]
    print('categorie:', coda)
    while coda:
        c = coda.pop()
        if c in viste or len(viste) > 160: continue
        viste.add(c); cont = {}
        while True:
            try: j = json.load(urllib.request.urlopen(urllib.request.Request(api + urllib.parse.urlencode(dict({'action': 'query', 'list': 'categorymembers', 'cmtitle': c, 'cmlimit': 500, 'format': 'json'}, **cont)), headers=UA), timeout=60))
            except Exception as e: print('  wikipedia:', e); break
            for m in j.get('query', {}).get('categorymembers', []): (coda.append if m['ns'] == 14 else titoli.add)(m['title'])
            cont = j.get('continue') or {}
            if not cont: break
    print('paesi abbandonati nelle categorie di Wikipedia:', len(titoli)); ids = set(); T = sorted(titoli)
    for i in range(0, len(T), 50):
        try: j = json.load(urllib.request.urlopen(urllib.request.Request(api + urllib.parse.urlencode({'action': 'query', 'prop': 'pageprops', 'ppprop': 'wikibase_item', 'titles': '|'.join(T[i:i + 50]), 'format': 'json'}), headers=UA), timeout=60))
        except Exception as e: print('  wikipedia:', e); continue
        ids |= set(p['pageprops']['wikibase_item'] for p in j['query']['pages'].values() if 'pageprops' in p)
    b = sparql('SELECT DISTINCT ?i WHERE {?i wdt:P31/wdt:P279* wd:Q74047; wdt:P17 wd:Q38}') or []; ids |= set(v(x, 'i').rsplit('/', 1)[1] for x in b); ids = sorted(ids); fuori = {}
    for i in range(0, len(ids), 80):
        for x in sparql('''SELECT ?i ?n ?q ?f ?k ?s ?a ?com WHERE {VALUES ?i {%s} ?i rdfs:label ?n; wikibase:sitelinks ?s. FILTER(LANG(?n)="it") OPTIONAL{?i wdt:P625 ?q} OPTIONAL{?i wdt:P18 ?f} OPTIONAL{?i wdt:P373 ?k} OPTIONAL{?a schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>} OPTIONAL{?i wdt:P131* ?com. ?com wdt:P31 wd:Q747074}}''' % ' '.join('wd:' + y for y in ids[i:i + 80])) or []:
            w = v(x, 'i').rsplit('/', 1)[1]; m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', v(x, 'q')); c = istat.get(v(x, 'com').rsplit('/', 1)[-1])
            if c and m: fuori[w] = (c, {'w': w, 'n': v(x, 'n'), 'f': 'abbandonati', 't': ['città fantasma'], 'q': [round(float(m.group(2)), 5), round(float(m.group(1)), 5)], 's': int(v(x, 's') or 0), 'foto': urllib.parse.unquote(v(x, 'f').rsplit('/', 1)[-1]), 'cat': v(x, 'k'), 'voce': urllib.parse.unquote(v(x, 'a').rsplit('/', 1)[-1]), 'mic': '', 'sito': '', 'tut': False})
    print('paesi abbandonati con punto e comune:', len(fuori), 'su', len(ids)); return fuori


def peso(x): return -30 * semplice(x) + x['s'] * 3 + (4 if x['voce'] else 0) + (3 if x['foto'] else 0) + (1 if x['cat'] else 0) + (2 if x['mic'] or x['tut'] else 0) + (6 if x['f'] == 'abbandonati' else 0)


def griglia(G):
    """le schede di tutta la guida per posizione: un luogo può stare in guida sotto il comune accanto"""
    Q = collections.defaultdict(list)
    for l in G.values():
        for g in l:
            if g['id'] and g['q'] and g['q'][0]: Q[(round(g['q'][0], 2), round(g['q'][1], 2))].append(g)
    return Q


def accanto(x, Q):
    a, b = round(x['q'][0], 2), round(x['q'][1], 2)
    return [g for i in (-1, 0, 1) for j in (-1, 0, 1) for g in Q.get((round(a + i / 100, 2), round(b + j / 100, 2)), []) if km(x['q'], g['q']) < 1.5 and forti(x['n']) and uguali(x['n'], g['n'], '', km(x['q'], g['q']))]


def confronta(voci, G, senza, Q=None):
    """voci di un comune contro le schede: (nuove, foto per le schede senza foto)"""
    nuovi, foto = [], []
    for x in voci:
        pari = [g for g in G if (x['mic'] and x['mic'] in g['mic']) or any(n and uguali(x['n'], n, x['c'], km(x['q'], g['q']) if g['q'] and g['q'][0] else None) for n in (g['n'], g['n2']))]
        if not pari and Q: pari = accanto(x, Q)
        if not pari: nuovi.append(x)
        elif x['foto']:
            for g in pari:
                if g['id'] in senza: foto.append({'p': g['id'], 'n': g['n'], 'wn': x['n'], 'file': x['foto'], 'q': x['w'], 'm': round(km(x['q'], g['q']) * 1000) if g['q'] and g['q'][0] else None})
    return nuovi, foto


def main():
    quanti = int(sys.argv[1]) if len(sys.argv) > 1 else 0; G, CG = leggi_guida(); C = comuni_italia(); persi = riconosci(G, CG, C); print('comuni di Wikidata', len(C), 'della guida', len(CG), 'non riconosciuti', len(persi), persi[:20])
    Q = griglia(G)
    if len(C) < 7000 and not quanti: sys.exit('elenco dei comuni incompleto')
    senza = set(json.load(open(os.path.join(QUI, 'senza-foto.json')))); istat = {c['w']: i for i, c in C.items()}; tutti = sorted(C)
    if quanti: tutti = tutti[::max(1, len(tutti) // quanti)][:quanti]
    nuovi, foto, conti, falliti, n = [], [], collections.Counter(), [], 0; coda = [tutti[i:i + 40] for i in range(0, len(tutti), 40)]; t0 = time.time()
    for i, x in abbandonati(istat).values():
        if quanti and i not in tutti: continue
        x.update(c=C[i]['n'], i=i, pv=CG.get(i, ('', C[i]['pv']))[1], ing=int(i in CG)); a, b_ = confronta([x], G.get(i, []), senza, Q); nuovi += a; foto += b_; conti['tot paesi abbandonati'] += 1; conti['nuovi paesi abbandonati'] += len(a)
    while coda:
        pz = coda.pop(0); r = blocco([C[i]['w'] for i in pz])
        if r is None:
            if len(pz) > 1: coda[:0] = [pz[:len(pz) // 2], pz[len(pz) // 2:]]
            else: falliti += pz
            continue
        per = collections.defaultdict(list)
        for b in r:
            i = istat.get(v(b, 'com').rsplit('/', 1)[1]); m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', v(b, 'p')); f = famiglia(v(b, 't').split('|'), v(b, 'n')); n += 1
            if not i or not m or not f: continue
            per[i].append({'w': v(b, 'i').rsplit('/', 1)[1], 'n': v(b, 'n'), 'f': f, 't': v(b, 't').split('|')[:3], 'c': C[i]['n'], 'i': i, 'pv': CG.get(i, ('', C[i]['pv']))[1], 'q': [round(float(m.group(2)), 5), round(float(m.group(1)), 5)], 's': int(v(b, 'link') or 0),
                           'foto': urllib.parse.unquote(v(b, 'foto').rsplit('/', 1)[-1]), 'cat': v(b, 'cat'), 'voce': urllib.parse.unquote(v(b, 'voce').rsplit('/', 1)[-1]), 'mic': v(b, 'mic') and 'DBUnico.' + re.sub(r'\D', '', v(b, 'mic')), 'sito': v(b, 'sito'), 'tut': bool(v(b, 'tut')), 'ing': int(i in CG)})
        for i, l in per.items():
            a, b_ = confronta(l, G.get(i, []), senza, Q); nuovi += a; foto += b_
            for x in l: conti['tot ' + x['f']] += 1
            for x in a: conti['nuovi ' + x['f']] += 1
        print(len(tutti) - sum(map(len, coda)), 'comuni,', n, 'elementi,', len(nuovi), 'nuovi,', len(foto), 'foto', int(time.time() - t0), 's', flush=True); time.sleep(1)
    visti = set(); nuovi = [x for x in sorted(nuovi, key=lambda x: -peso(x)) if not (x['w'] in visti or visti.add(x['w']))]
    # si tengono quelli che hanno almeno un segno di interesse: una voce, una foto, una tutela; gli altri si contano soltanto
    buoni = [x for x in nuovi if x['voce'] or x['foto'] or x['mic'] or x['cat'] or x['f'] == 'abbandonati']; buoni = [x for x in buoni if not semplice(x)]
    conti.update({'nuovi': len(nuovi), 'nuovi con un segno di interesse': len(buoni), 'comuni letti': len(tutti) - len(falliti), 'comuni falliti': len(falliti), 'comuni senza schede con luoghi': len(set(x['i'] for x in buoni if not x['ing'])), 'foto per schede senza foto': len(set(x['p'] for x in foto))})
    for nome, d in (('nuovi', buoni), ('foto', foto)):
        with open(os.path.join(QUI, nome + '.json'), 'w', encoding='utf-8') as f: f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in d) + '\n]\n')
    json.dump({'conti': dict(sorted(conti.items())), 'falliti': falliti, 'giorno': time.strftime('%Y-%m-%d')}, open(os.path.join(QUI, 'conti.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(conti, ensure_ascii=False, indent=1))
    if len(falliti) > len(tutti) * .02: print('::warning::comuni non letti:', len(falliti))


if __name__ == '__main__': main()
