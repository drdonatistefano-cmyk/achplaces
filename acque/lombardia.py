"""Regione Lombardia: dati aperti «Bella Lombardia» e catalogo delle architetture di Lombardia Beni Culturali (pagine pubbliche, una alla volta per filo)."""
import requests, json, re, time, trafilatura, concurrent.futures as F
from urllib.parse import urljoin
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; B = 'https://www.lombardiabeniculturali.it'
D = []
for o in range(0, 3000, 1000): D += requests.get('https://www.dati.lombardia.it/resource/4mr7-hfsh.json', params={'$limit': 1000, '$offset': o, '$order': ':id'}, headers=H, timeout=90).json()
json.dump(D, open('out/bella.json', 'w'), ensure_ascii=False); print('bella', len(D), flush=True)
fine = time.time() + 300 * 60; visti = {B + '/architetture/'}; coda = [B + '/architetture/']; O = {}; S = requests.Session(); S.headers.update(H)
def una(u):
    for i in range(3):
        try:
            r = S.get(u, timeout=40)
            if r.status_code == 200: return u, r.text
            if r.status_code in (403, 404): return u, ''
        except Exception: pass   # muto: si riprova
        time.sleep(5)
    return u, ''
with F.ThreadPoolExecutor(5) as E:
    while coda and time.time() < fine:
        L, coda = coda[:200], coda[200:]
        for u, h in E.map(una, L):
            if not h: continue
            if re.search(r'/architetture/schede/[^/?]+/?$', u):
                g = re.search(r'(?:lat|LatLng\()\D{0,12}(4[4-6]\.\d{4,})\D{1,20}(\d{1,2}\.\d{4,})', h); O[u] = [re.sub(r'\s+', ' ', (re.search(r'<title>(.*?)</title>', h, re.S) or [0, ''])[1]).strip(), [float(g[1]), float(g[2])] if g else None, (trafilatura.extract(h, favor_recall=True) or '')[:5000]]
            for a in re.findall(r'href="([^"#]+)"', h):
                w = urljoin(u, a)
                if w.startswith(B + '/architetture/') and w not in visti and not re.search(r'\.(jpg|pdf|png)|fototeca|immagini|stampa|/autori/|ricerca', w): visti.add(w); (coda.insert(0, w) if '/schede/' not in w else coda.append(w))
        print(len(O), len(coda), len(visti), flush=True); json.dump(O, open('out/lbc.json', 'w'), ensure_ascii=False)
