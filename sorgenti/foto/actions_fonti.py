#!/usr/bin/env python3
"""22/12/2026 (Stefano 11:16: «usa tutte le potenzialità di Orchestra e se non sufficienti potenzialo o evolvilo per reperire
tutte le foto necessarie»): le foto delle fonti ufficiali, solo dove il sito dichiara una licenza libera.

Strada nuova (coordinamento/RICERCHE-FATTE.md: mai provata). Ogni scheda ha la pagina ufficiale del luogo, quasi sempre con
la sua foto. La regola resta quella del 29/11: «le foto dei siti non si copiano», salvo che il sito dichiari una licenza
libera (CC BY, CC BY-SA, CC0, IODL 2.0, pubblico dominio). Molti siti dei Comuni fatti col modello nazionale scrivono nelle
note legali che i contenuti sono in CC BY 4.0.

MODO=licenze  per ogni sito della coda ({"dom", "url", "n"}) legge la pagina e fino a 4 pagine legali (note legali,
              licenza, copyright, crediti) e riporta le frasi sulla licenza e un esito proposto. Solo testo, nessuna foto.
              Uscita: <OUT_FOTO>licenze-<gruppo>.json  {dominio: {"url", "legali", "frasi", "esito"}}
MODO=foto     per i luoghi dei siti con licenza libera, già confermata dalla chat leggendo le frasi (coda: {"p", "n",
              "com", "url", "lic", "aut"}): scarica la foto della pagina del luogo (og:image o la prima immagine grande
              del contenuto), larga almeno 800. Si guarda a vista come tutte le altre. Uscita: meta-fu<gruppo>.json con
              [file, autore, licenza, pagina, colore, nome dell'immagine, "fonte-ufficiale", indirizzo dell'immagine, md5].
MODO=comuni   (22/12/2026, Stefano 15:27 «continua a cercare») per i luoghi che NON citano il sito del loro Comune. Coda per
              comune: {"slug", "com", "istat", "sito" (facoltativo), "luoghi": [{"p", "n"}]}. Trova il sito ufficiale
              (Wikidata, dal codice ISTAT; altrimenti comune.<nome>.<prov>.it), tiene solo quelli con la nota nazionale
              «rilasciati con licenza CC-BY 4.0» e nessun divieto, cerca la pagina del luogo (sezione Luoghi, mappa del
              sito, ricerca interna di WordPress) e ne scarica la foto come MODO=foto. Uscita in più: siti-<gruppo>.json.
MODO=copie    (22/12/2026, Stefano 20:12) copia grande (500 di larghezza, per g/) delle foto di Flickr e Mapillary GIÀ in guida:
              coda {"p", "url"}; indirizzo dell'immagine dal servizio pubblico oEmbed di Flickr o dall'API di Mapillary.
Rispetta robots.txt; una pagina alla volta per sito, con PAUSA secondi tra le richieste.
Uso: python sorgenti/foto/actions_fonti.py GRUPPO (con GRUPPI, CODA, OUT_FOTO, MINUTI, PAUSA, MODO). Prova: prova_fonti.py
"""
import hashlib, html, json, os, re, sys, time, urllib.parse, urllib.robotparser

OUT = os.environ.get('OUT_FOTO', 'sorgenti/foto/r60/')
UA = 'AchsPlacesGuide/0.4 (+https://achplaces.com; legge la licenza dichiarata dal sito)'
LEGALI = re.compile(r'note[\s_-]?legali|legal|licenz|license|copyright|credit[si]|crediti|disclaimer|condizioni|termini|terms|colophon', re.I)
PRIMA = re.compile(r'note[\s_-]?legali|licenz|license|copyright', re.I)
FRASE = re.compile(r'creative\s*commons|\bCC[\s-]?BY\b|\bCC0\b|\bIODL\b|italian open data licen|pubblico dominio|public domain|'
                   r'open by default|diritti\s+(?:sono\s+)?riservati|rights reserved|riproduzione\s+(?:è\s+)?(?:vietata|riservata)|'
                   r'licenza d.uso|©', re.I)
SCARTA_IMG = re.compile(r'logo|loghi|stemma|icon|sprite|banner|placeholder|avatar|footer|header|social|facebook|instagram|twitter|'
                        r'pnrr|finanziato|unione-europea|eu-|bandiera|flag|default|no-?image|noname|spinner|loader|\.svg|\.gif|\.ico|'
                        r'whatsapp|w2b|telegram|youtube|linkedin|pagopa|spid|app-?io\b|\bcie\b|'
                        # 22/12/2026 (giro r65): foto di altri riusate dal sito (Wikimedia, archivi a pagamento): non sono del Comune
                        r'raboe|wikimedia|wikipedia|panoramio|flickr|shutterstock|istock|getty|pixabay|unsplash|pexels|freepik|'
                        r'tribut|calcolatric|modulistic|adobe-?stock|depositphotos|dreamstime|123rf', re.I)


def testo_di(pagina):
    """Il testo che si legge nella pagina, senza script, stili e marcatori."""
    t = re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>', ' ', pagina or '')
    t = re.sub(r'(?s)<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def link_legali(pagina, base):
    """Fino a 4 pagine dello stesso sito che possono dire la licenza: prima note legali, licenza, copyright."""
    host = urllib.parse.urlsplit(base).netloc.lower().replace('www.', '')
    trovati = []
    for m in re.finditer(r'(?is)<a\b[^>]*?href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', pagina or ''):
        href, scritta = html.unescape(m.group(1)).strip(), testo_di(m.group(2))[:80]
        if href.lower().startswith(('mailto:', 'tel:', 'javascript:')) or not LEGALI.search(href + ' ' + scritta): continue
        u = urllib.parse.urljoin(base, href)
        if urllib.parse.urlsplit(u).netloc.lower().replace('www.', '') != host or re.search(r'\.(pdf|docx?|zip)$', u, re.I): continue
        if u not in [x[1] for x in trovati]:
            trovati.append((0 if PRIMA.search(href + ' ' + scritta) else 1, u))
    return [u for _, u in sorted(trovati, key=lambda x: x[0])][:4]


def frasi_licenza(testo, quante=8):
    """I pezzi di testo (220 caratteri attorno a ogni parola chiave; i pezzi che si toccano diventano uno solo, fino a 900
    caratteri) che parlano di licenza o diritti, i più precisi per primi."""
    testo = testo or ''; tratti = []
    for m in FRASE.finditer(testo):
        a, b = max(0, m.start() - 220), min(len(testo), m.end() + 220)
        if tratti and a <= tratti[-1][1] and b - tratti[-1][0] <= 900: tratti[-1][1] = b
        else: tratti.append([a, b])
    out = []
    for a, b in tratti:
        f = testo[a:b].strip()
        if f not in out: out.append(f)
    out.sort(key=lambda f: 0 if re.search(r'creative\s*commons|CC[\s-]?BY|CC0|IODL', f, re.I) else 1)
    return out[:quante]


def classifica(frasi):
    """L'esito proposto dalle frasi: «libera: CC BY 4.0» (o BY-SA, CC0, IODL 2.0), «nc», «nd», «riservati», «non dichiarata».
    Prudente: se compare un divieto (non commerciale, non opere derivate) vince il divieto. Lo conferma la chat leggendo."""
    t = ' '.join(frasi).lower()
    if re.search(r'non[\s-]?commercial|by[\s-]nc|\bnc\b|noncommercial', t): return 'nc'
    if re.search(r'non opere derivate|no[\s-]?deriv|by[\s-]nd|\bnd\b', t): return 'nd'
    v = re.search(r'(?:cc[\s-]?by(?:[\s-]sa)?|attribuzione|attribution)[^0-9]{0,40}(\d\.\d)', t)
    ver = (' ' + v.group(1)) if v else ''
    if re.search(r'\bcc0\b|pubblico dominio|public domain', t): return 'libera: CC0'
    if re.search(r'by[\s-]sa|condividi allo stesso modo|share[\s-]?alike', t): return 'libera: CC BY-SA' + ver
    if re.search(r'cc[\s-]?by|creative\s*commons[^.]{0,60}attribuzione|creative\s*commons[^.]{0,60}attribution', t): return 'libera: CC BY' + ver
    if re.search(r'\biodl\b|italian open data licen', t): return 'libera: IODL 2.0'
    if re.search(r'riservat|reserved|vietata', t): return 'riservati'
    return 'non dichiarata'


def immagini_pagina(pagina, base):
    """Le immagini candidate della pagina di un luogo, nell'ordine: og:image, twitter:image, poi le <img> (srcset: la più
    larga), senza loghi, stemmi, icone e segnaposto."""
    out = []
    for m in re.finditer(r'(?is)<meta\b[^>]*?(?:property|name)=["\'](?:og:image(?::secure_url)?|twitter:image)["\'][^>]*?content=["\']([^"\']+)["\']', pagina or ''):
        out.append(m.group(1))
    for m in re.finditer(r'(?is)<meta\b[^>]*?content=["\']([^"\']+)["\'][^>]*?(?:property|name)=["\'](?:og:image(?::secure_url)?|twitter:image)["\']', pagina or ''):
        out.append(m.group(1))
    for m in re.finditer(r'(?is)<img\b([^>]+)>', pagina or ''):
        a = m.group(1)
        ss = re.search(r'(?:data-)?srcset=["\']([^"\']+)["\']', a, re.I)
        if ss:
            pezzi = [p.strip().split() for p in ss.group(1).split(',') if p.strip()]
            pezzi = sorted(pezzi, key=lambda p: -int(re.sub(r'\D', '', p[1]) or 0) if len(p) > 1 else 0)
            if pezzi: out.append(pezzi[0][0])
        s = re.search(r'\b(?:data-src|data-lazy-src|src)=["\']([^"\']+)["\']', a, re.I)
        if s: out.append(s.group(1))
    puliti = []
    for u in out:
        u = urllib.parse.urljoin(base, html.unescape(u).strip())
        if u.startswith('http') and not SCARTA_IMG.search(urllib.parse.urlsplit(u).path) and u not in puliti: puliti.append(u)
    return puliti


def sociali_pagina(pagina, base):
    """Le sole immagini «social» (og:image, twitter:image) di una pagina: sulla pagina di casa di un sito sono l'immagine
    di ripiego di tutto il sito (stemma, logo), non la foto di un luogo."""
    out = []
    for rx in (r'(?is)<meta\b[^>]*?(?:property|name)=["\'](?:og:image(?::secure_url)?|twitter:image)["\'][^>]*?content=["\']([^"\']+)["\']',
               r'(?is)<meta\b[^>]*?content=["\']([^"\']+)["\'][^>]*?(?:property|name)=["\'](?:og:image(?::secure_url)?|twitter:image)["\']'):
        for m in re.finditer(rx, pagina or ''):
            out.append(urllib.parse.urljoin(base, html.unescape(m.group(1)).strip()))
    return out


def chiave_img(u):
    """Lo stesso file anche con http/https, www, maiuscole o parametri diversi."""
    x = urllib.parse.urlsplit(u)
    return (x.netloc.lower().removeprefix('www.'), x.path.lower())


def senza_quelle_del_sito(candidate, di_casa):
    """22/12/2026 (prova r64: 10 foto su 18 erano stemmi o l'immagine uguale in tutto il sito): toglie dalle candidate di un
    luogo le immagini social della pagina di casa del sito; l'ordine delle altre non cambia."""
    via = {chiave_img(u) for u in di_casa}
    return [u for u in candidate if chiave_img(u) not in via]


VIETA = re.compile(r'non[\s-]?commercial|by[\s-]nc|by[\s-]nd|non opere derivate|riservat[ie]|vietat|rights reserved|previa autorizzazione|'
                   r'senza (?:il )?(?:consenso|autorizzazione)|non possono essere (?:riprodott|utilizzat|copiat)|uso personale', re.I)
SEZIONE = re.compile(r'luogh[io]|vivere|turis|visita|cosa[\s_-]?vedere|monument|chies[ae]|muse[oi]|cultura|territorio|scopri|itinerar|patrimonio', re.I)


def licenza_stretta(frasi):
    """Vero solo con la nota del modello nazionale (contenuti del sito rilasciati in CC BY 4.0) e nessuna frase che vieta."""
    t = ' '.join(frasi)
    return bool(re.search(r'rilasciat\w*[^.]{0,60}licenza[^.]{0,40}(?:CC[\s-]?BY|Attribuzione)[^.]{0,30}4\.0', t, re.I)) and not VIETA.search(t)


def collegamenti(pagina, base):
    """[(indirizzo, scritta)] dei link interni della pagina, senza file e senza doppioni."""
    host = urllib.parse.urlsplit(base).netloc.lower().removeprefix('www.'); out, visti = [], set()
    for m in re.finditer(r'(?is)<a\b[^>]*?href=["\']([^"\'#]+)[^"\']*["\'][^>]*>(.*?)</a>', pagina or ''):
        h = html.unescape(m.group(1)).strip()
        if h.lower().startswith(('mailto:', 'tel:', 'javascript:', 'whatsapp:')): continue
        u = urllib.parse.urljoin(base, h)
        if urllib.parse.urlsplit(u).netloc.lower().removeprefix('www.') != host: continue
        if re.search(r'\.(pdf|docx?|zip|jpe?g|png|webp|xlsx?|p7m|ics)$', urllib.parse.urlsplit(u).path, re.I): continue
        t = testo_di(m.group(2))[:160]
        if (u, t) not in visti: visti.add((u, t)); out.append((u, t))
    return out


def e_la_pagina(nome, comune, titolo):
    """Il titolo della pagina (o la scritta del link, o la fine dell'indirizzo) è proprio quel luogo: stesso tipo e almeno due
    terzi delle parole distintive; con una parola sola serve anche il tipo nel nome."""
    from actions_commonstesto import distintive, norm, TIPI
    d = distintive(nome, comune); t = set(norm(titolo).split())
    if not d or not t: return False
    tipo = [w for w in norm(nome).split() if w in TIPI]
    if tipo and not any(w in t for w in tipo): return False
    if len(t) > 22: return False
    if len(d) == 1 and not tipo and len(t) > 6: return False
    return sum(1 for w in d if w in t) >= max(1, -(-2 * len(d) // 3))


def scritta_da_indirizzo(u):
    return re.sub(r'[-_+/.]+', ' ', urllib.parse.unquote(urllib.parse.urlsplit(u).path.rstrip('/').rsplit('/', 1)[-1])).strip()


def main():
    import requests
    from io import BytesIO
    gruppo, gruppi = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(os.environ.get('GRUPPI', '1'))
    pausa = float(os.environ.get('PAUSA', '1')); lim = time.time() + 60 * float(os.environ.get('MINUTI', '100'))
    modo = (os.environ.get('MODO') or 'licenze').lower(); grande = int(os.environ.get('GRANDE', '800'))
    os.makedirs(OUT, exist_ok=True)
    S = requests.Session(); S.headers.update({'User-Agent': UA, 'Accept-Language': 'it,en;q=0.7'})
    robots = {}

    def permesso(u):
        h = urllib.parse.urlsplit(u); k = h.scheme + '://' + h.netloc
        if k not in robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = S.get(k + '/robots.txt', timeout=15)
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except requests.RequestException as e:
                print('robots non letto:', k, type(e).__name__); rp.parse([])
            robots[k] = rp
        return robots[k].can_fetch(UA, u)

    def get(u, binario=False):
        if not permesso(u): return None
        try:
            r = S.get(u, timeout=25)
        except requests.RequestException as e:
            print('rete:', u[:90], type(e).__name__); return None
        time.sleep(pausa)
        if r.status_code != 200: print('stato', r.status_code, u[:90]); return None
        return r if binario else r.text

    coda = [x for i, x in enumerate(json.load(open(os.environ['CODA']))) if i % gruppi == gruppo]
    if modo == 'copie':
        from PIL import Image
        os.makedirs(OUT + 'g', exist_ok=True); esiti = {}
        for x in coda:
            try:
                if 'flickr.com' in x['url']:
                    j = S.get('https://www.flickr.com/services/oembed/', params={'format': 'json', 'url': x['url'] + '/', 'maxwidth': 1024}, timeout=30)
                    j.raise_for_status(); d = j.json(); u, lic = d.get('url') or d.get('thumbnail_url'), d.get('license', '')
                else:
                    n = re.search(r'pKey=(\d+)', x['url']).group(1)
                    j = S.get('https://graph.mapillary.com/' + n, params={'access_token': os.environ.get('MAPILLARY_TOKEN', ''), 'fields': 'thumb_1024_url'}, timeout=30)
                    j.raise_for_status(); u, lic = j.json()['thumb_1024_url'], 'CC BY-SA 4.0'
                r = S.get(u, timeout=40); r.raise_for_status()
                im = Image.open(BytesIO(r.content)).convert('RGB'); esiti[x['p']] = [im.size, lic]
                im.thumbnail((500 if im.size[1] * 2 >= im.size[0] else 1024, 1200), Image.LANCZOS); im.save(OUT + 'g/' + x['p'] + '.webp', 'WEBP', quality=78, method=6)
            except Exception as e:      # l'indirizzo non si stampa: per Mapillary porta il token
                esiti[x['p']] = type(e).__name__ + ' ' + str(getattr(getattr(e, 'response', None), 'status_code', ''))
            print(x['p'], esiti[x['p']]); time.sleep(pausa)
        json.dump(esiti, open(OUT + 'copie-%d.json' % gruppo, 'w'), ensure_ascii=False, indent=0)
        return
    if modo == 'licenze':
        fp = OUT + 'licenze-%d.json' % gruppo
        esiti = json.load(open(fp)) if os.path.exists(fp) else {}
        for n, x in enumerate([x for x in coda if x['dom'] not in esiti], 1):
            if time.time() > lim: print('tempo finito'); break
            if not permesso(x['url']):
                esiti[x['dom']] = {'url': x['url'], 'legali': [], 'frasi': [], 'esito': 'robots'}; continue
            pag = get(x['url'])
            if pag is None:
                esiti[x['dom']] = {'url': x['url'], 'legali': [], 'frasi': [], 'esito': 'non letta'}; continue
            legali = link_legali(pag, x['url']); frasi = frasi_licenza(testo_di(pag), 4)
            for u in legali:
                t = get(u)
                if t: frasi += [f for f in frasi_licenza(testo_di(t)) if f not in frasi]
            frasi.sort(key=lambda f: 0 if re.search(r'creative\s*commons|CC[\s-]?BY|CC0|IODL', f, re.I) else 1)
            esiti[x['dom']] = {'url': x['url'], 'legali': legali, 'frasi': frasi[:8], 'esito': classifica(frasi[:8])}
            if n % 20 == 0: json.dump(esiti, open(fp, 'w'), ensure_ascii=False, indent=0)
        json.dump(esiti, open(fp, 'w'), ensure_ascii=False, indent=0)
        import collections
        print('gruppo', gruppo, 'siti', len(esiti), dict(collections.Counter(v['esito'].split(':')[0] for v in esiti.values())))
        return
    from PIL import Image
    for d in ('img', 'grande'): os.makedirs(OUT + d, exist_ok=True)
    mp, pp = OUT + 'meta-fu%d.json' % gruppo, OUT + 'provati-fu%d.json' % gruppo
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    provati = set(json.load(open(pp))) if os.path.exists(pp) else set()
    CASA = {}
    minimo = 640 if modo == 'comuni' else 800      # nella scheda la foto si vede larga 500 (g/)

    def scarica(p, pag, url, di_casa, aut, lic):
        for u in senza_quelle_del_sito(immagini_pagina(pag, url), di_casa)[:4]:
            r = get(u, binario=True)
            if not r: continue
            try:
                im = Image.open(BytesIO(r.content)).convert('RGB')
            except Exception as e:
                print('immagine illeggibile', u[:90], type(e).__name__); continue
            w, h = im.size
            if w < minimo or h < minimo * 0.55: continue
            s = unicodedata_slug(p)
            g = im.copy(); g.thumbnail((grande, grande), Image.LANCZOS); g.save(OUT + 'grande/' + s, 'WEBP', quality=80, method=6)
            q = min(w, h); im2 = im.crop(((w - q) // 2, (h - q) // 2, (w - q) // 2 + q, (h - q) // 2 + q)).resize((168, 168), Image.LANCZOS)
            im2.save(OUT + 'img/' + s, 'WEBP', quality=72, method=6)
            meta[p] = [s, aut, lic, url, '#%02x%02x%02x' % im2.resize((1, 1)).getpixel((0, 0)),
                       os.path.basename(urllib.parse.urlsplit(u).path)[:80], 'fonte-ufficiale', u, hashlib.md5(r.content).hexdigest()[:12]]
            return True
        return False

    if modo == 'comuni':
        fp = OUT + 'siti-%d.json' % gruppo
        siti = json.load(open(fp)) if os.path.exists(fp) else {}
        def salva():
            json.dump(siti, open(fp, 'w'), ensure_ascii=False, indent=0)
            json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
        uff = {}
        cod = [c['istat'] for c in coda if c.get('istat') and not c.get('sito') and c['slug'] not in siti]
        for k in range(0, len(cod), 150):
            q = 'SELECT ?c ?s WHERE { VALUES ?c { %s } ?i wdt:P635 ?c; wdt:P856 ?s }' % ' '.join('"%s"' % c for c in cod[k:k + 150])
            try:
                r = S.get('https://query.wikidata.org/sparql', params={'format': 'json', 'query': q}, timeout=60)
                for b in r.json()['results']['bindings']: uff.setdefault(b['c']['value'], b['s']['value'])
            except Exception as e:
                print('Wikidata non letto:', type(e).__name__)
        print('siti ufficiali da Wikidata', len(uff), 'su', len(cod))
        for c in [c for c in coda if c['slug'] not in siti]:
            if time.time() > lim: print('tempo finito'); break
            nome, prov = c['slug'].rsplit('-', 1)
            prove = [c.get('sito'), uff.get(c.get('istat')), 'https://www.comune.%s.%s.it/' % (nome.replace('-', ''), prov)]
            home = base = None
            for u in dict.fromkeys(x for x in prove if x):
                home = get(u if u.startswith('http') else 'https://' + u)
                if home: base = u if u.startswith('http') else 'https://' + u; break
            e = siti[c['slug']] = {'sito': base, 'esito': 'sito non letto', 'pagine': 0, 'trovati': {}}
            if not home: continue
            frasi = frasi_licenza(testo_di(home), 4)
            for u in link_legali(home, base):
                if licenza_stretta(frasi): break
                t = get(u)
                if t: frasi += [f for f in frasi_licenza(testo_di(t)) if f not in frasi]
            if not licenza_stretta(frasi):
                e['esito'] = 'licenza: ' + classifica(frasi)
                if not classifica(frasi).startswith('libera: CC BY'): continue
                e['frasi'] = frasi[:5]       # scritta in altro modo: si cercano le pagine senza scaricare foto; la legge la chat
            else:
                e['esito'] = 'libera'; e['frase'] = next((f for f in frasi if licenza_stretta([f])), '')[:300]
            radice = '{0.scheme}://{0.netloc}/'.format(urllib.parse.urlsplit(base))
            tutti = collegamenti(home, base); letti = {base}
            coda_p = [u for u, t in tutti if SEZIONE.search(u + ' ' + t)]
            coda_p.sort(key=lambda u: 0 if re.search(r'luogh', u, re.I) else 1 if re.search(r'viver|turis|vedere|visita', u, re.I) else 2)
            while coda_p and len(letti) < 14:
                u = coda_p.pop(0)
                if u in letti: continue
                letti.add(u); pag = get(u)
                if not pag: continue
                nuovi = collegamenti(pag, u); tutti += nuovi
                prima = [v for v, t in nuovi if v not in letti and re.search(r'luogh', v, re.I)
                         and (re.search(r'page|pagina|start=|/luoghi/?$|categor|tipo|argoment', v, re.I))]
                coda_p = prima[:8] + coda_p
            mappe = [radice + 'sitemap.xml']; fatte = 0
            while mappe and fatte < 8:
                t = get(mappe.pop(0)); fatte += 1
                loc = [html.unescape(x.strip()) for x in re.findall(r'(?is)<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>', t or '')]
                sotto = [x for x in loc if x.lower().endswith('.xml')]
                mappe += sorted(sotto, key=lambda x: 0 if re.search(r'luog', x, re.I) else 1)
                tutti += [(x, '') for x in loc if not x.lower().endswith('.xml') and not re.search(r'\.(pdf|jpe?g|png)$', x, re.I)]
            e['pagine'] = len({u for u, _ in tutti}); wp = 'wp-content' in home
            sociali = sociali_pagina(home, base)
            for l in c['luoghi']:
                if l['p'] in provati: continue
                provati.add(l['p'])
                def buone(elenco):
                    return list(dict.fromkeys(u for u, t in elenco if (e_la_pagina(l['n'], c['com'], t) or e_la_pagina(l['n'], c['com'], scritta_da_indirizzo(u)))
                                              and not re.search(r'notizi|novita|news|comunicat|event|manifestazion|avvis|albo|delibera|bando|document|servizi|amministrazione', u, re.I)))
                b = buone(tutti)
                if not b and wp: b = buone(collegamenti(get(radice + '?s=' + urllib.parse.quote_plus(l['n'][:60])) or '', radice))
                b.sort(key=lambda u: 0 if re.search(r'luog', u, re.I) else 1)
                for u in b[:3]:
                    pag = get(u)
                    if not pag: continue
                    e['trovati'][l['p']] = u
                    if e['esito'] != 'libera': break
                    if scarica(l['p'], pag, u, sociali, 'Comune di ' + c['com'], 'CC BY 4.0'): break
            salva()
        salva()
        import collections
        print('gruppo', gruppo, 'comuni', len(siti), dict(collections.Counter(v['esito'] for v in siti.values())), 'pagine di luoghi',
              sum(len(v['trovati']) for v in siti.values()), 'foto', len(meta))
        return
    for x in [x for x in coda if x['p'] not in provati]:
        if time.time() > lim: print('tempo finito'); break
        provati.add(x['p'])
        if not str(x.get('lic', '')).strip(): continue      # senza licenza confermata non si scarica niente
        pag = get(x['url'])
        if not pag: continue
        radice = '{0.scheme}://{0.netloc}/'.format(urllib.parse.urlsplit(x['url']))
        if radice not in CASA:                              # una volta per sito
            CASA[radice] = sociali_pagina(get(radice) or '', radice)
        scarica(x['p'], pag, x['url'], CASA[radice], x.get('aut') or urllib.parse.urlsplit(x['url']).netloc, x['lic'])
        if len(provati) % 20 == 0:
            json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    json.dump(meta, open(mp, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(sorted(provati), open(pp, 'w'))
    print('gruppo', gruppo, 'provati', len(provati), 'foto', len(meta))


def unicodedata_slug(p):
    """Lo stesso nome di file delle altre ricerche (actions_commonstesto.nome_img)."""
    import unicodedata
    s = unicodedata.normalize('NFD', p.replace('--', '-').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] + '-' + hashlib.md5(p.encode()).hexdigest()[:6] + '.webp'


if __name__ == '__main__':
    main()
