"""Rocche, castelli, palazzi, torri e porte che la guida non ha (Stefano 29/12/2026): dai collegamenti della voce e da Wikidata si trovano le
pagine ufficiali (Comune, Regione, Ministero, turismo, sito del castello) e se ne legge il testo. La voce non e' mai la fonte. Rispetta robots.txt."""
import json, re, sys, time, requests, collections, threading
from urllib.parse import unquote, urlparse
from concurrent.futures import ThreadPoolExecutor
import urllib.robotparser as RP
sys.argv = sys.argv[:1]; src = open('acque/leggi3.py').read(); exec(src[:src.index('def punto(')])
from lxml import html as LH
PEZZO = int(__import__('os').environ.get('PEZZO', 0)); QUANTI = 4
L = json.load(open('acque/castelli.json'))[PEZZO::QUANTI]
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; S = requests.Session(); S.headers.update(H)
OK = re.compile(r'(\.gov\.it|(^|\.)comune\.|(^|\.)comuni?\w*\.\w+\.it|regione\.|provincia\.|provinz\.|beniculturali|cultura|patrimonio|turism|visit|fondoambiente|touringclub|(^|\.)italia\.it|parco|parchi|museo|musei|castell|rocca|palazzo|fortezza|suedtirol|trentino|burgen|unesco|soprintend|archeo|borgh|diocesi|proloco|istitutocastelli|sirbec|sitap|heritage)', re.I)
NOK = re.compile(r'wikipedia|wikimedia|wikidata|google|youtube|facebook|instagram|twitter|tripadvisor|booking|repubblica|corriere|lastampa|blog|archive\.org|viaf|treccani|mondimedievali|catastale|worldcat|isbn|doi\.org|jstor|academia|\.pdf$|openstreetmap|geohack|toolforge', re.I)
def api(u, p):
    for k in range(6):
        try:
            r = S.get(u, params={**p, 'format': 'json'}, timeout=60)
            if r.ok: return r.json()
            print(r.status_code, r.headers.get('retry-after'), flush=True); time.sleep(int(r.headers.get('retry-after') or 0) + 15 * (k + 1))
        except Exception as e: print(repr(e)[:90], flush=True); time.sleep(15)
    return {}
U = collections.defaultdict(list)
for i in range(0, len(L), 50):
    d = api('https://www.wikidata.org/w/api.php', {'action': 'wbgetentities', 'ids': '|'.join(x['wd'] for x in L[i:i + 50]), 'props': 'claims'})
    for q, v in d.get('entities', {}).items():
        for c in v.get('claims', {}).get('P856', []):
            try: U[q].append((c['mainsnak']['datavalue']['value'], 'suo'))
            except KeyError: pass
    time.sleep(1.5)
T = {unquote(x['wp'].rsplit('/wiki/', 1)[1]).replace('_', ' '): x['wd'] for x in L if x['wp']}; K = list(T)
for i in range(0, len(K), 20):
    p = {'action': 'query', 'prop': 'extlinks', 'titles': '|'.join(K[i:i + 20]), 'ellimit': 'max'}; c = {}
    for _ in range(6):
        d = api('https://it.wikipedia.org/w/api.php', {**p, **c})
        for v in d.get('query', {}).get('pages', {}).values():
            for e in v.get('extlinks', []):
                u = e.get('*', ''); u = 'https:' + u if u.startswith('//') else u
                if v['title'] in T: U[T[v['title']]].append((u, 'voce'))
        c = d.get('continue') or {}
        if not c: break
    time.sleep(1.5)
print('collegamenti', len(U), sum(map(len, U.values())), flush=True)
R = {}; ROB = {}; LK = collections.defaultdict(threading.Lock); fine = time.time() + 150 * 60
par = lambda s: {w for w in re.findall(r'[a-zà-ÿ]{4,}', s.lower())} - set('castello castel rocca torre palazzo fortezza forte porta mura della delle degli dello dell nella sulla ruderi villa casa'.split())
def leggi(x):
    o = []; visti = set()
    for u, da in sorted(U.get(x['wd'], []), key=lambda z: z[1] != 'suo'):
        if len(o) >= 4 or len(visti) > 14 or time.time() > fine: break
        h = urlparse(u).netloc.lower()
        if u in visti or NOK.search(u) or (da != 'suo' and not OK.search(h)): continue
        visti.add(u)
        with LK[h]:
            try:
                if h not in ROB:
                    rb = RP.RobotFileParser(); z = requests.get(f'https://{h}/robots.txt', headers=H, timeout=15); rb.parse(z.text.splitlines() if z.ok else []); ROB[h] = rb
            except Exception: rb = RP.RobotFileParser(); rb.parse([]); ROB[h] = rb   # muto: sito senza robots
            if not ROB[h].can_fetch(H['User-Agent'], u): continue
            try: r = requests.get(re.sub('^http:', 'https:', u), headers={**H, 'Accept-Language': 'it'}, timeout=25)
            except Exception: continue   # muto: pagina che non risponde
            time.sleep(.6)
        if not r.ok or 'html' not in r.headers.get('content-type', '') or not r.url.startswith('https'): continue
        try: d = LH.fromstring(r.content); ti = (d.findtext('.//title') or '').strip()[:140]; t = testo(d)
        except Exception: continue   # muto: pagina illeggibile
        w = par(x['n']) or par(x['com']); low = (ti + ' ' + t).lower()
        if len(t) < 250 or not any(z in low for z in w) or not re.search(r'castel|rocc|torr|palazz|fort|mura|porta|burg|schloss', low): continue
        # la parte che parla del luogo, se la pagina e' lunga
        if len(t) > 4500:
            k = min([low.find(z) for z in w if z in low]); t = t[max(0, k - 600):k + 4000]
        o.append({'u': r.url, 't': ti, 'x': t, 'da': da})
    return x['wd'], o
with ThreadPoolExecutor(16) as E:
    for n, (k, o) in enumerate(E.map(leggi, L)):
        if o: R[k] = o
        if n % 50 == 0: print(n, len(R), flush=True); json.dump(R, open(f'out/castelli-{PEZZO}.json', 'w'), ensure_ascii=False)
json.dump(R, open(f'out/castelli-{PEZZO}.json', 'w'), ensure_ascii=False); json.dump({k: [u for u, _ in v] for k, v in U.items()}, open(f'out/link-{PEZZO}.json', 'w')); print('fine', len(L), len(R))
