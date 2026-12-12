#!/usr/bin/env python3
"""5/12/2026 diciannovesima ricerca foto: le categorie di Commons di ogni comune (regola di Stefano 11:31: metodo nuovo).

Le ricerche 1-14 hanno cercato su Commons per nome, per Wikidata e per vicinanza. Qui si parte dalla categoria del comune
(«Commons category», P373 su Wikidata, trovata dal codice ISTAT P635) e si scende nelle sottocategorie fino a due livelli:
una sottocategoria che ha nel titolo tutte le parole distintive del luogo (stesse regole di actions_openverse.distinte) è
il luogo; se ne prende la foto migliore: prima le «Quality images»/«Valued images», poi la più grande. Se nessuna
sottocategoria corrisponde, si guarda il titolo dei file della categoria del comune. Solo file di Commons (licenze libere).
Uso: python actions_commonscat.py <gruppo>   (dal 12/12/2026 flusso unico foto-ricerca.yml; prima fotocat.yml, ramo claude/foto-commonscat)
"""
import hashlib
import json
import os
import re
import sys
import time
from io import BytesIO

import requests
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OUT_FOTO', 'sorgenti/foto/r19/')
# actions_openverse legge la sua coda appena importato: gliene si dà una vuota (la nostra, per comune, ha un altro formato)
import tempfile  # noqa: E402
_vuota = tempfile.mktemp(); open(_vuota, 'w').write('[]')
_coda_cat = os.environ.get('CODA_CAT') or os.environ.get('CODA', 'sorgenti/foto/coda-cat.json')
os.environ['CODA'] = _vuota
from actions_openverse import distinte, norm, slug40  # noqa: E402

G = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NG = int(os.environ.get('GRUPPI', '1'))
CODA = _coda_cat
OUT = os.environ['OUT_FOTO']
LIM = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
S = requests.Session()
S.headers.update({'User-Agent': 'AchsPlacesGuide/0.6 (https://achplaces.com; redazione@achplaces.com) python-requests'})
API = 'https://commons.wikimedia.org/w/api.php'
BRUTTI = re.compile(r'stemma|coat of arms|logo|map|mappa|pianta|plan\b|interior|interno|detail|dettaglio|svg$|pdf$|tif$', re.I)


def get(url, **p):
    for k in range(4):
        try:
            r = S.get(url, params=p, timeout=40)
            if r.status_code == 200:
                return r.json()
            time.sleep(5 * (k + 1))
        except Exception:
            time.sleep(5 * (k + 1))
    return {}


def categoria_comune(istat):
    q = f'SELECT ?c WHERE {{ ?i wdt:P635 "{istat}"; wdt:P373 ?c }} LIMIT 1'
    j = get('https://query.wikidata.org/sparql', query=q, format='json')
    b = (j.get('results') or {}).get('bindings') or []
    return b[0]['c']['value'] if b else None


def membri(cat, tipo):
    out, cont = [], {}
    while True:
        j = get(API, action='query', list='categorymembers', cmtitle='Category:' + cat, cmtype=tipo, cmlimit=500, format='json', **cont)
        out += [m['title'] for m in (j.get('query') or {}).get('categorymembers', [])]
        if 'continue' not in j or len(out) > 2000:
            return out
        cont = j['continue']


def corrisponde(titolo, ws):
    t = norm(titolo.split(':', 1)[-1]).split()
    return bool(ws) and all(w in t for w in ws)


def migliore(files):
    """la foto migliore: categorie di qualità, poi la più grande; niente stemmi, piante, interni"""
    files = [f for f in files if not BRUTTI.search(f)][:50]
    if not files:
        return None
    j = get(API, action='query', titles='|'.join(files[:50]), prop='imageinfo|categories', iiprop='url|size|extmetadata',
            iiurlwidth=1200, iiextmetadatafilter='LicenseShortName|Artist', cllimit=500, format='json')
    best = None
    for p in ((j.get('query') or {}).get('pages') or {}).values():
        ii = (p.get('imageinfo') or [{}])[0]
        if not ii.get('thumburl') or ii.get('width', 0) < 800:
            continue
        cats = ' '.join(c['title'] for c in p.get('categories', []))
        voto = (3 if 'Quality images' in cats else 0) + (2 if 'Valued images' in cats else 0) + min(ii.get('width', 0) * ii.get('height', 0) / 2e7, 1)
        if best is None or voto > best[0]:
            best = (voto, p['title'], ii)
    return best


def main():
    for d in ('img', 'grande'):
        os.makedirs(OUT + d, exist_ok=True)
    FM, FP = OUT + f'meta-{G}.json', OUT + f'provati-{G}.json'
    meta = json.load(open(FM)) if os.path.exists(FM) else {}
    provati = set(json.load(open(FP))) if os.path.exists(FP) else set()
    coda = [x for i, x in enumerate(json.load(open(CODA))) if i % NG == G]
    st = {'comuni': 0, 'luoghi': 0, 'trovate': 0}
    for c in coda:
        if time.time() > LIM:
            break
        resto = [x for x in c['luoghi'] if x['p'] not in provati and x['p'] not in meta]
        if not resto:
            continue
        cat = categoria_comune(c['istat'])
        st['comuni'] += 1
        sub1 = membri(cat, 'subcat') if cat else []
        sub = list(sub1)
        for s in sub1[:60]:                          # secondo livello: per i comuni grandi le chiese stanno in «Churches in X»
            if re.search(r'church|chies|building|palaz|museum|muse|castl|castel|tower|torr|villa|square|piazz|monument|park|parc', s, re.I):
                sub += membri(s.split(':', 1)[1], 'subcat')
        file_com = None
        for x in resto:
            ws = distinte(x['n'])
            scelta = None
            for s in sub:
                if corrisponde(s, ws):
                    scelta = migliore(membri(s.split(':', 1)[1], 'file'))
                    if scelta:
                        break
            if not scelta and ws and cat:
                if file_com is None:
                    file_com = membri(cat, 'file')
                scelta = migliore([f for f in file_com if corrisponde(f, ws)])
            provati.add(x['p'])
            st['luoghi'] += 1
            if scelta:
                _, tit, ii = scelta
                try:
                    im = Image.open(BytesIO(S.get(ii['thumburl'], timeout=60).content)).convert('RGB')
                    fn = slug40(x['p'].replace('--', '-')) + '-' + hashlib.md5(x['p'].encode()).hexdigest()[:6] + '.webp'
                    g = im.copy(); g.thumbnail((800, 800), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
                    w, h = im.size; s2 = min(w, h)
                    q = im.crop(((w - s2) // 2, (h - s2) // 2, (w - s2) // 2 + s2, (h - s2) // 2 + s2)).resize((168, 168), Image.LANCZOS)
                    q.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                    md = ii.get('extmetadata') or {}
                    aut = re.sub(r'<[^>]+>', '', (md.get('Artist') or {}).get('value', ''))[:120] or 'vedi pagina della foto'
                    lic = (md.get('LicenseShortName') or {}).get('value', 'vedi pagina della foto')
                    meta[x['p']] = [fn, aut, lic, 'https://commons.wikimedia.org/wiki/' + tit.replace(' ', '_'),
                                    '#%02x%02x%02x' % q.resize((1, 1)).getpixel((0, 0)), tit, 'commons-categoria', '', '']
                    st['trovate'] += 1
                except Exception:
                    pass
        if st['comuni'] % 25 == 0:
            json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
            print(st, flush=True)
    json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
    print('fine', st, flush=True)


if __name__ == '__main__':
    main()
