#!/usr/bin/env python3
"""Prova della scelta che si vede (Stefano 1/1/2027 18:29: «una cornicetta ed una lieve colorazione»): categoria e tipo scelti nella guida, tema scelto nel viaggio, hanno cornice e tinta;
gli altri no.  uso: python3 sorgenti/scorri/prova_scelta_vista.py [cartella]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass  # muto: il browser ha cambiato pagina
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0
def prova(n, c, d=""):
    global male
    if not c: male += 1
    print("OK  " if c else "MALE", n, "" if c else d)
V = "([q,si])=>{const f=e=>{const c=getComputedStyle(e);return /inset/.test(c.boxShadow)&&!/rgba\\(0, 0, 0, 0\\)|^rgb\\(255, 255, 255\\)$/.test(c.backgroundColor)},l=[...document.querySelectorAll(q)].filter(e=>e.getBoundingClientRect().width);return [l.filter(e=>e.matches(si)).length,l.filter(e=>e.matches(si)).every(f),l.filter(e=>!e.matches(si)).some(f)]}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for n, w, h in (("telefono", 390, 844), ("tavoletta", 820, 1180), ("computer", 1440, 900)):
            g = await (await b.new_context(viewport={"width": w, "height": h}, locale="it-IT")).new_page()
            await g.goto(B + "scorri/index.html"); await g.wait_for_selector("#sezioni button", timeout=40000); await g.wait_for_timeout(2500); await g.evaluate("document.querySelectorAll('#sezioni button')[2].click()"); await g.wait_for_selector("#filtri .chip.tip", timeout=20000); await g.evaluate("document.querySelectorAll('#filtri .chip.tip')[2].click()"); await g.wait_for_timeout(700)
            x = await g.evaluate(V, ["#sezioni button", ".on"]); prova(n + ": la categoria scelta ha cornice e tinta, le altre no", x == [1, True, False], str(x)); x = await g.evaluate(V, ["#filtri .chip.tip", ".on"]); prova(n + ": il tipo scelto ha cornice e tinta, gli altri no", x == [1, True, False], str(x))
            await g.goto(B + "viaggio/imposta/?lang=it#zona..2"); await g.wait_for_function("window.N&&N.ci", timeout=40000); await g.wait_for_timeout(400); await g.evaluate("document.querySelectorAll('.el [data-f=voce]')[1].click()"); await g.wait_for_timeout(400)
            x = await g.evaluate(V, [".fam button", "[aria-pressed=true]"]); prova(n + ": viaggio, la famiglia aperta si vede", x == [1, True, False], str(x)); x = await g.evaluate(V, [".el li", ".on"]); prova(n + ": viaggio, il tema scelto si vede", x == [1, True, False], str(x))
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
