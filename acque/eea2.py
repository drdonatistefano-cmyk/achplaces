import requests, json, time, gzip
S = requests.Session(); S.headers['User-Agent'] = 'AchsPlacesGuide/1.0 (https://achplaces.com)'
def prova(u, **k):
    try: r = S.get(u, timeout=90, **k); print(r.status_code, u, len(r.content), r.text[:400].replace('\n', ' '), flush=True); return r
    except Exception as e: print(type(e).__name__, u, flush=True)
for b in ('https://water.discomap.eea.europa.eu/arcgis/rest/services/BathingWater?f=json', 'https://water.discomap.eea.europa.eu/arcgis/rest/services?f=json', 'https://www.portaleacque.salute.gov.it/', 'https://www.portaleacque.salute.gov.it/PortaleAcquePubblico/', 'https://www.dati.gov.it/opendata/api/3/action/package_search?q=balneazione&rows=100', 'https://data.europa.eu/api/hub/search/search?q=bathing%20water%20italy&limit=20', 'https://discodata.eea.europa.eu/'): prova(b)
Q = "SELECT %s FROM [WISE_BWD].[latest].[assessment_BathingWaterStatus] WHERE countryCode='IT'%s"
for g in range(7):
    r = prova('https://discodata.eea.europa.eu/sql', params={'query': Q % ('TOP 5 *', ''), 'p': 1, 'nrOfHits': 5})
    if r is not None and r.ok and '"results":[{' in r.text.replace(' ', ''):
        T = []
        for p in range(1, 60):
            x = (S.get('https://discodata.eea.europa.eu/sql', params={'query': Q % ('*', ' AND season>=2023'), 'p': p, 'nrOfHits': 5000}, timeout=180).json() or {}).get('results') or []; T += x; print(p, len(x), flush=True)
            if len(x) < 5000: break
        gzip.open('out/_eea.json.gz', 'wt').write(json.dumps(T, ensure_ascii=False)); break
    time.sleep(600)
