#!/usr/bin/env python3
"""Coordinate dei singoli luoghi per la mappa del prototipo Scorri (Stefano 3/12/2026 15:19: «vorrei vedere la distribuzione»).

Nella guida solo i 45 luoghi della città di Bologna hanno coordinate proprie: tutti gli altri stanno sul punto del comune.
Questo programma cerca le coordinate vere, solo da fonti libere (niente Google):
  1. la scorta in blocco di Xweb (OpenStreetMap e Wikidata), con la stessa regola di Xweb: nome e comune devono corrispondere;
  2. la pagina Wikipedia già collegata al luogo (sorgenti/data/wiki.json), con le coordinate della voce
     (le risposte restano in sorgenti/data/coord-wiki.json, così non si richiedono);
  3. le voci di Wikipedia con coordinate attorno al centro dei comuni con almeno 3 luoghi («geosearch»: 6 km; a griglia
     per le città con 20 luoghi o più e per Roma): si tengono solo le voci il cui nome ha una parola forte in comune con un
     luogo di quel comune (sorgenti/data/coord-vicini.json, una voce per comune: si riprende da dove si era fermato).
     Le voci Wikipedia senza coordinate proprie si chiedono a Wikidata (collegamento della voce), 150 per richiesta.
     Abbinamento: tutte le parole forti del nome della guida (o della sua parte prima della parentesi, o fra parentesi)
     stanno nel nome Wikidata, con la regola dei tipi di Xweb («Castello Estense» non è «Sala Estense»);
     oppure, al contrario, almeno due parole forti del nome Wikidata stanno nel nome della guida.
Una coordinata più lontana di 35 km dal centro del comune si scarta (omonimi).
Scrive scorri/coord.json: {id: [lat, lng, fonte]} con fonte «o» OpenStreetMap, «d» Wikidata, «w» Wikipedia.

Uso: python3 sorgenti/scorri/coordinate.py [--archivio ../ristoranti-archivio] [--senza-rete]
"""
import argparse, asyncio, json, math, sys, time, urllib.parse, urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
CACHE_WIKI = RADICE / 'sorgenti' / 'data' / 'coord-wiki.json'
CACHE_WD = RADICE / 'sorgenti' / 'data' / 'coord-vicini.json'
USCITA = RADICE / 'scorri' / 'coord.json'
MAX_KM = 35
UA = {'User-Agent': 'AchPlaces/1.0 (guida culturale; achplaces.com)', 'Accept': 'application/sparql-results+json'}


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


async def luoghi_della_guida():
    """I luoghi come li vede il prototipo (stessi dati della guida): id, nome, comune, centro del comune."""
    sys.path.insert(0, str(QUI))
    import prova_scorri_giro as P
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.route('**/*', P.dal_disco)
        await pg.goto(P.URL)
        await pg.wait_for_function('window.SCORRI&&SCORRI.V0&&SCORRI.V0()', timeout=120000)
        L = await pg.evaluate("""()=>SCORRI.G().COMUNI.flatMap(c=>c.places.map(p=>({id:p.id,nome:p.name,com:p.com,
            c:p.clat!=null?[p.clat,p.clng]:(c.lat!=null?[c.lat,c.lng]:null),own:p.lat!=null})))""")
        await b.close()
    return L


def wiki_coordinate(titoli, senza_rete=False):
    """Coordinate delle voci di it.wikipedia, 50 per richiesta; quelle già chieste restano nella cache."""
    cache = json.loads(CACHE_WIKI.read_text()) if CACHE_WIKI.exists() else {}
    manca = [t for t in dict.fromkeys(titoli) if t not in cache]
    # prima Wikidata (collegamento della voce it.wikipedia → coordinate dell'oggetto), 150 titoli per richiesta: è rapido
    if manca and not senza_rete:
        print(f'Wikidata per le voci Wikipedia: {len(manca)} titoli', flush=True)
        for i in range(0, len(manca), 150):
            gruppo = manca[i:i + 150]
            vals = ' '.join('"' + t.replace('\\', '').replace('"', '\\"') + '"@it' for t in gruppo)
            q = ('SELECT ?t ?c WHERE { VALUES ?t { ' + vals + ' } ?a schema:name ?t; schema:isPartOf <https://it.wikipedia.org/>; '
                 'schema:about ?i. ?i wdt:P625 ?c. }')
            try:
                req = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q}).encode(), headers=UA)
                d = json.loads(urllib.request.urlopen(req, timeout=90).read())
            except Exception as e:
                print('  richiesta non riuscita:', e, flush=True)
                time.sleep(5)
                continue
            trovati = {}
            for b in d['results']['bindings']:
                lo, la = b['c']['value'][6:-1].split()[:2]
                trovati.setdefault(b['t']['value'], [round(float(la), 5), round(float(lo), 5)])
            for t in gruppo:
                if t in trovati:
                    cache[t] = trovati[t]
            CACHE_WIKI.write_text(json.dumps(cache, ensure_ascii=False, sort_keys=True, indent=0))
            time.sleep(1)
        manca = [t for t in manca if t not in cache]
    if manca and not senza_rete:
        print(f'Wikipedia: {len(manca)} voci da chiedere ({math.ceil(len(manca) / 50)} richieste)')
        for i in range(0, len(manca), 50):
            gruppo = manca[i:i + 50]
            q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'redirects': 1,
                                        'prop': 'coordinates', 'colimit': 'max', 'titles': '|'.join(gruppo)})
            req = urllib.request.Request('https://it.wikipedia.org/w/api.php?' + q,
                                         headers={'User-Agent': "AchPlaces/1.0 (guida culturale; achplaces.com)"})
            try:
                d = json.loads(urllib.request.urlopen(req, timeout=30).read())
            except Exception as e:
                print('  Wikipedia:', e, '— mi fermo, il resto al prossimo giro', flush=True)
                break
            q = d.get('query', {})
            nomi = {x['from']: x['to'] for x in q.get('normalized', []) + q.get('redirects', [])}
            trovati = {}
            for pg in q.get('pages', []):
                co = (pg.get('coordinates') or [None])[0]
                trovati[pg['title']] = [co['lat'], co['lon']] if co else None
            for t in gruppo:
                x = t
                for _ in range(3):
                    x = nomi.get(x, x)
                cache[t] = trovati.get(x)
            CACHE_WIKI.write_text(json.dumps(cache, ensure_ascii=False, sort_keys=True, indent=0))
            time.sleep(0.5)
    return cache




def wikidata_comuni(L, X, senza_rete=False, minimo=3, quanti=None):
    """Per ogni comune con almeno «minimo» luoghi: oggetti Wikidata con coordinate attorno al centro, filtrati per parola."""
    import collections, concurrent.futures as cf
    cache = json.loads(CACHE_WD.read_text()) if CACHE_WD.exists() else {}
    per = collections.defaultdict(list)
    for p in L:
        if p['c'] and not p['own']:
            per[(p['com'], tuple(p['c']))].append(p)
    lavori = [(k, v) for k, v in per.items() if len(v) >= minimo and f'{k[0]}|{k[1][0]},{k[1][1]}' not in cache]
    lavori.sort(key=lambda kv: -len(kv[1]))
    if quanti:
        lavori = lavori[:quanti]
    if senza_rete or not lavori:
        return cache
    print(f'Wikipedia vicino ai comuni: {len(lavori)} comuni da chiedere', flush=True)

    def chiedi(kv):
        """Wikipedia «geosearch»: le voci con coordinate attorno al centro del comune (500 al massimo per punto).
        Per le città grandi si chiedono più punti a griglia, così non si perde niente per il tetto dei 500.
        (Wikidata SPARQL dal 3/12/2026 accetta 1 richiesta al minuto: troppo lento per 2.476 comuni.)"""
        (com, c), ps = kv
        if com == 'Roma':
            passi, gr, r = [-.06, -.03, 0, .03, .06], 0, 3000
        elif len(ps) >= 20:
            passi, r = [-.035, 0, .035], 3500
        else:
            passi, r = [0], 6000
        voci = {}
        for dy in passi:
            for dx in passi:
                q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'list': 'geosearch',
                                            'gscoord': f'{c[0] + dy}|{c[1] + dx * 1.3}', 'gsradius': r, 'gslimit': 500})
                for prova in range(5):
                    try:
                        req = urllib.request.Request('https://it.wikipedia.org/w/api.php?' + q, headers=UA)
                        d = json.loads(urllib.request.urlopen(req, timeout=40).read())
                        break
                    except Exception as e:
                        ra = int((getattr(e, 'headers', None) or {}).get('retry-after') or 0)
                        print(f'  {com}: {e} (attendo {ra or 10 * (prova + 1)} s)', flush=True)
                        time.sleep(ra or 10 * (prova + 1))
                else:
                    return kv, None
                for g in d.get('query', {}).get('geosearch', []):
                    voci[g['title']] = (g['lat'], g['lon'])
                time.sleep(1.1)

        d = {'results': {'bindings': [{'l': {'value': t}, 'c': {'value': f'Point({lo} {la})'}} for t, (la, lo) in voci.items()]}}
        parole = set()
        for p in ps:
            parole |= set(X.forti(p['nome']))
        tieni = []
        for b in d['results']['bindings']:
            lab = b['l']['value']
            if set(X.norm(lab).split()) & parole:
                lo, la = b['c']['value'][6:-1].split()
                tieni.append([lab, round(float(la), 5), round(float(lo), 5)])
        return kv, tieni

    fatti = 0
    with cf.ThreadPoolExecutor(1) as ex:
        for kv, tieni in ex.map(chiedi, lavori):
            if tieni is None:
                continue
            (com, c), _ = kv
            cache[f'{com}|{c[0]},{c[1]}'] = tieni
            fatti += 1
            if fatti % 5 == 0:
                CACHE_WD.write_text(json.dumps(cache, ensure_ascii=False, separators=(',', ':')))
                print(f'  {fatti}/{len(lavori)}', flush=True)
    CACHE_WD.write_text(json.dumps(cache, ensure_ascii=False, separators=(',', ':')))
    return cache


def varianti(nome):
    import re
    v = [nome, re.split(r'\s*[(:–—]|\s+-\s+', nome)[0]]
    v += re.findall(r'\(([^)]+)\)', nome)
    return [x for x in dict.fromkeys(v) if x.strip()]


def abbina_wd(p, voci, X):
    """Il punto Wikidata del luogo p fra le voci del suo comune (None se non c'è un abbinamento sicuro)."""
    com = X.norm(p['com'])
    avanti, indietro = [], []
    for nome in varianti(p['nome']):
        f = set(X.forti(nome))
        if not f:
            continue
        t = set(X.norm(nome).split()) & X.TIPI_LUOGO
        for lab, la, lo in voci:
            w = set(X.norm(lab).split())
            if X.norm(lab) == com:
                continue
            tx = w & X.TIPI_LUOGO
            if f <= w and not (t and tx and not (t & tx)):
                avanti.append((len(w - f), [la, lo]))
    if not avanti:
        tutte = set(X.norm(p['nome']).split())
        for lab, la, lo in voci:
            fl = set(X.forti(lab))
            if len(fl) >= 2 and fl <= tutte and X.norm(lab) != com:
                indietro.append((len(tutte - fl), [la, lo]))
    scelte = sorted(avanti) or sorted(indietro)
    return scelte[0][1] if scelte else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archivio', default=str(RADICE.parent / 'ristoranti-archivio'))
    ap.add_argument('--senza-rete', action='store_true')
    ap.add_argument('--quanti', type=int, default=None, help='al massimo tanti comuni nuovi da chiedere a Wikidata in questo giro')
    ap.add_argument('--luoghi', default=None, help='elenco dei luoghi già estratto (json), per non riaprire il prototipo')
    a = ap.parse_args()
    sys.path.insert(0, str(Path(a.archivio) / 'strumenti'))
    import xweb_scorte as X
    B = json.loads((Path(a.archivio) / 'contatti' / 'letture' / 'xweb' / 'blocco.json').read_text())

    L = json.loads(Path(a.luoghi).read_text()) if a.luoghi else asyncio.run(luoghi_della_guida())
    wiki = json.loads((RADICE / 'sorgenti' / 'data' / 'wiki.json').read_text())
    WC = wiki_coordinate([wiki[p['id']] for p in L if p['id'] in wiki], a.senza_rete)
    WD = wikidata_comuni(L, X, a.senza_rete, quanti=a.quanti)

    out, conti = {}, {'o': 0, 'd': 0, 'w': 0, 'lontani': 0, 'nessuna': 0, 'propri': 0}
    for p in L:
        if p['own']:
            conti['propri'] += 1
            continue
        cand = []
        x = X.dal_blocco(p['nome'], p['com'], B)
        if x and x.get('lat') is not None:
            cand.append(([x['lat'], x.get('lon', x.get('lng'))], 'd' if 'wikidata' in (x.get('fonte') or '').lower() else 'o'))
        t = wiki.get(p['id'])
        if t and WC.get(t):
            cand.append((WC[t], 'w'))
        if p['c']:
            voci = WD.get(f"{p['com']}|{p['c'][0]},{p['c'][1]}")
            q = abbina_wd(p, voci, X) if voci else None
            if q:
                cand.append((q, 'w'))
        scelto = None
        for q, f in cand:
            if q[1] is None:
                continue
            if p['c'] and km(q, p['c']) > MAX_KM:
                conti['lontani'] += 1
                continue
            scelto = (q, f)
            break
        if scelto:
            out[p['id']] = [round(scelto[0][0], 5), round(scelto[0][1], 5), scelto[1]]
            conti[scelto[1]] += 1
        else:
            conti['nessuna'] += 1
    USCITA.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    tot = len(L)
    print(f'luoghi {tot}: con coordinate proprie {conti["propri"]}, trovate {len(out)} '
          f'(OpenStreetMap {conti["o"]}, Wikidata {conti["d"]}, Wikipedia {conti["w"]}), '
          f'scartate perché lontane {conti["lontani"]}, ancora sul punto del comune {conti["nessuna"]}')
    print(f'{USCITA.relative_to(RADICE)}: {USCITA.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
