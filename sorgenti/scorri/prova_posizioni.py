#!/usr/bin/env python3
"""Le posizioni compatte della mappa (coordc.json, 2/1/2027, Cobra) danno a ogni luogo della guida lo stesso punto di coord.json; senza punto si
resta sul centro del comune; se coordc.json manca o è rotto la mappa usa coord.json. Nel browser, sul programma vero della guida.
Uso: python3 sorgenti/scorri/prova_posizioni.py"""
import functools, gzip, http.server, pathlib, sys, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parents[2]; male = []
def prova(c, cosa):
    print(("OK   " if c else "MALE ") + cosa); c or male.append(cosa)
class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=str(R))); s.handle_error = lambda *a: None
threading.Thread(target=s.serve_forever, daemon=True).start()
PUNTI = "()=>({modo:SCORRI.posizioni(),p:Object.fromEntries(SCORRI.idLuoghi().map(i=>[i,SCORRI.puntoDi(i)]))})"
tutti = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for caso in ("normale", "manca", "rotto"):
        c = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT", service_workers="block"); g = c.new_page(); err = []
        g.on("pageerror", lambda e: err.append(str(e)))
        g.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        if caso == "manca": g.route("**/coordc.json", lambda r: r.fulfill(status=404, body="no"))
        if caso == "rotto": g.route("**/coordc.json", lambda r: r.abort())
        g.goto(f"http://127.0.0.1:{s.server_address[1]}/scorri/"); g.wait_for_selector("#vista .voce"); g.wait_for_function("window.SCORRI&&SCORRI.idLuoghi().length>20000", timeout=60000)
        g.click('nav.basso button[data-v="mappa"]'); g.wait_for_function("SCORRI.posizioni()&&document.querySelectorAll('#carta .leaflet-marker-icon,#carta .leaflet-interactive').length>3", timeout=60000)
        x = g.evaluate(PUNTI); tutti[caso] = x["p"]
        prova(x["modo"] == ("compatte" if caso == "normale" else "intere"), f"{caso}: posizioni {x['modo']}"); prova(not err, f"{caso}: nessun errore {err[:1]}")
        c.close()
    b.close()
for caso in ("manca", "rotto"):
    d = [i for i, q in tutti[caso].items() if tutti["normale"].get(i) != q]
    prova(len(tutti[caso]) > 20000 and len(tutti[caso]) == len(tutti["normale"]) and not d, f"{len(tutti[caso])} luoghi, stesso punto col file compatto e con coord.json ({caso}); diversi {len(d)} {d[:3]}")
p, v = (len(gzip.compress((R / "scorri" / f).read_bytes())) // 1024 for f in ("coordc.json", "coord.json"))
prova(p < v * .6, f"peso compresso {p} KB contro {v}")
print("TUTTO OK" if not male else f"{len(male)} COSE NON RIUSCITE"); sys.exit(1 if male else 0)
