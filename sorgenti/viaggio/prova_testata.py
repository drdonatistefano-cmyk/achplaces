#!/usr/bin/env python3
"""Prova della testata su iPhone e iPad (26/12/2026 e 27/12/2026, Stefano: «Dove andiamo… viene offuscato nell'alto»): con la fascia dell'orario (--su) la testata
e le finestre a tutto schermo restano sotto la fascia, e chiusa la tastiera la pagina torna in cima. uso: python3 sorgenti/viaggio/prova_testata.py [cartella]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for su, w, h in ((0, 390, 760), (59, 390, 760), (32, 820, 1180), (32, 1180, 820)):   # telefono, iPhone, iPad in piedi e sdraiato
            giu = su + 24 if su else 0   # sotto la fascia iPadOS 26 sfuma ancora circa 25-30 punti (foto di Stefano, 27/12)
            c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=2); g = await c.new_page()
            for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            cd = await c.new_cdp_session(g); su_ = lambda: cd.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"top": su}}); await su_(); y = lambda q: g.evaluate("q=>Math.round(document.querySelector(q).getBoundingClientRect().top)", q)
            copre = lambda: g.evaluate("x=>{const s=getComputedStyle(document.body,':before');return s.position==='fixed'&&s.top==='0px'&&parseFloat(s.height)===x}", giu)   # la striscia bianca fissa in cima
            foto = lambda n: g.screenshot(path=f"{F}/su{su}-{w}-{n}.png") if F else asyncio.sleep(0)
            await g.goto(U + "imposta/"); await g.wait_for_function("window.N&&N.I"); await g.wait_for_timeout(500); await su_()
            prova(f"fascia {su}, largo {w}: «Dove andiamo?» sotto la fascia", await y(".pillola") >= giu and await copre(), await y(".pillola")); await foto("imposta")
            await g.click(".pillola"); await g.wait_for_timeout(300); prova(f"fascia {su}, largo {w}: la ricerca del posto sotto la fascia", await y(".ds input") >= giu + 8, await y(".ds input")); await foto("dove")
            await g.click(".ds input"); await g.evaluate("()=>{document.body.style.overflow='visible';document.body.style.height='1400px';document.documentElement.style.height='1400px';scrollTo(0,200)}"); await g.wait_for_timeout(300); mosso = await g.evaluate("scrollY"); await g.evaluate("document.activeElement.blur()"); await g.wait_for_timeout(400); prova(f"fascia {su}, largo {w}: chiusa la tastiera la pagina torna in cima", mosso > 0 and await g.evaluate("scrollY") == 0, mosso)
            await g.goto(U + "#c=siena-si&d=2027-01-05&g=2&m=p"); await g.reload(); await g.wait_for_function("window.V&&V.G"); await su_(); await g.wait_for_timeout(500); prova(f"fascia {su}, largo {w}: nel viaggio testata sotto la fascia e giorni sotto la testata", await y(".pillola") >= giu and await copre() and await y("#giorni") >= giu + 59, [await y(".pillola"), await y("#giorni")]); await foto("viaggio"); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
