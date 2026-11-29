#!/usr/bin/env python3
"""29/11/2026: porta nella guida le foto del giro largo (foto più vicina al punto OSM) (sorgenti/foto/r10/), al posto della foto del comune.
Scarta: un file assegnato a più luoghi; esemplari da museo e cartelli; dalle categorie, i file il cui nome non ha
nessuna parola in comune né con la categoria né col comune (foto generiche della cartella).
Scrive foto.<impronta>.json e f/<luogo>.webp, aggiorna il manifest; poi va lanciato sorgenti/foto_split.py.
Uso: python3 sorgenti/foto/integra10.py [--secco]   (copia di integra9.py, stesse regole)"""
import json, glob, os, re, sys, shutil, hashlib, collections, unicodedata
SECCO = '--secco' in sys.argv
R = 'sorgenti/foto/r10/'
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
C = {x['p']: x for x in json.load(open('sorgenti/foto/coda10.json'))}
# Scartate a vista il 29/11/2026 sera (196 foto del giro largo guardate una per una): non mostrano il luogo.
A_VISTA = {
 "acqualagna-pu--antiquarium-pitinum-mergens": "oggetto",
 "albissola-marina-sv--centro-esposizioni-muda": "persona",
 "baselice-bn--chiesa-di-san-leonardo-abate": "dipinto",
 "bidoni-or--museo-sa-omo-e-sa-majarza": "sfocata",
 "bivongi-rc--macam-museo-di-arte-contemporanea": "vetrina",
 "bojano-cb--museo-di-palazzo-colagrossi": "notturna dall'alto",
 "boves-cn--museo-del-fungo-e-di-scienze-naturali": "lapide",
 "capri-na--belvedere-di-via-tragara-e-faraglioni": "nave",
 "casalzuigno-va--casa-del-pittore": "cartello",
 "castiglione-olona-va--borgo-rinascimentale": "cielo",
 "centola-sa--arco-naturale": "fiori",
 "chiari-bs--museo-della-citta": "persona",
 "civitella-alfedena-aq--chiesa-santuario-di-santa-lucia": "animali",
 "cortina-d-ampezzo-bl--museo-etnografico-regole-d-ampezzo": "oggetti",
 "curon-venosta-bz--museo-alta-val-venosta": "crocifisso",
 "egna-bz--museo-di-cultura-popolare": "particolare",
 "fasano-br--centro-storico-chiesa-madre-e-piazza-cia": "persone",
 "forli-fc--mosaici-del-volo-ex-collegio-aeronautico": "statua",
 "frascati-rm--museo-etiopico-guglielmo-massaia": "edicola",
 "gemona-del-friuli-ud--museo-della-pieve-e-tesoro-del-duomo": "vicolo generico",
 "gignese-vb--museo-dell-ombrello-e-del-parasole": "edicola",
 "gorizia-go--museo-della-moda-e-delle-arti-applicate": "notturna",
 "govone-cn--parco-e-giardini-del-castello": "paesaggio",
 "lacco-ameno-na--villa-arbusto-e-giardino-museo-angelo-ri": "vaso",
 "loreto-an--museo-storico-aeronautico": "altro luogo",
 "malles-venosta-bz--museo-locale-di-laudes": "torrente",
 "marino-rm--fontana-dei-quattro-mori": "luminarie",
 "milano-mi--building-gallery": "strada con auto",
 "milano-mi--fondazione-luigi-rovati-museo-d-arte": "oggetto",
 "montefiore-dell-aso-ap--polo-museale-di-san-francesco": "dipinto",
 "monteriggioni-si--mura-e-torri-del-castello": "fiori",
 "offida-ap--chiesa-dell-addolorata": "altro luogo",
 "oriolo-romano-vt--fontana-delle-picche": "mappa",
 "ormea-cn--museo-etnografico-alta-val-tanaro": "interno generico",
 "orte-vt--fontana-ipogea": "sfocata",
 "orte-vt--orte-sotterranea": "processione",
 "padova-pd--mura-veneziane": "disegno",
 "penne-pe--riserva-naturale-regionale-lago-di-penne": "interno generico",
 "petralia-sottana-pa--museo-civico-antonio-collisani": "tabella",
 "petriolo-mc--chiesa-di-santa-maria-delle-grazie": "paesaggio",
 "piano-di-sorrento-na--museo-archeologico-della-penisola-sorren": "oggetto",
 "pineto-te--spiagge-e-pineta-litoranea": "altro luogo",
 "polizzi-generosa-pa--palazzo-comunale-e-chiesa-di-san-girolam": "vaso",
 "pozzomaggiore-ss--museo-del-cavallo": "altro luogo",
 "procida-na--museo-del-mare-di-procida": "altro luogo",
 "rocca-di-papa-rm--santuario-della-madonna-del-tufo": "paesaggio",
 "san-potito-ultra-av--museo-del-lavoro": "automobile",
 "san-vito-al-tagliamento-pn--palazzo-altan-rota-e-il-suo-giardino": "tetto",
 "sant-angelo-lodigiano-lo--casa-natale-di-santa-francesca-cabrini": "statua",
 "santa-maria-maggiore-vb--casa-del-profumo-feminis-farina": "dipinto",
 "segni-rm--acropoli-chiesa-di-san-pietro-e-cisterna": "concerto",
 "siena-si--museo-d-arte-per-bambini": "lampione",
 "tivoli-rm--santuario-della-madonna-di-quintiliolo": "paesaggio",
 "valmontone-rm--convento-di-sant-angelo": "organo",
 "valmozzola-pr--monte-barigazzo-e-la-tagliata": "cartello",
 "verona-vr--museo-africano": "cartello",
 "villanova-monteleone-ss--santuario-di-nostra-signora-di-interrios": "campana",
 "villetta-barrea-aq--museo-della-transumanza": "animale"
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
