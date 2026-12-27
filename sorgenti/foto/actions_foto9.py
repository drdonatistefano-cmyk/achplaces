#!/usr/bin/env python3
"""29/11/2026 nona ricerca foto (Stefano: «voglio le foto su tutta Places»), per i luoghi che hanno solo la foto del comune
o nessuna. Uso: python actions_foto9.py <gruppo 0-4>. Eseguito da GitHub Actions (dal 12/12/2026 flusso unico foto-ricerca.yml; prima foto9.yml) sul ramo claude/foto-cerca9.
Le otto ricerche precedenti cercavano per nome (Wikipedia, Commons, Wikidata): nessuno dei luoghi rimasti ha le sue
coordinate. Via nuova: OpenStreetMap.
 1) i luoghi d'interesse con un nome di tutta Italia (storici, turistici, chiese, musei, teatri, parchi, torri, fari,
    grotte, cascate…) dall'estratto OSM di Geofabrik (licenza ODbL), filtrato con osmium nel flusso; per ogni comune
    quelli entro 12 km dal suo centro;
 2) il luogo della guida prende il punto OSM il cui nome ha tutte le sue parole distintive (stesse regole dell'ottava);
    se i punti che combaciano sono lontani fra loro (oltre 300 m) è ambiguo e si salta;
 3) foto, in quest'ordine: etichetta OSM «image» o «wikimedia_commons» (file o categoria), elemento Wikidata collegato
    (P18, poi categoria P373), foto di Commons scattate entro 80 m il cui titolo ha le parole distintive del luogo.
Scarti come nell'ottava: stemmi, mappe, dipinti, cartoline, svg; solo licenze libere verificate su Commons.
Risultati: sorgenti/foto/r9/meta-<gruppo>.json (come r8), r9/img/, e r9/coord-<gruppo>.json {luogo: [lat, lon, «osm:tipo/id»]}
(coordinate dei luoghi, utili anche alla Mappa). Li porta nella guida sorgenti/foto/integra9.py dopo il controllo."""
import json, os, re, sys, time, html, hashlib, math, subprocess, unicodedata
import requests
from PIL import Image
from io import BytesIO
G = int(sys.argv[1]) if len(sys.argv) > 1 else 0
GRUPPI = [['piemonte', 'valle-d-aosta', 'liguria', 'sardegna'],
          ['lombardia', 'trentino-alto-adige', 'veneto', 'friuli-venezia-giulia'],
          ['emilia-romagna', 'toscana', 'marche', 'umbria'],
          ['lazio', 'abruzzo', 'molise', 'campania'],
          ['puglia', 'basilicata', 'calabria', 'sicilia']]
CODA = os.environ.get('CODA', 'sorgenti/foto/coda9.json')
UA = {'User-Agent': "AchsPlacesGuide/0.5 (https://achplaces.com; guida turistica non commerciale) python-requests"}
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r9/'); os.makedirs(OUT + 'img', exist_ok=True)
FM = OUT + f'meta-{G}.json'; FP = OUT + f'provati-{G}.json'; FC = OUT + f'coord-{G}.json'
meta = json.load(open(FM)) if os.path.exists(FM) else {}
provati = set(json.load(open(FP))) if os.path.exists(FP) else set()
coord = json.load(open(FC)) if os.path.exists(FC) else {}
coda = [x for x in json.load(open(CODA)) if x['reg'] in GRUPPI[G] and x['p'] not in provati and x['p'] not in meta]
if os.environ.get('PROVA'): coda = coda[:int(os.environ['PROVA'])]
print('gruppo', G, GRUPPI[G], 'da lavorare', len(coda), flush=True)
LIM = time.time() + 60 * float(os.environ.get('MINUTI', '300'))
S = requests.Session(); S.headers.update(UA)
WD = 'https://www.wikidata.org/w/api.php'; CAPI = 'https://commons.wikimedia.org/w/api.php'


def get(url, **kw):
    for k in range(6):
        try: r = S.get(url, timeout=60, **kw)
        except Exception: time.sleep(3 * (k + 1)); continue
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        time.sleep(int(r.headers.get('retry-after', 0) or 0) + 2 * (k + 1))
    return None


def norm(t):
    t = unicodedata.normalize('NFD', (t or '').lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()
def pulisci(s):
    s = re.sub(r'<[^>]+>', '', s or ''); s = html.unescape(s); return re.sub(r'\s+', ' ', s).strip()[:120]
def slug40(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]
STOP = set('di del della dei delle degli e la il lo le i gli d l a al alla in con sul sulla da dal dalla san santa santo s'.split())
GENW = set('chiesa museo palazzo castello torre piazza parrocchiale santuario basilica cattedrale duomo civico civica borgo centro storico lago parco rocca teatro fontana abbazia convento monastero villa ponte porta mura eremo oratorio pieve collegiata pinacoteca galleria cappella grotta grotte resti area archeologica archeologico sito antiquarium complesso monumentale riserva naturale oasi giardino orto botanico cascata cascate monte valle via corso nazionale comunale diocesano diocesana arte storia'.split())
DEBOLI = set('ruderi rovine resti madre matrice antico antica antiche vecchio vecchia nuovo nuova principale'.split())
BRUTTI = re.compile(r'stemma|coat[ _]of[ _]arms|wappen|blason|logo|mappa|map[ _.]|locator|flag|bandiera|cartina|pianta[ _]|planimetria|schema|diagram|signpost|cartello|targa|lapide|banner|painting|dipinto|olio su tela|oil on canvas|acquerello|watercolou?r|engraving|incisione|xilografia|litografia|lithograph|woodcut|postcard|cartolina|\.svg|\.tif', re.I)
STORICHE = re.compile(r'Paolo Monti|BEIC|\b1[89]\d\d\b', re.I)
NO_TIPI = {'Q5', 'Q747074', 'Q515', 'Q1549591', 'Q3146899', 'Q4167410'}   # persona, comune d'Italia, città, frazione, diocesi, disambigua
def distinte(t, com):
    ct = set(norm(com).split()); return [w for w in norm(t).split() if w not in STOP and w not in GENW and w not in ct and len(w) > 2]
def ha(ws, testo):
    tt = ' ' + testo + ' '; return all((' ' + w + ' ') in tt or (len(w) > 5 and w[:6] in testo) for w in ws)
def varianti(n):
    v = [re.sub(r'\s*\([^)]*\)', '', n).strip()] + re.findall(r'\(([^)]+)\)', n)
    v += [re.split(r'\s+e\s+|,|\s+[–-]\s+|:', v[0])[0].strip()]
    v += [x.strip() for x in re.split(r'\s+[–-]\s+|:', v[0])[1:]]
    out = []
    for x in v:
        if len(x) > 3 and x not in out: out.append(x)
    return out[:3]
def km(a, b, c, d):
    if None in (a, b, c, d): return 1e9
    r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
def nome_ok(x, titolo, nome=None):
    nome = nome or x['n']; t = norm(titolo); com = norm(x['com'])
    dv = [w for w in distinte(nome, x['com']) if w not in DEBOLI]
    if dv: return ha(dv, t)
    pw = [w for w in norm(nome).split() if w not in STOP and w not in DEBOLI and len(w) > 1 and w not in set(com.split())]
    return bool(pw) and ha(pw, t) and (' ' + com + ' ') in (' ' + t + ' ' + ' '.join(x.get('_desc', [])) + ' ')



OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
Q_OSM = """[out:json][timeout:120];
area["ref:ISTAT"="{istat}"]["boundary"="administrative"]->.a;
(nwr(area.a)[name][historic];
 nwr(area.a)[name][tourism~"^(attraction|museum|gallery|artwork|viewpoint)$"];
 nwr(area.a)[name][heritage];
 nwr(area.a)[name][amenity~"^(place_of_worship|theatre|arts_centre|library|monastery|fountain|townhall)$"];
 nwr(area.a)[name][building~"^(church|cathedral|chapel|basilica|castle|tower|monastery|palace)$"];
 nwr(area.a)[name][leisure~"^(park|garden|nature_reserve)$"];
 nwr(area.a)[name][natural~"^(cave_entrance|peak|waterfall|spring|beach|bay|cape|volcano|gorge)$"];
 nwr(area.a)[name][man_made~"^(tower|lighthouse|bridge|watermill|windmill)$"];
 nwr(area.a)[name][boundary=protected_area];);
out center tags;"""
FORTI = ('historic', 'tourism', 'heritage', 'amenity', 'building')


def osm_comune(istat):
    """Luoghi OSM con nome nel comune: [{n, nomi, lat, lon, id, tags}]. [] se Overpass non risponde."""
    q = Q_OSM.replace("{istat}", istat)
    for k in range(6):
        url = OVERPASS[k % len(OVERPASS)]
        try:
            r = S.post(url, data={'data': q}, timeout=180)
        except Exception:
            time.sleep(5 * (k + 1)); continue
        if r.status_code == 200:
            try:
                el = r.json().get('elements', [])
            except Exception:
                el = []
            out = []
            for e in el:
                t = e.get('tags', {}); c = e.get('center') or e
                if 'lat' not in c: continue
                nomi = [t[k2] for k2 in ('name', 'name:it', 'alt_name', 'official_name', 'old_name', 'short_name') if t.get(k2)]
                out.append({'n': t['name'], 'nomi': nomi, 'lat': c['lat'], 'lon': c['lon'], 'id': f"{e['type']}/{e['id']}", 'tags': t})
            return out
        time.sleep(int(r.headers.get('retry-after', 0) or 0) + 10 * (k + 1))
    return None


# 29/11/2026 (prima prova): Overpass pubblico risponde in 2-3 minuti per comune e frena le richieste: con 2.490 comuni
# servirebbero giorni. Ora il flusso scarica una volta l'Italia intera (Geofabrik, gratuita), tiene con osmium solo i luoghi
# d'interesse (stessi filtri della richiesta qui sopra) e li passa qui come file: sorgenti/foto/r9/luoghi.geojsonseq.
# Per ogni comune si prendono i punti entro RAGGIO km dal centro del comune (nessun confine: niente richieste in rete).
OSM_FILE = os.environ.get('OSM_FILE', 'luoghi.geojsonseq')
RAGGIO = 12.0
_GRIGLIA = None


def carica_osm(percorso=None):
    """Indice a griglia (0,1 gradi) dei luoghi OSM con un nome dal file di osmium export (GeoJSON, una riga per luogo)."""
    global _GRIGLIA
    import collections
    _GRIGLIA = collections.defaultdict(list)
    n = 0
    for riga in open(percorso or OSM_FILE, encoding='utf-8'):
        riga = riga.strip().lstrip('\x1e')
        if not riga: continue
        try: f = json.loads(riga)
        except Exception: continue
        t = f.get('properties') or {}
        if not t.get('name'): continue
        g = f.get('geometry') or {}
        pts = []
        def giu(c):
            if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)): pts.append(c)
            elif isinstance(c, (list, tuple)):
                for y in c: giu(y)
        giu(g.get('coordinates'))
        if not pts: continue
        lon = sum(p[0] for p in pts) / len(pts); lat = sum(p[1] for p in pts) / len(pts)
        nomi = [t[k2] for k2 in ('name', 'name:it', 'alt_name', 'official_name', 'old_name', 'short_name') if t.get(k2)]
        oid = f"{t.get('@type', f.get('type', '?'))}/{t.get('@id', f.get('id', '?'))}"
        _GRIGLIA[(int(lat * 10), int(lon * 10))].append({'n': t['name'], 'nomi': nomi, 'lat': lat, 'lon': lon, 'id': oid, 'tags': t})
        n += 1
    print('luoghi OSM caricati:', n, flush=True)
    return n


def osm_vicino(lat, lon, raggio=None):
    """Luoghi OSM entro «raggio» km dal punto (centro del comune)."""
    raggio = raggio or RAGGIO
    if _GRIGLIA is None or lat is None: return []
    out = []
    for i in range(int(lat * 10) - 2, int(lat * 10) + 3):
        for j in range(int(lon * 10) - 3, int(lon * 10) + 4):
            for o in _GRIGLIA.get((i, j), []):
                if km(lat, lon, o['lat'], o['lon']) <= raggio: out.append(o)
    return out


def abbina(x, osm):
    """Il punto OSM del luogo x, o None. Tutte le parole distintive del luogo nel nome OSM (regole dell'ottava);
    se combaciano più punti lontani fra loro (oltre 300 m) il luogo è ambiguo."""
    cand = [o for o in osm if any(nome_ok(x, n) or any(nome_ok(x, n, nome=v) for v in varianti(x['n'])) for n in o['nomi'])]
    if not cand: return None
    forti = [o for o in cand if any(k in o['tags'] for k in FORTI)] or cand
    a = forti[0]
    if any(km(a['lat'], a['lon'], o['lat'], o['lon']) > 0.3 for o in forti[1:]): return None
    return a


def file_commons(v):
    """Nome del file di Commons da un valore di etichetta OSM (File:..., URL di commons o upload.wikimedia.org)."""
    v = (v or '').strip()
    m = re.search(r'(?:File:|/wiki/File:)([^|#?]+\.(?:jpe?g|png|webp))', v, re.I) or re.search(r'upload\.wikimedia\.org/.+/([^/]+\.(?:jpe?g|png|webp))$', v, re.I)
    if not m: return None
    f = requests.utils.unquote(m.group(1)).replace('_', ' ')
    return None if BRUTTI.search(f) else f


def p18(qid, x):
    r = get(WD, params={'action': 'wbgetentities', 'format': 'json', 'ids': qid, 'props': 'claims', 'maxlag': 5})
    e = (r.json().get('entities', {}) if r else {}).get(qid, {})
    for p, via in (('P18', 'osm-wikidata-P18'), ('P373', 'osm-wikidata-P373')):
        for c in e.get('claims', {}).get(p, []):
            v = c.get('mainsnak', {}).get('datavalue', {}).get('value')
            if p == 'P18' and isinstance(v, str) and re.search(r'\.(jpe?g|png|webp)$', v, re.I) and not BRUTTI.search(v):
                return v, via, ''
            if p == 'P373' and isinstance(v, str):
                f = file_della('Category:' + v, x)
                if f: return f, via, 'Category:' + v
    return None, None, None


def vicine(lat, lon, x):
    """Foto di Commons entro 80 m il cui titolo ha le parole distintive del luogo (se il luogo non ne ha, nessuna)."""
    dv = [w for w in distinte(x['n'], x['com']) if w not in DEBOLI]
    if not dv: return None
    r = get(CAPI, params={'action': 'query', 'format': 'json', 'list': 'geosearch', 'gscoord': f'{lat}|{lon}', 'gsradius': 80,
                          'gsnamespace': 6, 'gslimit': 40, 'maxlag': 5})
    fs = [g['title'][5:] for g in (r.json().get('query', {}).get('geosearch', []) if r else [])]
    fs = [f for f in fs if re.search(r'\.(jpe?g|png|webp)$', f, re.I) and not BRUTTI.search(f) and ha(dv, norm(f))]
    return sorted(fs, key=lambda f: bool(STORICHE.search(f)))[0] if fs else None


# 29/11/2026 sera, giro «largo» (Stefano: più foto): per i luoghi di cui la nona ricerca ha trovato il punto OSM ma non la
# foto, la foto di Commons scattata più vicino (entro LARGO_M metri), anche senza il nome del luogo nel titolo. Scarti come
# sempre (stemmi, mappe, dipinti, cartoline, svg) e controllo a vista prima della guida. Si attiva con LARGO=1.
LARGO_M = int(os.environ.get('LARGO_M', '40'))   # 5/12/2026: la tredicesima ricerca lo sceglie dal flusso


def vicina_largo(lat, lon):
    r = get(CAPI, params={'action': 'query', 'format': 'json', 'list': 'geosearch', 'gscoord': f'{lat}|{lon}', 'gsradius': LARGO_M,
                          'gsnamespace': 6, 'gslimit': 20, 'maxlag': 5})
    gs = sorted((r.json().get('query', {}).get('geosearch', []) if r else []), key=lambda g: g.get('dist', 1e9))
    for g in gs:
        f = g['title'][5:]
        if re.search(r'\.(jpe?g|png|webp)$', f, re.I) and not BRUTTI.search(f) and not STORICHE.search(f):
            return f
    return None


def cerca(x, osm):
    if os.environ.get('LARGO') and x.get('lat') is not None:
        f = vicina_largo(x['lat'], x['lng'])
        if f: x['file'] = f; x['via'] = 'commons-vicino-largo'
        x['_osm'] = {'lat': x['lat'], 'lon': x['lng'], 'id': x.get('osm', '?')}
        return
    o = abbina(x, osm)
    if not o: return
    x['_osm'] = o
    t = o['tags']
    f = file_commons(t.get('image', '')) or file_commons(t.get('wikimedia_commons', ''))
    if f: x['file'] = f; x['via'] = 'osm-foto'; return
    wc = t.get('wikimedia_commons', '')
    if wc.startswith('Category:'):
        f = file_della(wc, x)
        if f: x['file'] = f; x['via'] = 'osm-categoria'; x['catf'] = wc; return
    if re.match(r'^Q\d+$', t.get('wikidata', '')):
        f, via, cat = p18(t['wikidata'], x)
        if f: x['file'] = f; x['via'] = via; x['catf'] = cat; x['qid'] = t['wikidata']; return
    f = vicine(o['lat'], o['lon'], x)
    if f: x['file'] = f; x['via'] = 'commons-vicino'



def file_della(cat, x):
    r = get(CAPI, params={'action': 'query', 'format': 'json', 'list': 'categorymembers', 'cmtitle': cat, 'cmtype': 'file', 'cmlimit': 50, 'maxlag': 5})
    fs = [m['title'][5:] for m in (r.json().get('query', {}).get('categorymembers', []) if r else [])]
    fs = [f for f in fs if re.search(r'\.(jpe?g|png|webp)$', f, re.I) and not BRUTTI.search(f)]
    if not fs: return None
    dv = distinte(x['n'], x['com'])
    buoni = [f for f in fs if dv and ha(dv, norm(f))]
    return sorted(buoni or fs, key=lambda f: bool(STORICHE.search(f)))[0]


def scarica(lotto):
    lotto = [x for x in lotto if x.get('file')]
    for i in range(0, len(lotto), 50):
        pz = lotto[i:i + 50]
        r = get(CAPI, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'prop': 'imageinfo', 'iiprop': 'extmetadata|url', 'iiurlwidth': int(os.environ.get('GRANDE', '0')) or 330,
                              'iiextmetadatafilter': 'Artist|LicenseShortName', 'titles': '|'.join('File:' + x['file'].replace('_', ' ') for x in pz), 'maxlag': 5})
        if not r: continue
        q = r.json().get('query', {}); nm = {e['to']: e['from'] for e in q.get('normalized', [])}; info = {}
        for pg in q.get('pages', []):
            ii = (pg.get('imageinfo') or [None])[0]
            if ii: info[nm.get(pg['title'], pg['title'])[5:].replace('_', ' ')] = ii
        for x in pz:
            ii = info.get(x['file'].replace('_', ' '))
            if not ii: continue
            em = ii.get('extmetadata') or {}; lic = pulisci(em.get('LicenseShortName', {}).get('value'))
            if not lic or re.search(r'non.?free|fair.?use', lic, re.I): continue
            aut = pulisci(em.get('Artist', {}).get('value')) or 'vedi pagina del file'
            t = get(ii.get('thumburl') or ii['url'])
            if not t: continue
            try:
                im = Image.open(BytesIO(t.content)).convert('RGB'); w, h = im.size; s = min(w, h)
                if os.environ.get('GRANDE'):   # 5/12/2026: anche la foto intera, larga fino a GRANDE, per il carboncino artistico
                    os.makedirs(OUT + 'grande', exist_ok=True)
                    g = im.copy(); g.thumbnail((int(os.environ['GRANDE']), int(os.environ['GRANDE'])), Image.LANCZOS)
                    g.save(OUT + 'grande/' + slug40(x['p'].replace('--', '-'))[:40] + '-' + hashlib.md5(x['p'].encode()).hexdigest()[:6] + '.webp', 'WEBP', quality=80, method=6)
                im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
                fn = slug40(x['p'].replace('--', '-'))[:40] + '-' + hashlib.md5(x['p'].encode()).hexdigest()[:6] + '.webp'
                im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                col = '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0))
            except Exception: continue
            meta[x['p']] = [fn, aut, lic, ii.get('descriptionurl', ''), col, x['file'], x['via'], x.get('catf', ''), x.get('qid', '')]
            time.sleep(0.15)
        time.sleep(0.5)



def salva(msg):
    json.dump(meta, open(FM, 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(sorted(provati), open(FP, 'w'))
    json.dump(coord, open(FC, 'w'), ensure_ascii=False, separators=(',', ':'))
    if os.environ.get('NO_PUSH'): return
    sh = lambda *a: subprocess.run(['git'] + list(a), capture_output=True, text=True)
    sh('add', OUT); c = sh('commit', '-q', '-m', f'Foto, nona ricerca, gruppo {G}: {msg} ({len(meta)} trovate, {len(coord)} coordinate)')
    if 'nothing to commit' in (c.stdout + c.stderr): return
    ramo = os.environ.get('RAMO', 'claude/foto-cerca9')
    for k in range(8):
        sh('pull', '--rebase', '-q', 'origin', ramo)
        if sh('push', '-q', 'origin', 'HEAD:' + ramo).returncode == 0: print('salvato', msg, len(meta), flush=True); return
        time.sleep(5 + 5 * k)
    print('salvataggio non riuscito', flush=True); sys.exit(1)


if __name__ == '__main__':
    import collections
    per_comune = collections.OrderedDict()
    for x in coda:
        per_comune.setdefault(x['istat'], []).append(x)
    vie = collections.Counter(); ultimo = time.time(); n = 0
    if not os.environ.get('LARGO') and not carica_osm():
        print('file dei luoghi OSM vuoto o mancante: mi fermo', flush=True); sys.exit(1)
    for istat, luoghi in per_comune.items():
        if time.time() > LIM: break
        osm = [] if os.environ.get('LARGO') else osm_vicino(luoghi[0].get('clat'), luoghi[0].get('clng'))
        for x in luoghi:
            try: cerca(x, osm)
            except Exception as e: print('errore', x['p'], e, flush=True)
            if x.get('_osm'): coord[x['p']] = [x['_osm']['lat'], x['_osm']['lon'], 'osm:' + x['_osm']['id']]
        try: scarica(luoghi)
        except Exception as e: print('scarica', e, flush=True)
        for x in luoghi:
            provati.add(x['p'])
            if x['p'] in meta: vie[x['via']] += 1
        n += 1
        if time.time() - ultimo > 600:
            salva(f'{n} comuni'); ultimo = time.time(); print(n, 'comuni', dict(vie), len(coord), 'coordinate', flush=True)
    salva('fine'); print('fine gruppo', G, dict(vie), 'coordinate', len(coord), flush=True)
