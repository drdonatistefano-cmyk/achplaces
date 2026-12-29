"""Lombardia Beni Culturali, architetture: comune per comune (luoghi/P.C/) e poi le schede. Una scheda: titolo, comune, punto se c'è, testo."""
import requests, json, re, time, trafilatura, concurrent.futures as F
from urllib.parse import urljoin
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; B = 'https://www.lombardiabeniculturali.it'; S = requests.Session(); S.headers.update(H)
fine = time.time() + 300 * 60; HR = re.compile(r'''<a[^>]*href=["']([^"'#]+)["'][^>]*>(.*?)</a>''', re.S)
def una(u):
    for i in range(3):
        try:
            r = S.get(u, timeout=40)
            if r.status_code == 200: return u, r.text
            if r.status_code in (403, 404): return u, ''
        except Exception: pass   # muto: si riprova
        time.sleep(5)
    return u, ''
L0 = B + '/architetture/luoghi/'; COM = {}; h = una(L0)[1]
for a, t in HR.findall(h):
    if re.fullmatch(r'\d+\.\d+/', a): COM[urljoin(L0, a)] = re.sub(r'<[^>]+>', '', t).strip()
print('comuni', len(COM), flush=True); SCH = {}; visti = set(COM); coda = list(COM); n = 0
with F.ThreadPoolExecutor(5) as E:
    while coda:
        L, coda = coda[:200], coda[200:]
        for u, h in E.map(una, L):
            n += 1
            if n < 3: print(u, [a for a, t in HR.findall(h) if 'schede' in a][:5], [a for a, t in HR.findall(h) if '?' in a][:5], flush=True)
            for a, t in HR.findall(h):
                w = urljoin(u, a); t = re.sub(r'<[^>]+>|\s+', ' ', t).strip()
                w = w.split('?')[0] if '/architetture/schede/' in w else w.replace('&amp;', '&')
                if re.search(r'/architetture/schede/[^/?]+/?$', w): SCH.setdefault(w, [t, COM[u]]); SCH[w][0] = SCH[w][0] or t
                elif w.startswith(u) and w not in visti and 'offset=' in w: visti.add(w); COM[w] = COM[u]; coda.append(w)
        print('pagine', n, 'schede', len(SCH), flush=True)
json.dump(SCH, open('out/lbc-elenco.json', 'w'), ensure_ascii=False)
V = re.compile(r'(?i)castell|palazz|\bvilla\b|torr[ei]|rocc[ah]|fort|santuar|basilic|abbazi|monaster|convent|certos|cattedral|duomo|teatr|\bponte\b|pieve|museo|orator|chiesa|battister|mulin|filand|villaggio|porta\b|mura\b|giardin|parco|monument|faro|borgo|ricett')
T = [u for u, (t, c) in SCH.items() if V.search(t)] or list(SCH); T.sort(key=lambda u: bool(re.search(r'(?i)chiesa|orator', SCH[u][0]))); O = {}; print('da leggere', len(T), flush=True)
with F.ThreadPoolExecutor(5) as E:
    for i in range(0, len(T), 200):
        if time.time() > fine: break
        for u, h in E.map(una, T[i:i + 200]):
            if not h: continue
            g = re.search(r'(4[4-6]\.\d{4,})\D{1,40}((?:8|9|1[01])\.\d{4,})', h); O[u] = SCH[u] + [[float(g[1]), float(g[2])] if g else None, (trafilatura.extract(h, favor_recall=True) or '')[:5000]]
        print(len(O), flush=True); json.dump(O, open('out/lbc.json', 'w'), ensure_ascii=False)
