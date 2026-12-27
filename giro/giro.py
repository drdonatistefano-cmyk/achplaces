"""Controllo del 27/12/2026 (Stefano 20:36): link mai controllati, pagine foto di Commons, catalogo dei biglietti, pagine di Dishes. Solo lettura."""
import json, re, sys, time, threading, collections, gzip, urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
import requests, urllib3
urllib3.disable_warnings()
L = json.load(open('giro/liste.json')); G = sys.argv[1]; S = requests.Session()
H = {'User-Agent': 'Mozilla/5.0 (compatible; AchsPlacesGuide-linkcheck/1.0; +https://achplaces.com)', 'Accept-Language': 'it,en;q=0.5'}
out = {}
def salva(): json.dump(out, open(f'esito-{G}.json', 'w'), ensure_ascii=False)
if G == 'commons':
    t = {}
    for u in L['commons']: t.setdefault(U.unquote(u.split('/wiki/', 1)[1].split('#')[0].split('?')[0]).replace('_', ' '), []).append(u)
    k = list(t)
    for i in range(0, len(k), 50):
        for g in range(6):
            r = S.post('https://commons.wikimedia.org/w/api.php', data={'action': 'query', 'format': 'json', 'formatversion': 2, 'redirects': 1, 'titles': '|'.join(k[i:i + 50]), 'prop': 'imageinfo', 'iiprop': 'size|mime|extmetadata', 'iiextmetadatafilter': 'LicenseShortName|Artist'}, headers={'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}, timeout=60)
            if r.status_code == 200 and 'query' in r.json(): break
            time.sleep(5 * (g + 1))
        q = r.json()['query']; nor = {x['to']: x['from'] for x in q.get('normalized', [])}; red = {x['to']: x['from'] for x in q.get('redirects', [])}
        for p in q['pages']:
            a = p['title']; a = red.get(a, a); a = nor.get(a, a); ii = (p.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata') or {}
            out[a] = ['manca' if p.get('missing') and not ii else 'ok', p['title'], (m.get('LicenseShortName') or {}).get('value', ''), re.sub('<[^>]+>', '', (m.get('Artist') or {}).get('value', ''))[:90], ii.get('width')]
        time.sleep(.5)
    salva()
elif G == 'cataloghi':
    def get(u):
        for k in range(4):
            try:
                r = requests.get(u, headers={'User-Agent': "AchsPlacesGuide/0.3 (https://achplaces.com; guida turistica) python-requests"}, timeout=60)
                if r.status_code == 200:
                    b = r.content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
                    return b.decode('utf-8', 'replace')
                if r.status_code in (403, 404): print(r.status_code, u); return ''
            except Exception as e: print(u, e)
            time.sleep(3 * k + 1)
        return ''
    for nome, basi, rx in (('gyg', ('https://www.getyourguide.it', 'https://www.getyourguide.com'), r'-t(\d+)/?<'), ('tq', ('https://www.tiqets.com',), r'-p(\d+)/?<')):
        coda = [x for b in basi for x in re.findall(r'(?im)^sitemap:\s*(\S+)', get(b + '/robots.txt'))]; viste = set(); vivi = set()
        while coda and len(viste) < 4000:
            u = coda.pop()
            if u in viste: continue
            viste.add(u); t = get(u); loc = re.findall(r'<loc>\s*([^<\s]+)', t)
            if '<sitemapindex' in t: coda += [x for x in loc if x not in viste]
            else: vivi |= set(re.findall(rx, t.replace(' ', '')))
        out[nome] = {'sitemap': len(viste), 'vivi': len(vivi), 'mancano': [x for x in L[nome] if x not in vivi]}; salva(); print(nome, len(viste), len(vivi), len(out[nome]['mancano']), flush=True)
    t = get('https://achdishes.com/sitemap.xml'); lo = set(re.findall(r'<loc>\s*([^<\s]+)', t))
    for x in list(lo):
        if x.endswith('.xml'): lo |= set(re.findall(r'<loc>\s*([^<\s]+)', get(x)))
    man = [x for x in L['dis'] if f'https://achdishes.com/r/{U.quote(x)}.html' not in lo]; out['dis_sitemap'] = len(lo); out['dis_non_in_sitemap'] = len(man)
    def d(x):
        try: return x, S.get(f'https://achdishes.com/r/{U.quote(x)}.html', headers=H, timeout=30).status_code
        except Exception as e: return x, str(e)[:60]
    with ThreadPoolExecutor(8) as ex: out['dis'] = {x: c for x, c in ex.map(d, L['dis']) if c != 200}
    salva()
else:
    g = int(G); h = lambda u: U.urlsplit(u).netloc; per = collections.Counter(map(h, L['http'])); car = [0] * 6; gr = {}
    for x, n in per.most_common(): j = car.index(min(car)); gr[x] = j; car[j] += n
    mie = [u for u in L['http'] if gr[h(u)] == g]; lk = collections.defaultdict(threading.Lock); ko = collections.Counter()
    def uno(u):
        with lk[h(u)]:
            if ko[h(u)] >= 4: return u, [0, '', 'sito non raggiungibile']
            for k in range(2):
                try:
                    r = S.get(u, headers=H, timeout=15, stream=True, verify=False); c, f = r.status_code, r.url; r.close(); ko[h(u)] = 0
                    if c in (429, 503) and not k: time.sleep(6); continue
                    time.sleep(.2); return u, [c, f if f != u else '', '']
                except Exception as e: er = type(e).__name__; time.sleep(1)
            ko[h(u)] += 1; return u, [0, '', er]
    with ThreadPoolExecutor(48) as ex:
        for i, (u, v) in enumerate(ex.map(uno, mie)):
            out[u] = v
    salva()
