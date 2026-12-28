"""Sito ufficiale (Wikidata P856 o OpenStreetMap) di ogni luogo noto: si legge la pagina e, se è la radice, anche storia/visita."""
import json, re, time, requests, trafilatura, concurrent.futures as F
from urllib.parse import urljoin, urlparse
N = json.load(open('acque/noti.json')); H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)', 'Accept-Language': 'it'}
sito = {k: s for k, n, s in N}
for i in range(0, len(N), 50):
    ids = '|'.join(k for k, _, _ in N[i:i + 50])
    for z in range(4):
        try: j = requests.get('https://www.wikidata.org/w/api.php', params=dict(action='wbgetentities', ids=ids, props='claims', format='json'), headers=H, timeout=60).json()['entities']; break
        except Exception: time.sleep(6); j = {}   # muto: si riprova, poi vuoto
    for k, e in j.items():
        for c in e.get('claims', {}).get('P856', []):
            v = c['mainsnak'].get('datavalue', {}).get('value')
            if v: sito[k] = v; break
    time.sleep(.3)
NO = re.compile(r'facebook|instagram|wikipedia|tripadvisor|booking|google|youtube|twitter|blogspot|wordpress|geocities|castelliere|web\.archive', re.I)
V = [(k, n, sito[k]) for k, n, _ in N if sito[k].startswith('http') and not NO.search(sito[k])]; print('siti', len(V), flush=True)
def leggi(a):
    try: return leggi1(a)
    except Exception as e: print('KO', a[2][:80], type(e).__name__); return a[0], a[1], []
def leggi1(a):
    k, n, u = a; o = []; S = requests.Session(); S.headers.update(H)
    def una(u):
        try:
            r = S.get(u, timeout=30)
            if r.status_code == 200 and 'html' in r.headers.get('content-type', ''): return r.url, r.text
        except Exception: pass   # muto: sito che non risponde
        return None
    p = una(u)
    if not p: return k, n, o
    def tx(p): return trafilatura.extract(p[1], include_comments=False, favor_recall=True) or ''
    o.append([p[0], tx(p)[:6000]]); L = []
    for h, t in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', p[1], re.S):
        t = re.sub(r'<[^>]+>|\s+', ' ', t).strip().lower()
        try: w = urljoin(p[0], h); urlparse(w)
        except ValueError: continue   # muto: indirizzo scritto male nella pagina
        if urlparse(w).netloc == urlparse(p[0]).netloc and re.search(r'storia|il castello|il palazzo|la villa|il museo|la torre|il teatro|visita|orari|chi siamo|la chiesa|abbazia|giardin|architettura', t) and w not in L and w != p[0]: L.append(w)
    for w in L[:4]:
        q = una(w)
        if q: o.append([q[0], tx(q)[:6000]])
        time.sleep(.4)
    return k, n, o
R = []
with F.ThreadPoolExecutor(24) as E:
    for i, r in enumerate(E.map(leggi, V)):
        if r[2]: R.append(r)
        if i % 200 == 0: print(i, len(R), flush=True); json.dump(R, open('out/siti4.json', 'w'), ensure_ascii=False)
json.dump(R, open('out/siti4.json', 'w'), ensure_ascii=False); print('letti', len(R))
