"""29/12/2026 (Stefano 19:14 «la rocca di Lugo come fai a non averla?»): c'era, ma la ricerca non la trovava. Le frasi di tutti i giorni devono portare
al luogo giusto, coi comuni in cima e le foto; la scheda nuova sta nei bordi e ha i tasti grandi. MOTORE=webkit per Safari."""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0
def prova(n, ok, x=""):
    global male; male += not ok; print("ok  " if ok else "MALE", n, "" if ok else x)
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
CASI = [("la rocca di Lugo", "Rocca di Lugo", 1), ("rocca estense lugo", "Rocca di Lugo", 1), ("castello lugo", "Rocca di Lugo", 1), ("lugo", "Rocca di Lugo", 2), ("castello estense", "Castello Estense", 3), ("il colosseo", "Colosseo", 1),
        ("duomo di milano", "Duomo di Milano", 3), ("museo egizio torino", "Museo Egizio", 1), ("beach tropea", "Tropea", 3), ("castello di fenis", "Castello di Fénis", 1)]
async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=R)); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/scorri/index.html"
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get("MOTORE", "chromium")).launch()
        for w, h in ((360, 740), (390, 844), (820, 1180), (1470, 860)):
            g = await b.new_page(viewport={"width": w, "height": h}, locale="it-IT"); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            await g.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort()); await g.goto(U); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(500)
            await g.click("#cercab")
            for q, vuole, entro in CASI if w == 390 else CASI[:1]:
                await g.fill("#q", q); await g.wait_for_timeout(150); l = await g.evaluate("[...document.querySelectorAll('.risultato')].slice(0,5).map(x=>x.innerText)"); prova(f"{w}: «{q}» trova {vuole}", any(vuole.lower() in x.lower() for x in l[:entro]), l)
            await g.fill("#q", "lugo"); await g.wait_for_timeout(200); prova(f"{w}: il comune in cima", "Lugo" in await g.inner_text(".riscom >> nth=0")); prova(f"{w}: i risultati hanno la foto", await g.locator(".rif img").count() >= 4)
            await g.screenshot(path=f"/tmp/ricerca-{w}.png"); await g.fill("#q", "la rocca di Lugo"); await g.wait_for_timeout(200); prova(f"{w}: l'elenco e i conti usano la stessa ricerca", await g.evaluate("SCORRI.lista().length") == 1 and "1 risultato in" in await g.inner_text("#ris .testa")); await g.fill("#q", "lugo"); await g.wait_for_timeout(200)
            await g.click(".risultato >> nth=0"); await g.wait_for_selector("#scheda .stx h2"); await g.wait_for_timeout(500)
            x = await g.evaluate("""()=>{const S=document.querySelector('#scheda>div'),R=S.getBoundingClientRect();return {fuori:[...S.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>R.right+1||r.left<R.left-1)&&!e.closest('svg,.shero')}).length,
              piccoli:[...S.querySelectorAll('.sgb,.sx')].filter(e=>e.offsetWidth&&(e.offsetHeight<40||e.offsetWidth<40)).length,tit:S.querySelector('h2').textContent}}"""); prova(f"{w}: la scheda si apre, niente fuori dai bordi, tasti grandi", not x["fuori"] and not x["piccoli"] and x["tit"] == "Rocca di Lugo", x)
            await g.click("#scheda .sx"); await g.fill("#q", "lugo"); await g.wait_for_timeout(150); await g.click(".riscom >> nth=0"); await g.wait_for_selector(".ptesto h2"); prova(f"{w}: il comune si apre dalla ricerca", await g.inner_text(".ptesto h2") == "Lugo")
            await g.evaluate("SCORRI.apriArea('r:toscana')"); await g.wait_for_selector(".area .stx"); prova(f"{w}: la scheda della regione non sborda", await g.evaluate("(()=>{const S=document.querySelector('#scheda .fcorpo');return S.scrollWidth<=S.clientWidth+1})()"))
            prova(f"{w}: nessun errore", not err, err); await g.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)
asyncio.run(main())
