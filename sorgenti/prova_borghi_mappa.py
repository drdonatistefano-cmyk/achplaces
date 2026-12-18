#!/usr/bin/env python3
"""17/12/2026 (Stefano 22:49-22:50): prova del punto dei Borghi più belli d'Italia sulla mappa.
Controlla che: ogni comune col bollino «borghi» abbia una scheda segnata con la lettera b; nessun comune abbia due punti
del borgo; i dati della mappa portino la lettera b; il filtro «Borghi più belli» della mappa guardi la scheda (un punto per
borgo) e il segno oro sia nella pagina e in lib/mappa/sopra.js. Uso: python3 sorgenti/prova_borghi_mappa.py"""
import glob, json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.dirname(QUI)
ok = no = 0
def prova(cond, msg):
    global ok, no
    if cond: ok += 1
    else: no += 1; print('NO', msg)
senza, doppi = [], []
for f in glob.glob(os.path.join(QUI, 'data', 'spec-*.txt')):
    com = None; aw = []; nb = 0
    for l in open(f, encoding='utf-8').read().split('\n') + ['@ fine | | | |']:
        if l.startswith('@ '):
            if com and 'borghi' in aw and nb == 0: senza.append(com)
            if com and nb > 1: doppi.append(com)
            p = [x.strip() for x in l[2:].split('|')]; com = p[0]; aw = p[4].split() if len(p) > 4 else []; nb = 0
        elif l.startswith('- '):
            if 'b' in l.split(' | ')[3]: nb += 1
prova(not senza, 'comuni col bollino senza punto del borgo: %s' % senza[:10])
prova(not doppi, 'comuni con più punti del borgo: %s' % doppi[:10])
m = json.load(open(os.path.join(RAD, 'manifest.json')))
pf = json.load(open(os.path.join(RAD, m['mappa'])))['pf']
nb = sum(1 for x in pf if 'b' in (x or ''))
prova(nb >= 300, 'punti del borgo nei dati della mappa: %d' % nb)
t = open(os.path.join(RAD, 'filtri.html'), encoding='utf-8').read()
prova("if(q==='b'){if(!p.fl.includes('b'))return false;}" in t, 'filtro della mappa: un punto per borgo')
prova('.mpin.borgo span' in t, 'segno oro del borgo nella pagina della mappa')
prova("(v.bo ? ' borgo' : '')" in open(os.path.join(RAD, 'lib', 'mappa', 'sopra.js'), encoding='utf-8').read(), 'sopra.js segna il borgo')
prova("('b' if p.get('borgo') else '')" in open(os.path.join(QUI, 'mappa_build.py'), encoding='utf-8').read(), 'mappa_build porta la lettera b')
print('prova borghi sulla mappa: %d su %d riuscite' % (ok, ok + no))
sys.exit(1 if no else 0)
