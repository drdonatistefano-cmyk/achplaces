"""5/12/2026 coda per la tredicesima ricerca foto (Stefano 10:27 «Sì»: immagini affini al luogo per farne carboncini artistici).

I luoghi che hanno solo la foto del comune (fotom: «colore @istat»), che hanno le coordinate della guida
(sorgenti/data/coord-luoghi.json) e che la decima ricerca (foto più vicina al punto OSM, r10/provati-*.json) non ha già
provato. Il giro cerca la foto libera di Commons scattata più vicino a quelle coordinate (actions_foto9.py, LARGO=1).
Uso, dalla radice del sito: python3 sorgenti/foto/gen_coda13.py
"""
import collections
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, 'sorgenti')
from leggi_dati import righe  # noqa: E402


def sl(s):
    s = ''.join(ch for ch in unicodedata.normalize('NFD', s) if not unicodedata.combining(ch)).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40].rstrip('-')


m = json.load(open('manifest.json'))
d = json.load(open(m['dati']))
r = righe(d)
Z = d['dz']
fotom = json.load(open(m['fotom']))
coord = json.load(open('sorgenti/data/coord-luoghi.json'))
provati = set()
for f in os.listdir('sorgenti/foto/r10'):
    if f.startswith('provati'):
        provati |= set(json.load(open('sorgenti/foto/r10/' + f)))
CK = ['storia', 'musei', 'sacro', 'natura', 'locale']
out = []
for c in r['c']:
    reg = Z['regione'][c['regione']] if isinstance(c['regione'], int) else c['regione']
    for a in c['places']:
        pid = c['slug'] + '--' + (a[0] if a[0] else sl(a[1]))
        v = fotom.get(pid)
        if not v or len(v.split(' ')) < 2:      # ha una foto propria (o nessuna voce): non serve
            continue
        if pid not in coord or pid in provati:
            continue
        la, lo = coord[pid][0], coord[pid][1]
        out.append({'p': pid, 'n': a[1], 'com': c['name'], 'istat': c.get('istat', ''), 'reg': reg, 'cat': CK[a[2]],
                    'clat': c.get('lat'), 'clng': c.get('lng'), 'lat': la, 'lng': lo, 'osm': 'guida'})
json.dump(out, open('sorgenti/foto/coda13.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'luoghi in coda;', collections.Counter(x['reg'] for x in out).most_common(6))
