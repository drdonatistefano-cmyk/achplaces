#!/usr/bin/env python3
"""Prova di mappa_veloce.py e delle correzioni del 30/11/2026 sera alla mappa di Places (Stefano: «quando metto su mappa
si vede la precedente per un momento … va a scatti soprattutto nella mappa»). Senza playwright la parte nel browser si salta."""
import functools, http.server, importlib.util, os, re, sys, threading
QUI = os.path.dirname(os.path.abspath(__file__)); SITO = os.path.dirname(QUI)
spec = importlib.util.spec_from_file_location('mv', os.path.join(QUI, 'mappa_veloce.py'))
mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
F = []
def prova(n, c):
    print(('ok      ' if c else 'FALLITA ') + n)
    if not c: F.append(n)

finta = ('<html><head><title>x</title></head><body><div id="map"></div>' + mv.FOGLI +
         '<style id="sopra-css">#a{}</style>\n<script src="lib/mappa/sopra.js"></script></body></html>')
n1, e1 = mv.trasforma(finta); n2, e2 = mv.trasforma(n1)
testa = n1.split('</head>')[0]
prova('lo stile della carta va in testa alla pagina', e1 == 'fatta' and 'id="sopra-css"' in testa and mv.FOGLI in testa)
prova('in fondo non resta una seconda copia dello stile', n1.count('id="sopra-css"') == 1 and n1.count(mv.FOGLI) == 1)
prova('in testa: CARTA_VERA, attesa e richiesta anticipata dei programmi',
      'window.CARTA_VERA=1' in testa and 'sopra-attesa' in testa and testa.count('rel="preload"') == 3)
prova('l\'attesa finisce comunque dopo 8 secondi', "remove('sopra-attesa')},8000)" in testa)
prova('rilanciata non cambia niente', e2 == 'già fatta' and n2 == n1)
prova('senza lo stile della carta lascia la pagina com\'era', mv.trasforma(finta.replace('id="sopra-css"', 'id="x"'))[0] is None)

tpl = open(os.path.join(QUI, 'mappa_tpl.html'), encoding='utf-8').read()
prova('modello: la vecchia mappa non si ridisegna sotto la carta (5 punti)', tpl.count('window.CARTA_VERA') == 5)
ist = open(os.path.join(QUI, 'istantanea.py'), encoding='utf-8').read()
prova('istantanea.py non mette più la vecchia mappa in testa alla pagina', '"CARTA_VERA" in t' in ist)
sj = open(os.path.join(SITO, 'lib', 'mappa', 'sopra.js'), encoding='utf-8').read()
prova('sopra.js: toglie l\'attesa quando la carta è pronta', "classList.remove('sopra-attesa')" in sj)
prova('sopra.js: gruppi senza animazione e tessere a ingrandimento finito', 'animate: false' in sj and 'updateWhenZooming: false' in sj)
prova('sopra.js: sul computer i tasti dello zoom vanno sotto la riga in alto', "z.style.setProperty('top', (s.getBoundingClientRect().bottom" in sj)

pag = os.path.join(SITO, 'filtri.html')
if os.path.isfile(pag):
    t = open(pag, encoding='utf-8').read()
    prova('filtri.html: già con il nuovo aspetto dal primo istante', mv.SEGNO in t.split('</head>')[0])
    prova('filtri.html: senza l\'istantanea della vecchia mappa', 'id="mappaprima-dati"' not in t)

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
if sync_playwright and os.path.isfile(pag):
    class Zitto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    H = functools.partial(Zitto, directory=SITO)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/filtri.html'
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        pg.route('**/lib/mappa/sopra.js', lambda r: r.fulfill(status=200, body='', content_type='text/javascript'))  # la carta «non arriva ancora»
        pg.route('https://tile.openstreetmap.org/**', lambda r: r.abort())
        pg.goto(url, wait_until='domcontentloaded'); pg.wait_for_timeout(1500)
        vis = pg.evaluate("['top','zoom','list','lbtn'].map(i=>{const e=document.getElementById(i);return e?getComputedStyle(e).visibility:'nessuno'})")
        prova('telefono, carta non ancora pronta: niente comandi della vecchia videata', all(v in ('hidden', 'nessuno') for v in vis))
        prova('telefono, carta non ancora pronta: niente vecchia mappa disegnata',
              pg.evaluate("getComputedStyle(document.getElementById('layer')).display") == 'none')
        b.close()
    srv.shutdown()
print(f'prova_mappa_veloce: {len(F)} fallite' if F else 'prova_mappa_veloce: tutto bene')
sys.exit(1 if F else 0)
