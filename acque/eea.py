"""Agenzia europea dell'ambiente: acque di balneazione, stato di qualità per stagione (riuso libero citando la fonte)"""
import requests, re, zipfile, io, json, os
S = requests.Session(); S.headers['User-Agent'] = 'AchsPlacesGuide/1.0 (https://achplaces.com)'
B = 'https://sdi.eea.europa.eu/webdav/datastore/public/'; ok = None
def el(u):
    r = S.get(u, timeout=60); print(r.status_code, u); return re.findall(r'href="([^"]+)"', r.text) if r.ok else []
cand = [f'eea_t_bathing-water-status_p_1990-{y}_v01_r0{k}' for y in (2025, 2024) for k in (1, 0)]
for c in cand:
    L = el(B + c + '/')
    f = [x for x in L if re.search(r'\.(xlsx|zip|csv)$', x)] + [y for x in L if x.rstrip('/').split('/')[-1] in ('XLS', 'XLSX', 'CSV', 'data', 'ACCDB') for y in el(requests.compat.urljoin(B + c + '/', x)) if re.search(r'\.(xlsx|zip|csv)$', y)]
    if f: ok = requests.compat.urljoin(B + c + '/', f[0]); break
if not ok:
    for i in ('30e5d599-6bc1-408d-9e65-a10e433b81ef', 'c3858959-90da-4c1b-b9ca-492db0e514df'):
        r = S.get(f'https://sdi.eea.europa.eu/catalogue/srv/api/records/{i}/formatters/xml', timeout=60); print(r.status_code, sorted(set(re.findall(r'https?://[^<"\s]+', r.text)))[:40])
if not ok:
    q = "SELECT * FROM [WISE_BWD].[latest].[assessment_BathingWaterStatus] WHERE countryCode='IT'"
    for p in range(1, 200):
        r = S.get('https://discodata.eea.europa.eu/sql', params={'query': q, 'p': p, 'nrOfHits': 2000}, timeout=120); j = r.json() if r.ok else {}; x = j.get('results') or []; print('disco', p, r.status_code, len(x), str(j)[:300] if not x else '')
        if not x: break
        json.dump(x, open(f'out/eea-{p}.json', 'w'), ensure_ascii=False)
        if len(x) < 2000: break
else:
    b = S.get(ok, timeout=600).content; print(ok, len(b))
    import openpyxl, csv
    if ok.endswith('.zip'):
        z = zipfile.ZipFile(io.BytesIO(b)); n = [x for x in z.namelist() if x.lower().endswith(('.xlsx', '.csv'))]; print(z.namelist()[:20]); b = z.read(n[0]); ok = n[0]
    if ok.endswith('.xlsx'):
        w = openpyxl.load_workbook(io.BytesIO(b), read_only=True); 
        for s in w.worksheets:
            it = s.iter_rows(values_only=True); h = next(it); L = [r for r in it if 'IT' in r[:4] or 'Italy' in r[:4]]; print(s.title, h, len(L)); json.dump([h] + L, open(f'out/eea-{re.sub("[^a-zA-Z0-9]", "", s.title)}.json', 'w'), ensure_ascii=False, default=str)
