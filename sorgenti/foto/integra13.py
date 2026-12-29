#!/usr/bin/env python3
"""5/12/2026: porta nella guida le foto della tredicesima ricerca (foto di Commons più vicina alle coordinate della guida, r13/),
al posto della foto del comune (Stefano 10:28 «se hai la foto libera ci metti la foto»). Copia di integra9.py; le foto scartate a
vista (340 su 514, 5/12) stanno in r13/a_vista.json. Per ogni foto tenuta fa anche il carboncino (c/<luogo>.webp, Stefano 5/12). Non toglie le foto dei comuni: servono alle pagine dei comuni.
Scarta: un file assegnato a più luoghi; esemplari da museo e cartelli; dalle categorie, i file il cui nome non ha
nessuna parola in comune né con la categoria né col comune (foto generiche della cartella).
Scrive foto.<impronta>.json e f/<luogo>.webp, aggiorna il manifest; poi va lanciato sorgenti/foto_split.py.
Uso: python3 sorgenti/foto/integra9.py [--secco]   (copia di integra8.py, stesse regole)"""
import json, glob, os, re, sys, shutil, hashlib, collections, unicodedata
SECCO = '--secco' in sys.argv
R = os.environ.get('INTEGRA_R', 'sorgenti/foto/r13/')   # 5/12: anche r14 e r15 (Openverse)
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
C = {x['p']: x for x in json.load(open(os.environ.get('INTEGRA_CODA', 'sorgenti/foto/coda13.json')))}
# Scartate a vista il 22/11/2026 (fogli di controllo): dipinti, oggetti e reperti, un cartello, una foto di un altro posto.
# Scartate a vista il 29/11/2026 (fogli di controllo di tutte le 297 foto): dipinti, statue, cartelli, oggetti, altri posti.
A_VISTA = json.load(open(R + 'a_vista.json'))
def stesso_file(v):
    """Fuori da Commons lo stesso nome («museo.jpg») può essere una foto diversa di un altro sito: conta l'impronta o l'indirizzo
    dell'immagine (22/12/2026, giro r67: 5 foto buone scartate per il nome uguale)."""
    return v[5] if 'commons.wikimedia.org/' in (v[3] or '') or len(v) < 9 else v[8]


uso = collections.Counter(stesso_file(v) for v in M.values())
tolti = collections.Counter(); buoni = {}
for p, v in sorted(M.items()):
    fil = v[5]
    if p in A_VISTA: tolti['a vista: ' + A_VISTA[p]] += 1; continue
    if uso[stesso_file(v)] > 1: tolti['stesso file su più luoghi'] += 1; continue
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
    if p in F and len(F[p]) != 7 and len(F[p][4] or '') != 4: continue          # ha già una foto propria
    if p in F and len(F[p][4] or '') == 4 and os.path.exists('g/' + p + '.webp'): os.remove('g/' + p + '.webp')   # 27/12/2026: la foto vera prende il posto della vista dall'alto
    ch = p.split('--')[0].rsplit('-', 1)[-1] if '--' in p else 'bo'   # 29/12/2026: i luoghi di Bologna hanno l'id senza comune: le ricerche li saltavano tutti
    F[p] = [ch, v[1], v[2], v[3], v[4]]
    shutil.copyfile(R + 'img/' + v[0], 'f/' + p + '.webp'); nuove += 1
    if 'commons.wikimedia.org/' not in v[3]:
        # 22/12/2026: una foto che non è di Commons (sito di un Comune con CC BY, Stefano «Sì») non ha una miniatura grande da
        # chiedere a Wikimedia: Scorri la prende da g/<luogo>.webp, larga al massimo 500 pixel (fotoGrande in modello.html)
        from PIL import Image
        os.makedirs('g', exist_ok=True)
        gr = Image.open(R + 'grande/' + v[0]).convert('RGB'); gr.thumbnail((500, 1200), Image.LANCZOS)
        gr.save('g/' + p + '.webp', 'WEBP', quality=78, method=6)
via = 0   # le foto dei comuni restano (pagine dei comuni)
b = json.dumps(dict(sorted(F.items())), ensure_ascii=False, separators=(',', ':')).encode()
nome = 'foto.%s.json' % hashlib.sha256(b).hexdigest()[:10]
if nome != m['foto']:
    os.remove(m['foto']); open(nome, 'wb').write(b); m['foto'] = nome
    json.dump(m, open('manifest.json', 'w'), ensure_ascii=False)
print('foto proprie nuove', nuove, 'foto del comune non più usate tolte', via, nome)
# 5/12/2026 (Stefano 10:00 «esteticamente gradevole… affini al luogo», 10:54 «procedi»): il carboncino artistico di ogni foto
# tenuta, calcolato dalla foto intera (r13/grande/) con sorgenti/foto/carboncino.py; l'elenco va a Scorri (carboncini.json).
sys.path.insert(0, 'sorgenti/foto')
import cv2                                    # noqa: E402
from carboncino import carboncino             # noqa: E402
os.makedirs('c', exist_ok=True)
EL = 'sorgenti/scorri/carboncini.json'
fatti = json.load(open(EL)) if os.path.exists(EL) else []
for p, v in buoni.items():
    g = R + 'grande/' + v[0]
    img = cv2.imread(g, cv2.IMREAD_COLOR) if os.path.exists(g) else None
    if img is None or max(img.shape[:2]) < 400:     # foto intera troppo piccola: il carboncino verrebbe a quadretti
        continue
    cv2.imwrite('c/' + p + '.webp', carboncino(img, 560), [cv2.IMWRITE_WEBP_QUALITY, 72])
    if p not in fatti:
        fatti.append(p)
json.dump(sorted(fatti), open(EL, 'w'), ensure_ascii=False, separators=(',', ':'))
print('carboncini', len(fatti))
