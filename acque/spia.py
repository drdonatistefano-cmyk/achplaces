import requests, time
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}
PR = 'PREFIX arco: <https://w3id.org/arco/ontology/arco/> PREFIX dc: <http://purl.org/dc/elements/1.1/> '
for q in ('SELECT ?s ?t ?y ?d WHERE { ?s dc:coverage "Dorgali (NU)" ; a arco:ArchitecturalOrLandscapeHeritage ; dc:title ?t . OPTIONAL{?s dc:type ?y} ?s dc:description ?d } LIMIT 300', 'SELECT ?s ?t ?y ?d WHERE { ?s dc:coverage "Dorgali (NU)"@it ; a arco:ArchitecturalOrLandscapeHeritage ; dc:title ?t . OPTIONAL{?s dc:type ?y} ?s dc:description ?d } LIMIT 300', 'SELECT ?c (COUNT(?s) AS ?n) WHERE { VALUES ?c {"Dorgali (NU)" "Biella (BI)" "Bra (CN)" "Acri (CS)" "Asolo (TV)"} ?s dc:coverage ?c ; a arco:ArchitecturalOrLandscapeHeritage } GROUP BY ?c','SELECT ?c (COUNT(?s) AS ?n) WHERE { VALUES ?y {"castello" "palazzo" "villa"} ?s dc:type ?y ; a arco:ArchitecturalOrLandscapeHeritage ; dc:type ?c } GROUP BY ?c'):
    t = time.time(); r = requests.get('https://dati.cultura.gov.it/sparql', params={'query': PR + q, 'format': 'application/sparql-results+json'}, headers=H, timeout=200); print(r.status_code, round(time.time() - t, 1), len(r.text))
    try: B = r.json()['results']['bindings']; print(len(B), [{k: v['value'][:300] for k, v in b.items()} for b in B[:4]])
    except Exception as e: print(r.text[:300])
