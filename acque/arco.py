"""Catalogo generale dei beni culturali (ArCo, Ministero della Cultura, dati aperti): nome, tipo, comune, descrizione, epoca, punto dei beni architettonici. uso: arco.py K/N"""
import requests, json, time, sys, collections
k, n = map(int, sys.argv[1].split('/')); H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; S = requests.Session(); S.headers.update(H)
PR = 'PREFIX arco: <https://w3id.org/arco/ontology/arco/> PREFIX dc: <http://purl.org/dc/elements/1.1/> PREFIX core: <https://w3id.org/arco/ontology/core/> PREFIX clv: <https://w3id.org/italia/onto/CLV/> '
def sp(q):
    for i in range(6):
        try:
            r = S.get('https://dati.cultura.gov.it/sparql', params={'query': PR + q, 'format': 'application/sparql-results+json'}, timeout=200)
            if r.status_code == 200: return [{a: v['value'] for a, v in b.items()} for b in r.json()['results']['bindings']]
        except Exception: pass   # muto: si riprova con attesa
        time.sleep(15 * (i + 1))
    print('KO', q[:120], flush=True); return None
P = 1000; O = {}; TOT = 105000
for z, off in enumerate(range(k * P, TOT, n * P)):
    sub = f'{{SELECT ?s WHERE {{?s a arco:ArchitecturalOrLandscapeHeritage}} ORDER BY ?s LIMIT {P} OFFSET {off}}}'
    a = sp(f'SELECT ?s ?t ?c ?d ?y ?da WHERE {{ {sub} OPTIONAL{{?s dc:title ?t}} OPTIONAL{{?s dc:coverage ?c}} OPTIONAL{{?s dc:type ?y}} OPTIONAL{{?s dc:date ?da}} ?s dc:description ?d }}')
    if a is None:
        sub = f'{{SELECT ?s WHERE {{?s a arco:ArchitecturalOrLandscapeHeritage}} LIMIT {P} OFFSET {off}}}'; a = sp(f'SELECT ?s ?t ?c ?d ?y ?da WHERE {{ {sub} OPTIONAL{{?s dc:title ?t}} OPTIONAL{{?s dc:coverage ?c}} OPTIONAL{{?s dc:type ?y}} OPTIONAL{{?s dc:date ?da}} ?s dc:description ?d }}') or []
    for x in a:
        if len(x['d']) < 200: continue
        i = x['s'].rsplit('/', 1)[1]; e = O.setdefault(i, {'t': x.get('t', ''), 'c': x.get('c', ''), 'y': x.get('y', ''), 'da': x.get('da', ''), 'd': ''})
        if x['d'] not in e['d']: e['d'] = (e['d'] + '\n' + x['d']).strip()[:4000]
    print(z, off, len(a), len(O), flush=True); json.dump(O, open(f'out/arco{k}.json', 'w'), ensure_ascii=False); time.sleep(1)
