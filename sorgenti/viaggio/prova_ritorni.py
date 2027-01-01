#!/usr/bin/env python3
"""Prova dei ritorni nel viaggio (Stefano 1/1/2027 15:40: «non so come tornare al riepilogo, non so come tornare alla mappa»): ogni scheda dice dove si torna e ci torna,
Mappa/Tappe/Riepilogo sono sempre a un tocco, il tasto Indietro chiude la finestra e non esce dal viaggio; foto del ristorante su Google Maps, Dinners già filtrata.
uso: python3 sorgenti/viaggio/prova_ritorni.py [cartella del sito]   (FOTO=cartella)"""
import asyncio, functools, http.server, json, os, sys, threading
from urllib.parse import unquote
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
STATO = "(()=>[[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join('+'),V.foglio.si()?V.foglio.pos():-1,(document.querySelector('nav.basso button.on')||{}).dataset?.az||''])()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        vi = [x[0] for x in json.load(open(os.path.join(RAD, "viaggio/imposta/fatti/VI.json"), encoding="utf-8"))["l"] if x[0].startswith("vicenza-vi--")][:5]
        for nome, w, h, lg in (("tavoletta", 820, 1180, "it"), ("telefono", 360, 740, "en"), ("computer", 1280, 800, "it")):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); n = nome + ": "; en = lg == "en"
            await g.goto(B + f"viaggio/imposta/?lang={lg}#" + ".".join(["zona", "", "1", "2099-01-03", "", "giusto", "", "_".join(vi), "solo", "pc"])); await g.wait_for_function("window.N&&N.ci&&N.S.pl.length>0"); await g.wait_for_timeout(700); u = await g.evaluate("N.collega(N.stato())")
            await g.goto(B + "viaggio/?lang=" + lg + u[3:][u[3:].index("#"):]); await g.wait_for_selector("#riepilogo[open]", timeout=30000); at = lambda ms=450: g.wait_for_timeout(ms); await at(); st = lambda: g.evaluate(STATO); h0 = await g.evaluate("location.hash")
            await g.locator("#riepilogo .rg li button").nth(0).click(); await at()
            prova(n + "dal riepilogo la scheda dice che si torna al riepilogo", await g.inner_text(".torna2 .ind") == ("Back to the summary" if en else "Torna al riepilogo"), await g.inner_text(".torna2 .ind")); await g.click(".torna2 .ind"); await at(); prova(n + "e ci torna", (await st())[0] == "riepilogo", str(await st()))
            await g.locator("#riepilogo .rg li button").nth(0).click(); await at(); await g.go_back(); await at(); prova(n + "Indietro chiude la scheda e resta il riepilogo", (await st())[0] == "riepilogo", str(await st()))
            await g.go_back(); await at(); prova(n + "Indietro chiude il riepilogo e resta il viaggio", (await st())[0] == "" and "/viaggio/" in g.url and await g.evaluate("location.hash") == h0, str(await st()) + g.url[:90])
            await g.click("nav.basso [data-az=riepilogo]"); await at(); await g.click("#riepilogo .tornap .alt"); await at(700); prova(n + "dal riepilogo alla mappa", (await st())[0] == "" and (w > 959 or (await st())[1:] == [0, "vmappa"]), str(await st()))
            if w < 960: await g.click("nav.basso [data-az=vtappe]"); await at(700); prova(n + "Tappe riporta all'elenco", (await st())[1:] == [1, "vtappe"], str(await st()))
            else: await g.evaluate("V.az.grande(false)")
            loc = await g.evaluate("V.din.locali[0].x.id"); await g.evaluate("V.az.filtro('locali')"); await at(); await g.locator("#elenco .r .rt").first.click(); await at(); await g.locator("#elenco .r.ap [data-az=scheda]").click(); await at()
            prova(n + "dall'elenco si torna alle tappe", await g.inner_text(".torna2 .ind") == ("Back to the stops" if en else "Torna alle tappe")); q = await g.evaluate("[...document.querySelectorAll('.fai a')].map(a=>a.href)"); nm = await g.inner_text("#sch-t")
            prova(n + "foto su Google Maps e Dinners filtrata sul ristorante", any(x.startswith("https://www.google.com/maps/search/?api=1&query=") and nm in unquote(x) for x in q) and any(x.startswith("https://achdinners.com/#cerca=") and nm in unquote(x) for x in q), str(q))
            k = await g.evaluate("[...document.querySelectorAll('.torna2 button,.fai a,.fai button')].filter(e=>{const r=e.getBoundingClientRect();return r.width<43.5||r.height<43.5||r.left<0||r.right>innerWidth||e.scrollWidth>e.clientWidth+1}).map(e=>e.textContent)"); prova(n + "bottoni grandi e dentro lo schermo", not k, str(k))
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-scheda.png"))
            await g.click(".fai [data-az=sullamia]"); await at(1200); prova(n + "«Vedi sulla mappa» accende il posto", (await st())[0] == "" and await g.locator(".brilla").count() > 0, str(await st()))
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-mappa.png"))
            # cambiare il viaggio con una scheda aperta: tornando indietro resta il viaggio di adesso
            await g.evaluate("V.az.scheda(%s)" % json.dumps(loc)); await at(); await g.evaluate("V.az.tavola('c0|'+%s)" % json.dumps(loc)); await at(900); h1 = await g.evaluate("location.hash"); await g.go_back(); await at(700)
            prova(n + "Indietro non perde l'ultima modifica", await g.evaluate("location.hash") == h1 and await g.evaluate("(V.G[0].cena||{}).id") == loc and (await st())[0] == "", await g.evaluate("location.hash"))
            await g.evaluate("V.az.scheda(%s)" % json.dumps(loc)); await at(); await g.click(".torna2 .ind"); await at(); prova(n + "chiusa col bottone, non restano voci a vuoto", await g.evaluate("location.hash") == h1 and await g.evaluate("!(history.state&&history.state.finestra)")); await g.click(".sele"); await g.wait_for_url("**/imposta/**"); await g.wait_for_selector("#carr[open]", timeout=30000); await at(700); prova(n + "«Selezione» riapre i luoghi scelti, coi giorni e le aggiunte", await g.evaluate("[N.S.pl.join()===%s,N.S.g,N.S.vu]" % json.dumps(",".join(vi))) == [True, 1, "pc"], str(await g.evaluate("[N.S.pl,N.S.g,N.S.vu]")))
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-selezione.png"))
            prova(n + "nessun errore", not er, str(er)); await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
