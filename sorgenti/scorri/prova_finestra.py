#!/usr/bin/env python3
"""Prova della finestra più larga dello schermo (Stefano 28/12/2026, app sul Mac con lo schermo ingrandito): coi bordi della finestra fuori dallo schermo la guida,
il viaggio e «Imposta il viaggio» si stringono alla parte visibile e ogni bottone si può premere; con una finestra normale non cambia niente.
uso: python3 sorgenti/scorri/prova_finestra.py"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
FINTA = """(()=>{const v=%d;const d=(o,k,x)=>Object.defineProperty(o,k,{get:()=>x,configurable:true});d(window,'screenX',0);d(window,'outerWidth',1470);d(screen,'availWidth',v);d(screen,'availLeft',0);
const m=window.matchMedia.bind(window);window.matchMedia=q=>/display-mode/.test(q)?{matches:true,addEventListener(){},addListener(){}}:m(q)})()"""
FUORI = """(v)=>[...document.querySelectorAll('header button,header a,nav a,nav button,.dock button,dialog[open] button,#main button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&e.checkVisibility()&&!e.closest('#sezioni,#filtri,.sezioni,.filtri,[data-sc],svg')&&r.right>v+1}).map(e=>(e.id||e.className)+'|'+e.textContent.trim().slice(0,18)+'|'+Math.round(e.getBoundingClientRect().right)).slice(0,6)"""
async def main():
    male = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for v in (1280, 1147, 1470):
            for u in ("scorri/", "viaggio/imposta/?lang=it", "viaggio/?lang=it#c=bologna-bo&d=2027-01-10&g=2&m=p&r=giusto&k=1"):
                c = await b.new_context(viewport={"width": 1470, "height": 860}); await c.add_init_script(FINTA % v); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:120]))
                await g.goto(f"http://127.0.0.1:{S.server_port}/{u}"); await g.wait_for_timeout(7000 if "scorri" in u else 5000)
                w = await g.evaluate("document.body.getBoundingClientRect().width"); f = await g.evaluate(FUORI, v)
                if abs(w - v) > 2: male.append(f"{u} schermo {v}: la pagina è larga {w}")
                if f: male.append(f"{u} schermo {v}: bottoni fuori {f}")
                if err: male.append(f"{u}: {err[:2]}")
                if "imposta" in u:
                    await g.wait_for_function("window.N&&N.I", timeout=30000); await g.click(".bg"); await g.wait_for_timeout(500); f = await g.evaluate(FUORI, v)
                    if f: male.append(f"{u} schermo {v}: giri pronti fuori {f}")
                if "--foto" in sys.argv: await g.screenshot(path=f"/tmp/fin-{v}-{u.split('/')[0]}{'-i' if 'imposta' in u else ''}.png")
                await c.close()
        await b.close()
    print("prova finestra: " + ("MALE " + "; ".join(male) if male else "9 su 9, tutto a posto")); sys.exit(bool(male))
asyncio.run(main())
