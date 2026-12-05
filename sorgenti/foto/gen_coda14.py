"""5/12/2026 coda della quattordicesima ricerca foto (Stefano 10:54 «chiudere anche tutti i posti rimanenti»).

Tutti i luoghi che hanno ancora solo la foto del comune, tranne quelli per cui la tredicesima ha già trovato una foto
(r13/meta-*.json, in controllo a vista):
- con le coordinate della guida (coord-luoghi.json): si riprovano con un raggio più largo (100 m);
- senza coordinate: geocodifica14.py le cerca prima con Nominatim (nome e comune, poi indirizzo).
Scrive sorgenti/foto/coda14-da-geo.json. Uso, dalla radice del sito: python3 sorgenti/foto/gen_coda14.py
"""
import collections
import glob
import json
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
r13 = {}
for f in glob.glob('sorgenti/foto/r13/meta-*.json'):
    r13.update(json.load(open(f)))
ind = {}
for pr, f in m['det'].items():
    for cs, c in json.load(open(f)).items():
        for k, v in c.items():
            if k != '_c':
                ind[k] = v.get('address', '')
CK = ['storia', 'musei', 'sacro', 'natura', 'locale']
out = []
for c in r['c']:
    reg = Z['regione'][c['regione']] if isinstance(c['regione'], int) else c['regione']
    for a in c['places']:
        pid = c['slug'] + '--' + (a[0] if a[0] else sl(a[1]))
        v = fotom.get(pid)
        if not v or len(v.split(' ')) < 2 or pid in r13:
            continue
        x = {'p': pid, 'n': a[1], 'com': c['name'], 'istat': c.get('istat', ''), 'reg': reg, 'cat': CK[a[2]],
             'clat': c.get('lat'), 'clng': c.get('lng'), 'osm': 'guida', 'ind': ind.get(pid, '')}
        if pid in coord:
            x['lat'], x['lng'] = coord[pid][0], coord[pid][1]
        out.append(x)
json.dump(out, open('sorgenti/foto/coda14-da-geo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'luoghi;', sum(1 for x in out if 'lat' in x), 'con coordinate,', sum(1 for x in out if 'lat' not in x), 'da geocodificare;',
      collections.Counter(x['reg'] for x in out).most_common(4))
