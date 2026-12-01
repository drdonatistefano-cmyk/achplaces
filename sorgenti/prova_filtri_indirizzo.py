#!/usr/bin/env python3
"""Prova: la guida si apre già filtrata dall'indirizzo (Stefano 1/12/2026: presentare il progetto «già filtrato per
sottocategoria» a università e istituzioni). /?cat=arch&tipo=Nuragici → solo i nuragici; categorie o tipi inesistenti si
ignorano; senza parametri nessun filtro. Senza playwright controlla solo il testo del modello."""
import functools, http.server, os, sys, threading
QUI = os.path.dirname(os.path.abspath(__file__)); SITO = os.path.dirname(QUI)
F = []
def prova(n, c):
    print(('ok      ' if c else 'FALLITA ') + n)
    if not c: F.append(n)
for nome in ('template.html',):
    t = open(os.path.join(QUI, nome), encoding='utf-8').read()
    i = t.find('URLSearchParams(location.search),k=u.get("cat")')
    prova(f'{nome}: legge cat e tipo dall\'indirizzo', i > 0)
    prova(f'{nome}: lo fa DOPO route(true), che azzera i filtri', i > t.find('route(true);') > 0)
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
pag = os.path.join(SITO, 'index.html')
if sync_playwright and os.path.isfile(pag):
    class Z(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Z, directory=SITO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
    casi = [('?cat=arch&tipo=Nuragici', ['arch'], ['arch|Nuragici']), ('?cat=musei&tipo=Archeologici', ['musei'], ['musei|Archeologici']),
            ('?cat=arch&tipo=Nuragici&tipo=Romani', ['arch'], ['arch|Nuragici', 'arch|Romani']), ('?cat=pippo', [], []),
            ('?cat=arch&tipo=Pippo', ['arch'], []), ('', [], [])]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for q, cat, sub in casi:
            pg = b.new_page(viewport={'width': 390, 'height': 844}); err = []
            pg.on('pageerror', lambda e: err.append(str(e)))
            pg.goto(base + q); pg.wait_for_function('window.__T', timeout=60000); pg.wait_for_timeout(2500)
            s = pg.evaluate('({cat:[...__T.S.cat],sub:[...__T.S.sub].sort()})')
            prova(f'pagina {q or "(senza filtri)"}: {s}', s['cat'] == cat and s['sub'] == sorted(sub) and not err)
            pg.close()
        b.close()
    srv.shutdown()
print(f'prova_filtri_indirizzo: {len(F)} fallite' if F else 'prova_filtri_indirizzo: tutto bene')
sys.exit(1 if F else 0)
