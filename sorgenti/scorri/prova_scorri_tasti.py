#!/usr/bin/env python3
"""Prova dei tasti che non escono dal loro posto (27/12/2026): tasto Foto, nome e comune dentro la card, tondo «Eventi» dentro il suo cerchio, tasti scritti alti
almeno 24 punti, Archivio delle fonti senza sbordi. uso: python3 sorgenti/scorri/prova_scorri_tasti.py [cartella immagini]"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d and not ok else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


# un luogo che oggi ha eventi: l'elenco cambia ogni giorno (2/1/2027: la Villa di Livia non ne aveva più e fermava ogni pubblicazione)
LUOGO = next(k for k, v in sorted(json.load(open(os.path.join(R, "eventi-qui.json"), encoding="utf-8")).items()) if "--" in k and v)


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=R)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for w, h in ((320, 640), (360, 740), (375, 667), (390, 844), (430, 932), (820, 1180), (1366, 900)):
            for q in ("", "?lang=en"):
                c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page()
                await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
                n = f"{w}{' inglese' if q else ''}: "
                await g.goto(U + "scorri/index.html" + q); await g.wait_for_selector("html.pronta", state="attached", timeout=60000)
                x = await g.evaluate("[...document.querySelectorAll('.voce')].flatMap(v=>{const R=v.getBoundingClientRect();return [...v.querySelectorAll('button,a')].map(b=>b.getBoundingClientRect()).filter(r=>r.width&&(r.right>R.right+1||r.left<R.left-1||r.width<24||r.height<24)).map(r=>Math.round(r.right-R.right))})")
                prova(n + "i tasti stanno dentro le card", not x, x[:5]); d = await g.evaluate("(()=>{const r=document.getElementById('zonab').getBoundingClientRect();return r.height})()"); prova(n + "«Tutta la guida» si tocca bene", d >= 24, d)
                if F and not q: await g.screenshot(path=f"{F}/tasti-card-{w}.png")
                await g.goto("about:blank"); await g.goto(U + "scorri/index.html" + q + "#luogo=" + LUOGO); await g.wait_for_selector(".sch .evqlogo", timeout=20000); await g.wait_for_timeout(400)
                x = await g.evaluate("(()=>{const a=document.querySelector('.sch .evqlogo'),r=a.getBoundingClientRect(),v=a.firstElementChild.getBoundingClientRect(),t=document.querySelector('.sch .sgb:not(.pri) svg.ic').getBoundingClientRect();return [v.left-r.left,v.top-r.top,v.right-r.right,v.bottom-r.bottom,r.width-t.width,r.top-t.top].map(Math.abs)})()")
                prova(n + "il tondo «Eventi» è al suo posto, grande come gli altri", max(x) <= 2, x)
                if F and not q: await g.locator(".sch .sgrid").screenshot(path=f"{F}/tasti-scheda-{w}.png")
                await g.goto(U + "fonti/index.html" + q); await g.wait_for_timeout(300); prova(n + "Archivio delle fonti non sborda", await g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
                await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
