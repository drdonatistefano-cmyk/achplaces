#!/usr/bin/env python3
"""Porta nella guida una costruzione nuova (26/12/2026: prima era un programma di chat, che si perdeva ogni volta).

  cp -r sorgenti /tmp/costr && cd /tmp/costr && ACHPLACES=<sito> python3 build.py && python3 mappa_build.py
  python3 sorgenti/porta.py /tmp/costr        dalla cartella del sito
Copia solo i file dei dati con l'impronta cambiata, toglie quelli vecchi, aggiorna manifest.json (foto, inglese e il resto non si
toccano) e i nomi scritti dentro index.html e filtri.html. Poi: foto/integra13.py se ci sono foto, foto_split.py, traduci/en_build.py,
zone.py, scorri/costruisci.py. Rilanciabile: la seconda volta non cambia niente."""
import json, os, re, shutil, sys
C = sys.argv[1]; N = json.load(open(os.path.join(C, 'manifest.json'))); M = json.load(open('manifest.json')); cambi = {}
def porta(v, n):
    if v == n: return
    if not os.path.exists(os.path.join(C, n)): sys.exit('manca nella costruzione: ' + n)
    shutil.copy(os.path.join(C, n), n)
    if v:
        cambi[v] = n
        if os.path.exists(v): os.remove(v)
for k in ('dati', 'meta', 'fonti', 'cerca', 'mappa', 'mappan', 'mappax'):
    if k not in N: sys.exit('la costruzione non ha «%s»: lanciati build.py e mappa_build.py?' % k)
    porta(M.get(k), N[k]); M[k] = N[k]
spariti = set(M['det']) - set(N['det'])
if spariti: sys.exit('province sparite dalla costruzione: ' + ', '.join(sorted(spariti)))
for p, n in N['det'].items(): porta(M['det'].get(p), n)
M['det'] = N['det']; json.dump(M, open('manifest.json', 'w'), ensure_ascii=False, separators=(',', ':'))
conto = re.search(r'([\d.]+) luoghi da visitare in ([\d.]+) comuni', open(os.path.join(C, 'index.html'), encoding='utf-8').read())
for f in ('index.html', 'filtri.html'):
    s = v = open(f, encoding='utf-8').read()
    for a, b in cambi.items(): s = s.replace(a, b)
    if conto: s = re.sub(r'[\d.]+ luoghi da visitare in [\d.]+ comuni', conto.group(0), s)
    # 27/12/2026: le schede di Bologna città stanno scritte dentro index.html e non si aggiornavano mai (Pepoli Campogrande restava «chiuso»)
    if 'const PLACES = [' in s:
        bo = open(os.path.join('sorgenti', 'data', 'places-bologna.js'), encoding='utf-8').read(); i = s.index('const PLACES = ['); j = s.index('\n];', i) + 3
        s = s[:i] + bo[bo.index('const PLACES = ['):bo.rindex('\n];') + 3] + s[j:]
    if s != v: open(f, 'w', encoding='utf-8').write(s)
print('file portati:', len(cambi), '·', conto.group(0) if conto else '')
