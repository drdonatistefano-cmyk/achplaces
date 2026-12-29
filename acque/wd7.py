"""Wikidata (CC0): frazioni, borghi abbandonati, siti archeologici, angoli di natura: nome, punto, comune, foto, voce, categoria."""
import json, requests, time, os
C = {'frazione': 'Q1134686', 'borgata': 'Q5084', 'villaggio': 'Q532', 'borgo abbandonato': 'Q350895', 'citta fantasma': 'Q74047', 'sito archeologico': 'Q839954', 'nuraghe': 'Q202390', 'dolmen': 'Q101659', 'menhir': 'Q193475', 'necropoli': 'Q200141', 'tomba dei giganti': 'Q1126477', 'domus de janas': 'Q1236923', 'villa romana': 'Q2087181', 'tempio': 'Q44539', 'anfiteatro': 'Q7362268', 'gola': 'Q150784', 'forra': 'Q133056', 'cascata': 'Q34038', 'arco naturale': 'Q199403', 'formazione rocciosa': 'Q1200524', 'spiaggia': 'Q40080', 'riserva': 'Q179049', 'area protetta': 'Q473972', 'albero monumentale': 'Q811534', 'sorgente': 'Q124714', 'terme': 'Q177380', 'sentiero': 'Q628179', 'isola': 'Q23442', 'passo': 'Q133056', 'vulcano': 'Q8072', 'eremo': 'Q917182', 'chiesa rupestre': 'Q2087181', 'mulino ad acqua': 'Q185187', 'ghiacciaia': 'Q1530022', 'casa museo': 'Q2087181', 'ecomuseo': 'Q1311064', 'borgo': 'Q3957', 'centro storico': 'Q676050', 'ponte romano': 'Q15709854', 'acquedotto romano': 'Q18552642', 'monumento naturale': 'Q23790', 'lago': 'Q23397', 'grotta': 'Q35509', 'belvedere': 'Q6017969', 'faro': 'Q39715', 'orto botanico': 'Q167346', 'giardino': 'Q1107656', 'parco': 'Q22698', 'baia': 'Q39594', 'capo': 'Q185113'}
os.makedirs('out', exist_ok=True); out = {}; visti = set()
for n, q in C.items():
    if q in visti: continue
    visti.add(q)
    for img in ('?i wdt:P18 ?img.', '?i wdt:P373 ?cat. FILTER NOT EXISTS{?i wdt:P18 ?x}'):
        s = f'''SELECT ?i ?l ?c ?img ?cat ?w ?sl ?ist ?u WHERE {{ ?i wdt:P17 wd:Q38; wdt:P31/wdt:P279* wd:{q}; wdt:P625 ?c. {img} OPTIONAL{{?i rdfs:label ?l FILTER(lang(?l)="it")}} OPTIONAL{{?i wdt:P373 ?cat}} OPTIONAL{{?w schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>}} OPTIONAL{{?i wikibase:sitelinks ?sl}} OPTIONAL{{?i wdt:P131 ?a. ?a wdt:P635 ?ist}} OPTIONAL{{?i wdt:P856 ?u}} }}'''
        for k in range(4):
            try:
                r = requests.get('https://query.wikidata.org/sparql', params={'query': s, 'format': 'json'}, headers={'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}, timeout=120)
                if r.ok: break
                print(n, r.status_code, flush=True)
            except Exception as e: print(n, repr(e)[:90], flush=True)
            time.sleep(20 * (k + 1))
        else: print('KO', n); continue
        for b in r.json()['results']['bindings']:
            v = lambda x: b[x]['value'] if x in b else ''
            if not v('l') or not v('c').startswith('Point'): continue
            i = v('i').rsplit('/', 1)[1]; o, a = v('c')[6:-1].split(' '); e = out.setdefault(i, {'n': v('l'), 'q': [float(a), float(o)], 'tipi': [], 'img': v('img'), 'cat': v('cat'), 'wp': v('w'), 'sl': int(v('sl') or 0), 'istat': [], 'u': v('u')})
            if n not in e['tipi']: e['tipi'].append(n)
            if v('ist') and v('ist') not in e['istat']: e['istat'].append(v('ist'))
        time.sleep(3)
    print(n, len(out), flush=True); json.dump(out, open('out/wd7.json', 'w'), ensure_ascii=False)
