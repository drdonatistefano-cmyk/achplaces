"""Legge dai siti ufficiali (turismo regionale, aree marine protette, parchi, oasi) le pagine su spiagge, laghi, fiumi, cascate, oasi. Rispetta robots.txt; una richiesta alla volta per sito."""
import sys, re, json, gzip, time, html, requests, urllib.robotparser as RP
from urllib.parse import urljoin, urlparse, unquote
from concurrent.futures import ThreadPoolExecutor
from lxml import html as LH
UA = 'AchsPlacesGuide/1.0 (https://achplaces.com)'
FORTI = r'archeo|necropol|nurag|scavi|dolmen|menhir|domus|tomb[ae]|villa-roman|anfiteatr|teatro-(grec|roman)|terme-roman|tempio|templi|acropol|insediament|rupestr|megalit|catacomb|mitreo|foro-roman|citta-roman|antica-citta|borgh|borgo|castr|villaggi|ghost|fantasma|abbandonat|centro-storico|oasi|riserv|parc[ho]|biotop|palud|zps|sic-|bosco|foresta|giardin'
RX = re.compile(FORTI + r'|natur|storia|cultur|dove-andare|localit|luogh|poi|attrattor|scopr|cosa-vedere|territori|destinazion|esplora|visit', re.I); RF = re.compile(FORTI, re.I)
NO = re.compile(r'\.(jpe?g|png|gif|webp|pdf|zip|docx?|xlsx?|mp4|svg|css|js|ics)$|/(en|de|fr|es|ru|zh|nl|pl|pt|ja|ar|cs)(/|$)|/(event[io]?|events|news|notizie|bandi|gare|albo|amministrazione|comunicat|press|wp-json|feed|tag|author|hotel|alloggi|dormire|ristorant|mangiare|privacy|cookie|login|cart|carrello)', re.I)
pul = lambda u: re.sub(r'\?(page|p|start|utm|date|replytocom|print|share|lang)[^#]*$', '', u.split('#')[0])
def testo(d):
    for x in d.xpath('//script|//style|//nav|//footer|//header[not(ancestor::article)]|//form|//noscript|//aside'):
        if x.getparent() is not None: x.drop_tree()
    m = d.xpath('//main|//article') or d.xpath('//body'); m = max(m, key=lambda e: len(e.text_content())) if m else d
    o = []
    for e in m.iter('p', 'h1', 'h2', 'h3', 'h4', 'li', 'td', 'dd', 'dt', 'blockquote', 'div', 'span'):
        if e.tag in ('div', 'span') and any(c.tag in ('p', 'div', 'li', 'ul', 'h2', 'h3', 'h4', 'table', 'span') for c in e): continue
        s = re.sub(r'\s+', ' ', e.text_content()).strip()
        if len(s) > 2 and s not in o[-6:] and not (o and s in o[-1]): o.append(s)
    return '\n'.join(o)[:9000]
def punto(h):
    for r in (r'"latitude"\s*:\s*"?(3[5-9]\.\d{3,}|4[0-7]\.\d{3,})"?\s*,\s*"longitude"\s*:\s*"?(\d{1,2}\.\d{3,})', r'data-lat(?:itude)?="(3[5-9]\.\d+|4[0-7]\.\d+)"[^>]{0,200}data-(?:lng|lon|long|longitude)="(\d{1,2}\.\d+)"', r'"?lat"?\s*[:=]\s*["\']?(3[5-9]\.\d{3,}|4[0-7]\.\d{3,})["\']?\s*[,;&]\s*["\']?(?:lng|lon|long)["\']?\s*[:=]\s*["\']?(\d{1,2}\.\d{3,})', r'[@=/(\[](3[5-9]\.\d{4,}|4[0-7]\.\d{4,})\s*(?:,|%2C)\s*(\d{1,2}\.\d{4,})', r'POINT\s*\((\d{1,2}\.\d+) (\d{2}\.\d+)\)'):
        z = set(re.findall(r, h))
        if len(z) == 1:
            a, b = map(float, z.pop()); return [b, a] if r[0] == 'P' else [a, b]
def sito(d, minuti=100, tetto=2500):
    fine = time.time() + minuti * 60; S = requests.Session(); S.headers['User-Agent'] = UA; S.headers['Accept-Language'] = 'it'; b = None; out = []; stato = ''
    for p in ('https://www.' + d, 'https://' + d):
        try:
            r = S.get(p, timeout=30); stato = str(r.status_code)
            if r.ok: b = r.url; break
        except Exception as e: stato = type(e).__name__
    if not b: return d, stato, out
    host = re.sub('^www.', '', urlparse(b).netloc); rb = RP.RobotFileParser(); sm = []
    try:
        z = S.get(urljoin(b, '/robots.txt'), timeout=20); rb.parse(z.text.splitlines() if z.ok else []); sm = re.findall(r'(?im)^\s*sitemap:\s*(\S+)', z.text) if z.ok else []
    except Exception: rb.parse([])   # muto: senza robots.txt si legge con la pausa
    pausa = max(.35, min(float(rb.crawl_delay(UA) or 0), 5)); vis = set(); url = {}; cod = (sm or [urljoin(b, '/sitemap.xml'), urljoin(b, '/sitemap_index.xml')])[:]
    while cod and len(vis) < 80 and time.time() < fine:
        u = cod.pop(0)
        if u in vis: continue
        vis.add(u)
        try:
            z = S.get(u, timeout=40); t = gzip.decompress(z.content).decode('utf8', 'ignore') if z.content[:2] == b'\x1f\x8b' else z.text
            for x in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)', t):
                x = html.unescape(x)
                if '<sitemapindex' in t or x.endswith(('.xml', '.xml.gz')): cod.append(x)
                else: url[pul(x)] = 1
        except Exception: pass   # muto: mappa del sito illeggibile, si seguono i link
        time.sleep(pausa)
    dsm = len(url); F = sorted((u for u in url if not NO.search(u) and RX.search(unquote(urlparse(u).path))), key=lambda u: -len(RF.findall(unquote(urlparse(u).path))))
    A, B = [b] + F, []; fatti = set(); err = 0
    while (A or B) and len(out) < tetto and time.time() < fine and err < 40:
        u = pul((A or B).pop(0))
        if u in fatti or not rb.can_fetch(UA, u): continue
        fatti.add(u)
        try:
            r = S.get(u, timeout=30)
            if not r.ok: err += r.status_code in (403, 429, 503); continue
            if 'html' not in r.headers.get('content-type', ''): continue
            err = 0; h = r.content.decode('utf8', 'replace') if b'utf-8' in r.content[:3000].lower() else r.text
            D = LH.fromstring(h.encode('utf8'), parser=LH.HTMLParser(encoding='utf8')); t = (D.xpath('string(//h1)') or '').strip(); tt = (D.xpath('string(//title)') or '').strip(); og = (D.xpath('//meta[@property="og:title"]/@content') or [''])[0]; de = (D.xpath('//meta[@name="description"]/@content') or [''])[0]
            if dsm < 200 or not F:
                for a in D.xpath('//a/@href'):
                    try: v = pul(urljoin(r.url, a.strip())); p = urlparse(v)
                    except ValueError: continue
                    if p.scheme[:4] == 'http' and re.sub('^www.', '', p.netloc) == host and v not in fatti and len(A) + len(B) < 8000 and not NO.search(v): (A if RF.search(unquote(p.path)) else B).append(v)
            q = punto(h); x = testo(D)
            if len(x) > 200: out.append({'u': r.url, 't': re.sub(r'\s+', ' ', t)[:200], 'tt': re.sub(r'\s+', ' ', tt)[:200], 'og': og[:200], 'd': de[:300], 'q': q, 'x': x})
        except Exception: err += 1
        time.sleep(pausa)
    return d, f'{stato} sitemap {dsm} utili {len(F)} lette {len(fatti)}', out
if __name__ == '__main__':
    L = open('acque/siti3.txt').read().split(); k, n = map(int, sys.argv[1].split('/')); M = L[k::n]
    with ThreadPoolExecutor(12) as E:
        for d, s, o in E.map(sito, M):
            print(d, s, len(o), sum(1 for x in o if x['q']), flush=True)
            if o:
                with gzip.open(f'out/{d}.jsonl.gz', 'wt', encoding='utf8') as f:
                    for x in o: f.write(json.dumps(x, ensure_ascii=False) + '\n')
