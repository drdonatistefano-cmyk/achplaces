#!/usr/bin/env python3
"""5/12/2026 sedicesima ricerca foto: Mapillary (Stefano 11:31 «trova altre fonti», 11:45 autorizza Mapillary).

Mapillary ha foto scattate dalla strada (licenza CC BY-SA 4.0) quasi ovunque nelle città. Per ogni luogo con le coordinate
cerca le foto entro circa 60 m e tiene quella che GUARDA verso il luogo: non panoramica, scattata tra 8 e 60 m di distanza,
con la direzione della macchina (compass_angle) entro 35 gradi dalla direzione verso il luogo; a parità, la più vicina
alla direzione giusta e la più recente. Il controllo a vista viene dopo, come sempre.
Credito: «autore (Mapillary), CC BY-SA 4.0», link alla foto su mapillary.com.
Uso: python actions_mapillary.py <gruppo>   (dal 12/12/2026 flusso unico foto-ricerca.yml; prima fotomap.yml, ramo claude/foto-mapillary, segreto MAPILLARY_TOKEN)
"""
import hashlib
import json
import math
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
CODA = os.environ.get('CODA', 'sorgenti/foto/coda-map.json')
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r16/')
TOKEN = os.environ.get('MAPILLARY_TOKEN', '')
RAGGIO, DMIN, DMAX, ANGOLO = 0.0006, 8, 60, 35
LIM = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
S = requests.Session()
S.headers.update({'User-Agent': 'AchsPlacesGuide/0.6 (https://achplaces.com)'})


def metri(a, b, c, d):
    return 6371000 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))


def direzione(a, b, c, d):
    """gradi da nord, dal punto (a,b) verso (c,d)"""
    y = math.sin(math.radians(d - b)) * math.cos(math.radians(c))
    x = math.cos(math.radians(a)) * math.sin(math.radians(c)) - math.sin(math.radians(a)) * math.cos(math.radians(c)) * math.cos(math.radians(d - b))
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def scarto(a, b):
    return abs((a - b + 180) % 360 - 180)


def scegli(lat, lng, foto):
    """la foto che guarda verso il luogo, o None"""
    buone = []
    for f in foto:
        if f.get('is_pano') or f.get('compass_angle') is None:
            continue
        g = (f.get('computed_geometry') or f.get('geometry') or {}).get('coordinates')
        if not g:
            continue
        flng, flat = g[0], g[1]
        d = metri(flat, flng, lat, lng)
        if not DMIN <= d <= DMAX:
            continue
        s = scarto(f.get('computed_compass_angle', f['compass_angle']), direzione(flat, flng, lat, lng))
        if s > ANGOLO:
            continue
        buone.append((s + d / 4 - (f.get('captured_at', 0) or 0) / 3.15e11, f))
    return min(buone, key=lambda t: t[0])[1] if buone else None


def slug40(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]


def main():
    if not TOKEN:
        print('MANCA il segreto MAPILLARY_TOKEN: mi fermo', flush=True)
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
        la, lo = x['lat'], x['lng']
        p = {'access_token': TOKEN, 'bbox': f'{lo-RAGGIO},{la-RAGGIO*0.75},{lo+RAGGIO},{la+RAGGIO*0.75}', 'limit': 100,
             'fields': 'id,thumb_1024_url,captured_at,compass_angle,computed_compass_angle,computed_geometry,geometry,is_pano,creator'}
        try:
            r = S.get('https://graph.mapillary.com/images', params=p, timeout=40)
            st['richieste'] += 1
            if r.status_code in (401, 403):
                print('Mapillary rifiuta il token (', r.status_code, '): mi fermo', flush=True)
                break
            if r.status_code == 429:
                time.sleep(60); continue
            f = scegli(la, lo, r.json().get('data', [])) if r.status_code == 200 else None
        except Exception:
            st['errori'] += 1; f = None
        if f and f.get('thumb_1024_url'):
            try:
                im = Image.open(BytesIO(S.get(f['thumb_1024_url'], timeout=60).content)).convert('RGB')
                fn = slug40(x['p'].replace('--', '-')) + '-' + hashlib.md5(x['p'].encode()).hexdigest()[:6] + '.webp'
                g = im.copy(); g.thumbnail((800, 800), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
                w, h = im.size; s = min(w, h)
                q = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
                q.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
                col = '#%02x%02x%02x' % q.resize((1, 1)).getpixel((0, 0))
                aut = ((f.get('creator') or {}).get('username') or 'utente Mapillary') + ' (Mapillary)'
                meta[x['p']] = [fn, aut, 'CC BY-SA 4.0', 'https://www.mapillary.com/app/?pKey=' + str(f['id']), col,
                                'mapillary-' + str(f['id']), 'mapillary', str(f['id']), '']
                st['trovate'] += 1
            except Exception:
                st['errori'] += 1
        provati.add(x['p'])
        if i % 100 == 99:
            json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
            print(i + 1, 'provati', st, flush=True)
    json.dump(meta, open(FM, 'w'), ensure_ascii=False); json.dump(sorted(provati), open(FP, 'w'))
    print('fine', len(provati), 'provati', st, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
