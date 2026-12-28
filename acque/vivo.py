"""Legge con un browser vero i siti ufficiali di turismo fatti in JavaScript (autorizzato da Stefano il 28/12/2026). Stesse regole di leggi.py: ci si presenta col nome della guida, si rispetta robots.txt, una pagina alla volta; se il sito rifiuta ci si ferma."""
import sys, json, gzip, time, re, urllib.robotparser as RP, requests
from urllib.parse import urljoin, urlparse, unquote
sys.path.insert(0, 'acque'); import leggi as G
from lxml import html as LH
from playwright.sync_api import sync_playwright
inizio = sys.argv[1:]; host = re.sub('^www.', '', urlparse(inizio[0]).netloc); rb = RP.RobotFileParser(); mappe = []
try:
    z = requests.get(urljoin(inizio[0], '/robots.txt'), headers={'User-Agent': G.UA}, timeout=25); print('robots', z.status_code)
    if z.status_code in (401, 403): print('il sito rifiuta: ci si ferma'); sys.exit()
    ok = z.ok and '<html' not in z.text[:300].lower(); rb.parse(z.text.splitlines() if ok else []); mappe = re.findall(r'(?im)^\s*sitemap:\s*(\S+)', z.text) if ok else []
except requests.RequestException as e: print('robots', type(e).__name__); rb.parse([])
A, B, fatti, out, rif = list(inizio), [], set(), [], 0; fine = time.time() + 75 * 60; pausa = max(.5, min(float(rb.crawl_delay(G.UA) or 0), 6))
with sync_playwright() as P:
    b = P.chromium.launch(); c = b.new_context(user_agent=G.UA, locale='it-IT'); p = c.new_page()
    p.route('**/*', lambda r: r.abort() if r.request.resource_type in ('image', 'media', 'font') else r.continue_())
    for m in (mappe or [urljoin(inizio[0], '/sitemap.xml')])[:12]:
        try:
            t = c.request.get(m, timeout=40000).text(); L = re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', t)
            if '<sitemapindex' in t: L = [x for s in L[:25] for x in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', c.request.get(s, timeout=40000).text())]
            A += [x for x in map(G.pul, L) if not G.NO.search(x) and G.RF.search(unquote(urlparse(x).path))]; print('mappa', m, len(L), len(A))
        except Exception as e: print('mappa no', m, type(e).__name__)
    while (A or B) and time.time() < fine and len(out) < 1100 and rif < 12:
        u = G.pul((A or B).pop(0))
        if u in fatti or not rb.can_fetch(G.UA, u): continue
        fatti.add(u)
        try:
            r = p.goto(u, timeout=45000, wait_until='domcontentloaded')
            if r and r.status in (401, 403, 429): rif += 1; time.sleep(5); continue
            rif = 0
            try: p.wait_for_load_state('networkidle', timeout=8000)
            except Exception: pass   # muto: pagina che non smette di caricare, si legge com'è
            if len(fatti) < 40:
                for _ in range(6): p.mouse.wheel(0, 2500); p.wait_for_timeout(250)
            h = p.content(); D = LH.fromstring(h)
            for a in p.eval_on_selector_all('a[href]', 'e=>e.map(x=>x.href)'):
                try: v = G.pul(a); q = urlparse(v)
                except ValueError: continue
                if q.scheme[:4] == 'http' and re.sub('^www.', '', q.netloc) == host and v not in fatti and len(A) + len(B) < 7000 and not G.NO.search(v): (A if G.RF.search(unquote(q.path)) else B).append(v)
            t = (D.xpath('string(//h1)') or '').strip(); tt = (D.xpath('string(//title)') or '').strip(); q = G.punto(h); x = G.testo(D)
            if len(fatti) < 5: print(r.status if r else '', u, '|', t[:60], len(x), len(A), len(B), flush=True)
            if len(x) > 200: out.append({'u': p.url, 't': re.sub(r'\s+', ' ', t)[:200], 'tt': re.sub(r'\s+', ' ', tt)[:200], 'og': '', 'd': '', 'q': q, 'x': x})
        except Exception as e:
            if len(fatti) < 15: print(type(e).__name__, str(e)[:120].replace('\n', ' '), u[:100], flush=True)
        time.sleep(pausa)
print(host, 'lette', len(fatti), 'buone', len(out), 'rifiuti', rif)
if out:
    with gzip.open(f'out/{host}.jsonl.gz', 'wt', encoding='utf8') as f: f.write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in out))
