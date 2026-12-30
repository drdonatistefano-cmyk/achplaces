#!/usr/bin/env python3
"""13/12/2026 (Stefano 18:47 «noi dobbiamo sistemare tutte le foto, tutte»): ventunesima ricerca, fonte «commons-testo» del
flusso «Foto: ricerca». Per ogni luogo senza foto propria (coda di gen_coda_commonstesto.py) chiede a Commons «nome comune»
e tiene la prima foto che passa le regole di corrisponde(): nel titolo, nelle categorie o nella descrizione del file ci sono
le parole distintive del nome (tutte se sono una o due, due terzi se di più) e il comune (o almeno due parole distintive);
solo JPEG/PNG larghi almeno 800, licenza libera, niente stemmi, mappe, disegni, dipinti, cartoline. Poi si guarda a vista.
Scrive OUT_FOTO/meta-ct<gruppo>.json nel formato di actions_foto9.py, img/ (168) e grande/ (GRANDE, 800).
Nomi solo generici (Centro storico, Borgo, Museo civico): corrisponde_generico().
MODO=vicine (13/12/2026, Stefano 20:05 «Sì, ok»): foto di Commons entro 300 m dal punto del luogo col nome distintivo nel testo.
MODO=file (17/12/2026, controllo di qualità delle schede nuove): la coda dice il file di Commons scelto ("file"):
si scarica proprio quello, con autore e licenza; poi il controllo a vista come sempre.
MODO=tutte (17/12/2026, Stefano 14:17 «cerca tutte le foto possibili»): per ogni luogo fino a 8 foto diverse da più
ricerche (categorie di Commons e altri nomi indicati nella coda, nome e comune, parole distintive e comune, nome da solo,
Commons entro 1 km dal punto); le chiavi sono «id~1», «id~2»…
Nessun filtro automatico sul testo: si sceglie a vista sul foglio e solo la scelta entra nella guida.
MODO=voce (21/12/2026, Stefano 19:48 «Dai, allora, inizia»): la coda dà le voci di Wikipedia trovate da Orchestra ("wiki":
["it:Titolo", ...]); si prende la foto principale di ciascuna voce, saltando la voce del comune; chiavi «id~1», «id~2»…;
nessun filtro sul testo, si sceglie a vista.
MODO=piste (22/12/2026, Stefano 11:16 «usa tutte le potenzialità di Orchestra»): tutte le piste di Orchestra non ancora usate,
in un passaggio solo. La coda dà per ogni luogo: "files" (file di Commons indicati dai motori e mai scaricati), "voci" (la voce
di Wikipedia del luogo, da sorgenti/data/wiki.json: tutte le sue immagini), "wiki" (voci trovate da Orchestra: la foto
principale), "cat" (categorie di Commons: i primi file) e "no" (file già guardati a vista: non si riscaricano). Fino a 6
foto per luogo, chiavi «id~1»…; in meta la fonte e l'attinenza (parole del nome nel testo del file) per sceglierle a vista.
MODO=didascalie (22/12/2026, stessa richiesta: segnale mai usato): la voce di Wikipedia del COMUNE ("istat" nella coda →
Wikidata → voce) ha foto con didascalie che nominano i suoi monumenti anche quando il file ha un nome che non dice niente;
si tengono le foto la cui didascalia (col titolo del paragrafo) parla del luogo. Fino a 3 per luogo, da guardare a vista.
MODO=wikipedia: la foto principale della voce di Wikipedia in italiano che è proprio quel luogo (titolo e comune o coordinate).
Uso: python sorgenti/foto/actions_commonstesto.py GRUPPO (con GRUPPI, CODA, OUT_FOTO, MINUTI, PAUSA). Prova: prova_commonstesto.py"""
import hashlib, html, json, os, re, sys, time, unicodedata
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r21/')
API = 'https://commons.wikimedia.org/w/api.php'
WAPI = 'https://it.wikipedia.org/w/api.php'
UA = {'User-Agent': 'AchsPlacesGuide/0.2 (https://achplaces.com; guida turistica non commerciale) python-requests'}
STOP = set('di del della dello dei degli delle il lo la i gli le l e ed a al alla allo ai agli alle in nel nella da dal dalla con per su sul sulla tra fra'.split())
GENERICHE = set('chiesa chiese parrocchiale museo musei civico civica castello palazzo villa torre santuario pieve oratorio cappella '
                'convento monastero abbazia basilica duomo cattedrale borgo centro storico parco riserva naturale area archeologica '
                'lago fiume monte grotta grotte cascata cascate spiaggia piazza porta mura rocca fortezza teatro giardino '
                'san santa santo santi ss s sant beata vergine maria madonna collezione raccolta casa ex antico antica vecchio vecchia'.split())
BRUTTI = re.compile(r'stemma|coat.of.arms|\bmap\b|mappa|carta.topografica|\bplan\b|pianta|logo|disegno|drawing|dipinto|painting|'
                    r'cartolina|postcard|\bsvg\b|locator|blason|flag|bandiera|ritratto|portrait|interno.di.un|signboard|cartello|'
                    r'MHNT|specimen|\b1[89]\d\d\b', re.I)
LIBERA = re.compile(r'^(CC BY(-SA)?( [1-4]\.\d)?|CC0|Public domain|PD\b|Attribution)', re.I)


def norm(t):
    t = unicodedata.normalize('NFD', (t or '').lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r'([a-z])([A-Z])', r'\1 \2', t)
    return re.sub(r'[^a-z0-9]+', ' ', t.replace("'", ' ')).strip()


def distintive(nome, comune):
    c = set(norm(comune).split())
    return [w for w in norm(nome).split() if w not in STOP and w not in GENERICHE and w not in c and len(w) > 1]


def corrisponde(nome, comune, testo):
    """vero se il testo del file (titolo, categorie, descrizione) parla proprio di questo luogo"""
    d = distintive(nome, comune); t = set(norm(testo).split())
    if not d: return False
    trovate = sum(1 for w in d if w in t)
    if trovate < (len(d) if len(d) <= 2 else -(-2 * len(d) // 3)): return False
    com = [w for w in norm(comune).split() if w not in STOP]
    return all(w in t for w in com) or trovate >= 2


BORGO = set('centro storico borgo mura chiese chiesa paese antico vecchio'.split())


def corrisponde_generico(nome, comune, testo):
    """13/12/2026 (Stefano 18:58 «basta abbinare il centro storico al borgo ed a tutto»): per i nomi solo generici il comune
    fa da nome. «Centro storico», «Borgo di X», «Centro storico e mura»: basta una foto del comune (il comune intero nel testo).
    «Museo civico», «Torre civica»…: comune e tutte le parole del tipo di luogo."""
    t = set(norm(testo).split()); com = [w for w in norm(comune).split() if w not in STOP]
    if not com or not all(w in t for w in com): return False
    tipo = [w for w in norm(nome).split() if w not in STOP and w not in set(com) and w not in ('s', 'ss', 'san', 'santa', 'santo', 'santi', 'sant')]
    return set(tipo) <= BORGO or all(w in t for w in tipo)


def parole_trovate(nome, comune, testo):
    d = distintive(nome, comune); t = set(norm(testo).split())
    return bool(d) and sum(1 for w in d if w in t) >= (len(d) if len(d) <= 2 else -(-2 * len(d) // 3))


def corrisponde_wiki(nome, comune, titolo, km):
    """13/12/2026 MODO=wikipedia: la voce di Wikipedia è questo luogo se il titolo ha le parole distintive del nome e
    nomina il comune, oppure se le coordinate della voce sono entro 2 km dal punto del luogo."""
    if not parole_trovate(nome, comune, titolo): return False
    com = [w for w in norm(comune).split() if w not in STOP]
    return all(w in set(norm(titolo).split()) for w in com) or (km is not None and km <= 2)


def corrisponde_vicine(nome, comune, testo):
    """13/12/2026 MODO=vicine: la foto è già entro 300 m dal punto del luogo, basta il nome distintivo nel testo del file."""
    return parole_trovate(nome, comune, testo)


TIPI = set('chiesa museo castello palazzo villa torre santuario pieve oratorio cappella convento monastero abbazia basilica duomo '
           'cattedrale rocca fortezza teatro fontana ponte porta grotta lago cascata parco giardino mulino necropoli anfiteatro '
           'tempio biblioteca pinacoteca eremo campanile battistero loggia mura'.split())
OPZ_IMG = re.compile(r'^(thumb|thumbnail|miniatura|min|frame|frameless|riquadrato|left|right|center|centre|sinistra|destra|centro|none|'
                     r'upright(=.*)?|verticale(=.*)?|\d+\s*px|x\d+px|\d+x\d+px|alt=.*|link=.*|border|bordo)$', re.I)


def _senza_wiki(t):
    t = re.sub(r'\{\{[^{}]*\}\}', ' ', t or '')
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'{2,}", '', t); t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def didascalie_wikitext(wt):
    """MODO=didascalie: [(file, testo)] dal wikitesto di una voce: le immagini nel testo con la loro didascalia e le righe
    delle gallerie; al testo si aggiunge il titolo del paragrafo in cui stanno (spesso è il nome del monumento)."""
    out, titolo, galleria = [], '', False
    for riga in (wt or '').split('\n'):
        m = re.match(r'^(={2,5})\s*(.*?)\s*\1\s*$', riga)
        if m:
            titolo = _senza_wiki(m.group(2)); continue
        if re.search(r'<gallery', riga, re.I): galleria = True
        if galleria:
            g = re.match(r'^\s*(?:(?:File|Immagine|Image)\s*:)?\s*([^|\[\]<>{}=]+\.(?:jpe?g|png))\s*(?:\|(.*))?$', riga, re.I)
            if g: out.append((g.group(1).strip().replace('_', ' '), (_senza_wiki(g.group(2)) + ' ' + titolo).strip()))
            if re.search(r'</gallery', riga, re.I): galleria = False
            continue
        for m in re.finditer(r'\[\[\s*(?:File|Immagine|Image)\s*:\s*([^|\]]+\.(?:jpe?g|png))\s*((?:\|(?:[^\[\]]|\[\[[^\]]*\]\])*)?)\]\]', riga, re.I):
            parti = [q.strip() for q in re.split(r'\|(?![^\[]*\]\])', m.group(2).lstrip('|'))] if m.group(2) else []
            did = ' '.join(q for q in parti if q and not OPZ_IMG.match(q))
            out.append((m.group(1).strip().replace('_', ' '), (_senza_wiki(did) + ' ' + titolo).strip()))
    return out


def corrisponde_didascalia(nome, comune, testo):
    """MODO=didascalie: la didascalia (col titolo del paragrafo) della voce del comune parla del luogo: stesso tipo di luogo,
    se il nome ne ha uno (chiesa, museo, castello…), e almeno metà delle parole distintive (almeno una)."""
    d = distintive(nome, comune); t = set(norm(testo).split())
    if not d: return False
    tipo = [w for w in norm(nome).split() if w in TIPI]
    if tipo and not any(w in t for w in tipo): return False
    return sum(1 for w in d if w in t) >= max(1, -(-len(d) // 2))


def attinenza(nome, comune, testo):
    """MODO=piste: quanto il testo di un file parla del luogo: «trovate/distintive», più «c» se c'è il comune."""
    d = distintive(nome, comune); t = set(norm(testo).split())
    com = [w for w in norm(comune).split() if w not in STOP]
    return '%d/%d%s' % (sum(1 for w in d if w in t), len(d), 'c' if com and all(w in t for w in com) else '')


def passa_piste(fonte, att):
    """MODO=piste: la foto si scarica solo se il testo del file nomina il comune e almeno una parola distintiva del luogo
    (prova del 22/12 su 80 luoghi: con questa regola 3 foto giuste su 8 luoghi, senza 4 su 80: il resto sono omonimi di
    altri posti). Le immagini della voce di Wikipedia del luogo stesso passano sempre."""
    if fonte == 'piste-voce': return True
    m = re.match(r'^(\d+)/(\d+)(c?)$', att or '')
    return bool(m) and m.group(3) == 'c' and int(m.group(1)) >= 1


def km(a, b, c, d):
    import math
    p = math.radians
    return 2 * 6371 * math.asin(math.sqrt(math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2))


def buona(titolo, larg, lic):
    return bool(re.search(r'\.(jpe?g|png)$', titolo, re.I)) and not BRUTTI.search(titolo) and larg >= 800 and bool(LIBERA.search(lic or ''))


def pulisci(s):
    s = re.sub(r'<[^>]+>', ' ', s or ''); s = html.unescape(s); return re.sub(r'\s+', ' ', s).strip()


def nome_img(p):
    s = unicodedata.normalize('NFD', p.replace('--', '-').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] + '-' + hashlib.md5(p.encode()).hexdigest()[:6] + '.webp'


def domanda_file(x, II):
    """MODO=file: i parametri per leggere il file scelto nella coda (None se la riga non ne ha uno)."""
    f = (x.get('file') or '').strip()
    if not f:
        return None
    return dict(II, titles=f if f.startswith('File:') else 'File:' + f)


def voci_wiki(x):
    """MODO=voce: le voci (lingua, titolo) della coda, senza doppioni e senza la voce del comune."""
    out, com = [], norm(x.get('com', ''))
    for v in x.get('wiki', []):
        if ':' not in v: continue
        l, t = v.split(':', 1)
        if norm(t) == com or (l, t) in out: continue
        out.append((l, t))
    return out


def ricerche_tutte(x):
    """MODO=tutte: le ricerche su Commons per un luogo, dalla più precisa alla più larga (senza doppioni)."""
    dist = ' '.join(sorted(distintive(x['n'], x['com']) or []))
    q = ['"%s" %s' % (x['n'], x['com']), '%s %s' % (dist, x['com']) if dist else '', x['n']]
    out = []
    for v in q:
        v = v.strip()
        if v and v not in out: out.append(v)
    return out


def main():
    import requests
    from io import BytesIO
    from PIL import Image
    gruppo, gruppi = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(os.environ.get('GRUPPI', '1'))
    grande = int(os.environ.get('GRANDE', '800')); pausa = float(os.environ.get('PAUSA', '1'))
    lim = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
    modo = (os.environ.get('MODO') or 'testo').lower()
    for d in ('img', 'grande'): os.makedirs(OUT + d, exist_ok=True)
    mp, pp = OUT + 'meta-ct%d.json' % gruppo, OUT + 'provati-ct%d.json' % gruppo
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    provati = set(json.load(open(pp))) if os.path.exists(pp) else set()
    coda = [x for i, x in enumerate(json.load(open(os.environ['CODA']))) if i % gruppi == gruppo and x['p'] not in provati]
    S = requests.Session(); S.headers.update(UA)

    def get(u, **kw):
        for k in range(6):
            try:
                r = S.get(u, timeout=60, **kw)
            except requests.RequestException as e:
                print('rete:', e); time.sleep(5 * (k + 1)); continue
            if r.status_code == 200: return r
            if r.status_code == 404: return None
            time.sleep(int(r.headers.get('retry-after', 0) or 0) + 3 * (k + 1))
        print('rinuncio dopo 6 tentativi:', u[:100]); return None
    n = 0
    VOCI_COM = {}   # MODO=didascalie: istat del comune -> [(file, didascalia)] della sua voce
    for x in coda:
        if time.time() > lim: print('tempo finito'); break
        provati.add(x['p']); n += 1
        generico = not distintive(x['n'], x['com'])
        if generico and modo not in ('testo', 'file', 'tutte', 'voce', 'piste'): continue
        II = {'prop': 'imageinfo|categories', 'cllimit': 'max', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': grande, 'maxlag': 5,
              'iiextmetadatafilter': 'Artist|LicenseShortName|ImageDescription', 'action': 'query', 'format': 'json', 'formatversion': 2}
        xy = x.get('xy')
        if modo == 'tutte':
            visti, k = set(), 0
            ric = [dict(II, generator='search', gsrnamespace=6, gsrlimit=15, gsrsearch=v + ' filetype:bitmap') for v in ricerche_tutte(x)]
            # categorie di Commons e altri nomi noti del luogo (dalla coda: "cat", "altri"), prima delle ricerche larghe
            ric = [dict(II, generator='categorymembers', gcmtitle=c, gcmtype='file', gcmlimit=20) for c in x.get('cat', [])] + \
                  [dict(II, generator='search', gsrnamespace=6, gsrlimit=15, gsrsearch=v + ' filetype:bitmap') for v in x.get('altri', [])] + ric
            if xy: ric.append(dict(II, generator='geosearch', ggscoord='%s|%s' % (xy[0], xy[1]), ggsradius=1000, ggsnamespace=6, ggslimit=30))
            for q in ric:
                if k >= 8: break
                r = get(API, params=q); time.sleep(pausa)
                for pg in sorted((r.json().get('query', {}).get('pages', []) if r else []), key=lambda p: p.get('index', 99)):
                    if k >= 8 or pg['title'] in visti: continue
                    ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata') or {}
                    lic = pulisci(em.get('LicenseShortName', {}).get('value'))
                    if not buona(pg['title'], ii.get('width', 0), lic): continue
                    t = get(ii.get('thumburl') or ii['url'])
                    if not t: continue
                    try:
                        im = Image.open(BytesIO(t.content)).convert('RGB')
                    except Exception as e:
                        print('immagine illeggibile', pg['title'], e); continue
                    visti.add(pg['title']); k += 1; chiave = '%s~%d' % (x['p'], k)
                    w, h = im.size; s2 = min(w, h); fn = nome_img(chiave)
                    g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
                    im = im.crop(((w - s2) // 2, (h - s2) // 2, (w - s2) // 2 + s2, (h - s2) // 2 + s2)).resize((168, 168), Image.LANCZOS)
                    im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                    meta[chiave] = [fn, pulisci(em.get('Artist', {}).get('value'))[:120] or 'vedi pagina del file', lic, ii.get('descriptionurl', ''),
                                    '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), pg['title'][5:], 'commons-tutte', '', '']
                    time.sleep(pausa)
            continue
        if modo in ('piste', 'didascalie'):
            no = set(v.lower() for v in x.get('no', []))
            cand = []   # (titolo «File:…», fonte), nell'ordine in cui provarli
            QV = {'action': 'query', 'format': 'json', 'formatversion': 2, 'redirects': 1, 'maxlag': 5}
            if modo == 'piste':
                cand += [((f if f.startswith('File:') else 'File:' + f), 'piste-file') for f in x.get('files', [])]
                for v in x.get('voci', []):          # la voce del luogo: la foto principale e le altre immagini della voce
                    if ':' not in v: continue
                    l, t = v.split(':', 1)
                    w = get('https://%s.wikipedia.org/w/api.php' % l, params=dict(QV, titles=t, prop='images|pageimages', piprop='name', imlimit=30))
                    time.sleep(pausa)
                    for pg in (w.json().get('query', {}).get('pages', []) if w else []):
                        if pg.get('pageimage'): cand.append(('File:' + pg['pageimage'], 'piste-voce'))
                        cand += [('File:' + im['title'].split(':', 1)[1], 'piste-voce') for im in pg.get('images', []) if ':' in im.get('title', '')]
                for l, t in voci_wiki(x)[:4]:        # le voci trovate da Orchestra: solo la foto principale
                    w = get('https://%s.wikipedia.org/w/api.php' % l, params=dict(QV, titles=t, prop='pageimages', piprop='name'))
                    time.sleep(pausa)
                    cand += [('File:' + pg['pageimage'], 'piste-wiki') for pg in (w.json().get('query', {}).get('pages', []) if w else []) if pg.get('pageimage')]
                for c in x.get('cat', [])[:3]:       # le categorie di Commons trovate da Orchestra: i primi file
                    r = get(API, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'list': 'categorymembers', 'cmtitle': c,
                                         'cmtype': 'file', 'cmlimit': 12, 'maxlag': 5})
                    time.sleep(pausa)
                    cand += [(m['title'], 'piste-cat') for m in (r.json().get('query', {}).get('categorymembers', []) if r else [])]
            else:
                ist = str(x.get('istat') or '')
                if ist and ist not in VOCI_COM:      # la voce del comune si legge una volta sola
                    j = get('https://query.wikidata.org/sparql', params={'format': 'json', 'query':
                            'SELECT ?t WHERE { ?i wdt:P635 "%s". ?a schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>; schema:name ?t } LIMIT 1' % ist})
                    time.sleep(pausa)
                    b = j.json().get('results', {}).get('bindings', []) if j else []
                    did = []
                    if b:
                        w = get(WAPI, params={'action': 'parse', 'page': b[0]['t']['value'], 'prop': 'wikitext', 'format': 'json', 'formatversion': 2, 'redirects': 1})
                        time.sleep(pausa)
                        did = didascalie_wikitext(w.json().get('parse', {}).get('wikitext', '') if w else '')
                    VOCI_COM[ist] = did
                cand = [('File:' + f, 'didascalia: ' + t[:70]) for f, t in VOCI_COM.get(ist, []) if corrisponde_didascalia(x['n'], x['com'], t)]
            scelti, fonti = [], {}
            for titolo, fonte in cand:
                titolo = titolo.replace('_', ' ')
                if titolo in fonti or titolo[5:].lower() in no or not re.search(r'\.(jpe?g|png)$', titolo, re.I) or BRUTTI.search(titolo): continue
                fonti[titolo] = fonte; scelti.append(titolo)
            k, tetto = 0, (6 if modo == 'piste' else 3)
            for i in range(0, min(len(scelti), 40), 20):
                if k >= tetto: break
                r = get(API, params=dict(II, titles='|'.join(scelti[i:i + 20]))); time.sleep(pausa)
                q = r.json().get('query', {}) if r else {}
                torna = {m['to']: m['from'] for m in q.get('normalized', [])}
                pagine = {torna.get(pg['title'], pg['title']): pg for pg in q.get('pages', [])}
                for titolo in scelti[i:i + 20]:
                    pg = pagine.get(titolo)
                    if k >= tetto or not pg: continue
                    ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata') or {}
                    lic = pulisci(em.get('LicenseShortName', {}).get('value'))
                    if not buona(pg['title'], ii.get('width', 0), lic): continue
                    testo = ' '.join([pg['title']] + [c['title'] for c in pg.get('categories', [])] + [pulisci(em.get('ImageDescription', {}).get('value'))[:400]])
                    if modo == 'piste' and not passa_piste(fonti[titolo], attinenza(x['n'], x['com'], testo)): continue
                    tt = get(ii.get('thumburl') or ii['url'])
                    if not tt: continue
                    try:
                        im = Image.open(BytesIO(tt.content)).convert('RGB')
                    except Exception as e:
                        print('immagine illeggibile', pg['title'], e); continue
                    k += 1; chiave = '%s~%d' % (x['p'], k)
                    w2, h = im.size; s2 = min(w2, h); fn = nome_img(chiave)
                    g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
                    im = im.crop(((w2 - s2) // 2, (h - s2) // 2, (w2 - s2) // 2 + s2, (h - s2) // 2 + s2)).resize((168, 168), Image.LANCZOS)
                    im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                    meta[chiave] = [fn, pulisci(em.get('Artist', {}).get('value'))[:120] or 'vedi pagina del file', lic, ii.get('descriptionurl', ''),
                                    '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), pg['title'][5:], fonti[titolo], attinenza(x['n'], x['com'], testo), '']
            if n % 25 == 0:
                json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
            continue
        if modo == 'voce':
            k = 0
            for l, t in voci_wiki(x)[:6]:
                w = get('https://%s.wikipedia.org/w/api.php' % l, params={'action': 'query', 'format': 'json', 'formatversion': 2,
                        'titles': t, 'prop': 'pageimages', 'piprop': 'name', 'redirects': 1, 'maxlag': 5})
                time.sleep(pausa)
                pi = [pg.get('pageimage') for pg in (w.json().get('query', {}).get('pages', []) if w else []) if pg.get('pageimage')]
                if not pi: continue
                r = get(API, params=dict(II, titles='File:' + pi[0])); time.sleep(pausa)
                for pg in (r.json().get('query', {}).get('pages', []) if r else []):
                    ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata') or {}
                    lic = pulisci(em.get('LicenseShortName', {}).get('value'))
                    if not buona(pg['title'], ii.get('width', 0), lic): continue
                    tt = get(ii.get('thumburl') or ii['url'])
                    if not tt: continue
                    try:
                        im = Image.open(BytesIO(tt.content)).convert('RGB')
                    except Exception as e:
                        print('immagine illeggibile', pg['title'], e); continue
                    k += 1; chiave = '%s~%d' % (x['p'], k)
                    w2, h = im.size; s2 = min(w2, h); fn = nome_img(chiave)
                    g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
                    im = im.crop(((w2 - s2) // 2, (h - s2) // 2, (w2 - s2) // 2 + s2, (h - s2) // 2 + s2)).resize((168, 168), Image.LANCZOS)
                    im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                    meta[chiave] = [fn, pulisci(em.get('Artist', {}).get('value'))[:120] or 'vedi pagina del file', lic, ii.get('descriptionurl', ''),
                                    '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), pg['title'][5:], 'voce-' + l + ':' + t[:60], '', '']
            continue
        if modo == 'file':
            q = domanda_file(x, II)
            if not q: continue
            r = get(API, params=q)
        elif modo == 'vicine':
            if not xy or generico: continue
            r = get(API, params=dict(II, generator='geosearch', ggscoord='%s|%s' % (xy[0], xy[1]), ggsradius=300, ggsnamespace=6, ggslimit=30))
        elif modo == 'wikipedia':
            if generico: continue
            w = get(WAPI, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'generator': 'search', 'gsrlimit': 5,
                                  'gsrsearch': '%s %s' % (x['n'], x['com']), 'prop': 'pageimages|coordinates', 'piprop': 'name', 'maxlag': 5})
            time.sleep(pausa); scelto = None
            for pg in sorted((w.json().get('query', {}).get('pages', []) if w else []), key=lambda p: p.get('index', 99)):
                co = (pg.get('coordinates') or [None])[0]
                d = km(xy[0], xy[1], co['lat'], co['lon']) if co and xy else None
                if pg.get('pageimage') and corrisponde_wiki(x['n'], x['com'], pg['title'], d): scelto = pg; break
            if not scelto: continue
            r = get(API, params=dict(II, titles='File:' + scelto['pageimage']))
        else:
            r = get(API, params=dict(II, generator='search', gsrnamespace=6, gsrlimit=10, gsrsearch='%s %s filetype:bitmap' % (x['n'], x['com'])))
        time.sleep(pausa)
        pagine = sorted((r.json().get('query', {}).get('pages', []) if r else []), key=lambda p: p.get('index', 99))
        for pg in pagine:
            ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata') or {}
            lic = pulisci(em.get('LicenseShortName', {}).get('value'))
            if not buona(pg['title'], ii.get('width', 0), lic): continue
            testo = ' '.join([pg['title']] + [c['title'] for c in pg.get('categories', [])] + [pulisci(em.get('ImageDescription', {}).get('value'))[:400]])
            if modo == 'vicine' and not corrisponde_vicine(x['n'], x['com'], testo): continue
            if modo == 'testo' and not (corrisponde_generico if generico else corrisponde)(x['n'], x['com'], testo): continue
            t = get(ii.get('thumburl') or ii['url'])
            if not t: break
            try:
                im = Image.open(BytesIO(t.content)).convert('RGB')
            except Exception as e:
                print('immagine illeggibile', pg['title'], e); continue
            w, h = im.size; s = min(w, h); fn = nome_img(x['p'])
            g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
            im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
            im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
            meta[x['p']] = [fn, pulisci(em.get('Artist', {}).get('value'))[:120] or 'vedi pagina del file', lic, ii.get('descriptionurl', ''),
                            '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), pg['title'][5:], 'commons-testo-generico' if generico else ('commons-testo' if modo == 'testo' else modo), '', '']
            time.sleep(pausa); break
        if n % 25 == 0:
            json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    print('gruppo', gruppo, 'provati', len(provati), 'foto', len(meta))


if __name__ == '__main__':
    main()
