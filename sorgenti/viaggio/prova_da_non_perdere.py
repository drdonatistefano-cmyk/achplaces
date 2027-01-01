#!/usr/bin/env python3
"""Prova dei luoghi da non perdere e delle mostre (Stefano 1/1/2027 15:52): creando il viaggio si vedono i più famosi vicino ai luoghi scelti, o nella zona scelta, e un tocco
li aggiunge; nel viaggio restano proposti quelli che mancano; le mostre si accendono come le visite.  uso: python3 sorgenti/viaggio/prova_da_non_perdere.py [cartella]   (FOTO=cartella)"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass  # muto: il browser ha cambiato pagina
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0; FOTO = os.environ.get("FOTO")
def prova(n, c, d=""):
    global male
    if not c: male += 1
    print("OK  " if c else "MALE", n, "" if c else d)
NOMI = "[...document.querySelectorAll('#carr .fila.piu button')].map(b=>b.dataset.v)"
async def main():
    D = json.load(open(os.path.join(RAD, "sorgenti/data/da-non-perdere.json"), encoding="utf-8"))["l"]
    for k in ("roma-rm--colosseo-anfiteatro-flavio", "pisa-pi--torre-pendente", "venezia-ve--basilica-di-san-marco", "pompei-na--area-archeologica-di-pompei", "milano-mi--duomo-di-milano-e-terrazze"): prova("fra i più famosi c'è " + k, D.get(k, [0])[0] == 1, str(D.get(k)))
    prova("i più famosi sono pochi", 250 < sum(v[0] == 1 for v in D.values()) < 450)
    if not any(len(x) > 7 for x in json.load(open(os.path.join(RAD, "viaggio/imposta/luoghi.json"), encoding="utf-8"))["l"]): print("dati del viaggio senza livelli (li mette la pubblicazione): la pagina non si prova"); return
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for nome, w, h, lg in (("tavoletta", 820, 1180, "it"), ("telefono", 390, 780, "en"), ("computer", 1280, 800, "it")):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); n = nome + ": "; at = g.wait_for_timeout
            await g.goto(B + f"viaggio/imposta/?lang={lg}#zona..1...giusto..siena-si--torre-del-mangia"); await g.wait_for_selector("#carr[open] .fila.piu button", timeout=40000); await at(600); q = await g.evaluate(NOMI)
            prova(n + "da un luogo solo si propongono i più famosi lì vicino", "siena-si--piazza-del-campo" in q and "siena-si--duomo-di-siena-e-pavimento" in q and "siena-si--torre-del-mangia" not in q and len(q) <= 8, str(q))
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-dnp.png"))
            k = await g.evaluate("[...document.querySelectorAll('#carr .fila.piu button')].filter(e=>{const r=e.getBoundingClientRect();return r.width<44||r.height<44}).length"); prova(n + "si toccano bene", k == 0)
            await g.locator("#carr .fila.piu button[data-v$=piazza-del-campo]").click(); await at(400); prova(n + "un tocco e il luogo è nel viaggio", await g.evaluate("N.S.pl.join()") == "siena-si--torre-del-mangia,siena-si--piazza-del-campo" and "siena-si--piazza-del-campo" not in await g.evaluate(NOMI))
            await g.locator("#carr .vuoi [data-v=m]").click(); prova(n + "le mostre si accendono", await g.evaluate("N.S.vu") == "m"); await g.click("#carr .crea"); await g.wait_for_url("**/viaggio/**#*", timeout=30000); await g.wait_for_selector("#riepilogo[open]", timeout=30000); await at(500)
            prova(n + "le mostre arrivano al viaggio, o si dice che non ce ne sono", await g.evaluate("V.S.vu==='m'&&(V.G.some(x=>x.righe.some(r=>r.x.tipo==='m'))||V.manca.length===1)")); await g.evaluate("V.az.chiudirie()"); await at(400)
            f = await g.evaluate("V.M.restano(V.D,V.O,V.G,V.q,4).famosi.map(z=>z.x.id)"); tx = await g.inner_text("#elenco .lista"); prova(n + "nel viaggio restano proposti quelli che mancano", "siena-si--duomo-di-siena-e-pavimento" in f and ("Not to be missed nearby" if lg == "en" else "Da non perdere qui vicino") in tx, str(f))
            # dai filtri: una zona e un tema, senza luoghi scelti
            await g.goto(B + f"viaggio/imposta/?lang={lg}&x=1"); await g.wait_for_function("window.N&&N.ci"); await g.evaluate("N.S.liv='comune';N.S.area=N.trova('comune','vicenza-vi');N.S.voci={[N.I.voci.findIndex(v=>v[1]==='palazzi')]:2};N.agg();N.az.apri('carr');N.agg()"); await g.wait_for_selector("#carr .fila.piu button", timeout=20000); q = await g.evaluate(NOMI)
            prova(n + "dai filtri si propongono i più famosi della zona", "vicenza-vi--teatro-olimpico" in q and all(x.startswith("vicenza-vi--") for x in q), str(q))
            if FOTO: await at(500); await g.screenshot(path=os.path.join(FOTO, nome + "-dnp2.png"))
            prova(n + "nessun errore", not er, str(er)); await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
