#!/usr/bin/env python3
"""4/12/2026 dodicesima ricerca foto (Stefano 10:50: «io voglio in carboncino l'immagine del monumento reale rifatto a
carboncino… così sono tutte diverse e personalizzate»). Il carboncino si ricava dalla foto del luogo nel telefono; serve
quindi una foto vera e LIBERA (Commons) di ogni luogo che oggi ha solo la foto del comune. Una foto non libera (sito del
museo, Google) resta una copia anche rifatta a carboncino: non si usa.

Le undici ricerche precedenti cercavano per nome (Wikipedia, Commons, Wikidata) e per posizione (OpenStreetMap). Vie nuove:
 1) codice del Ministero: gli elementi di Wikidata con la proprietà «DBUnico» (trovata per nome con SPARQL) e una foto
    (P18): il luogo della guida con lo stesso codice MiC (campo mic= delle schede) prende quella foto;
 2) Wiki Loves Monuments Italia: gli elementi di Wikidata con «WLM ID» (P2186), foto (P18) e coordinate (P625): il luogo
    della guida prende la foto dell'elemento più vicino entro 150 m dalle sue coordinate (o entro 3 km dal centro del
    comune se non le ha) il cui nome ha tutte le parole distintive del luogo (stesse regole delle ricerche precedenti).
Scarti come prima (stemmi, mappe, dipinti, cartoline, svg); solo licenze libere verificate su Commons (scarica di
actions_foto9.py). Risultati in sorgenti/foto/r12/ (stesso formato di r9); nella guida solo dopo il controllo e il
«pubblica» di Stefano. Uso: python actions_foto12.py   (GitHub Actions, foto12.yml, ramo claude/foto-cerca12)"""
import json, os, re, sys, time
os.environ.setdefault('OUT_FOTO', 'sorgenti/foto/r12/')
os.environ.setdefault('CODA', 'sorgenti/foto/coda12.json')
os.environ.setdefault('RAMO', 'claude/foto-cerca12')
sys.argv = [sys.argv[0], '0']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_foto9 as F  # noqa: E402  (funzioni comuni: get, nome_ok, km, BRUTTI, scarica, salva)

SPARQL = 'https://query.wikidata.org/sparql'


def sparql(q):
    for k in range(5):
        try:
            r = F.S.get(SPARQL, params={'query': q, 'format': 'json'}, timeout=180, headers={'Accept': 'application/sparql-results+json'})
            if r.status_code == 200:
                return r.json()['results']['bindings']
            print('sparql', r.status_code, r.text[:200], flush=True)
        except Exception as e:
            print('sparql errore', e, flush=True)
        time.sleep(20 * (k + 1))
    return []


def prop_dbunico():
    b = sparql('SELECT ?p ?l WHERE { ?prop wikibase:directClaim ?p; rdfs:label ?l. FILTER(LANG(?l)="en") '
               'FILTER(CONTAINS(LCASE(?l),"dbunico")) }')
    ps = [x['p']['value'].rsplit('/', 1)[1] for x in b]
    print('proprietà DBUnico:', [(x['p']['value'].rsplit('/', 1)[1], x['l']['value']) for x in b], flush=True)
    return ps[0] if ps else None


def file_di(url):
    f = re.sub(r'^.*/Special:FilePath/', '', url)
    f = F.requests.utils.unquote(f).replace('_', ' ')
    return None if F.BRUTTI.search(f) or not re.search(r'\.(jpe?g|png|webp)$', f, re.I) else f


def tessere():
    # Italia in tessere di 1x1 gradi, per non far scadere le interrogazioni
    for la in range(36, 48):
        for lo in range(6, 19):
            yield la, lo


def elementi_wlm():
    out = []
    for la, lo in tessere():
        q = f'''SELECT ?item ?itemLabel ?img ?c WHERE {{
  SERVICE wikibase:box {{ ?item wdt:P625 ?c. bd:serviceParam wikibase:cornerSouthWest "Point({lo} {la})"^^geo:wktLiteral.
                          bd:serviceParam wikibase:cornerNorthEast "Point({lo + 1} {la + 1})"^^geo:wktLiteral. }}
  ?item wdt:P2186 ?wlm; wdt:P18 ?img.
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "it,en". }} }}'''
        for x in sparql(q):
            m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', x['c']['value'])
            f = file_di(x['img']['value'])
            if m and f:
                out.append({'q': x['item']['value'].rsplit('/', 1)[1], 'n': x.get('itemLabel', {}).get('value', ''),
                            'lat': float(m.group(2)), 'lng': float(m.group(1)), 'file': f})
        time.sleep(1)
    print('elementi WLM con foto:', len(out), flush=True)
    return out


def elementi_mic(p):
    if not p:
        return {}
    b = sparql(f'SELECT ?item ?id ?img WHERE {{ ?item wdt:{p} ?id; wdt:P18 ?img. }}')
    out = {}
    for x in b:
        f = file_di(x['img']['value'])
        if f:
            out.setdefault(x['id']['value'].strip(), (f, x['item']['value'].rsplit('/', 1)[1]))
    print('elementi con codice MiC e foto:', len(out), flush=True)
    return out


def codici(x):
    # «DBUnico.12345» nella guida; su Wikidata di solito solo il numero
    return [c for k in x.get('mic', []) for c in (k, k.split('.')[-1])]


def main():
    coda = json.load(open(os.environ['CODA']))
    cache = os.environ['OUT_FOTO'] + 'wikidata.json'   # le interrogazioni a Wikidata si fanno una volta sola
    if os.path.exists(cache):
        mic, wlm = json.load(open(cache))
    else:
        mic = elementi_mic(prop_dbunico())
        wlm = elementi_wlm()
        json.dump([mic, wlm], open(cache, 'w'), ensure_ascii=False)
    griglia = {}
    for e in wlm:
        griglia.setdefault((round(e['lat'], 1), round(e['lng'], 1)), []).append(e)

    def vicini(lat, lng):
        for a in (-0.1, 0, 0.1):
            for b in (-0.1, 0, 0.1):
                yield from griglia.get((round(lat + a, 1), round(lng + b, 1)), [])

    usati, vie = {}, {}
    for x in coda:
        if x['p'] in F.meta:
            continue
        for c in codici(x):
            if c in mic:
                x['file'], x['qid'] = mic[c]; x['via'] = 'wikidata-codice-mic'; break
        if not x.get('file'):
            lat, lng = x.get('lat'), x.get('lng')
            raggio = 0.15
            if lat is None:
                lat, lng, raggio = x.get('clat'), x.get('clng'), 3.0
            if lat is None:
                continue
            cand = sorted(((F.km(lat, lng, e['lat'], e['lng']), e['q'], e) for e in vicini(lat, lng)), key=lambda t: (t[0], t[1]))
            for d, _, e in cand:
                if d > raggio:
                    break
                if F.nome_ok(x, e['n'] + ' ' + e['file']):
                    x['file'], x['qid'] = e['file'], e['q']; x['via'] = 'wikidata-wlm'; break
        if x.get('file'):
            usati.setdefault(x['file'], []).append(x['p'])
    # un file per un solo luogo: se due luoghi prendono la stessa foto, nessuno dei due la tiene (vale la regola di integra)
    doppi = {f for f, ps in usati.items() if len(ps) > 1}
    lotto = [x for x in coda if x.get('file') and x['file'] not in doppi]
    print('abbinati', len(lotto), 'scartati perché doppi', sum(len(usati[f]) for f in doppi), flush=True)
    for i in range(0, len(lotto), 200):
        F.scarica(lotto[i:i + 200])
        for x in lotto[i:i + 200]:
            if x['p'] in F.meta:
                vie[x['via']] = vie.get(x['via'], 0) + 1
            F.provati.add(x['p'])
        F.salva(f'{i + 200} provati')
    F.salva('fine')
    print('fine', vie, len(F.meta), 'foto', flush=True)


if __name__ == '__main__':
    main()
