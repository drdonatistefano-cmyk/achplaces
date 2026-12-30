#!/usr/bin/env python3
"""La scheda del luogo (Stefano 30/12/2026 13:32): frecce avanti e indietro anche in alto, informazioni con la loro icona, in basso i luoghi vicini con nome e foto.
uso: python3 sorgenti/scorri/prova_scheda_frecce.py"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RAD)); S.handle_error = lambda *a: None; threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0
def prova(n, v, d=""):
    global male; male += not v; print("ok  " if v else "MALE", n, "" if v else d)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, lg in ((1440, 860, "it"), (1024, 700, "en"), (390, 844, "en"), (350, 640, "it")):
            tel = w < 500; n = f"{w} {lg}: "; c = await b.new_context(viewport={"width": w, "height": h}, has_touch=tel, is_mobile=tel, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200])); await c.route(lambda u: "127.0.0.1" not in u, lambda r: r.abort())
            await g.goto(f"http://127.0.0.1:{S.server_port}/scorri/?lang={lg}"); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(600)
            T = lambda: g.inner_text("#s-title")
            async def apri(k): await g.locator(".voce h4 .apri").nth(k).click(); await g.wait_for_selector("#scheda .srows svg", timeout=20000); await g.wait_for_timeout(500)
            await apri(0); prova(n + "la prima non torna indietro", await g.locator(".snav [data-sn='-1']").is_disabled() and await g.locator(".gnav [data-sn='-1']").count() == 0); a = await T(); q = await g.inner_text(".gnav [data-sn='1'] b")
            await g.click(".snav [data-sn='1']"); await g.wait_for_timeout(1200); x = await T(); prova(n + "in alto si va avanti, al luogo annunciato in basso", x != a and x == q, f"{a} > {x} / {q}")
            await g.click(".gnav [data-sn='-1']"); await g.wait_for_timeout(1200); prova(n + "in basso si torna", await T() == a); await g.click(".snav [data-sn='1']"); await g.wait_for_timeout(1000)
            r = await g.evaluate("""()=>{const S=document.querySelector('#scheda .sch'),R=x=>x.getBoundingClientRect(),W=R(S),o={};o.senza=[...S.querySelectorAll('.srow')].filter(x=>!x.querySelector('svg')).length;o.righe=S.querySelectorAll('.srow').length;
              o.fuori=[...S.querySelectorAll('.srow,.gv,.snav,.scorr')].filter(x=>R(x).right>W.right+1||R(x).left<W.left-1||x.scrollWidth>x.clientWidth+1).map(x=>x.className);const k=R(S.querySelector('.skick')),s=R(S.querySelector('.snav')),t=R(S.querySelector('#s-title'));o.sopra=k.right>s.left+1||s.bottom>t.top+8;
              o.piccoli=[...S.querySelectorAll('.snav button,.gv')].filter(x=>R(x).height<44||R(x).width<44).length;o.nomi=[...S.querySelectorAll('.snav button')].map(x=>x.getAttribute('aria-label')).join();return o}""")
            prova(n + "ogni informazione ha la sua icona", r["righe"] >= 4 and not r["senza"], str(r)); prova(n + "niente esce, niente si sovrappone, tasti grandi", not r["fuori"] and not r["sopra"] and not r["piccoli"], str(r)); prova(n + "nomi dei tasti nella lingua giusta", r["nomi"] == ("Previous,Next" if lg == "en" else "Precedente,Successivo"), r["nomi"])
            await g.keyboard.press("ArrowRight"); await g.wait_for_timeout(1000); prova(n + "le frecce della tastiera vanno ancora", await T() != x); prova(n + "nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print("tutto a posto" if not male else f"{male} MALE"); sys.exit(1 if male else 0)
asyncio.run(main())
