"""Catalogo generale dei beni culturali (Ministero, dati aperti), comune per comune fra quelli senza schede. Una domanda alla volta con pausa; se il servizio non risponde si aspetta 20 minuti, mai a raffica."""
import requests, json, time
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; S = requests.Session(); S.headers.update(H); fine = time.time() + 325 * 60
PR = 'PREFIX arco: <https://w3id.org/arco/ontology/arco/> PREFIX dc: <http://purl.org/dc/elements/1.1/> '
L = json.load(open('acque/scoperti.json')); O = {}; fatti = 0; i = 0; G = 6
def salva(): json.dump({'fatti': i, 'O': O}, open('out/arco2.json', 'w'), ensure_ascii=False)
salva(); tent = 0
while i < len(L) and time.time() < fine:
    V = ' '.join(f'{json.dumps(n, ensure_ascii=False)} {json.dumps(n, ensure_ascii=False)}@it' for _, n in L[i:i + G]); t = time.time()
    q = PR + f'SELECT ?s ?c ?t ?y ?d WHERE {{ VALUES ?c {{ {V} }} ?s dc:coverage ?c ; a arco:ArchitecturalOrLandscapeHeritage ; dc:title ?t ; dc:description ?d . OPTIONAL{{?s dc:type ?y}} }} LIMIT 3000'
    try:
        r = S.get('https://dati.cultura.gov.it/sparql', params={'query': q, 'format': 'application/sparql-results+json'}, timeout=120)
        if r.status_code != 200: raise ValueError(f'{r.status_code} {r.text[:150]}')
        B = r.json()['results']['bindings']
    except Exception as e:
        tent += 1; print('KO', i, repr(e)[:160], flush=True); salva()
        if tent % 3 == 0 and 'Timeout' not in repr(e) and 'Connection' not in repr(e): i += G; continue
        time.sleep(1200 if 'Connect' in repr(e) else 120); continue
    tent = 0
    for b in B:
        x = {k: v['value'] for k, v in b.items()}
        if len(x['d']) < 150: continue
        e = O.setdefault(x['s'].rsplit('/', 1)[1], {'t': x['t'], 'c': x['c'], 'y': x.get('y', ''), 'd': ''})
        if x['d'] not in e['d']: e['d'] = (e['d'] + '\n' + x['d']).strip()[:4000]
    i += G
    if i % 60 < G: print(i, len(B), len(O), round(time.time() - t, 1), flush=True); salva()
    time.sleep(2.5)
salva()
