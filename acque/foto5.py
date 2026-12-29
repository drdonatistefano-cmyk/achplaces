"""Foto libere di Commons per i luoghi di natura: elemento di Wikidata, categoria, foto vicine (raggio secondo il tipo), nome e comune. Fino a 6 per luogo; poi si guardano a vista.
Coda: [{p,n,com,xy,r,file,cat,q}]  uso: foto.py K/N"""
import sys, os, re, io, json, time, html, hashlib, unicodedata, requests
from urllib.parse import unquote
from PIL import Image
API = 'https://commons.wikimedia.org/w/api.php'; S = requests.Session(); S.headers['User-Agent'] = 'AchsPlacesGuide/1.0 (https://achplaces.com; guida turistica) python-requests'
LIB = re.compile(r'^(CC BY(-SA)?( [1-4]\.\d)?|CC0|Public domain|PD\b|Attribution)', re.I)
NO = re.compile(r'stemma|coat.of.arms|\bmap|mappa|carta.|plan\b|pianta\b|logo|disegno|drawing|dipint|painting|cartolin|postcard|locator|flag|bandiera\b|ritratt|portrait|signboard|cartell|specimen|MHNT|herbar|\b1[5-9]\d\d\b|gemeinde|panneau|satellit|sentinel|landsat|iss0|STS\d|aircraft|railway|\btrain|\btreno|hotel|\bbus\b|insect|butterfl|farfall|orchid|fungo|mushroom|iNaturalist|observation', re.I)
ST = set('di del della dello dei degli delle il lo la i gli le l e ed a al alla in nel nella da con per su sul sulla spiaggia lago laghi riserva naturale parco oasi cala baia cascata cascate isola grotta grotte fiume torrente punta capo san santa santo regionale statale'.split())
def nor(t): t = unicodedata.normalize('NFD', (t or '').lower()); return re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in t if not unicodedata.combining(c))).strip()
def ask(**k):
    for i in range(5):
        try:
            r = S.get(API, params=dict(k, format='json', formatversion=2, maxlag=5), timeout=60)
            if r.status_code == 429 or 'maxlag' in r.text[:200]: time.sleep(8 * (i + 1)); continue
            return r.json()
        except Exception: time.sleep(4)   # muto: si riprova, poi vuoto
    return {}
FAM = [set('castello castle rocca forte fortezza fort castel schloss maniero burg'.split()), set('torre tower torri'.split()), set('palazzo palace casa'.split()), set('villa'.split()), set('chiesa church pieve santuario oratorio cappella duomo cattedrale cathedral basilica sanctuary abbazia abbey monastero convento'.split()), set('teatro theatre theater'.split()), set('museo museum'.split()), set('ponte bridge'.split()), set('porta gate'.split()), set('piazza square'.split())]
def TW(n): w = set(nor(n).split()); return set().union(*[f for f in FAM if f & w])
II = dict(action='query', prop='imageinfo', iiprop='url|size|extmetadata|mime', iiurlwidth=800, iiextmetadatafilter='Artist|LicenseShortName|Categories|ImageDescription|DateTimeOriginal')
pul = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def cerca(x):
    par = [w for w in nor(x['n']).split() if w not in ST and len(w) > 2]; com = nor(x['com']); v = []; visti = set()
    def metti(j, via):
        for g in sorted((j.get('query') or {}).get('pages', []), key=lambda g: g.get('index', 0)):
            i = (g.get('imageinfo') or [None])[0]
            if not i or g['title'] in visti or i.get('mime') not in ('image/jpeg', 'image/png') or i['width'] < 800 or i['width'] / i['height'] > 3.2 or i['height'] / i['width'] > 1.8: continue
            e = {k: pul(z.get('value')) for k, z in (i.get('extmetadata') or {}).items()}
            if not LIB.search(e.get('LicenseShortName', '')) or (via != 'P18' and NO.search(g['title'])): continue
            t = ' ' + nor(g['title'] + ' ' + e.get('Categories', '') + ' ' + e.get('ImageDescription', '')) + ' '; k = sum(f' {w} ' in t for w in par); c = f' {com} ' in t
            if via == 'nome' and not (par and k == len(par) or k >= 2): continue
            if via == 'vicina' and not (par and (k == len(par) or k >= 2 or (k and TW(x['n']) and TW(x['n']) & set(t.split())))): continue
            visti.add(g['title']); v.append((dict(P18=0, categoria=1).get(via, 2) - (k == len(par) and bool(par)) - .4 * c - .2 * ('quality images' in t), g, i, e, via, k))
    if x.get('file'): metti(ask(**II, titles='File:' + unquote(x['file'])), 'P18')
    if x.get('cat'): metti(ask(**II, generator='categorymembers', gcmtitle='Category:' + x['cat'], gcmtype='file', gcmlimit=30), 'categoria')
    if v: v.sort(key=lambda z: z[0]); return v[:3]
    a, b = x['xy']; metti(ask(**II, generator='geosearch', ggscoord=f'{a}|{b}', ggsradius=max(100, min(x.get('r', 500), 3000)), ggslimit=40, ggsnamespace=6), 'vicina')
    if par: metti(ask(**II, generator='search', gsrnamespace=6, gsrlimit=15, gsrsearch=' '.join(dict.fromkeys(nor(x['n']).split() + com.split())) + ' filetype:bitmap'), 'nome')
    v.sort(key=lambda z: z[0]); return v[:4]
k, n = map(int, sys.argv[1].split('/')); C = json.load(open('acque/coda.json'))[k::n]; M = {}; os.makedirs('out/img', exist_ok=True); os.makedirs('out/grande', exist_ok=True); fine = time.time() + 320 * 60
for z, x in enumerate(C):
    if time.time() > fine: print('tempo finito a', z); break
    for j, (_, g, i, e, via, kk) in enumerate(cerca(x)):
        key = f"{x['p']}~{j}" 
        try:
            b = S.get(i['thumburl'], timeout=60); 
            if b.status_code == 429: time.sleep(20); b = S.get(i['thumburl'], timeout=60)
            im = Image.open(io.BytesIO(b.content)).convert('RGB')
        except Exception as er: print('foto persa', key, type(er).__name__); continue
        h = hashlib.md5(key.encode()).hexdigest()[:16] + '.webp'; im.thumbnail((800, 800)); im.save('out/grande/' + h, quality=80); l = min(im.size); q = im.crop(((im.width - l) // 2, (im.height - l) // 2, (im.width + l) // 2, (im.height + l) // 2)).resize((168, 168), Image.LANCZOS); q.save('out/img/' + h, quality=78)
        M[key] = [h, (e.get('Artist') or 'Wikimedia Commons')[:120], e['LicenseShortName'], i['descriptionurl'], '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), g['title'][5:], 'acque-' + via, '', x.get('q', '')]; time.sleep(.12)
    if z % 25 == 0: json.dump(M, open(f'out/meta-{k}.json', 'w'), ensure_ascii=False); print(z, len(C), len(M), flush=True)
json.dump(M, open(f'out/meta-{k}.json', 'w'), ensure_ascii=False); print('luoghi', len(C), 'con foto', len({a.split('~')[0] for a in M}), 'foto', len(M))
