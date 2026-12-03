#!/usr/bin/env python3
"""Geolocalizza tutti i luoghi della guida (Stefano 3/12/2026 16:09: «occorre geolocalizzare tutto»).

Gira su GitHub (flusso .github/workflows/geolocalizza.yml): dall'officina OpenStreetMap non si raggiunge e Wikipedia/Wikidata
hanno risposto «troppe richieste» (REGOLE 5). Solo fonti libere, niente Google.

Ingresso: sorgenti/data/geo-luoghi.json — un elemento per luogo: id, nome, com, prov, cat, c (centro del comune), ind (indirizzo).
Lavoro per provincia (una domanda a Overpass per provincia, nel riquadro dei suoi comuni, con calma fra una e l'altra):
  osm   — tutti gli oggetti con nome di tipo culturale/naturale (chiese, castelli, musei, siti storici, parchi, cime, piazze…)
  vie   — le vie, piazze e località citate negli indirizzi della provincia, e i numeri civici di quelle vie
Le risposte restano in sorgenti/data/geo/<PROV>.json: un secondo giro rifà solo le province mancanti.
Poi, per ogni luogo, il punto migliore (lettera della fonte nel risultato):
  w  voce Wikipedia collegata al luogo (sorgenti/data/coord-wiki.json, già raccolta)
  o  oggetto OpenStreetMap con lo stesso nome vicino al comune (regola di Xweb: tutte le parole forti; i tipi devono concordare)
  n  via e numero civico dell'indirizzo
  s  via o piazza dell'indirizzo (centro della via)
  l  località o frazione dell'indirizzo
  c  nessun punto trovato: centro del comune (resta raccolto col numero sulla mappa)
Uscita: scorri/coord.json {id: [lat, lng, fonte]} (senza la «c») e sorgenti/data/geo-esito.json (conti per fonte e provincia).

Uso: python3 sorgenti/geolocalizza.py scarica [PARTE PARTI]   (su GitHub, a pezzi in parallelo)
     python3 sorgenti/geolocalizza.py estratto OGGETTI VIE CIVICI   (dall'estratto Geofabrik filtrato con osmium: il modo usato)
     python3 sorgenti/geolocalizza.py unisci                   (abbina e scrive il risultato; non usa la rete)
"""
import json, math, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
DATI = QUI / 'data'
GEO = DATI / 'geo-cache'
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
            'https://overpass.private.coffee/api/interpreter']
UA = {'User-Agent': "AchPlaces/1.0 (guida culturale gratuita; achplaces.com)"}

# --------------------------------------------------------------- parole (come Xweb, strumenti/xweb_scorte.py del coordinamento)
VUOTE = set('il lo la i gli le l un una uno di del della dello dei degli delle d da dal dalla dai dagli dalle in nel nella nei '
            'negli nelle con su sul sulla per tra fra e ed o a al alla allo ai agli alle san santa santo santi s ss '
            'the of and de des du le la'.split())
TIPI_LUOGO = {'teatro', 'museo', 'castello', 'chiesa', 'basilica', 'duomo', 'cattedrale', 'palazzo', 'villa', 'parco', 'giardino',
              'rocca', 'torre', 'abbazia', 'pieve', 'santuario', 'convento', 'monastero', 'oratorio', 'cappella', 'piazza',
              'fontana', 'ponte', 'porta', 'mura', 'lago', 'monte', 'grotta', 'cascata', 'riserva', 'oasi', 'galleria',
              'pinacoteca', 'biblioteca', 'archivio', 'cimitero', 'certosa', 'eremo', 'fortezza', 'forte', 'anfiteatro',
              'necropoli', 'tempio', 'terme', 'faro', 'spiaggia', 'isola', 'borgo', 'casa', 'mulino'}
GENERICHE = TIPI_LUOGO | {'antico', 'antica', 'vecchio', 'vecchia', 'nuovo', 'nuova', 'grande', 'piccolo', 'museo', 'civico', 'civica',
                          'comunale', 'nazionale', 'regionale', 'parrocchiale', 'chiesa', 'storico', 'storica', 'centro', 'area',
                          'sito', 'archeologico', 'archeologica', 'naturale', 'collezione', 'raccolta', 'complesso', 'resti'}


def norm(t):
    t = unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def parole(t):
    return [w for w in norm(t).split() if w not in VUOTE]


def forti(t):
    """Le parole che distinguono un luogo: non vuote, non generiche, almeno 3 lettere (o numeri)."""
    return [w for w in parole(t) if w not in GENERICHE and (len(w) >= 3 or w.isdigit())]


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


# --------------------------------------------------------------- indirizzi
ODONIMI = r'(?:via|viale|vicolo|vico|piazza|piazzale|piazzetta|largo|corso|contrada|strada|stradone|salita|discesa|lungomare|' \
          r'lungarno|lungotevere|lungolago|borgo|calle|campo|campiello|fondamenta|rio terà|riva|ruga|rampa|scalinata|traversa|' \
          r'circonvallazione|passeggiata|galleria|via vecchia|via nuova|sentiero)'
RE_VIA = re.compile(r'\b(' + ODONIMI + r'\s+[^,\d/()]+?)\s*(?:,|\s(\d+[a-zA-Z]?)\b|$)', re.I)
RE_LOC = re.compile(r'\b(?:località|loc\.|frazione|fraz\.|borgata|contrada|c\.da)\s+([^,\d/()]+)', re.I)


def leggi_indirizzo(ind):
    """«Via dei Fori Imperiali 1, 00186 Roma» → ('Via dei Fori Imperiali', '1', None)."""
    via = civ = loc = None
    m = RE_VIA.search(ind or '')
    if m:
        via = re.sub(r'\s+', ' ', m.group(1)).strip(' .-')
        civ = m.group(2)
    m = RE_LOC.search(ind or '')
    if m:
        loc = m.group(1).strip(' .-')
    return via, civ, loc


# --------------------------------------------------------------- rete
def _post(url, dati, timeout):
    req = urllib.request.Request(url, data=dati, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read()


DIARIO = []


def diario(t):
    """Il diario del giro: si salva sul ramo a ogni provincia, così da fuori si vede cosa succede."""
    riga = time.strftime('%H:%M:%S ') + t
    print(riga, flush=True)
    DIARIO.append(riga)


def overpass(q, attesa=20, server=0):
    ultimo = None
    for i in range(4):
        url = OVERPASS[(server + i) % len(OVERPASS)]
        try:
            t0 = time.time()
            d = json.loads(_post(url, urllib.parse.urlencode({'data': q}).encode(), 200))
            diario(f'    {url.split("/")[2]}: risposta in {time.time() - t0:.0f} s, {len(d.get("elements", []))} elementi')
            return d
        except Exception as e:
            ultimo = e
            diario(f'    {url.split("/")[2]}: {str(e)[:120]} — riprovo fra {attesa * (i + 1)} s')
            time.sleep(attesa * (i + 1))
    raise ultimo


FILTRI_OSM = ['historic', 'tourism~"museum|attraction|gallery|viewpoint|artwork|zoo|aquarium|theme_park"',
              'amenity~"place_of_worship|theatre|library|arts_centre|monastery|fountain|planetarium"',
              'building~"church|cathedral|chapel|basilica|castle|palace|temple|monastery|tower"',
              'leisure~"park|garden|nature_reserve"', 'boundary~"protected_area|national_park"',
              'natural~"peak|cave_entrance|waterfall|spring|beach|bay|cape|volcano|gorge|cliff|glacier|valley|water|rock|arch"',
              'man_made~"lighthouse|tower|bridge|watermill|windmill"', 'place~"square|island|islet|locality|hamlet|village"',
              'waterway=waterfall', 'heritage', 'wikidata']


def riquadro(ps, margine=0.12):
    la = [p['c'][0] for p in ps]
    lo = [p['c'][1] for p in ps]
    return f'{min(la) - margine},{min(lo) - margine},{max(la) + margine},{max(lo) + margine}'


def compatta(d):
    """Dalla risposta di Overpass tengo solo nomi e punto: [[nomi…], lat, lng, tipo] e per i civici [via, numero, lat, lng]."""
    oggetti, civici = [], []
    for e in d.get('elements', []):
        t = e.get('tags') or {}
        c = e.get('center') or e
        if c.get('lat') is None:
            continue
        la, lo = round(c['lat'], 6), round(c['lon'], 6)
        if t.get('addr:housenumber') and t.get('addr:street') and not t.get('name'):
            civici.append([t['addr:street'], t['addr:housenumber'], la, lo])
            continue
        nomi = [t[k] for k in ('name', 'name:it', 'alt_name', 'official_name', 'old_name', 'loc_name', 'short_name') if t.get(k)]
        if nomi:
            tipo = t.get('highway') and 'via' or t.get('place') and 'luogo' or 'oggetto'
            oggetti.append([list(dict.fromkeys(nomi)), la, lo, tipo])
        if t.get('addr:housenumber') and t.get('addr:street'):
            civici.append([t['addr:street'], t['addr:housenumber'], la, lo])
    return oggetti, civici


def scarica_provincia(pr, ps):
    bb = riquadro(ps)
    q1 = '[out:json][timeout:180][maxsize:536870912];(' + ''.join(f'nwr[name][{f}]({bb});' for f in FILTRI_OSM) + ');out tags center;'
    ogg, civ = compatta(overpass(q1, server=SERVER))
    vie, locs = set(), set()
    for p in ps:
        v, _, l = leggi_indirizzo(p.get('ind'))
        if v:
            vie.add(v)
        if l:
            locs.add(l)
    vie_ogg, vie_civ = [], []
    nomi = sorted(vie | locs)
    for i in range(0, len(nomi), 120):           # a gruppi, perché l'espressione non diventi enorme
        pezzo = '|'.join(re.escape(n).replace('"', '\\"') for n in nomi[i:i + 120])
        q2 = (f'[out:json][timeout:180];(way[highway][name~"^({pezzo})$",i]({bb});nwr[place][name~"^({pezzo})$",i]({bb});'
              f'nwr["addr:housenumber"]["addr:street"~"^({pezzo})$",i]({bb}););out tags center;')
        o, c = compatta(overpass(q2, server=SERVER))
        vie_ogg += o
        vie_civ += c
        time.sleep(10)
    return {'quando': time.strftime('%Y-%m-%d'), 'riquadro': bb, 'oggetti': ogg + vie_ogg, 'civici': civ + vie_civ}


SERVER = 0


def salva_git(msg, parte=0):
    if os.environ.get('SALVA_GIT') != '1':
        return
    GEO.mkdir(parents=True, exist_ok=True)
    (GEO / f'_diario-{parte}.txt').write_text('\n'.join(DIARIO[-400:]) + '\n')
    subprocess.run(['git', 'add', str(GEO)], check=True)
    if subprocess.run(['git', 'diff', '--cached', '--quiet']).returncode == 0:
        return
    subprocess.run(['git', 'commit', '-qm', msg], check=True)
    for _ in range(5):
        if subprocess.run(['git', 'pull', '-q', '--rebase']).returncode == 0 and subprocess.run(['git', 'push', '-q']).returncode == 0:
            return
        time.sleep(5)


def scarica(parte=0, parti=1):
    global SERVER
    SERVER = parte          # ogni parte comincia da un server diverso
    L = json.loads((DATI / 'geo-luoghi.json').read_text())
    per = defaultdict(list)
    for p in L:
        if p.get('c'):
            per[p['prov']].append(p)
    GEO.mkdir(parents=True, exist_ok=True)
    mie = [pr for i, pr in enumerate(sorted(per)) if i % parti == parte]
    fatte = 0
    for pr in mie:
        f = GEO / f'{pr}.json'
        if f.exists():
            continue
        diario(f'{pr}: {len(per[pr])} luoghi')
        try:
            d = scarica_provincia(pr, per[pr])
        except Exception as e:
            diario(f'  {pr}: non riuscita ({str(e)[:120]}) — al prossimo giro')
            salva_git(f'Geolocalizzazione: diario (non riuscita {pr})', parte)
            continue
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
        diario(f'  {pr}: {len(d["oggetti"])} oggetti, {len(d["civici"])} civici')
        fatte += 1
        salva_git(f'Geolocalizzazione: risposte OpenStreetMap fino a {pr}', parte)
        time.sleep(10)
    salva_git(f'Geolocalizzazione: risposte OpenStreetMap, parte {parte + 1} di {parti}', parte)


# --------------------------------------------------------------- abbinamento
def raggio(p, n_com):
    if p.get('cat') == 'natura':
        return 30
    if p['com'] == 'Roma':
        return 18
    return 12 if n_com >= 20 else 8


def varianti(nome):
    v = [nome, re.split(r'\s*[(:–—]|\s+-\s+|\s+e\s+(?=[A-Z])', nome)[0]]
    v += re.findall(r'\(([^)]+)\)', nome)
    return [x for x in dict.fromkeys(v) if forti(x)]


def per_nome(p, oggetti, R):
    """Oggetto OSM con lo stesso nome: tutte le parole forti del nome (o di una sua parte) e i tipi d'accordo."""
    migliori = []
    tutte = set(parole(p['nome']))
    for v in varianti(p['nome']):
        f = set(forti(v))
        tutte_v = set(parole(v))
        t = set(norm(v).split()) & TIPI_LUOGO
        for nomi, la, lo, tipo in oggetti:
            if tipo == 'via':
                continue
            d = km((la, lo), p['c'])
            if d > R:
                continue
            for n in nomi:
                w = set(norm(n).split())
                tx = w & TIPI_LUOGO
                if t and tx and not (t & tx):
                    continue
                if f <= w:
                    migliori.append((0, len(tutte_v - w), len(w - f - VUOTE), d, la, lo))
                    break
                fn = set(forti(n))
                if len(fn) >= 2 and fn <= tutte and not (t and tx and not (t & tx)):
                    migliori.append((1, len(tutte - fn), 0, d, la, lo))
                    break
    if not migliori:
        return None
    migliori.sort()
    return [migliori[0][4], migliori[0][5]]


def per_indirizzo(p, oggetti, civici, R):
    via, civ, loc = leggi_indirizzo(p.get('ind'))
    if via and civ:
        nv = norm(via)
        for s, n, la, lo in civici:
            if norm(s) == nv and norm(n) == norm(civ) and km((la, lo), p['c']) <= R:
                return [la, lo], 'n'
    for nome, lett in ((via, 's'), (loc, 'l')):
        if not nome:
            continue
        nn = norm(nome)
        vicini = []
        for nomi, la, lo, tipo in oggetti:
            if any(norm(x) == nn for x in nomi):
                d = km((la, lo), p['c'])
                if d <= R:
                    vicini.append((d, la, lo))
        if vicini:
            vicini.sort()
            return [vicini[0][1], vicini[0][2]], lett
    return None, None


def unisci():
    L = json.loads((DATI / 'geo-luoghi.json').read_text())
    wiki = json.loads((DATI / 'wiki.json').read_text())
    wc = json.loads((DATI / 'coord-wiki.json').read_text()) if (DATI / 'coord-wiki.json').exists() else {}
    vecchio = json.loads((RADICE / 'scorri' / 'coord.json').read_text()) if (RADICE / 'scorri' / 'coord.json').exists() else {}
    n_com = Counter(p['com'] for p in L)
    cache = {}
    out, conti, per_prov = {}, Counter(), defaultdict(Counter)
    for p in L:
        if p.get('own'):
            conti['propri'] += 1
            continue
        if not p.get('c'):
            conti['c'] += 1
            continue
        R = raggio(p, n_com[p['com']])
        pr = p['prov']
        if pr not in cache:
            f = GEO / f'{pr}.json'
            cache[pr] = json.loads(f.read_text()) if f.exists() else None
        G = cache[pr]
        q, lett = None, 'c'
        t = wiki.get(p['id'])
        if t and wc.get(t) and km(wc[t], p['c']) <= R:
            q, lett = wc[t], 'w'
        if not q and G:
            q = per_nome(p, G['oggetti'], R)
            lett = 'o' if q else 'c'
            if not q:
                q, l2 = per_indirizzo(p, G['oggetti'], G['civici'], R)
                lett = l2 or 'c'
        if not q and vecchio.get(p['id']) and vecchio[p['id']][2] in ('o', 'w', 'd'):
            q, lett = vecchio[p['id']][:2], vecchio[p['id']][2]      # già trovato in un giro precedente
        conti[lett] += 1
        per_prov[pr][lett] += 1
        if q:
            out[p['id']] = [round(q[0], 5), round(q[1], 5), lett]
    (RADICE / 'scorri' / 'coord.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    esito = {'quando': time.strftime('%Y-%m-%d %H:%M'), 'luoghi': len(L), 'conti': dict(conti),
             'province_mancanti': sorted({p['prov'] for p in L} - {k for k, v in cache.items() if v}),
             'per_provincia': {k: dict(v) for k, v in sorted(per_prov.items())}}
    (DATI / 'geo-esito.json').write_text(json.dumps(esito, ensure_ascii=False, indent=1))
    print(json.dumps({k: esito[k] for k in ('luoghi', 'conti', 'province_mancanti')}, ensure_ascii=False))


# --------------------------------------------------------------- estratto completo (3/12 18:00)
# I server Overpass gratuiti dal giro di GitHub rispondono 502 o vuoto (diario del 3/12): si legge invece l'estratto completo
# dell'Italia di Geofabrik (OpenStreetMap, ODbL), filtrato con osmium (vedi il flusso). Tre file geojsonseq: oggetti, vie, civici.
def _punto(g):
    t, c = g.get('type'), g.get('coordinates')
    try:
        if t == 'Point':
            return c[1], c[0]
        if t == 'LineString':
            m = c[len(c) // 2]
            return m[1], m[0]
        if t == 'MultiLineString':
            m = c[0][len(c[0]) // 2]
            return m[1], m[0]
        anello = c[0] if t == 'Polygon' else c[0][0]
        return sum(p[1] for p in anello) / len(anello), sum(p[0] for p in anello) / len(anello)
    except Exception:
        return None


def _leggi_seq(nome):
    with open(nome, encoding='utf-8') as fh:
        for riga in fh:
            riga = riga.strip().lstrip('\x1e')
            if riga:
                try:
                    yield json.loads(riga)
                except ValueError:
                    continue


def estratto(f_ogg, f_vie, f_civ):
    L = json.loads((DATI / 'geo-luoghi.json').read_text())
    per = defaultdict(list)
    for p in L:
        if p.get('c'):
            per[p['prov']].append(p)
    bb = {}
    for pr, ps in per.items():
        a = [float(x) for x in riquadro(ps, 0.15).split(',')]
        bb[pr] = a
    def province(la, lo):
        return [pr for pr, (s, w, n, e) in bb.items() if s <= la <= n and w <= lo <= e]
    parole_utili = set()
    vie_utili, civ_utili = set(), defaultdict(set)
    for p in L:
        for v in varianti(p['nome']) or [p['nome']]:
            parole_utili |= set(forti(v))
        via, civ, loc = leggi_indirizzo(p.get('ind'))
        for x in (via, loc):
            if x:
                vie_utili.add(norm(x))
        if via and civ:
            civ_utili[norm(via)].add(norm(civ))
    out = {pr: {'quando': time.strftime('%Y-%m-%d'), 'riquadro': ','.join(map(str, bb[pr])), 'oggetti': [], 'civici': []} for pr in per}
    n = Counter()
    for ft in _leggi_seq(f_ogg):
        t = ft.get('properties') or {}
        nomi = [t[k] for k in ('name', 'name:it', 'alt_name', 'official_name', 'old_name', 'loc_name', 'short_name') if t.get(k)]
        if not nomi or not any(set(norm(x).split()) & parole_utili for x in nomi):
            continue
        q = _punto(ft.get('geometry') or {})
        if not q:
            continue
        tipo = 'luogo' if t.get('place') else 'oggetto'
        for pr in province(*q):
            out[pr]['oggetti'].append([list(dict.fromkeys(nomi)), round(q[0], 6), round(q[1], 6), tipo])
            n['oggetti'] += 1
    for ft in _leggi_seq(f_vie):
        t = ft.get('properties') or {}
        nome = t.get('name')
        if not nome or norm(nome) not in vie_utili:
            continue
        q = _punto(ft.get('geometry') or {})
        if not q:
            continue
        for pr in province(*q):
            out[pr]['oggetti'].append([[nome], round(q[0], 6), round(q[1], 6), 'via' if t.get('highway') else 'luogo'])
            n['vie'] += 1
    for ft in _leggi_seq(f_civ):
        t = ft.get('properties') or {}
        s, h = t.get('addr:street'), t.get('addr:housenumber')
        if not s or not h or norm(h) not in civ_utili.get(norm(s), ()):
            continue
        q = _punto(ft.get('geometry') or {})
        if not q:
            continue
        for pr in province(*q):
            out[pr]['civici'].append([s, h, round(q[0], 6), round(q[1], 6)])
            n['civici'] += 1
    GEO.mkdir(parents=True, exist_ok=True)
    for pr, d in out.items():
        (GEO / f'{pr}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    print('estratto:', dict(n), flush=True)


if __name__ == '__main__':
    cosa = sys.argv[1] if len(sys.argv) > 1 else 'unisci'
    if cosa == 'estratto':
        estratto(*sys.argv[2:5])
    elif cosa == 'scarica':
        scarica(int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    else:
        unisci()
