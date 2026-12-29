#!/usr/bin/env python3
"""Prova di «La tua guida su misura» (prototipo, 28/12/2026): dal viaggio al testo per l'intelligenza artificiale.
Controlla che nel testo ci siano tutte le tappe con le loro ore, le scelte fatte, nessun riferimento a Google come fonte, e che copia e finestra funzionino.
Uso: python3 sorgenti/viaggio/prova_ia.py"""
import asyncio, functools, http.server, re, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright
RADICE = Path(__file__).resolve().parents[2]
class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=str(RADICE)))
threading.Thread(target=S.serve_forever, daemon=True).start()
esiti = []
def prova(ok, che): esiti.append(bool(ok)); print("OK " if ok else "NO ", che)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for n, w, h, lin, dove in (("telefono", 390, 844, "it", "c=matera-mt&d=2027-04-10&g=2&m=p"), ("telefono piccolo", 320, 640, "it", "c=siena-si&d=2027-05-03&g=7&m=a"), ("PC inglese", 1280, 860, "en", "c=ferrara-fe&d=2027-04-10&g=1&m=p")):
            c = await b.new_context(viewport={"width": w, "height": h}, permissions=["clipboard-read", "clipboard-write"]); g = await c.new_page(); err = []
            g.on("pageerror", lambda e: err.append(str(e)))
            # 29/12/2026: dove c'è rete le strade vere arrivavano fra la copia del testo e il confronto, e le ore cambiavano: cadeva solo nell'officina
            await c.route(lambda x: x.startswith("http") and "127.0.0.1" not in x, lambda r: r.abort())
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang={lin}#{dove}"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.wait_for_timeout(1200)
            await g.evaluate("V.az.riepilogo()")
            r = await g.evaluate("(()=>{var l=[...document.querySelectorAll('#riepilogo .ia-o button')],R=x=>x.getBoundingClientRect();return [l.length,l.every(x=>{var i=R(x.querySelector('i')),b=R(x.querySelector('b'));return Math.abs(i.width-i.height)<1&&i.width>=60&&getComputedStyle(x.querySelector('i')).borderRadius==='50%'&&x.scrollWidth<=x.clientWidth+1&&b.right<=innerWidth}),l.every((x,i)=>l.every((y,j)=>i===j||R(x).right<=R(y).left+1||R(y).right<=R(x).left+1||R(x).bottom<=R(y).top||R(y).bottom<=R(x).top))]})()"); prova(r == [6, True, True], f"{n}: sei bottoni tondi in fondo al riepilogo, staccati fra loro {r}")
            await g.click("#riepilogo .ia-o-diario"); prova(await g.get_attribute('#ia .ia-o-diario', 'aria-pressed') == "true", n + ": il bottone apre la finestra già sulla sua idea"); await g.evaluate("V.az.chiudiia();V.az.riepilogo()"); await g.click("#riepilogo .ia-o-guida"); prova(await g.evaluate("document.querySelector('#ia').open&&!document.querySelector('#riepilogo').open"), n + ": la finestra si apre dal riepilogo")
            await g.evaluate("V.promptIA()"); await g.wait_for_timeout(400); prova("# DATI DEL VIAGGIO" in await g.evaluate("navigator.clipboard.readText()"), n + ": copiato da solo all'apertura")
            await g.click('[data-v="chi|famiglia"]'); await g.wait_for_timeout(250); prova("viaggia con bambini" in await g.evaluate("navigator.clipboard.readText()"), n + ": ricopiato da solo dopo una scelta"); await g.click('[data-v="tagli|natura"]'); await g.fill("#ia-x", "Non mangiamo carne"); await g.click("[data-az=iacopia]"); await g.wait_for_timeout(250)
            x = await g.evaluate("navigator.clipboard.readText()"); tappe = await g.evaluate("[].concat.apply([],V.G.map(g=>V.tappeOra(g).map(k=>[V.M.hhmm(k.a),k.x.n])))")
            prova(tappe and all(f"### {o} · {nome} (" in x for o, nome in tappe), f"{n}: tutte le {len(tappe)} tappe con la loro ora")
            prova("viaggia con bambini" in x and "natura e paesaggio" in x and "«Non mangiamo carne»" in x, n + ": le scelte entrano nel testo")
            prova(("British English" in x) == (lin == "en"), n + ": lingua del documento")
            prova("google" not in x.lower(), n + ": nessun Google nel testo"); prova(not re.search(r"undefined|NaN|\[object|<span|&amp;", x), n + ": testo pulito")
            prova(x.count("Fonti: ") >= len([t for t in tappe]) // 3, n + ": le fonti ufficiali ci sono"); prova(len(x) < 90000, f"{n}: lunghezza {len(x)} caratteri")
            prova(await g.evaluate("(()=>{var d=document.querySelector('#ia'),r=d.getBoundingClientRect();return r.right<=innerWidth+1&&d.firstElementChild.scrollWidth<=d.firstElementChild.clientWidth+1&&[...d.querySelectorAll('button')].filter(b=>b.offsetParent).every(b=>b.offsetHeight>=43&&b.scrollWidth<=b.clientWidth+1)})()"), n + ": niente fuori dai bordi, tasti da almeno 44")
            u = await g.evaluate("V.cortoIA()"); gio = await g.evaluate("V.G.length"); prova(u[2] == "" and (gio > 3 or (u[0] and len(u[0]) <= 7000 and u[1])), f"{n}: ChatGPT e Claude col testo già scritto ({len(u[0])})")
            prova(await g.evaluate("document.querySelectorAll('.ia-due .ia-cop').length") == 2 and await g.evaluate("document.querySelectorAll('#ia [data-v^=\"cosa|\"]').length") == 6 and await g.evaluate("document.querySelectorAll('.ia-d li').length") == 3, n + ": due guide in evidenza, quattro idee semplici, che cosa c'è dentro")
            await g.click('[data-az=iaapri][data-v="2"]'); await g.wait_for_timeout(250); gx = await g.evaluate("navigator.clipboard.readText()"); pg = len(c.pages)
            prova(pg == 1 and await g.is_visible(".ia-cv") and await g.inner_text(".ia-cv ol") and await g.get_attribute(".ia-cv a", "href") == "https://gemini.google.com/app", n + ": Gemini mostra i tre passi e non si apre da solo")
            prova([z.split("\n")[-1] for z in await g.evaluate("[...document.querySelectorAll('.ia-cv li span')].map(x=>x.textContent)")] == (["Tocca il +", "Scegli Canvas", "Incolla e invia"] if lin == "it" else ["Tap +", "Choose Canvas", "Paste and send"]), n + ": i passi nella lingua giusta")
            prova(gx.startswith("Se Canvas non è acceso, non scrivere codice nella chat" if lin == "it" else "If Canvas is not switched on") and "Apri Canvas e crea" in gx and "vero file PDF" not in gx and "in un tag <img>" in gx and f"{await g.evaluate('V.G.length')} giorn" in gx and  "# DATI DEL VIAGGIO" in gx, n + ": richiesta per Gemini già copiata, con Canvas")
            prova(await g.evaluate("(()=>{var a=document.querySelector('.ia-cv').getBoundingClientRect();return a.top>=0&&a.bottom<=innerHeight+1&&a.right<=innerWidth+1&&a.height>200})()"), n + ": i tre passi stanno tutti nello schermo")
            await g.click("[data-az=iacvno]"); await g.wait_for_timeout(250); prova(await g.is_visible(".ia-a") and "vero file PDF" in await g.evaluate("navigator.clipboard.readText()"), n + ": tornando indietro si ricopia il testo di sempre")
            prova(await g.evaluate("[...document.querySelectorAll('.ia-a button')].map(x=>x.textContent).join()") == "ChatGPT,Claude,Gemini", n + ": ChatGPT resta la prima")
            await g.click('[data-v="cosa|bimbi"]'); x = await g.evaluate("V.promptIA()"); prova("CACCIA AL TESORO" in x and "un foglio A4 per giorno" in x and "Niente foto" in x and "Sigillo in SVG" not in x, n + ": la caccia al tesoro è un foglio per giorno, nero su bianco")
            for z, frase in (("diario", "UN FOGLIO PER GIORNO"), ("regalo", "DUE FOGLI IN TUTTO"), ("audio", "150-200 parole"), ("menu", "QUADERNO DI CUCINA")):
                await g.click(f'[data-v="cosa|{z}"]'); x = await g.evaluate("V.promptIA()"); prova(frase in x and ("Sigillo in SVG" in x) == (z == "menu"), f"{n}: {z}, testo giusto")
            await g.click("[data-az=chiudiia]"); prova(not err, n + ": nessun errore " + " ".join(err)); await c.close()
        await b.close()
asyncio.run(main()); print(f"{sum(esiti)}/{len(esiti)}"); sys.exit(0 if all(esiti) else 1)
