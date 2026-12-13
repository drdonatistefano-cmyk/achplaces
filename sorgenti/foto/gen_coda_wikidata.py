#!/usr/bin/env python3
"""13/12/2026 (Stefano 18:02 «cerca altre foto, che siamo molto indietro»): coda della ventesima ricerca foto (fonte «wikidata»).
Per i luoghi che hanno ancora solo la foto del comune (o nessuna) chiede a Wikidata, 40 comuni per domanda (codice ISTAT, P635),
gli elementi del comune (P131, anche di una frazione) con una foto (P18), e abbina per nome: nome uguale, o parole distintive
in comune per almeno il 60%, o nome di Wikidata di almeno due parole tutto contenuto nel nostro; se tutti e due hanno le
coordinate, entro 1,5 km. Mai il comune stesso, mai una foto per due luoghi. Wikidata risponde anche dalla chat.
Scrive sorgenti/foto/coda-wd-candidate.json (da guardare a vista prima dell'uso). Uso, dalla radice del sito, con dati e coord:
python3 sorgenti/foto/gen_coda_wikidata.py   Prova: prova_wikidata.py"""
import collections, json, math, re, sys, time, unicodedata, urllib.parse
STOP = set('di del della dei degli delle il lo la i gli le e ed a al alla in da con per su san santa santo s ss chiesa parrocchiale'.split())


def norm(t):
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', t.replace("'", ' ')).strip()


def parole(t):
    return {w for w in norm(t).split() if w not in STOP}


def somiglia(nostro, wd, comune):
    """0 se non è lo stesso luogo; altrimenti un punteggio (1 = nome uguale)."""
    a, b = parole(nostro), parole(wd)
    if not a or not b or norm(wd) == norm(comune) or not (a & b): return 0
    if norm(nostro) == norm(wd): return 1.0
    j = len(a & b) / len(a | b)
    if j >= 0.6: return round(j, 2)
    return 0.59 if len(b) >= 2 and b <= a else 0


def km(a, b, c, d):
    p = math.radians
    return 2 * 6371 * math.asin(math.sqrt(math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2))


Q = '''SELECT ?istat ?it ?lab ?img ?coord WHERE { VALUES ?istat { %s } ?com wdt:P635 ?istat .
 { ?it wdt:P131 ?com } UNION { ?it wdt:P131/wdt:P131 ?com } ?it wdt:P18 ?img . OPTIONAL { ?it wdt:P625 ?coord }
 ?it rdfs:label ?lab . FILTER(lang(?lab)="it") }'''


def main():
    import requests
    sys.path.insert(0, 'sorgenti')
    from leggi_dati import righe
    m = json.load(open('manifest.json')); r = righe(json.load(open(m['dati']))); fotom = json.load(open(m['fotom']))
    coord = json.load(open('sorgenti/data/coord-luoghi.json'))
    sl = lambda s: re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:40].rstrip('-')
    coda = []
    for c in r['c']:
        for a in c['places']:
            p = c['slug'] + '--' + (a[0] if a[0] else sl(a[1])); v = fotom.get(p)
            if v and len(v.split(' ')) < 2: continue                     # ha già una foto propria
            coda.append({'p': p, 'n': a[1], 'com': c['name'], 'istat': c.get('istat', ''), 'xy': coord.get(p)})
    S = requests.Session(); S.headers['User-Agent'] = 'AchsPlacesGuide/0.2 (https://achplaces.com; guida turistica non commerciale)'
    wd = collections.defaultdict(list); ist = sorted({x['istat'] for x in coda if x['istat']})
    for i in range(0, len(ist), 40):
        for k in range(4):
            rr = S.get('https://query.wikidata.org/sparql', timeout=90, params={'format': 'json', 'query': Q % ' '.join('"%s"' % s for s in ist[i:i + 40])})
            if rr.status_code == 200: break
            time.sleep(10 * (k + 1))
        else: print('comuni saltati:', ist[i:i + 40]); continue
        for b in rr.json()['results']['bindings']:
            wd[b['istat']['value']].append((b['it']['value'].rsplit('/', 1)[1], b['lab']['value'],
                                            urllib.parse.unquote(b['img']['value'].rsplit('/', 1)[1]).replace('_', ' '), b.get('coord', {}).get('value', '')))
        time.sleep(1)
    out = []
    for x in coda:
        best = None
        for q, lab, img, co in wd.get(x['istat'], []):
            sc = somiglia(x['n'], lab, x['com'])
            if not sc: continue
            d = None; mm = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', co)
            if mm and x['xy']: d = km(x['xy'][0], x['xy'][1], float(mm.group(2)), float(mm.group(1)))
            if d is not None and d > 1.5: continue
            if best is None or (sc, -(d or 0.8)) > best[0]: best = ((sc, -(d or 0.8)), q, lab, img, d)
        if best: out.append({'p': x['p'], 'n': x['n'], 'com': x['com'], 'q': best[1], 'lab': best[2], 'file': best[3], 'sc': best[0][0],
                             'km': None if best[4] is None else round(best[4], 2)})
    uso = collections.Counter(o['file'] for o in out); out = [o for o in out if uso[o['file']] == 1]
    json.dump(out, open('sorgenti/foto/coda-wd-candidate.json', 'w'), ensure_ascii=False, indent=0)
    print(len(coda), 'luoghi senza foto propria;', len(out), 'candidate da guardare a vista')


if __name__ == '__main__':
    main()
