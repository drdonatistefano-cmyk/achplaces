import json, requests, concurrent.futures as F, collections, time, random
from urllib.parse import urlparse
U = json.load(open('acque/link.json')); H = collections.defaultdict(list)
for u in U: H[urlparse(u).netloc].append(u)
def host(L):
    S = requests.Session(); S.headers.update({'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; controllo link)', 'Accept-Language': 'it'}); o = []
    for u in L:
        for k in range(2):
            try: r = S.get(u, timeout=35, stream=True); s = [r.status_code, r.url, r.headers.get('content-type', '')[:40]]; r.close()
            except Exception as e: s = [type(e).__name__, '', '']
            if s[0] in (200, 404, 410, 403): break
            time.sleep(6)
        o.append([u] + s); time.sleep(.5)
    return o
with F.ThreadPoolExecutor(30) as E: R = [x for o in E.map(host, H.values()) for x in o]
json.dump(R, open('out/link-esiti.json', 'w'), ensure_ascii=False); print(collections.Counter(str(x[1]) for x in R))
