#!/usr/bin/env python3
"""29/11/2026: porta nella guida le foto della nona ricerca (coordinate OpenStreetMap) (sorgenti/foto/r9/), al posto della foto del comune.
Scarta: un file assegnato a più luoghi; esemplari da museo e cartelli; dalle categorie, i file il cui nome non ha
nessuna parola in comune né con la categoria né col comune (foto generiche della cartella).
Scrive foto.<impronta>.json e f/<luogo>.webp, aggiorna il manifest; poi va lanciato sorgenti/foto_split.py.
Uso: python3 sorgenti/foto/integra9.py [--secco]   (copia di integra8.py, stesse regole)"""
import json, glob, os, re, sys, shutil, hashlib, collections, unicodedata
SECCO = '--secco' in sys.argv
R = 'sorgenti/foto/r9/'
def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
VUOTE = set('della delle dello degli del dei di da la le il lo gli and the with from chiesa church file jpeg jpg png webp category'.split())
def parole(s):
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)          # «FossatoDiVicoSanBenedetto1»
    return {w for w in norm(s).split() if len(w) > 3 and w not in VUOTE}
NO = re.compile(r'MHNT|specimen|dorsal|ventral|herbari|bacheca|cartello|\bsign(board)?\b|consolle|segnaletica', re.I)
M = {}
for f in sorted(glob.glob(R + 'meta-*.json')): M.update(json.load(open(f)))
C = {x['p']: x for x in json.load(open('sorgenti/foto/coda9.json'))}
# Scartate a vista il 22/11/2026 (fogli di controllo): dipinti, oggetti e reperti, un cartello, una foto di un altro posto.
# Scartate a vista il 29/11/2026 (fogli di controllo di tutte le 297 foto): dipinti, statue, cartelli, oggetti, altri posti.
A_VISTA = {
 "apricale-im--piazza-vittorio-emanuele": "busto, non la piazza",
 "bagolino-bs--chiesa-parrocchiale-di-san-giorgio": "cartello stradale",
 "castel-san-niccolo-ar--castello-dei-conti-guidi": "statua, non il castello",
 "castellaneta-ta--cattedrale": "statua, non la cattedrale",
 "catanzaro-cz--marca-museo-delle-arti": "dipinto",
 "clusone-bg--mat-museo-arte-tempo-e-parco-nastro-azzu": "ritratto dipinto",
 "cornuda-tv--monumento-ossario-ai-caduti-del-1848": "dipinto",
 "genazzano-rm--basilica-santuario-della-madre-del-buon-": "dipinto",
 "limone-sul-garda-bs--museo-del-turismo": "targa",
 "modigliana-fc--pinacoteca-comunale-silvestro-lega": "dipinto",
 "napoli-na--museo-della-ceramica-duca-di-martina": "dipinto",
 "noli-sv--torre-della-marina-e-palazzo-viale-salva": "nave, non la torre",
 "padova-pd--palazzo-moroni": "presentazione, non il palazzo",
 "palu-del-fersina-tn--lago-di-erdemolo": "miniera, non il lago",
 "piano-di-sorrento-na--parco-di-villa-fondi": "decorazione, non il parco",
 "ponte-gardena-bz--castel-trostburg-e-museo-dei-castelli-de": "dipinto",
 "roma-rm--la-nuvola": "busto, non la Nuvola",
 "santena-to--parco-del-castello-cavour": "stucco, non il parco",
 "selva-di-cadore-bl--museo-civico-vittorino-cazzetta": "reperto (scheletro)",
 "settimo-torinese-to--parco-del-po-piemontese": "confezione di videogioco",
 "torremaggiore-fg--parco-archeologico-di-castel-fiorentino": "disegno antico",
 "venezia-ve--museo-di-storia-naturale-di-venezia": "reperto (fossile)"
}
uso = collections.Counter(v[5] for v in M.values())
tolti = collections.Counter(); buoni = {}
for p, v in sorted(M.items()):
    fil = v[5]
    if p in A_VISTA: tolti['a vista: ' + A_VISTA[p]] += 1; continue
    if uso[fil] > 1: tolti['stesso file su più luoghi'] += 1; continue
    if NO.search(fil): tolti['esemplari o cartelli'] += 1; continue
    if v[6] in ('categoria', 'osm-categoria', 'osm-wikidata-P373'):
        cat = v[7][9:] if len(v) > 7 else ''
        if not (parole(fil) & (parole(cat) | parole(C[p]['com']) | parole(C[p]['n']))): tolti['foto generica della categoria'] += 1; continue
    if not os.path.exists(R + 'img/' + v[0]): tolti['immagine mancante'] += 1; continue
    buoni[p] = v
print('trovate', len(M), 'tenute', len(buoni), dict(tolti))
if SECCO: sys.exit()
m = json.load(open('manifest.json')); F = json.load(open(m['foto']))
nuove = 0
for p, v in buoni.items():
    if p in F and len(F[p]) != 7: continue          # ha già una foto propria
    ch = p.split('--')[0].rsplit('-', 1)[-1]
    F[p] = [ch, v[1], v[2], v[3], v[4]]
    shutil.copyfile(R + 'img/' + v[0], 'f/' + p + '.webp'); nuove += 1
usate = {v[5] for v in F.values() if len(v) == 7}
via = 0
for f in glob.glob('f/@*.webp'):
    if os.path.basename(f)[:-5] not in usate: os.remove(f); via += 1
b = json.dumps(dict(sorted(F.items())), ensure_ascii=False, separators=(',', ':')).encode()
nome = 'foto.%s.json' % hashlib.sha256(b).hexdigest()[:10]
if nome != m['foto']:
    os.remove(m['foto']); open(nome, 'wb').write(b); m['foto'] = nome
    json.dump(m, open('manifest.json', 'w'), ensure_ascii=False)
print('foto proprie nuove', nuove, 'foto del comune non più usate tolte', via, nome)
