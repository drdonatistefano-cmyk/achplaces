"""Autore, epoca e notizie storiche delle schede scelte: dati aperti del Ministero (sparql) e pagina del catalogo; poi UNESCO e Palladio Museum per le ville."""
import requests, json, time, re
from lxml import html
S = requests.Session(); S.headers['User-Agent'] = 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'; O = {}
for k, U in json.load(open('acque/sesto.json')).items():
    for u in U:
        i = u.rsplit('/', 1)[1]; b = 'https://w3id.org/arco/resource/ArchitecturalOrLandscapeHeritage/' + i; o = {}
        q = f'SELECT DISTINCT ?p ?l ?l2 WHERE {{ <{b}> ?p ?x . OPTIONAL{{?x <http://www.w3.org/2000/01/rdf-schema#label> ?l}} OPTIONAL{{?x ?p2 ?y . ?y <http://www.w3.org/2000/01/rdf-schema#label> ?l2}} }} LIMIT 600'
        for t in range(4):
            try:
                r = S.get('https://dati.cultura.gov.it/sparql', params={'query': q, 'format': 'application/sparql-results+json'}, timeout=90); r.raise_for_status()
                for z in r.json()['results']['bindings']:
                    p = z['p']['value'].rsplit('/', 1)[1]
                    for c in ('l', 'l2'):
                        if c in z and len(z[c]['value']) > 2: o.setdefault(p, []); o[p].append(z[c]['value'][:300]) if z[c]['value'][:300] not in o[p] else 0
                break
            except Exception as e: print(k, repr(e)[:120], flush=True); time.sleep(20)
        try: r = S.get(u, timeout=60); o['pagina'] = [str(r.status_code), re.sub(r'\s+', ' ', html.fromstring(r.text).text_content())[:3000]]
        except Exception as e: o['pagina'] = [repr(e)[:100]]
        O[i] = dict(o, k=k); time.sleep(2)
    json.dump(O, open('out/sesto.json', 'w'), ensure_ascii=False, indent=1)
for u in ('https://whc.unesco.org/en/list/712/multiple=1&unique_number=846', 'https://whc.unesco.org/en/list/712/', 'https://mediateca.palladiomuseum.org/palladio/opera.php?id=15', 'https://mediateca.palladiomuseum.org/palladio/opere.php', 'https://www.villevenete.net/'):
    try:
        r = S.get(u, timeout=60); d = html.fromstring(r.content); [x.drop_tree() for x in d.xpath('//script|//style')]; O[u] = [r.status_code, re.sub(r'\s+', ' ', d.text_content())[:20000], [[a.text_content().strip()[:80], a.get('href')] for a in d.xpath('//a[@href]')][:400]]
    except Exception as e: O[u] = [repr(e)[:150]]
json.dump(O, open('out/sesto.json', 'w'), ensure_ascii=False, indent=1)
