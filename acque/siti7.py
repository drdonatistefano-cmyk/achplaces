"""Settimo giro: il sito ufficiale di ogni Comune, letto a fondo dove parla di frazioni, borghi, chiese, natura, storia. Si salvano le pagine (indirizzo, titolo, testo)."""
import json, re, os, time, gzip, requests, html, unicodedata
from urllib.parse import urljoin, urlparse, unquote
from concurrent.futures import ThreadPoolExecutor
import urllib.robotparser as RP
src = open('acque/leggi3.py').read(); exec(src[:src.index('def punto(')])
from lxml import html as LH
PZ = int(os.environ.get('PEZZO', 0)); D = json.load(open('acque/siti7.json'))[PZ::8]
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)', 'Accept-Language': 'it'}
pia = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
GEN = set('chiesa santuario palazzo museo civico parco lago torre castello villa ponte santa santo della delle dello degli monte piazza fontana parrocchiale madonna maria comunale centro storico naturale riserva sito casa convento monastero grotta cascata spiaggia isola'.split())
RX = re.compile(r'frazion|localit|borgh|borgat|contrad|castel|rocca|palazz|torr[ei]|mura|chies|santuar|piev|abbaz|monaster|eremo|cappell|monument|vedere|visitare|scopri|storia|storic|luogh|turism|cultur|patrimoni|architett|visit|natura|sentier|itinerar|percors|cascat|grott|lago|laghi|bosc|parco|riserva|spiagg|panoram|archeolog|necropol|nuragh|dolmen|museo|musei|mulin|ponte|territorio|tradizion|arte', re.I)
NOU = re.compile(r'\.(jpe?g|png|gif|pdf|docx?|odt|zip|xml|css|js|ics|mp4|p7m)($|\?)|/(news|notizi|event|bando|bandi|gare|albo|atti|delib|determin|servizi|modul|documenti|amministrazione|privacy|feed|tag|author|login|argomenti|novita|en|de|fr|es)(/|$|-)|facebook|twitter|whatsapp|mailto|share|stampa=|print', re.I)
fine = time.time() + 320 * 60; F = gzip.open(f'out/siti7-{PZ}.jsonl.gz', 'at', encoding='utf-8'); import threading; LK = threading.Lock(); NP = [0]
def comune(c):
    S = requests.Session(); S.headers.update(H); b = re.sub('^http:', 'https:', c['s']); t0 = time.time()
    def g(u, t=20): time.sleep(.45); return S.get(u, timeout=t)
    try: r = g(b)
    except Exception:
        try: b = b.replace('https://www.', 'https://') if '://www.' in b else b.replace('https://', 'https://www.'); r = g(b)
        except Exception: return 'muto'
    if not r.ok: return str(r.status_code)
    b = r.url; host = re.sub('^www.', '', urlparse(b).netloc); rb = RP.RobotFileParser(); sm = []
    try: z = g(urljoin(b, '/robots.txt'), 12); rb.parse(z.text.splitlines() if z.ok else []); sm = re.findall(r'(?im)^\s*sitemap:\s*(\S+)', z.text) if z.ok else []
    except Exception: rb.parse([])   # muto: senza robots
    U = {}; par = {w for n in c['l'] for w in re.findall(r'[a-z]{4,}', pia(n)) if w not in GEN and w not in pia(c['n'])}
    def link(r):
        try: d = LH.fromstring(r.content)
        except Exception: return   # muto
        for a in d.xpath('//a[@href]'):
            u = urljoin(r.url, a.get('href')).split('#')[0]; tx = re.sub(r'\s+', ' ', a.text_content()).strip()[:120]
            if re.sub('^www.', '', urlparse(u).netloc) == host and not NOU.search(u): 
                p = pia(unquote(urlparse(u).path) + ' ' + tx)
                if RX.search(p) or any(w in p for w in par): U.setdefault(u, tx)
    link(r)
    for s in (sm or [urljoin(b, '/sitemap.xml')])[:3]:
        try:
            z = g(s); t = gzip.decompress(z.content).decode('utf8', 'ignore') if z.content[:2] == b'\x1f\x8b' else z.text; k = re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', t)
            if '<sitemapindex' in t:
                for y in k[:15]:
                    try: k += re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', g(y).text)
                    except Exception: pass   # muto
            for u in k:
                u = html.unescape(u); p = pia(unquote(urlparse(u).path))
                if not NOU.search(u) and (RX.search(p) or any(w in p for w in par)): U.setdefault(u, '')
        except Exception: pass   # muto
    for p in ('/vivere-il-comune/luoghi', '/it/vivere-il-comune/luoghi', '/vivere-il-comune', '/luoghi', '/it/luoghi', '/turismo', '/it/point-of-interest', '/it-it/vivere-il-comune/cosa-vedere', '/it-it/vivere-il-comune/storia', '/storia', '/frazioni', '/?s=frazione', '/?s=chiesa'):
        try:
            z = g(urljoin(b, p), 15)
            if z.ok and 'html' in z.headers.get('content-type', ''): link(z)
        except Exception: pass   # muto
    def peso(u):
        x = pia(unquote(urlparse(u).path) + ' ' + U[u]); return -(3 * min(3, sum(w in x for w in par)) + 2 * ('frazion' in x or 'luogh' in x or 'vedere' in x or 'borgh' in x) + ('stori' in x or 'monument' in x or 'sentier' in x or 'natur' in x)), len(u)
    n = 0; coda = sorted(U, key=peso); visti = set(); tit = set()
    while coda and n < 45 and time.time() < fine and time.time() - t0 < 900:
        u = coda.pop(0)
        if u in visti or not rb.can_fetch(H['User-Agent'], u): continue
        visti.add(u); n += 1
        try: r = g(u)
        except Exception: continue   # muto
        if r.status_code in (403, 429, 503): break
        if not r.ok or 'html' not in r.headers.get('content-type', '') or not r.url.startswith('https'): continue
        pr = len(U); link(r)
        if len(U) > pr and n < 25: coda = sorted((x for x in U if x not in visti), key=peso)
        try: d = LH.fromstring(r.content); ti = (d.findtext('.//title') or '').strip()[:160]; h1 = ' '.join(x.text_content().strip() for x in d.xpath('//h1')[:1])[:120]; t = testo(d)
        except Exception: continue   # muto
        if len(t) < 350 or (ti, t[:200]) in tit: continue
        tit.add((ti, t[:200]))
        with LK: F.write(json.dumps({'u': r.url, 't': h1 or ti, 'x': t[:9000], 'i': c['i'], 'c': c['n']}, ensure_ascii=False) + '\n'); NP[0] += 1
    return 'ok'
ST = {}
def sic(c):
    if time.time() > fine: return c['i'], 'tempo'
    try: return c['i'], comune(c)
    except Exception as e: return c['i'], type(e).__name__
with ThreadPoolExecutor(28) as E:
    for n, (i, s) in enumerate(E.map(sic, D)):
        ST[i] = s
        if n % 25 == 0: print(n, len(D), NP[0], flush=True); json.dump(ST, open(f'out/stato-{PZ}.json', 'w'))
F.close(); json.dump(ST, open(f'out/stato-{PZ}.json', 'w')); print('fine', len(D), NP[0])
