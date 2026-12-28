import requests, json
H={'User-Agent':'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}
def sp(q):
    r=requests.get('https://dati.cultura.gov.it/sparql',params={'query':'PREFIX arco: <https://w3id.org/arco/ontology/arco/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX dc: <http://purl.org/dc/elements/1.1/> PREFIX core: <https://w3id.org/arco/ontology/core/> PREFIX clv: <https://w3id.org/italia/onto/CLV/> PREFIX loc: <https://w3id.org/arco/ontology/location/> '+q,'format':'application/sparql-results+json'},headers=H,timeout=170)
    try: return [{k:v['value'] for k,v in b.items()} for b in r.json()['results']['bindings']]
    except Exception: return r.status_code,r.text[:400]
r=sp('SELECT ?p (SAMPLE(?o) as ?x) (COUNT(*) as ?n) WHERE { {SELECT ?s WHERE {?s a arco:ArchitecturalOrLandscapeHeritage} LIMIT 400 OFFSET 30000} ?s ?p ?o } GROUP BY ?p ORDER BY DESC(?n)')
for x in r if isinstance(r,list) else [r]: print(x['n'],x['p'].rsplit('/',2)[-2:],x['x'][:160]) if isinstance(x,dict) else print(x)
print(sp('SELECT (COUNT(DISTINCT ?s) as ?n) WHERE {?s a arco:ArchitecturalOrLandscapeHeritage ; core:description ?d FILTER(strlen(str(?d))>300)}'))
print(sp('SELECT (COUNT(DISTINCT ?s) as ?n) WHERE {?s a arco:ArchitecturalOrLandscapeHeritage ; arco:historicalInformation ?d}'))
s=sp('SELECT ?s WHERE {?s a arco:ArchitecturalOrLandscapeHeritage ; core:description ?d FILTER(strlen(str(?d))>500)} LIMIT 3 ')
for z in s if isinstance(s,list) else []: 
    print('\n===',z); 
    for x in sp(f"SELECT ?p ?o WHERE {{<{z['s']}> ?p ?o}}"): print(x['p'].rsplit('/',1)[-1],'|',x['o'][:300])
m=requests.get('https://www.dati.lombardia.it/api/views/4mr7-hfsh.json',headers=H,timeout=60).json(); print(m.get('name'),[c['fieldName'] for c in m.get('columns',[])])
print(requests.get('https://www.dati.lombardia.it/resource/4mr7-hfsh.json',params={'$select':'count(*)'},headers=H).text)
print(requests.get('https://www.dati.lombardia.it/resource/4mr7-hfsh.json',params={'$limit':3,'$offset':5000},headers=H).text[:6000])
print(requests.get('https://www.dati.lombardia.it/resource/4mr7-hfsh.json',params={'$select':'categoria,tipologia,count(*)','$group':'categoria,tipologia','$order':'count(*) desc','$limit':60},headers=H).text[:4000])
