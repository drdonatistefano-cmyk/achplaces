#!/usr/bin/env python3
"""«Svuota» nella pagina iniziale (Stefano 31/12/2026 12:28: «un bottone per svuotare il viaggio o per ripartire da zero»):
una piccola ✕ dentro «Crea il viaggio» («meno invasivo»), toglie tutti i luoghi scelti e per qualche secondo si può annullare. uso: python3 sorgenti/scorri/prova_svuota.py [cartella foto]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); male = 0; FOTO = sys.argv[1] if len(sys.argv) > 1 else ""
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=R)); threading.Thread(target=S.serve_forever, daemon=True).start()
def prova(ok, che, d=""):
    global male; male += not ok; print("  ok " if ok else "MALE ", che, "" if ok else d, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for n, w, h, li in (("telefono", 390, 844, "it"), ("telefono piccolo", 320, 640, "it"), ("iPad", 820, 1180, "it"), ("Mac", 1440, 900, "it"), ("telefono inglese", 390, 844, "en")):
            c = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2); g = await c.new_page(); await g.goto(f"http://127.0.0.1:{S.server_port}/scorri/?lang={li}"); await g.wait_for_function("window.PRESTO&&PRESTO.pronta", timeout=60000)
            prova(not await g.is_visible("#favx"), n + ": senza luoghi scelti non c'è")
            for k in range(3): await g.locator(".vcuore").nth(k).click()
            await g.wait_for_timeout(400)
            m = await g.evaluate("""()=>{const b=q=>{const e=document.querySelector(q);return e&&e.getBoundingClientRect()},f=b('#fav'),x=b('#favx'),c=b('#chiediAch');return {seg:x.left>=f.right&&x.left-f.right<1&&Math.abs(x.top-f.top)<1,dentro:x.right<=innerWidth,libero:!c||!c.width||x.right<=c.left||x.bottom<=c.top||x.top>=c.bottom,alto:x.height,largo:x.width,t:document.querySelector('#favx').getAttribute('aria-label')}}""")
            prova(m["seg"] and m["dentro"] and m["libero"] and m["alto"] >= 44 and m["largo"] >= 40 and m["largo"] <= 46 and m["t"] == ("Clear the trip" if li == "en" else "Svuota il viaggio"), n + ": piccola ✕ dentro «Crea il viaggio», tutto nello schermo", str(m))
            if FOTO: await g.screenshot(path=f"{FOTO}/sv-{n.replace(' ', '')}1.png")
            await g.click("#favx"); await g.wait_for_timeout(300); prova(await g.evaluate("localStorage.fav") == "[]" and not await g.is_visible("#fav") and not await g.locator(".vcuore.salvato").count(), n + ": svuota tutto, anche i cuori sulle foto")
            if FOTO: await g.screenshot(path=f"{FOTO}/sv-{n.replace(' ', '')}2.png")
            prova(await g.evaluate("(()=>{const x=document.querySelector('#favx').getBoundingClientRect(),c=document.querySelector('#chiediAch').getBoundingClientRect();return x.right<=innerWidth&&(!c.width||x.right<=c.left)})()"), n + ": «Annulla» si legge tutto")
            await g.click("#favx"); await g.wait_for_timeout(300); prova(await g.evaluate("JSON.parse(localStorage.fav).length") == 3 and await g.is_visible("#fav"), n + ": «Annulla» rimette i luoghi")
            await g.click("#favx"); await g.wait_for_timeout(8500); prova(not await g.is_visible("#favx"), n + ": poi sparisce e si riparte da zero")
            await g.locator(".vcuore").nth(1).click(); prova(await g.is_visible("#favx") and not await g.inner_text("#favx"), n + ": con un luogo nuovo torna"); await c.close()
        await b.close()
    print("prova_svuota:", "tutto bene" if not male else f"{male} cose non vanno"); sys.exit(male > 0)
asyncio.run(main())
