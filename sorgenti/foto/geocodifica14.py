#!/usr/bin/env python3
"""5/12/2026 quattordicesima ricerca foto, primo passo (Stefano 10:54 «trova una modalità per chiudere anche tutti i posti
rimanenti… una guida veramente perfetta»).

Dà le coordinate ai luoghi della coda che non le hanno, con Nominatim (OpenStreetMap, gratis, licenza ODbL), rispettando
le sue regole: una richiesta al secondo, un solo processo, nome dell'applicazione nell'intestazione.
Per ogni luogo: prima «nome, comune», dentro un riquadro di circa 15 km intorno al centro del comune; se non trova nulla e
l'indirizzo della guida ha una via o una piazza, l'indirizzo. Un risultato a più di 15 km dal centro del comune si scarta.
Scrive sorgenti/foto/coda14.json con le coordinate trovate (campo «geo»: nome|indirizzo), pronta per actions_foto9.py LARGO.
Uso (dal 12/12/2026 flusso unico foto-ricerca.yml; prima foto14.yml): python sorgenti/foto/geocodifica14.py
"""
import json
import math
import os
import re
import sys
import time

import requests

CODA = os.environ.get('CODA_IN', 'sorgenti/foto/coda14-da-geo.json')
OUT = os.environ.get('CODA_OUT', 'sorgenti/foto/coda14.json')
MINUTI = float(os.environ.get('MINUTI', '100'))
S = requests.Session()
S.headers.update({'User-Agent': 'AchsPlacesGuide/0.5 (https://achplaces.com; guida turistica non commerciale) python-requests'})
VIA = re.compile(r'\b(via|viale|piazza|piazzale|largo|corso|vicolo|contrada|località|loc\.|strada|lungomare|salita|borgo|rione)\b', re.I)


def km(a, b, c, d):
    return 6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))


def cerca(q, x):
    p = {'q': q, 'format': 'jsonv2', 'countrycodes': 'it', 'limit': 3}
    if x.get('clat') is not None:
        dl = 0.14
        p.update({'viewbox': f"{x['clng']-dl},{x['clat']+dl},{x['clng']+dl},{x['clat']-dl}", 'bounded': 1})
    for k in range(4):
        try:
            r = S.get('https://nominatim.openstreetmap.org/search', params=p, timeout=30)
        except Exception:
            time.sleep(5 * (k + 1)); continue
        time.sleep(1.1)
        if r.status_code == 200:
            for e in r.json():
                la, lo = float(e['lat']), float(e['lon'])
                if x.get('clat') is None or km(la, lo, x['clat'], x['clng']) <= 15:
                    return la, lo
            return None
        time.sleep(10 * (k + 1))
    return None


def main():
    coda = json.load(open(CODA))
    fatto = {x['p']: x for x in json.load(open(OUT))} if os.path.exists(OUT) else {}
    lim = time.time() + 60 * MINUTI
    n = trovati = 0
    for x in coda:
        if x['p'] in fatto or x.get('lat') is not None:
            fatto.setdefault(x['p'], x)
            continue
        if time.time() > lim:
            break
        g = cerca(f"{x['n']}, {x['com']}", x)
        via = 'nome'
        if not g and x.get('ind') and VIA.search(x['ind']):
            g = cerca(x['ind'] if x['com'].lower() in x['ind'].lower() else f"{x['ind']}, {x['com']}", x)
            via = 'indirizzo'
        if g:
            x['lat'], x['lng'], x['geo'] = round(g[0], 6), round(g[1], 6), via
            trovati += 1
        else:
            x['geo'] = 'no'
        fatto[x['p']] = x
        n += 1
        if n % 200 == 0:
            json.dump(list(fatto.values()), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
            print(n, 'provati,', trovati, 'con coordinate', flush=True)
    json.dump(list(fatto.values()), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('fine:', n, 'provati,', trovati, 'con coordinate', flush=True)


if __name__ == '__main__':
    sys.exit(main())
