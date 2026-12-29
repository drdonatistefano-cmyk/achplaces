"""Castelli, rocche, palazzi, torri: il sito ufficiale del Comune, le pagine che ne parlano (mappa del sito, pagina iniziale, elenco dei luoghi, ricerca interna)."""
import json, re, os, time, gzip, requests, html, unicodedata
from urllib.parse import urljoin, urlparse, unquote, quote_plus
from concurrent.futures import ThreadPoolExecutor
import urllib.robotparser as RP
src = open('acque/leggi3.py').read(); exec(src[:src.index('def punto(')])
from lxml import html as LH
PZ = int(os.environ.get('PEZZO', 0)); D = json.load(open('acque/castelli-comuni.json'))[PZ::6]
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)', 'Accept-Language': 'it'}
pia = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
GEN = 'castello castel rocca torre palazzo fortezza forte porta mura della delle degli dello dell nella sulla ruderi villa casa comunale ducale baronale'.split()
RX = re.compile(r'castel|rocca|fortezz|palazz|torr[ei]|mura|monument|da-vedere|cosa-vedere|storia|luogh|turism|cultura|patrimonio|architettur|visit', re.I)
FORTE = re.compile(r'castel|rocca|fortezz|palazz|torr[ei]|/forte|mura', re.I)
NOU = re.compile(r'\.(jpe?g|png|gif|pdf|docx?|zip|xml|css|js|ics|mp4)($|\?)|/(news|notizi|event|bando|bandi|gare|albo|atti|delib|determin|servizi|modul|documenti|amministrazione-trasp|privacy|feed|tag|author|login|en|de|fr)(/|$)|facebook|twitter|whatsapp|mailto|share', re.I)
def par(n, com): return {w for w in re.findall(r'[a-z]{4,}', pia(n)) if w not in GEN and w not in pia(com)}
fine = time.time() + 170 * 60
def comune(c):
    S = requests.Session(); S.headers.update(H); b = c['s']; b = re.sub('^http:', 'https:', b); t0 = time.time(); O = {}
    def g(u, t=20):
        time.sleep(.5); return S.get(u, timeout=t)
    try: r = g(b)
    except Exception:
        try: b = b.replace('https://www.', 'https://') if '://www.' in b else b.replace('https://', 'https://www.'); r = g(b)
        except Exception: return c['i'], 'muto', O
    if not r.ok: return c['i'], str(r.status_code), O
    b = r.url; host = re.sub('^www.', '', urlparse(b).netloc); rb = RP.RobotFileParser(); sm = []
    try: z = g(urljoin(b, '/robots.txt'), 12); rb.parse(z.text.splitlines() if z.ok else []); sm = re.findall(r'(?im)^\s*sitemap:\s*(\S+)', z.text) if z.ok else []
    except Exception: rb.parse([])   # muto: senza robots
    U = {}
    def link(r):
        try: d = LH.fromstring(r.content)
        except Exception: return
        for a in d.xpath('//a[@href]'):
            u = urljoin(r.url, a.get('href')).split('#')[0]; tx = re.sub(r'\s+', ' ', a.text_content()).strip()[:120]
            if re.sub('^www.', '', urlparse(u).netloc) == host and not NOU.search(u) and (RX.search(unquote(urlparse(u).path)) or RX.search(tx)): U.setdefault(u, tx)
    link(r)
    for s in (sm or [urljoin(b, '/sitemap.xml')])[:3]:
        try:
            z = g(s); t = gzip.decompress(z.content).decode('utf8', 'ignore') if z.content[:2] == b'\x1f\x8b' else z.text; k = re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', t)
            if '<sitemapindex' in t:
                for y in k[:12]:
                    try: k += re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', g(y).text)
                    except Exception: pass   # muto
            for u in k:
                u = html.unescape(u)
                if not NOU.search(u) and RX.search(unquote(urlparse(u).path)): U.setdefault(u, '')
        except Exception: pass   # muto
    for p in ('/vivere-il-comune/luoghi', '/it/vivere-il-comune/luoghi', '/vivere-il-comune', '/luoghi', '/it/luoghi', '/turismo', '/it/point-of-interest'):
        try:
            z = g(urljoin(b, p), 15)
            if z.ok and 'html' in z.headers.get('content-type', ''): link(z)
        except Exception: pass   # muto
    tipi = {z[2] for z in c['l']}; q = 'castello' if tipi & {'castello', 'rocca', 'fortezza'} else 'palazzo' if 'palazzo' in tipi else 'torre'
    for p in (f'/?s={q}', f'/it/ricerca?q={q}', f'/ricerca?searchtext={q}'):
        try:
            z = g(urljoin(b, p), 15)
            if z.ok: link(z)
        except Exception: pass   # muto
    nomi = [(z[0], par(z[1], c['n']), z[1], z[2]) for z in c['l']]; tutte = set().union(*[n[1] for n in nomi]) if nomi else set()
    def peso(u):
        x = pia(unquote(urlparse(u).path) + ' ' + U[u]); return -(3 * sum(w in x for w in tutte) + 2 * bool(FORTE.search(x)) + ('luogh' in x or 'monument' in x or 'vedere' in x)), len(u)
    n = 0
    coda = sorted(U, key=peso); visti = set()
    while coda and n < 16 and time.time() < fine and time.time() - t0 < 420:
        u = coda.pop(0)
        if u in visti or not rb.can_fetch(H['User-Agent'], u): continue
        visti.add(u); n += 1
        try: r = g(u)
        except Exception: continue   # muto
        if not r.ok or 'html' not in r.headers.get('content-type', '') or not r.url.startswith('https'): continue
        pr = len(U); link(r)
        if len(U) > pr and n < 6: coda = sorted((x for x in U if x not in visti), key=peso)
        try: d = LH.fromstring(r.content); ti = (d.findtext('.//title') or '').strip()[:140]; t = testo(d)
        except Exception: continue   # muto
        low = pia(ti + ' ' + t)
        if len(t) < 300: continue
        for wd, w, nome, tipo in nomi:
            pt = {'castello': r'castell|rocca|fort', 'rocca': 'rocca|castell', 'fortezza': 'fort', 'palazzo': 'palazz', 'torre': r'\btorr'}.get(tipo, 'mura|porta')
            k = [low.find(z) for z in w if z in low] if w else ([m.start()] if (m := re.search(pt, pia(ti))) or (m := re.search(pt, low)) else [])
            if not k or not re.search(pt, low): continue
            if w and len(k) < min(len(w), 2): continue
            i = max(0, min(k) - 500) if len(t) > 4500 else 0; e = O.setdefault(wd, [])
            if len(e) < 3: e.append({'u': r.url, 't': ti, 'x': t[i:i + 4500]})
    return c['i'], 'ok', O
R = {}; ST = {}
def sic(c):
    if time.time() > fine: return c['i'], 'tempo', {}
    try: return comune(c)
    except Exception as e: return c['i'], type(e).__name__, {}
with ThreadPoolExecutor(24) as E:
    for n, (i, s, o) in enumerate(E.map(sic, D)):
        ST[i] = s
        for k, v in o.items(): R[k] = v
        if n % 25 == 0: print(n, len(D), len(R), flush=True); json.dump(R, open(f'out/com-{PZ}.json', 'w'), ensure_ascii=False)
json.dump(R, open(f'out/com-{PZ}.json', 'w'), ensure_ascii=False); json.dump(ST, open(f'out/stato-{PZ}.json', 'w')); print('fine', len(D), len(R))
