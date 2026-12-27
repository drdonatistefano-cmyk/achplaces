#!/usr/bin/env python3
"""13/12/2026 (Stefano 18:47 «dobbiamo sistemare tutte le foto, tutte»): coda della ventunesima ricerca foto (fonte «commons-testo»):
tutti i luoghi che hanno ancora solo la foto del comune o nessuna foto. Scrive sorgenti/foto/coda-ct.json [{p, n, com}].
Uso, dalla radice del sito: python3 sorgenti/foto/gen_coda_commonstesto.py"""
import json, re, sys, unicodedata
sys.path.insert(0, 'sorgenti')
from leggi_dati import righe  # noqa: E402


def sl(s):
    s = ''.join(ch for ch in unicodedata.normalize('NFD', s) if not unicodedata.combining(ch)).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40].rstrip('-')


coord = json.load(open('sorgenti/data/coord-luoghi.json'))   # 13/12: punto del luogo per MODO=vicine e wikipedia
m = json.load(open('manifest.json')); r = righe(json.load(open(m['dati']))); fotom = json.load(open(m['fotom']))
out = []
for c in r['c']:
    for a in c['places']:
        p = c['slug'] + '--' + (a[0] if a[0] else sl(a[1])); v = fotom.get(p)
        if v and len(v.split(' ')) < 2 and len(v) != 4: continue          # ha già una foto propria
        x = {'p': p, 'n': a[1], 'com': c['name']}
        if p in coord: x['xy'] = coord[p][:2]
        out.append(x)
json.dump(out, open('sorgenti/foto/coda-ct.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'luoghi senza foto propria')
