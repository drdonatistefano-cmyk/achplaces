#!/usr/bin/env python3
"""Prova di due richieste di Stefano dell'1/1/2027. 20:33: dalla scheda di un comune si va a provincia, regione e zona toccandone il nome, e si torna indietro un passo alla volta.
20:29: la scheda «Il tuo viaggio» sta ferma: niente scorrimento di lato, il tasto verde non copre le scelte.  uso: python3 sorgenti/scorri/prova_muoversi.py [cartella]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0
def prova(n, c, d=""):
    global male
    if not c: male += 1
    print("OK  " if c else "MALE", n, "" if c else d)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for n, w, h in (("telefono", 390, 844), ("tavoletta", 820, 1180), ("computer", 1280, 800)):
            g = await (await b.new_context(viewport={"width": w, "height": h}, locale="it-IT")).new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
            dove = lambda: g.evaluate("SCORRI.stato.vista+' '+SCORRI.stato.comAperto")
            await g.goto(B + "scorri/index.html#melendugno-le"); await g.wait_for_selector(".psub", timeout=40000); await g.wait_for_timeout(600)
            for k, nome in (("v:LE", "Provincia di Lecce"), ("r:puglia", "Puglia")):
                await g.click(f'.psub [data-prof="{k}"]'); await g.wait_for_timeout(500); t = await g.inner_text("#luogo h1, .ptesta h1, .ptesta h2")
                prova(f"{n}: si va a {nome}", (await dove()) == "luogo " + k and nome in t, f"{await dove()} {t}")
                x = await g.evaluate("[document.querySelectorAll('#pgrid .voce').length,document.querySelectorAll('.pstri [data-prof]').length,document.documentElement.scrollWidth-innerWidth]"); prova(f"{n}: {nome} ha luoghi e posti dentro, niente di lato", x[0] >= 40 and x[1] > 3 and x[2] <= 0, str(x))
            a = await g.evaluate("Math.min(...[...document.querySelectorAll('.psub button,.pstri button')].filter(e=>e.offsetHeight).map(e=>e.offsetHeight))"); prova(n + ": nomi comodi da toccare", a >= 44, str(a))
            if await g.is_visible("#lscorri"):  # sul computer non c'è
                await g.click("#lscorri"); await g.wait_for_timeout(900); v = await g.evaluate("document.body.classList.contains('inscorri')"); await g.keyboard.press("Escape"); await g.wait_for_timeout(600); prova(n + ": «Sfoglia» dalla regione e ritorno", v and not await g.evaluate("document.body.classList.contains('inscorri')") and (await dove()) == "luogo r:puglia", str(v) + " / " + await dove())
            await g.click("#lind"); await g.wait_for_timeout(400); x = await dove(); await g.click("#lind"); await g.wait_for_timeout(400); y = await dove(); prova(n + ": «Indietro» torna un passo alla volta", [x, y] == ["luogo v:LE", "luogo melendugno-le"], x + " / " + y)
            await g.click('.psub [data-prof="v:LE"]'); await g.wait_for_timeout(300); await g.click("#lmappa"); await g.wait_for_timeout(900); prova(n + ": dalla provincia si apre la mappa", (await g.evaluate("SCORRI.stato.vista")) == "mappa", await dove())
            await g.goto(B + "viaggio/?lang=it#c=solarolo-ra&d=2027-05-02&g=1&m=a"); await g.wait_for_selector(".muo", timeout=40000); await g.evaluate("[...document.querySelectorAll('[data-az=cerca]')].find(e=>e.offsetWidth).click()"); await g.wait_for_timeout(500)
            x = await g.evaluate("(()=>{const c=document.querySelector('#modulo .campi'),v=document.querySelector('#modulo .vai').getBoundingClientRect(),d=document.querySelector('#data').getBoundingClientRect(),r=c.getBoundingClientRect(),f=document.querySelector('#foglio>div');c.scrollTop=9999;const u=[...c.querySelectorAll('button')].pop().getBoundingClientRect();return [c.scrollWidth-c.clientWidth,f.scrollWidth-f.clientWidth,d.right<=r.right,r.bottom<=v.top+1,u.bottom<=r.bottom+1,v.bottom<=innerHeight+1]})()")
            prova(n + ": la scheda del viaggio sta ferma e il tasto non copre le scelte", x == [0, 0, True, True, True, True], str(x)); prova(n + ": nessun errore", not err, str(err[:2]))
        g = await (await b.new_context(viewport={"width": 820, "height": 1180}, locale="en-GB")).new_page(); await g.goto(B + "scorri/index.html?lang=en#melendugno-le"); await g.wait_for_selector(".psub", timeout=40000); await g.wait_for_timeout(1500)
        t = (await g.inner_text(".psub")) + " " + (await g.inner_text(".pstri em")); prova("in inglese", "Italy" in t and "nearby" in t and "Provincia" not in t, t)
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
