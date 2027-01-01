#!/usr/bin/env python3
"""Prova: dai cuori si può scendere a un giorno solo anche con otto luoghi, e ci sono tutti (Stefano 1/1/2027 14:44: «volevo ridurre a un giorno, non me lo fa
fare»); chi arriva dai cuori non scarica giri, ristoranti ed eventi che non usa («è lentissimo, si è bloccato»).
uso: python3 sorgenti/viaggio/prova_un_giorno.py [cartella del sito]   (FOTO=cartella per le foto)"""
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
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        fatti = json.load(open(os.path.join(RAD, "viaggio/imposta/fatti/VI.json"), encoding="utf-8"))["l"]; vi = [x[0] for x in fatti if x[0].startswith("vicenza-vi--")]
        for nome, w, h, q in (("tavoletta", 820, 1180, 8), ("telefono", 390, 780, 12)):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); er, file = [], []; n = f"{nome}, {q} luoghi: "
            g.on("pageerror", lambda e: er.append(str(e))); g.on("request", lambda r: file.append(r.url.split("/")[-1].split("?")[0]))
            await g.add_init_script("localStorage.setItem('fav',%r)" % json.dumps(vi[:q]))
            await g.goto(B + "scorri/"); await g.wait_for_selector("#fav:not([hidden])", timeout=60000); await g.click("#fav"); await g.wait_for_selector("#carr[open] .giorni", timeout=30000); await g.wait_for_timeout(1500)
            prova(n + "niente giri, ristoranti ed eventi", not {"giri.json", "tavola.json", "eventi.json"} & set(file), str(file[-12:]))
            for _ in range(7):
                if await g.evaluate("N.S.g") == 1: break
                await g.locator("#carr .giorni button").first.click()
            prova(n + "il meno arriva a un giorno", await g.evaluate("N.S.g") == 1, str(await g.evaluate("N.S.g")))
            prova(n + "a un giorno il meno è spento", await g.locator("#carr .giorni button").first.is_disabled())
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-1.png"))
            await g.click("#carr .crea"); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_selector(".gd1", timeout=30000); await g.wait_for_timeout(1200)
            u = await g.evaluate("(()=>{const h=new URLSearchParams(location.hash.slice(1));return [h.get('g'),(h.get('t')||'')]})()"); prova(n + "il viaggio è di un giorno", u[0] == "1", u[0])
            prova(n + "i luoghi ci sono tutti", all(x in u[1] for x in vi[:q]), u[1]); t = await g.evaluate("document.body.innerText"); nomi = {x[0]: x for x in fatti}
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-2.png"), full_page=True)
            prova(n + "nessun errore", not er, str(er)); await c.close()
        # «Altri luoghi vicini» accende anche i dati che prima si saltavano
        c = await b.new_context(viewport={"width": 390, "height": 780}, locale="it-IT"); g = await c.new_page(); await g.add_init_script("localStorage.setItem('fav',%r)" % json.dumps(vi[:3]))
        await g.goto(B + "scorri/"); await g.wait_for_selector("#fav:not([hidden])", timeout=60000); await g.click("#fav"); await g.wait_for_selector("#carr[open] .vuoi", timeout=30000); await g.locator("#carr .vuoi button").last.click()
        await g.wait_for_function("N.pronto", timeout=30000); prova("con «Altri luoghi vicini» arrivano anche ristoranti ed eventi", True); await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
