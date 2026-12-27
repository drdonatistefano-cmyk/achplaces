#!/usr/bin/env python3
"""13/12/2026 (Stefano 18:02 «cerca altre foto, che siamo molto indietro»): ventesima ricerca, fonte «wikidata» del flusso
«Foto: ricerca». La coda (CODA, preparata in chat da gen_coda_wikidata.py e controllata a vista) dà per ogni luogo senza
foto propria la foto principale (P18) dell'elemento di Wikidata con lo stesso nome nello stesso comune: {p, file, q}.
Qui, dove Commons risponde (dalla chat dà 429), si scaricano miniatura 168x168, foto intera fino a GRANDE (per il carboncino),
autore e licenza; solo licenze libere. Scrive OUT_FOTO/meta-wd<gruppo>.json nel formato di actions_foto9.py
{luogo: [img, autore, licenza, pagina, colore, file, 'wikidata-P18', '', qid]}, img/ e grande/.
Uso: python sorgenti/foto/actions_wikidata.py GRUPPO   (con GRUPPI, CODA, OUT_FOTO). Prova: prova_wikidata.py"""
import hashlib, html, json, os, re, sys, time, unicodedata
OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r20/')
API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'AchsPlacesGuide/0.2 (https://achplaces.com; guida turistica non commerciale) python-requests'}


def licenza_libera(lic):
    return bool(lic) and not re.search(r'non.?free|fair.?use', lic, re.I)


def pulisci(s):
    s = re.sub(r'<[^>]+>', '', s or ''); s = html.unescape(s); return re.sub(r'\s+', ' ', s).strip()[:120]


def nome_img(p):
    s = unicodedata.normalize('NFD', p.replace('--', '-').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] + '-' + hashlib.md5(p.encode()).hexdigest()[:6] + '.webp'


def mio_gruppo(coda, gruppo, gruppi):
    return [x for i, x in enumerate(coda) if i % gruppi == gruppo and x.get('file')]


def main():
    import requests
    from io import BytesIO
    from PIL import Image
    gruppo, gruppi = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(os.environ.get('GRUPPI', '1'))
    grande = int(os.environ.get('GRANDE', '800'))
    lim = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
    for d in ('img', 'grande'): os.makedirs(OUT + d, exist_ok=True)
    mp = OUT + 'meta-wd%d.json' % gruppo
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    coda = [x for x in mio_gruppo(json.load(open(os.environ['CODA'])), gruppo, gruppi) if x['p'] not in meta]
    S = requests.Session(); S.headers.update(UA)

    def get(u, **kw):
        for k in range(6):
            r = S.get(u, timeout=60, **kw)
            if r.status_code == 200: return r
            if r.status_code == 404: return None
            time.sleep(int(r.headers.get('retry-after', 0) or 0) + 3 * (k + 1))
        print('rinuncio dopo 6 tentativi:', u[:120]); return None
    saltati = {}
    for i in range(0, len(coda), 40):
        if time.time() > lim: print('tempo finito'); break
        pz = coda[i:i + 40]
        r = get(API, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'prop': 'imageinfo', 'iiprop': 'extmetadata|url',
                             'iiurlwidth': grande, 'iiextmetadatafilter': 'Artist|LicenseShortName', 'maxlag': 5,
                             'titles': '|'.join('File:' + x['file'].replace('_', ' ') for x in pz)})
        if not r: continue
        q = r.json().get('query', {}); nm = {e['to']: e['from'] for e in q.get('normalized', [])}; info = {}
        for pg in q.get('pages', []):
            ii = (pg.get('imageinfo') or [None])[0]
            if ii: info[nm.get(pg['title'], pg['title'])[5:].replace('_', ' ')] = ii
        for x in pz:
            ii = info.get(x['file'].replace('_', ' '))
            if not ii: saltati[x['p']] = 'file non trovato'; continue
            em = ii.get('extmetadata') or {}; lic = pulisci(em.get('LicenseShortName', {}).get('value'))
            if not licenza_libera(lic): saltati[x['p']] = 'licenza: ' + lic; continue
            t = get(ii.get('thumburl') or ii['url'])
            if not t: saltati[x['p']] = 'scarico fallito'; continue
            im = Image.open(BytesIO(t.content)).convert('RGB'); w, h = im.size; s = min(w, h); fn = nome_img(x['p'])
            g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + fn, 'WEBP', quality=80, method=6)
            im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((168, 168), Image.LANCZOS)
            im.save(OUT + 'img/' + fn, 'WEBP', quality=72, method=6)
            meta[x['p']] = [fn, pulisci(em.get('Artist', {}).get('value')) or 'vedi pagina del file', lic, ii.get('descriptionurl', ''),
                            '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), x['file'], 'wikidata-P18', '', x.get('q', '')]
            time.sleep(float(os.environ.get('PAUSA', '1')))
        json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(saltati, open(OUT + 'saltati-wd%d.json' % gruppo, 'w'), ensure_ascii=False, indent=0)
    print('gruppo', gruppo, 'foto', len(meta), 'saltate', len(saltati), dict(list(saltati.items())[:5]))


if __name__ == '__main__':
    main()
