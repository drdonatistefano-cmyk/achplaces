#!/usr/bin/env python3
"""13/12/2026 (Stefano 18:47 «noi dobbiamo sistemare tutte le foto, tutte»): ventunesima ricerca, fonte «commons-testo» del
flusso «Foto: ricerca». Per ogni luogo senza foto propria (coda di gen_coda_commonstesto.py) chiede a Commons «nome comune»
e tiene la prima foto che passa le regole di corrisponde(): nel titolo, nelle categorie o nella descrizione del file ci sono
le parole distintive del nome (tutte se sono una o due, due terzi se di più) e il comune (o almeno due parole distintive);
solo JPEG/PNG larghi almeno 800, licenza libera, niente stemmi, mappe, disegni, dipinti, cartoline. Poi si guarda a vista.
Scrive OUT_FOTO/meta-ct<gruppo>.json nel formato di actions_foto9.py, img/ (168) e grande/ (GRANDE, 800).
Nomi solo generici (Centro storico, Borgo, Museo civico): corrisponde_generico().
Uso: python sorgenti/foto/actions_commonstesto.py GRUPPO (con GRUPPI, CODA, OUT_FOTO, MINUTI, PAUSA). Prova: prova_commonstesto.py"""
import hashlib, html, json, os, re, sys, time, unicodedata
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r21/')
API = 'https://commons.wikimedia.org/w/api.php'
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


def buona(titolo, larg, lic):
    return bool(re.search(r'\.(jpe?g|png)$', titolo, re.I)) and not BRUTTI.search(titolo) and larg >= 800 and bool(LIBERA.search(lic or ''))


def pulisci(s):
    s = re.sub(r'<[^>]+>', ' ', s or ''); s = html.unescape(s); return re.sub(r'\s+', ' ', s).strip()


def nome_img(p):
    s = unicodedata.normalize('NFD', p.replace('--', '-').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] + '-' + hashlib.md5(p.encode()).hexdigest()[:6] + '.webp'


def main():
    import requests
    from io import BytesIO
    from PIL import Image
    gruppo, gruppi = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(os.environ.get('GRUPPI', '1'))
    grande = int(os.environ.get('GRANDE', '800')); pausa = float(os.environ.get('PAUSA', '1'))
    lim = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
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
    for x in coda:
        if time.time() > lim: print('tempo finito'); break
        provati.add(x['p']); n += 1
        generico = not distintive(x['n'], x['com'])
        r = get(API, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'generator': 'search', 'gsrnamespace': 6,
                             'gsrlimit': 10, 'gsrsearch': '%s %s filetype:bitmap' % (x['n'], x['com']), 'prop': 'imageinfo|categories',
                             'cllimit': 'max', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': grande, 'maxlag': 5,
                             'iiextmetadatafilter': 'Artist|LicenseShortName|ImageDescription'})
        time.sleep(pausa)
        pagine = sorted((r.json().get('query', {}).get('pages', []) if r else []), key=lambda p: p.get('index', 99))
        for pg in pagine:
            ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
            lic = pulisci(em.get('LicenseShortName', {}).get('value'))
            if not buona(pg['title'], ii.get('width', 0), lic): continue
            testo = ' '.join([pg['title']] + [c['title'] for c in pg.get('categories', [])] + [pulisci(em.get('ImageDescription', {}).get('value'))[:400]])
            if not (corrisponde_generico if generico else corrisponde)(x['n'], x['com'], testo): continue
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
                            '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), pg['title'][5:], 'commons-testo-generico' if generico else 'commons-testo', '', '']
            time.sleep(pausa); break
        if n % 25 == 0:
            json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    print('gruppo', gruppo, 'provati', len(provati), 'foto', len(meta))


if __name__ == '__main__':
    main()
