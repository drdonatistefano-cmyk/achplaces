#!/usr/bin/env python3
"""Le strade sulla cartina non sono mai righe dritte (Stefano 30/12/2026 13:35, Venezia: l'auto fino a Piazzale Roma e poi una riga retta in pieno centro).
Un finto calcolo delle strade: l'auto si ferma lontano dal luogo, come succede dove non può arrivare. uso: python3 sorgenti/viaggio/prova_strade.py"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0
def prova(n, v, d=""):
    global male; male += not v; print("ok  " if v else "MALE", n, "" if v else d)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/viaggio/"
        async def apri(hash, stacco=0):
            c = await b.new_context(locale="it-IT", viewport={"width": 1280, "height": 800}); g = await c.new_page(); auto, piedi, err = [], [], []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            for x in ("tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            async def strade(r):
                u = r.request.url; n = [list(map(float, x.split(","))) for x in u.split("driving/")[1].split("?")[0].split(";")]; car = "routed-car" in u; (auto if car else piedi).append(n)
                q = [[x + (stacco if car and i % 2 else 0), y] for i, (x, y) in enumerate(n)]      # l'auto si ferma a lato di un punto sì e uno no
                await r.fulfill(json={"code": "Ok", "waypoints": [{"distance": 1200 if a != z else 3, "location": z} for a, z in zip(n, q)], "routes": [{"legs": [{"distance": 900, "duration": 600}] * (len(n) - 1), "geometry": {"coordinates": q}}]})
            await c.route("**/routing.openstreetmap.de/**", strade); await g.goto(B + hash); await g.wait_for_function("window.V&&V.G&&V.G[0].linea", timeout=60000); r = await g.evaluate("V.G[0].righe.map(x=>[x.x.q,x.s?[x.s.m,x.s.piedi]:null])"); t = await g.inner_text("main"); await c.close(); return auto, piedi, err, r, t
        a, z, e, r, t = await apri("#c=venezia-ve&d=2026-12-31&g=1&m=a&r=giusto&k=1&n=Venezia"); prova("Venezia in centro: nessuna strada d'auto", not a and z, str(a)[:200]); prova("Venezia: le tappe sono tutte a piedi", all(x[1] is None or x[1][1] for x in r), str(r)); prova("nessun errore", not e, e)
        a, z, e, r, t = await apri("#c=siena-si&d=2026-12-31&g=1&m=a&r=giusto&k=1&n=Chianti&b=castellina-in-chianti-si&t=castellina-in-chianti-si--rocca-e-museo-archeologico-del-chianti-senese~siena-si--torre-del-mangia~monteriggioni-si--mura-e-torri-del-castello", .012)
        punti = [tuple(q) for n in z for q in n]; prova("dove l'auto si ferma prima, l'ultimo pezzo è a piedi", len(z) >= 1 and any(abs(x[0] - y[0] - .012) < 1e-6 or abs(y[0] - x[0] - .012) < 1e-6 for n in z for x, y in zip(n, n[1:])), str((a, z))[:400]); prova("i tempi contano tutti e due i pezzi", any(x[1] and not x[1][1] and x[1][0] >= 20 for x in r), str(r)[:300]); prova("nessun errore", not e, e)
        await b.close()
    print("tutto a posto" if not male else f"{male} MALE"); sys.exit(1 if male else 0)
asyncio.run(main())
