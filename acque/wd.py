"""Wikidata: tutto ciò che è acqua e natura in Italia con le coordinate (CC0)"""
import json, requests, time
C = {'spiaggia': 'Q40080', 'baia': 'Q39594', 'cala': 'Q204894', 'lago': 'Q23397', 'cascata': 'Q34038', 'riserva': 'Q179049', 'area protetta': 'Q473972', 'area marina protetta': 'Q2542546', 'zona umida': 'Q170321', 'laguna': 'Q187223', 'grotta marina': 'Q1435994', 'capo': 'Q185113', 'isola': 'Q23442', 'gola': 'Q150784', 'faraglione': 'Q212057', 'sorgente': 'Q124714', 'sorgente calda': 'Q177380', 'falesia': 'Q107679', 'duna': 'Q25391', 'stagno': 'Q3253281', 'fiordo': 'Q45776', 'oasi': 'Q43742', 'torrente': 'Q47521', 'fiume': 'Q4022', 'parco nazionale': 'Q46169', 'parco naturale': 'Q1995305', 'scogliera': 'Q184358'}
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
