#!/usr/bin/env python3
"""5/12/2026 quindicesima ricerca foto: Openverse (Stefano 11:31 «trova altre fonti», 11:45 autorizza Openverse).

Openverse è l'archivio di immagini con licenza libera (Flickr e molti altri, oltre a Wikimedia). Per ogni luogo della coda
cerca «nome del luogo + comune», solo licenze CC BY, CC BY-SA, CC0 e pubblico dominio, e scarta Wikimedia (già cercato
dalle ricerche 1-14). Tiene un risultato solo se il titolo o le etichette hanno il nome del comune e, quando il nome del
luogo ha parole distintive (non «chiesa», «museo», «centro storico»…), anche tutte quelle parole. Il controllo a vista
viene dopo, come sempre. Risultati come le altre ricerche: OUT/meta-<g>.json, OUT/img/ (168), OUT/grande/ (800).
Uso: python actions_openverse.py <gruppo 0-4>   (dal 12/12/2026 flusso unico foto-ricerca.yml; prima fotoov.yml, ramo claude/foto-openverse)
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import unicodedata
from io import BytesIO

import requests
from PIL import Image

G = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NG = int(os.environ.get('GRUPPI', '1'))
CODA = os.environ.get('CODA', 'sorgenti/foto/coda-ov.json')
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r15/')
for d in ('img', 'grande'):
    os.makedirs(OUT + d, exist_ok=True)
FM, FP = OUT + f'meta-{G}.json', OUT + f'provati-{G}.json'
meta = json.load(open(FM)) if os.path.exists(FM) else {}
provati = set(json.load(open(FP))) if os.path.exists(FP) else set()
coda = [x for i, x in enumerate(json.load(open(CODA))) if i % NG == G and x['p'] not in provati and x['p'] not in meta]
if os.environ.get('PROVA'):
    coda = coda[:int(os.environ['PROVA'])]
LIM = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
S = requests.Session()
S.headers.update({'User-Agent': 'AchsPlacesGuide/0.6 (https://achplaces.com; guida turistica non commerciale) python-requests'})
if os.environ.get('OV_TOKEN'):
    S.headers['Authorization'] = 'Bearer ' + os.environ['OV_TOKEN']
API = 'https://api.openverse.org/v1/images/'
STOP = set('di del della dei delle degli e la il lo le i gli d l a al alla in con sul sulla da dal dalla san santa santo s'.split())
GENW = set('chiesa museo palazzo castello torre piazza parrocchiale santuario basilica cattedrale duomo civico civica borgo centro storico lago parco rocca teatro fontana abbazia convento monastero villa ponte porta mura eremo oratorio pieve collegiata pinacoteca galleria cappella grotta grotte resti area archeologica archeologico sito antiquarium complesso monumentale riserva naturale oasi giardino orto botanico cascata cascate monte valle via corso nazionale comunale diocesano diocesana arte storia medievale antico antica vecchio vecchia nuovo nuova e'.split())
BRUTTI = re.compile(r'stemma|coat of arms|logo|mappa|\bmap\b|cartina|pianta|planimetria|painting|dipinto|engraving|incisione|postcard|cartolina|poster|locandina|menu|selfie', re.I)
stat = {'richieste': 0, 'trovate': 0, 'limite': 0}


def norm(t):
    t = unicodedata.normalize('NFD', (t or '').lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def slug40(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:40]


def distinte(n):
    return [w for w in norm(re.split(r'[:(]', n)[0]).split() if w not in STOP and w not in GENW and len(w) > 2]


def get(params):
    for k in range(5):
        try:
            r = S.get(API, params=params, timeout=40)
        except Exception:
            time.sleep(5 * (k + 1)); continue
        stat['richieste'] += 1
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            stat['limite'] += 1
            att = int(r.headers.get('retry-after', 0) or 0)
            if att > 600:          # limite del giorno: ci si ferma (REGOLE 5), si riprende al giro dopo
                print('limite di Openverse raggiunto, attesa richiesta', att, 's: mi fermo', flush=True)
                return 'stop'
            time.sleep(att + 5); continue
        time.sleep(3 * (k + 1))
    return None


def buono(x, r):
    testo = norm(' '.join([r.get('title') or '', ' '.join(t.get('name', '') for t in (r.get('tags') or []))]))
    if BRUTTI.search(r.get('title') or ''):
        return False
    com = norm(x['com'])
    if com not in testo and not all(w in testo.split() for w in com.split() if len(w) > 3):
        return False
    ws = distinte(x['n'])
    return all(w in testo.split() for w in ws)


LARGO = (os.environ.get('MODO') or '').lower() == 'largo'   # 18/12/2026 (Stefano 15:08 «prova altri motori»): giro largo


def buono_largo(x, r):
    """18/12/2026: giro largo di Openverse (Flickr e gli altri archivi con licenza libera): basta il comune nel titolo o nelle
    etichette (le foto dei viaggiatori si chiamano spesso solo «Villacidro, Sud Sardegna»); fino a 4 foto per luogo, poi
    ognuna si guarda a vista (il controllo vero è quello)."""
    if BRUTTI.search(r.get('title') or ''):
        return False
    testo = norm(' '.join([r.get('title') or '', ' '.join(t.get('name', '') for t in (r.get('tags') or []))]))
    com = norm(x['com'])
    return com in testo or all(w in testo.split() for w in com.split() if len(w) > 3)


def scarica(x, r, k=0):
    try:
        t = S.get(r.get('url') or r.get('thumbnail'), timeout=60)
        im = Image.open(BytesIO(t.content)).convert('RGB')
    except Exception:
        return False
    w, h = im.size
    if max(w, h) < 400:
        return False
    fn = slug40(x['p'].replace('--', '-')) + (f'-{k}' if k else '') + '-' + hashlib.md5((x['p'] + str(k)).encode()).hexdigest()[:6] + '.webp'
    g = im.copy(); g.thumbnail((800, 800), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
    s = min(w, h)
    q = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
    q.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
    col = '#%02x%02x%02x' % q.resize((1, 1)).getpixel((0, 0))
    lic = ('CC0' if r['license'] == 'cc0' else 'Public domain' if r['license'] == 'pdm' else f"CC {r['license'].upper()} {r.get('license_version') or ''}".strip())
    aut = html.unescape(r.get('creator') or 'vedi pagina della foto')[:120]
    meta[x['p'] + (f'~{k}' if k else '')] = [fn, aut, lic, r.get('foreign_landing_url') or '', col, r.get('title') or '', 'openverse-' + (r.get('source') or ''), r.get('id', ''), '']
    return True


def salva():
    json.dump(meta, open(FM, 'w'), ensure_ascii=False)
    json.dump(sorted(provati), open(FP, 'w'))


def main():
    print('gruppo', G, 'da lavorare', len(coda), flush=True)
    for i, x in enumerate(coda):
        if time.time() > LIM:
            break
        q = (' '.join(distinte(x['n'])[:3]) + ' ' + x['com']).strip() if LARGO and distinte(x['n']) else f"{re.split(r'[:(]', x['n'])[0].strip()} {x['com']}"
        j = get({'q': q, 'license': 'by,by-sa,cc0,pdm', 'page_size': 20,
                 'excluded_source': 'wikimedia', 'mature': 'false'})
        if j == 'stop':
            break
        if j and LARGO:
            k = 0
            for r in j.get('results', []):
                if k < 4 and buono_largo(x, r) and scarica(x, r, k + 1):
                    k += 1; stat['trovate'] += 1
        elif j:
            for r in j.get('results', []):
                if buono(x, r) and scarica(x, r):
                    stat['trovate'] += 1
                    break
        provati.add(x['p'])
        if i % 50 == 49:
            salva(); print(i + 1, 'provati', stat, flush=True)
        time.sleep(float(os.environ.get('PAUSA', '3')))
    salva()
    print('fine', len(provati), 'provati', stat, flush=True)


if __name__ == '__main__':
    main()
