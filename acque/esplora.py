import requests, json
H={'User-Agent':'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}
def g(u,**k):
    try: r=requests.get(u,params=k.pop('params',None),headers={**H,**k},timeout=90); print('\n##',r.status_code,r.url[:200],r.headers.get('content-type'),len(r.text)); print(r.text[:2500])
    except Exception as e: print('\n## KO',u,e)
g('https://www.dati.lombardia.it/api/catalog/v1',params={'q':'architetture beni culturali','domains':'www.dati.lombardia.it','limit':8})
for ep in('https://dati.cultura.gov.it/sparql','https://dati.beniculturali.it/sparql'):
    g(ep,params={'query':'''PREFIX arco: <https://w3id.org/arco/ontology/arco/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?p (SAMPLE(?o) as ?x) (COUNT(*) as ?n) WHERE { {SELECT ?s WHERE {?s a arco:ArchitecturalOrLandscapeHeritage} LIMIT 200} ?s ?p ?o } GROUP BY ?p ORDER BY DESC(?n)''','format':'application/sparql-results+json'})
    g(ep,params={'query':'PREFIX arco: <https://w3id.org/arco/ontology/arco/> SELECT (COUNT(*) as ?n) WHERE {?s a arco:ArchitecturalOrLandscapeHeritage}','format':'application/sparql-results+json'})
g('https://www.lombardiabeniculturali.it/architetture/schede/')
g('https://www.lombardiabeniculturali.it/architetture/province/')
g('https://ipac.regione.fvg.it/')
g('https://irvv.regione.veneto.it/')
g('https://www.dati.lombardia.it/resource/kf9b-rj2t.json',params={'$limit':2})
