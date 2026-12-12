#!/usr/bin/env python3
"""5/12/2026 diciassettesima ricerca foto: Europeana (Stefano 11:31 «trova altre fonti», 11:45 autorizza Europeana).

Europeana raccoglie foto di beni culturali da musei, archivi e fototeche europee, ognuna coi diritti dichiarati.
Per ogni luogo cerca «nome del luogo» insieme al comune, solo immagini riusabili liberamente (reusability=open:
CC0, pubblico dominio, CC BY, CC BY-SA) e con la foto disponibile. Tiene un risultato solo se il titolo ha il comune
e le parole distintive del luogo (stesse regole di Openverse, actions_openverse.buono). Controllo a vista dopo.
Uso: python actions_europeana.py <gruppo>   (dal 12/12/2026 flusso unico foto-ricerca.yml; prima fotoeu.yml, ramo claude/foto-europeana, segreto EUROPEANA_KEY)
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
os.environ.setdefault('OUT_FOTO', 'sorgenti/foto/r17/')
from actions_openverse import buono, slug40  # noqa: E402

G = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NG = int(os.environ.get('GRUPPI', '1'))
CODA = os.environ.get('CODA_EU', 'sorgenti/foto/coda-ov.json')
OUT = os.environ['OUT_FOTO']
KEY = os.environ.get('EUROPEANA_KEY', '')
LIM = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
S = requests.Session()
S.headers.update({'User-Agent': 'AchsPlacesGuide/0.6 (https://achplaces.com)'})
LIC = {'publicdomain/mark': 'Public domain', 'publicdomain/zero': 'CC0', 'licenses/by-sa': 'CC BY-SA', 'licenses/by/': 'CC BY'}


def licenza(r):
    for k, v in LIC.items():
        if k in r:
            n = re.search(r'/(\d\.\d)/', r)
            return v + (' ' + n.group(1) if n and v.startswith('CC B') else '')
    return None


def main():
    if not KEY:
        print('MANCA il segreto EUROPEANA_KEY: mi fermo', flush=True)
        return 2
    for d in ('img', 'grande'):
        os.makedirs(OUT + d, exist_ok=True)
    FM, FP = OUT + f'meta-{G}.json', OUT + f'provati-{G}.json'
    meta = json.load(open(FM)) if os.path.exists(FM) else {}
    provati = set(json.load(open(FP))) if os.path.exists(FP) else set()
    coda = [x for i, x in enumerate(json.load(open(CODA))) if i % NG == G and x['p'] not in provati and x['p'] not in meta]
    if os.environ.get('PROVA'):
        coda = coda[:int(os.environ['PROVA'])]
    print('gruppo', G, 'da lavorare', len(coda), flush=True)
    st = {'richieste': 0, 'trovate': 0, 'errori': 0}
    for i, x in enumerate(coda):
        if time.time() > LIM:
            break
        nome = re.split(r'[:(]', x['n'])[0].strip()
        # 5/12 sera: la prima volta «nome» AND «comune» ha dato 0 su 5.890 (troppo stretto). MODO=comune: si chiede tutto il
        # comune (fino a 100 immagini riusabili) e si sceglie qui con le regole di buono() (comune + parole distintive).
        q = f'"{x["com"]}"' if os.environ.get('MODO') == 'comune' else f'"{nome}" AND "{x["com"]}"'
        try:
            r = S.get('https://api.europeana.eu/record/v2/search.json', timeout=40, params={
                'wskey': KEY, 'query': q, 'qf': 'TYPE:IMAGE', 'reusability': 'open', 'media': 'true', 'rows': 100 if os.environ.get('MODO') == 'comune' else 12,
                'profile': 'rich'})
            st['richieste'] += 1
            if r.status_code in (401, 403):
                print('Europeana rifiuta la chiave (', r.status_code, '): mi fermo', flush=True)
                break
            items = r.json().get('items', []) if r.status_code == 200 else []
        except Exception:
            st['errori'] += 1; items = []
        for it in items:
            tit = ' '.join(it.get('title') or [])
            lic = licenza(' '.join(it.get('rights') or []))
            url = (it.get('edmIsShownBy') or [None])[0]
            if not (lic and url and buono(x, {'title': tit + ' ' + ' '.join(it.get('dcDescription') or [])[:300], 'tags': []})):
                continue
            try:
                im = Image.open(BytesIO(S.get(url, timeout=60).content)).convert('RGB')
            except Exception:
                continue
            w, h = im.size
            if max(w, h) < 400:
                continue
            fn = slug40(x['p'].replace('--', '-')) + '-' + hashlib.md5(x['p'].encode()).hexdigest()[:6] + '.webp'
            g = im.copy(); g.thumbnail((800, 800), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
            s = min(w, h)
            qd = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
            qd.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
            col = '#%02x%02x%02x' % qd.resize((1, 1)).getpixel((0, 0))
            aut = ((it.get('dcCreator') or [''])[0] or (it.get('dataProvider') or ['Europeana'])[0])[:120] + ' (Europeana)'
            meta[x['p']] = [fn, aut, lic, (it.get('guid') or it.get('link') or ''), col, tit[:200], 'europeana', it.get('id', ''), '']
            st['trovate'] += 1
            break
        provati.add(x['p'])
        if i % 100 == 99:
            json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
            print(i + 1, 'provati', st, flush=True)
        time.sleep(0.5)
    json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
    print('fine', len(provati), 'provati', st, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
