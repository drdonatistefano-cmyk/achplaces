"""Wikidata: tutto ciò che è acqua e natura in Italia con le coordinate (CC0)"""
import json, requests, time
C = {'sito archeologico': 'Q839954', 'nuraghe': 'Q182531', 'necropoli': 'Q200141', 'dolmen': 'Q101659', 'menhir': 'Q193475', 'tempio romano': 'Q267596', 'tempio greco': 'Q267596', 'anfiteatro romano': 'Q7362268', 'teatro romano': 'Q19757', 'villa romana': 'Q622425', 'parco archeologico': 'Q3363945', 'citta antica': 'Q15661340', 'borgo fantasma': 'Q74047', 'riserva': 'Q179049', 'area protetta': 'Q473972', 'parco': 'Q22698', 'giardino botanico': 'Q167346', 'parco regionale': 'Q1995305', 'frazione': 'Q1134686', 'borgo': 'Q22746', 'complesso rupestre': 'Q1739545', 'tomba': 'Q381885', 'terme romane': 'Q1524291', 'catacomba': 'Q186361', 'bosco': 'Q4421'}
out = {}
for n, q in C.items():
    s = f'''SELECT ?i ?l ?c ?img ?cat ?w ?sl ?adm WHERE {{ ?i wdt:P31/wdt:P279* wd:{q}; wdt:P17 wd:Q38; wdt:P625 ?c. OPTIONAL{{?i rdfs:label ?l FILTER(lang(?l)="it")}} OPTIONAL{{?i wdt:P18 ?img}} OPTIONAL{{?i wdt:P373 ?cat}} OPTIONAL{{?w schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>}} OPTIONAL{{?i wikibase:sitelinks ?sl}} OPTIONAL{{?i wdt:P131 ?a. ?a wdt:P635 ?adm}} }}'''
    for k in range(5):
        try:
            r = requests.get('https://query.wikidata.org/sparql', params={'query': s, 'format': 'json'}, headers={'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}, timeout=120)
            if r.status_code == 200: break
        except Exception as e: print(n, e)
        time.sleep(20 * (k + 1))
    else: print('KO', n); continue
    for b in r.json()['results']['bindings']:
        v = lambda x: b[x]['value'] if x in b else ''
        i = v('i').rsplit('/', 1)[1]; o, a = v('c')[6:-1].split(' ') if v('c').startswith('Point') else (0, 0); e = out.setdefault(i, {'n': v('l'), 'q': [float(a), float(o)], 'tipi': [], 'img': v('img'), 'cat': v('cat'), 'wp': v('w'), 'sl': int(v('sl') or 0), 'istat': []})
        if n not in e['tipi']: e['tipi'].append(n)
        if v('adm') and v('adm') not in e['istat']: e['istat'].append(v('adm'))
    print(n, len(out), flush=True); time.sleep(4)
json.dump(out, open('out/wikidata.json', 'w'), ensure_ascii=False)
