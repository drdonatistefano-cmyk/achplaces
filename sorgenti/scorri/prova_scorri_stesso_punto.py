#!/usr/bin/env python3
"""27/12/2026: più luoghi sullo stesso punto della mappa (una piazza, il centro di un borgo) stavano uno sull'altro e se ne
apriva uno solo. Per TUTTI i comuni che ne hanno: il cerchio li elenca tutti, e l'ultimo tasto apre la scheda giusta.
Uso: python3 sorgenti/scorri/prova_scorri_stesso_punto.py"""
import asyncio, collections, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
from prova_scorri_giro import dal_disco

C = json.loads((Path(__file__).resolve().parents[2] / "scorri" / "coord.json").read_text())


async def main():
    g = collections.defaultdict(list)
    for com, l in C.items():
        for k, v in l.items(): g[(com, *v)].append(com + "--" + k)
    g = {k: v for k, v in g.items() if len(v) > 1}
    err, visti = [], 0
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.route("**/*", dal_disco); pg.on("pageerror", lambda e: err.append(f"errore JS {e}"))
        await pg.goto("http://prova.locale/scorri/index.html")
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        for com in sorted({k[0] for k in g}):
            await pg.evaluate("c=>SCORRI.mappaComune(c)", com)
            for _ in range(60):
                await pg.wait_for_timeout(50)
                if await pg.evaluate("()=>{const m=SCORRI.carta();let n=0;m&&m.eachLayer(x=>{if(x.getPopup&&x.getPopup())n++});return n}"): break
            tasti = await pg.evaluate("()=>{const o=[];SCORRI.carta().eachLayer(x=>{const q=x.getPopup&&x.getPopup();if(q)o.push([...String(q.getContent()).matchAll(/data-p=\"([^\"]+)\"/g)].map(m=>m[1]))});return o}")
            vis = await pg.evaluate("ids=>ids.filter(i=>SCORRI.cartaDi(i))", [i for k, v in g.items() if k[0] == com for i in v])
            for k, v in g.items():
                if k[0] != com: continue
                v = [i for i in v if i in vis]
                if len(v) < 2: continue
                visti += 1
                if not any(set(v) <= set(t) for t in tasti): err.append(f"{com}: {v} non stanno nello stesso cerchio")
        # l'ultimo tasto apre il suo luogo
        k = next(k for k, v in sorted(g.items()) if len(v) == 2 and "bologna" not in k[0])
        await pg.evaluate("c=>SCORRI.mappaComune(c)", k[0]); await pg.wait_for_timeout(1500)
        nome = await pg.evaluate("ids=>{let r='';SCORRI.carta().eachLayer(x=>{const q=x.getPopup&&x.getPopup();if(q&&ids.every(i=>String(q.getContent()).includes(i))){x.openPopup();const t=[...document.querySelectorAll('.leaflet-popup button[data-p]')].pop();r=t.textContent;}});return r}", g[k])
        await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/stesso-punto.png")
        await pg.evaluate("()=>[...document.querySelectorAll('.leaflet-popup button[data-p]')].pop().click()"); await pg.wait_for_timeout(1500)
        t = await pg.evaluate("()=>document.getElementById('scheda').innerText")
        if not nome or nome.replace(" ›", "")[:20] not in t: err.append(f"il tasto «{nome}» non apre la sua scheda")
        await b.close()
    print(f"stesso punto: {visti} gruppi provati,", "tutto a posto" if not err else "ERRORI " + " · ".join(err[:8])); return bool(err)

sys.exit(asyncio.run(main()))
