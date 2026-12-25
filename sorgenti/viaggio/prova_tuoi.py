#!/usr/bin/env python3
"""Prova del prototipo «luoghi tuoi» e WhatsApp (25/12/2026). uso: python3 sorgenti/viaggio/prova_tuoi.py [cartella schermate]"""
import functools, http.server, os, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = sys.argv[1] if len(sys.argv) > 1 else None; male = 0
def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n, d)
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=R)); threading.Thread(target=s.serve_forever, daemon=True).start()
with sync_playwright() as p:
    c = "/usr/bin/google-chrome"; b = p.chromium.launch(executable_path=c if os.path.exists(c) else None, args=["--no-sandbox"])
    for nome, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
        x = b.new_context(viewport={"width": w, "height": h}, is_mobile=nome == "tel", has_touch=nome == "tel"); g = x.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
        for u in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): x.route(f"**/{u}/**", lambda r: r.abort())
        x.route("**/nominatim.openstreetmap.org/**", lambda r: r.fulfill(json=[{"lat": "44.5059", "lon": "11.3434", "name": "Bologna Centrale", "display_name": "Bologna Centrale, Piazza delle Medaglie d'Oro, Bologna, Italia"}]))
        foto = lambda n: F and g.screenshot(path=f"{F}/{nome}-t-{n}.png")
        g.goto(f"http://127.0.0.1:{s.server_port}/viaggio/index.html?lang=it#c=bologna-bo&d=2026-12-30&g=2&m=p"); g.wait_for_function("window.V&&V.G"); g.wait_for_timeout(500)
        g.fill("#cercaqui", "stazione zzz"); g.click("#voci [data-az=tuo]"); g.wait_for_selector(".trovato"); foto("cerca"); prova(nome + ": quello che la guida non ha si cerca fuori", True)
        g.click(".trovato"); foto("nome"); g.click("#tuomin [data-v='15']"); g.click("[data-az=tuometti] >> nth=0"); g.wait_for_timeout(1300); foto("messo")
        prova(nome + ": il luogo cercato entra nel giorno 1 e brilla", g.evaluate("V.G[0].righe.some(r=>r.x.n==='Bologna Centrale'&&r.x.min===15)&&document.querySelectorAll('.brilla').length===1"))
        g.evaluate("V.az.mira()"); g.wait_for_timeout(500); foto("mira"); g.click("[data-az=miraqui]"); g.fill("#tuonome", "Casa <b>di</b> | Anna~"); g.click("[data-az=tuometti] >> nth=1"); g.wait_for_timeout(700)
        prova(nome + ": il mirino mette un luogo nel giorno 2, nome ripulito", g.evaluate("V.G[1].righe.some(r=>r.x.n==='Casa <b>di</b> Anna')&&!document.querySelector('#elenco h3 b')"))
        for t, q in (("44.4938, 11.3426", [44.4938, 11.3426]), ("https://www.google.com/maps/place/Hotel+Roma/@44.1,11.1,17z/data=!3m1!4b1!3d44.4935!4d11.3411", [44.4935, 11.3411]), ("https://maps.app.goo.gl/abc", None), ("ciao", None)): r = g.evaluate("x=>V.leggiPunto(x)", t); prova(f"{nome}: incolla {t[:40]}", (r and r["q"]) == q, r)
        a = g.evaluate("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))"); k = x.new_page(); k.goto(g.url); k.wait_for_function("window.V&&V.G"); prova(nome + ": il link porta con sé i luoghi propri", k.evaluate("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))") == a); k.close()
        g.evaluate("V.az.riepilogo()"); g.wait_for_timeout(200); foto("riepilogo"); g.click("#riepilogo .fondo [data-az=wa]"); g.wait_for_timeout(200); foto("wa"); u = g.get_attribute("a.wa", "href"); m = urllib.parse.unquote(u.split("text=")[1])
        prova(nome + ": WhatsApp ha i due giorni, i percorsi e il link", u.startswith("https://wa.me/?text=") and m.count("google.com/maps/dir") == 2 and "Bologna Centrale" in m and "#c=bologna-bo" in m, len(u))
        prova(nome + ": al massimo nove tappe in mezzo nel link di Google", max(v.split("waypoints=")[1].split("&")[0].count("%7C") + 1 for v in m.split() if "waypoints=" in v) <= 9)
        g.click(".vie [data-v='0']"); prova(nome + ": solo il giorno 1", "Giorno 2" not in g.inner_text(".fumetto") and "Giorno 1" in g.inner_text(".fumetto"))
        prova(nome + ": niente scorrimento di lato", g.evaluate("document.documentElement.scrollWidth<=innerWidth")); prova(nome + ": nessun errore", not err, err[:2]); x.close()
    b.close()
print(f"{male} MALE" if male else "tutto a posto"); sys.exit(bool(male))
