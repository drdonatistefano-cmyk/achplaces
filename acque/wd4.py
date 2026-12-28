"""Wikidata: castelli, palazzi, torri e attrazioni in Italia con le coordinate (CC0)"""
import json, requests, time
C = {'castello': 'Q23413', 'fortezza': 'Q57831', 'rocca': 'Q1785071', 'torre': 'Q12518', 'torre costiera': 'Q1440300', 'palazzo': 'Q16560', 'villa': 'Q3950', 'casa torre': 'Q2055880', 'porta di citta': 'Q82117', 'mura': 'Q57346', 'ponte in pietra': 'Q12280', 'museo': 'Q33506', 'teatro': 'Q24354', 'piazza': 'Q174782', 'fontana': 'Q483453', 'monumento': 'Q4989906', 'faro': 'Q39715', 'abbazia': 'Q160742', 'monastero': 'Q44613', 'santuario': 'Q697295', 'cattedrale': 'Q2977', 'basilica': 'Q163687', 'pieve': 'Q3904442', 'eremo': 'Q1329623', 'sacro monte': 'Q1068842', 'mulino': 'Q44494', 'miniera': 'Q820477', 'archeologia industriale': 'Q1662011', 'attrazione': 'Q570116', 'belvedere': 'Q6017969', 'rovine': 'Q109607', 'acquedotto': 'Q474', 'grotta': 'Q35509', 'cascata': 'Q34038', 'lago': 'Q23397', 'giardino': 'Q1107656', 'sacrario': 'Q5003624', 'cimitero monumentale': 'Q39614'}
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
    print(n, len(out), flush=True); json.dump(out, open('out/wikidata.json', 'w'), ensure_ascii=False); time.sleep(4)
json.dump(out, open('out/wikidata.json', 'w'), ensure_ascii=False)
