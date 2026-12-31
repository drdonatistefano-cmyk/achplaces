#!/usr/bin/env python3
"""Nessuno resta davanti a uno schermo fermo (Stefano 31/12/2026: «gira la rotella e non va», «non vorrei che qualche utente rimanesse bloccato»).
Un file alla volta non arriva (errore) o non risponde (appeso): la pagina deve offrire «Riprova», non una rotella o un foglio bianco.
Controlla anche il sigillo di Dinners a pranzo e cena nel riepilogo e nella stampa (Stefano 31/12/2026 11:56). uso: python3 sorgenti/viaggio/prova_mai_fermi.py"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=R)); threading.Thread(target=S.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{S.server_port}"; male = 0
CUORI = "/viaggio/imposta/?lang=it#zona..1...giusto..martina-franca-ta--palazzo-ducale_cisternino-br--fornelli-del-centro-storico"
MATERA = "/viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=2&m=a"
def prova(ok, che, d=""):
    global male; male += not ok; print("  ok " if ok else "MALE ", che, "" if ok else d, flush=True)
CASI = [("creazione dai cuori", CUORI, f, "#custode button") for f in ("/imposta/cuore.js", "/imposta/fatti/TA.json", "/imposta/indice.json", "/imposta/icone.js")] + \
       [("viaggio", MATERA, f, "#custode button") for f in ("/viaggio/base.js", "/viaggio/d/MT.json", "/viaggio/comuni.json", "/viaggio/vista.js")] + \
       [("guida", "/scorri/?lang=it", "/manifest.json", "#caricaR2, #caricaR:not([hidden])")]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); sem = asyncio.Semaphore(6)
        async def caso(nome, u, file, tasto, modo):
            async with sem:
                c = await b.new_context(viewport={"width": 820, "height": 1180}, service_workers="block"); g = await c.new_page()
                async def rotta(r):
                    x = r.request.url
                    if not x.startswith(B): return await r.abort()
                    if x.split("?")[0].endswith(file):
                        if modo == "non arriva": await r.abort()
                        return
                    await r.continue_()
                await g.route("**/*", rotta); await g.goto(B + u, wait_until="commit")
                try: await g.wait_for_selector(tasto, timeout=20000 if modo == "non arriva" else 45000); ok = True
                except Exception: ok = False
                prova(ok, f"{nome}: {file} {modo} e c'è «Riprova»")
                await g.unroute_all(behavior="ignoreErrors"); await c.close()
        await asyncio.gather(*[caso(*k, m) for k in CASI for m in ("non arriva", "non risponde")])
        # quando tutto arriva il custode non si vede, e il viaggio si crea
        g = await b.new_page(viewport={"width": 390, "height": 844}); await g.goto(B + CUORI); await g.wait_for_selector("#carr[open] .crea"); await g.wait_for_function("window.CUSTODE===1"); prova(not await g.query_selector("#custode"), "con la rete buona nessun avviso")
        # pranzo e cena col sigillo di Dinners, grande e in fila coi numeri
        MIS = """r=>{const n=[...document.querySelectorAll(r+' .rg .n:not(.d):not(.p)')],d=[...document.querySelectorAll(r+' .rg .n.d svg')],b=x=>x.getBoundingClientRect();return d.length>0&&d.every(x=>{const col=b(x.closest('ol').querySelector('.n:not(.d)'));return Math.abs(b(x).width-col.width)<1&&Math.abs(b(x).height-col.height)<1&&Math.abs(b(x).left-col.left)<1&&x.querySelector('circle').getAttribute('fill')==='#8a6d1f'})}"""
        for n, w, h in (("telefono", 390, 844), ("Mac", 1440, 900)):
            g = await b.new_page(viewport={"width": w, "height": h}); await g.goto(B + MATERA); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.evaluate("V.az.riepilogo()"); await g.wait_for_selector("#riepilogo .rg")
            pasti = await g.evaluate("V.G.reduce((n,x)=>n+V.tappeOra(x).filter(k=>k.cibo).length,0)")
            prova(await g.evaluate(MIS, "#riepilogo") and await g.locator("#riepilogo .n.d").count() == pasti, f"{n}: ogni pranzo e cena ha il sigillo di Dinners, uguale ai numeri", str(pasti))
            await g.evaluate("window.print=()=>{};V.az.stampa()"); await g.wait_for_timeout(200); await g.emulate_media(media="print"); prova(await g.evaluate(MIS, "#carta-stampa"), f"{n}: anche nella stampa")
        await b.close()
    print("prova_mai_fermi:", "tutto bene" if not male else f"{male} cose non vanno"); sys.exit(male > 0)
asyncio.run(main())
