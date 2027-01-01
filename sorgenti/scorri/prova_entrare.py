#!/usr/bin/env python3
"""Prova di quattro richieste di Stefano dell'1/1/2027. 20:44: i luoghi della scheda del comune si aprono e si torna nello stesso punto. 21:22: regione, provincia e zona hanno la scheda del comune,
con la «i» e con sagome e icone. 21:37: dalla mappa «Mostra» porta all'elenco. 21:38: «Borghi più belli» mostra solo i borghi, uno per scheda.  uso: python3 sorgenti/scorri/prova_entrare.py [cartella]"""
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
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
            com = lambda: g.evaluate("SCORRI.stato.vista+' '+SCORRI.stato.comAperto")
            await g.goto(B + "scorri/#regione-piemonte"); await g.wait_for_selector(".alede", timeout=40000); await g.wait_for_timeout(1500); await g.evaluate("document.querySelector('.alede').click()"); await g.wait_for_selector("#lelenco")
            prova(n + ": la regione apre la scheda come quella del comune, con la «i»", (await com()) == "luogo r:piemonte" and await g.evaluate("document.querySelector('[data-scheda]').href.endsWith('/regione/piemonte/')&&document.getElementById('scheda').hidden"), await com())
            await g.wait_for_function("document.querySelectorAll('.pstri .sag path').length>5"); prova(n + ": le province con la loro sagoma", await g.evaluate("[...document.querySelectorAll('.pstri [data-prof^=\"v:\"]')].every(x=>x.querySelector('.sag path')&&!/Provincia/.test(x.textContent))"))
            await g.click("[data-soloric=borghi]"); await g.wait_for_timeout(1200); x = await g.evaluate("[document.querySelectorAll('.acard').length,document.querySelectorAll('.elenco-pag .voce').length,parseInt(document.querySelector('#nconta').textContent),new Set(CUR.filter(p=>(p.aw||[]).includes('borghi')).map(p=>p.comSlug)).size]"); prova(n + ": solo i borghi, uno per scheda", x[0] > 5 and x[1] == 0 and x[2] == x[3] and x[0] == min(x[3], x[0]), str(x))
            await g.click(".acard >> nth=1"); await g.wait_for_timeout(700); x = await com(); await g.click("#lind"); await g.wait_for_timeout(700); prova(n + ": il borgo si apre coi suoi luoghi e si torna ai borghi", x.startswith("luogo ") and "r:" not in x and await g.locator(".acard").count() > 5, x)
            await g.evaluate("document.querySelector('[data-v=mappa]').click()"); await g.wait_for_timeout(1200); await g.evaluate("document.querySelector('#gruppob').click()"); await g.click("#foglio .fvedi"); await g.wait_for_timeout(900); prova(n + ": dalla mappa «Mostra» porta all'elenco", (await com()).startswith("elenco") and await g.locator(".acard").count() > 5, await com())
            # 22:33 «quel bottone Entra è assai poco elegante»: niente scritte sulle foto, si tocca il riquadro; «Provincia di» non si ripete
            for fo in ("", "medio", "fitto"):
                await g.evaluate("([f])=>{SCORRI.stato.vista='elenco';S.ideal.clear();SCORRI.cambiaZona('provincia-bs');SCORRI.stato.grp='c';SCORRI.stato.drill=[];SCORRI.tutto();document.querySelector(`[data-fo=\"${f}\"]`).click()}", [fo]); await g.wait_for_timeout(700)
                x = await g.evaluate("[...document.querySelectorAll('.acard')].slice(0,12).map(a=>[a.querySelectorAll('.aentra').length,/Provincia|Entra/.test(a.innerText),a.scrollWidth-a.clientWidth])"); prova(f"{n} {fo or 'grandi'}: riquadri puliti", len(x) == 12 and all(y[0] == 0 and not y[1] and y[2] <= 2 for y in x), str([y for y in x if y[0] or y[1] or y[2] > 2]))
            await g.click(".acard >> nth=0"); await g.wait_for_timeout(700); prova(n + ": toccando il riquadro si entra nel comune", (await com()) == "luogo brescia-bs", await com())
            if os.path.isdir(os.path.join(RAD, "comune", "venezia-ve")):
                await g.goto(B + "comune/venezia-ve/"); await g.wait_for_selector(".torna"); await g.wait_for_timeout(1500); await g.evaluate("document.querySelectorAll('.luoghi .lu')[20].scrollIntoView({block:'center'})"); await g.wait_for_timeout(500); y = await g.evaluate("scrollY"); nome = await g.evaluate("document.querySelectorAll('.luoghi .lu h3')[20].textContent")
                await g.click(".luoghi .lu .l1 >> nth=20"); await g.wait_for_selector("dialog.sl[open]"); x = await g.evaluate("[document.querySelector('.sl h2').textContent,document.querySelector('.sl .sc').scrollWidth<=document.querySelector('.sl .sc').clientWidth,document.querySelector('.sl .in').getBoundingClientRect().bottom<=innerHeight+1]"); await g.click(".sl .torna"); await g.wait_for_timeout(500); z = await g.evaluate("[scrollY,!!document.querySelector('dialog.sl[open]'),location.hash]")
                prova(n + ": nel comune il luogo si apre e si torna nello stesso punto", x == [nome, True, True] and z == [y, False, ""], str((x, nome, y, z)))
                prova(n + ": ogni luogo del comune si apre", await g.evaluate("[...document.querySelectorAll('.luoghi .lu')].every(l=>l.querySelector('h3 a'))"))
                await g.goto(B + "regione/toscana/"); await g.wait_for_selector(".torna"); await g.wait_for_timeout(1200); await g.evaluate("document.querySelectorAll('.luoghi .lu')[4].scrollIntoView({block:'center'})"); await g.wait_for_timeout(500); y = await g.evaluate("scrollY"); await g.click(".luoghi .lu .l1 >> nth=4"); await g.wait_for_selector("dialog.sl[open]"); await g.click(".sl .torna"); await g.wait_for_url("**/regione/toscana/"); await g.wait_for_timeout(1500); z = await g.evaluate("scrollY")
                prova(n + ": dalla regione al luogo e ritorno nello stesso punto", abs(z - y) < 60, f"{y} {z}")
            prova(n + ": nessun errore", not err, str(err[:2])); await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
