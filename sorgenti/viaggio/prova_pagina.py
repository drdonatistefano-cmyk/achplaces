#!/usr/bin/env python3
"""Prova della pagina «Organizza il viaggio» nel navigatore (25/12/2026): modulo, tasti, link condiviso, strade vere e senza rete.
uso: python3 sorgenti/viaggio/prova_pagina.py [cartella per le schermate]"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FOTO = sys.argv[1] if len(sys.argv) > 1 else None; male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f"http://127.0.0.1:{s.server_port}/viaggio/"
    async with async_playwright() as p:
        ch = "/usr/bin/google-chrome"; b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome == "tel", permissions=["geolocation"], geolocation={"latitude": 43.318, "longitude": 11.33}); g = await c.new_page(); err = []
            g.on("pageerror", lambda e: err.append(str(e))); strade = []; tavole = []
            async def osrm(r):
                u = r.request.url
                if "overview=false" in u:
                    tavole.append(u); k = u.split("driving/")[1].split("?")[0].count(";")
                    return await r.fulfill(json={"code": "Ok", "routes": [{"legs": [{"distance": 450 if i // 2 % 3 != 1 else 1900, "duration": 330 if i // 2 % 3 != 1 else 1400} for i in range(k)]}]})
                strade.append(u); n = r.request.url.split("driving/")[1].split("?")[0].split(";")
                await r.fulfill(json={"code": "Ok", "routes": [{"legs": [{"duration": 720, "distance": 900}] * (len(n) - 1), "geometry": {"coordinates": [list(map(float, x.split(","))) for x in n]}}]})
            await c.route("**/routing.openstreetmap.de/**", osrm); await c.route("**/tile.openstreetmap.org/**", lambda r: r.abort())
            tappe = lambda: g.evaluate("()=>[...document.querySelectorAll('.tappa h3')].map(x=>x.textContent)")
            await g.goto(U); await g.wait_for_timeout(600)
            prova(nome + ": senza un posto il tasto è spento", await g.is_disabled("#crea"))
            await g.click("#vicino"); await g.wait_for_timeout(500); prova(nome + ": «vicino a me» trova Siena", "Siena" in await g.input_value("#citta"), await g.input_value("#citta"))
            await g.fill("#citta", "ferrar"); await g.keyboard.press("ArrowDown"); await g.keyboard.press("Enter"); prova(nome + ": scelta con la tastiera", await g.input_value("#citta") == "Ferrara (FE)")
            await g.fill("#data", "2026-12-29"); await g.click('[data-k=g] [data-v="2"]'); await g.click("#crea"); await g.wait_for_selector(".tappa"); await g.wait_for_timeout(500)
            t = await tappe(); prova(nome + ": il viaggio c'è, con pranzo e cena", len(t) >= 6 and await g.locator(".tavola").count() == 2 and await g.locator(".piatto").count() == 2, len(t))
            await g.wait_for_timeout(6000); tx = await g.inner_text("#tempi"); prova(nome + ": tempi veri dalle strade", "OpenStreetMap" in tx and "stima" not in await g.inner_text(".tappe") and len(strade) == 1, tx)
            vic = await g.evaluate("()=>[...document.querySelectorAll('.altri small')].map(x=>x.textContent)"); prova(nome + ": i locali oltre la distanza vera sono usciti", len(tavole) == 2 and vic and not any("1,9" in x for x in vic) and "6 min a piedi" in await g.inner_text(".tavola >> nth=0"), len(vic))
            prova(nome + ": guide in evidenza ed eventi in città in alto", await g.locator(".tavola .premi .pr").count() > 2 and "Eventi a Ferrara" in await g.inner_text(".citta"))
            await g.wait_for_timeout(400)
            if FOTO: await g.locator(".tavola").first.scroll_into_view_if_needed(); await g.screenshot(path=f"{FOTO}/{nome}1.png"); await g.evaluate("scrollTo(0,0)"); await g.screenshot(path=f"{FOTO}/{nome}0.png"); await g.screenshot(path=f"{FOTO}/{nome}2.png", full_page=True)
            await g.locator("[data-cambia]").nth(1).click(); await g.wait_for_timeout(300); t2 = await tappe(); prova(nome + ": «Cambia» mette un altro luogo", len(t2) == len(t) and set(x.split(". ", 1)[-1] for x in t2) != set(x.split(". ", 1)[-1] for x in t))
            await g.locator("[data-togli]").first.click(); await g.wait_for_timeout(300); prova(nome + ": «Togli» toglie una tappa", len(await tappe()) == len(t) - 1)
            await g.locator(".altri summary").first.click(); al = await g.inner_text(".altri button b >> nth=0"); await g.locator("[data-siede]").first.click(); await g.wait_for_timeout(300); prova(nome + ": «Scegli» cambia il pranzo", al in await g.inner_text(".tavola h3 >> nth=0"), al)
            n = len(await tappe()); await g.locator("[data-metti]").first.click(); await g.wait_for_timeout(300); await g.locator("[data-metti]").last.click(); await g.wait_for_timeout(300); prova(nome + ": «Aggiungi al giorno» mette mostra e spettacolo", len(await tappe()) == n + 2)
            await g.wait_for_timeout(3500); giusto = await tappe(); link = g.url; g2 = await c.new_page(); await g2.goto(link); await g2.wait_for_selector(".tappa"); await g2.wait_for_timeout(3500)
            uguale = await g2.evaluate("()=>[...document.querySelectorAll('.tappa h3')].map(x=>x.textContent)"); prova(nome + ": il link condiviso riapre lo stesso viaggio", uguale == giusto, len(link)); await g2.close()
            await g.click('[data-g="1"]'); await g.wait_for_timeout(300); prova(nome + ": il secondo giorno", "Giorno 2" in await g.inner_text("[data-g][aria-selected=true]") and len(await tappe()) >= 5)
            href = await g.evaluate("()=>[...document.querySelectorAll('#viaggio a')].map(a=>a.href)"); prova(nome + ": tutti i collegamenti sono buoni", all(x.startswith("http") for x in href) and any("google.com/maps/dir" in x for x in href), len(href))
            piccoli = await g.evaluate("()=>[...document.querySelectorAll('main button,nav a')].filter(b=>b.offsetParent&&b.getBoundingClientRect().height<36).length"); prova(nome + ": tasti comodi e niente scorrimento di lato", not piccoli and await g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            await g.goto("about:blank"); await g.goto(U + "#c=ferrara-fe&d=2026-12-30&g=1&m=p&k=2&tp=trattoria&gd=slowfood"); await g.wait_for_selector(".tappa"); await g.wait_for_timeout(500)
            tt = await g.inner_text("#giornata"); prova(nome + ": solo Slow Food, il mercoledì Noemi è chiusa a pranzo e aperta a cena", "Nessun locale segnalato entro 2 km" in tt and "Trattoria da Noemi" in tt and await g.get_attribute("[data-k=gd] [data-v=slowfood]", "aria-pressed") == "true")
            if FOTO: await g.screenshot(path=f"{FOTO}/{nome}4.png", full_page=True)
            await g.locator("[data-libera]").first.click(); await g.wait_for_timeout(400); prova(nome + ": «Togli tipo e guida» trova il pranzo", "Nessun locale" not in await g.inner_text("#giornata"))
            await g.goto("about:blank"); await g.goto(U + "?lang=en#c=ferrara-fe&d=2026-12-29&g=1&m=p"); await g.wait_for_selector(".tappa"); await g.wait_for_timeout(700)
            tt = await g.inner_text("body"); prova(nome + ": in inglese non resta italiano nei comandi", all(x in tt for x in ("One day in Ferrara", "Lunch", "The dish to look for", "Events in Ferrara", "Where to eat")) and not any(x in tt for x in ("Pranzo", "Cambia", "Togli", "Aperto", "entro ", "a piedi", "Mostra", "dicembre")), [x for x in ("Pranzo", "Cambia", "Togli", "Aperto", "entro ", "a piedi", "Mostra", "dicembre") if x in tt])
            if FOTO: await g.screenshot(path=f"{FOTO}/{nome}5.png", full_page=True)
            await g.goto("about:blank"); await g.goto(U + "?lang=it"); await g.wait_for_timeout(300)
            strade.clear(); await g.goto("about:blank"); await g.goto(U + "#c=siena-si&d=2027-01-02&g=1&m=a"); await g.wait_for_selector(".tappa"); await g.wait_for_timeout(8000)
            prova(nome + ": in auto, dentro il centro si va a piedi", any("routed-foot" in x for x in strade) and "A piedi" in await g.inner_text(".tappe"), len(strade))
            await c.unroute("**/routing.openstreetmap.de/**"); await c.route("**/routing.openstreetmap.de/**", lambda r: r.abort())
            await g.goto("about:blank"); await g.goto(U + "?a#c=chitignano-ar&d=2026-12-29&g=1&m=a"); await g.wait_for_selector(".tappa"); await g.wait_for_timeout(1500)
            prova(nome + ": paese piccolo in auto, senza il servizio delle strade resta la stima", "stima" in (await g.inner_text(".tappe")), len(await tappe()))
            await g.goto("about:blank"); await g.goto(U + "#c=%3Cimg%3E&t=xx"); await g.wait_for_timeout(500); prova(nome + ": un link rotto apre il modulo vuoto", await g.is_hidden("#viaggio"))
            await g.goto(U.replace("viaggio/", "scorri/")); await g.wait_for_selector(".voce", timeout=60000); await g.wait_for_timeout(1500)
            if FOTO: await g.screenshot(path=f"{FOTO}/{nome}3.png")
            await g.click("nav.basso [data-v=viaggio]"); await g.wait_for_url("**/viaggio/**"); prova(nome + ": il tasto «Viaggio» della guida apre la sezione", True)
            prova(nome + ": nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print(f"{male} MALE" if male else "tutto a posto"); sys.exit(1 if male else 0)
asyncio.run(main())
