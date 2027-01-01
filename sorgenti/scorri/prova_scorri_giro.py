#!/usr/bin/env python3
"""Giro di prova del prototipo «Scorri» di Places (MODELLO-SCORRI 5.4): apre scorri/index.html in un browser vero su
telefono, iPad e PC, tocca le parti principali e cerca errori JavaScript, «undefined», «NaN», «null» e link vuoti.
Salva le foto in /tmp/scorri-*.png.

Uso: avviare prima un server nella cartella di achplaces (python3 -m http.server 8765), poi
     python3 sorgenti/scorri/prova_scorri_giro.py [URL]
"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

import mimetypes
import pathlib
RADICE = pathlib.Path(__file__).resolve().parent.parent.parent
# senza argomento il browser legge i file dalla cartella di achplaces (nessun server): http://prova.locale/…
URL = sys.argv[1] if len(sys.argv) > 1 else "http://prova.locale/scorri/index.html"


async def dal_disco(route):
    u = route.request.url
    if not u.startswith("http://prova.locale/"):
        if "tile.openstreetmap.org" in u:
            return await route.fulfill(status=204, body=b"")
        return await route.continue_()
    rel = u.split("http://prova.locale/", 1)[1].split("?")[0].split("#")[0] or "index.html"
    f = RADICE / rel
    if f.is_dir():
        f = f / "index.html"
    if not f.exists():
        return await route.fulfill(status=404, body=b"")
    await route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
MISURE = {"telefono": (390, 844), "ipad": (820, 1180), "pc": (1440, 900)}
SPIE = r"/\bundefined\b|\bNaN\b|\bnull\b/"


async def giro(b, nome, w, h, errori):
    pg = await b.new_page(viewport={"width": w, "height": h})
    if URL.startswith("http://prova.locale/"):
        await pg.route("**/*", dal_disco)
    pg.on("pageerror", lambda e: errori.append(f"{nome}: errore JS {e}"))
    pg.on("console", lambda m: errori.append(f"{nome}: console {m.text}") if m.type == "error" and "favicon" not in m.text and "404" not in m.text else None)
    # le foto mancanti si tolgono da sole (onerror); gli altri 404 sono errori
    pg.on("response", lambda r: errori.append(f"{nome}: 404 {r.url}") if r.status == 404 and "/f/" not in r.url else None)
    await pg.goto(URL)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(2500)

    async def spia(dove):
        t = await pg.evaluate(f"()=>{{const m=document.body.innerText.match({SPIE});return m?m[0]:''}}")
        if t:
            errori.append(f"{nome} {dove}: scritta «{t}» nella pagina")
        vuoti = await pg.evaluate("()=>[...document.querySelectorAll('a[href]')].filter(a=>!a.getAttribute('href')||a.getAttribute('href')==='#').length")
        if vuoti:
            errori.append(f"{nome} {dove}: {vuoti} link vuoti")

    await spia("elenco")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-1-elenco.png")
    # a scomparsa: scendendo la barra delle viste sparisce, risalendo torna
    await pg.evaluate("()=>{const p=document.querySelector('.pagina');p.scrollTop=40;p.dispatchEvent(new Event('scroll'));p.scrollTop=400;p.dispatchEvent(new Event('scroll'))}")
    await pg.wait_for_timeout(400)
    giu = await pg.evaluate("document.body.classList.contains('compatta')")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-1b-scomparsa.png")
    await pg.evaluate("()=>{const p=document.querySelector('.pagina');p.scrollTop=300;p.dispatchEvent(new Event('scroll'));p.scrollTop=0;p.dispatchEvent(new Event('scroll'))}")
    await pg.wait_for_timeout(400)
    su = await pg.evaluate("document.body.classList.contains('compatta')")
    if not giu or su:
        errori.append(f"{nome}: barra a scomparsa non va (giù {giu}, su {su})")
    # ogni categoria: il numero della linguetta deve essere quello dell'elenco
    tabs = await pg.evaluate("()=>[...document.querySelectorAll('#sezioni button')].length")
    for i in range(tabs):
        await pg.click("#sezioni button >> nth=0")
        await pg.click(f"#sezioni button >> nth={i}")
        await pg.wait_for_timeout(250)
        r = await pg.evaluate("()=>{const b=document.querySelector('#sezioni button.on'),n=(b.querySelector('small')||{}).textContent||'0';return [b.textContent,+n.replace(/\\./g,''),SCORRI.lista().length]}")
        if r[1] != r[2]:
            errori.append(f"{nome}: la linguetta {r[0]!r} dice {r[1]} ma l'elenco ne ha {r[2]}")
        await spia(f"categoria {r[0]}")
    await pg.click("#sezioni button >> nth=0"); await pg.wait_for_timeout(300)      # «Tutto» toglie anche i riconoscimenti: i numeri si rifanno
    # doppia selezione: due categorie insieme = la somma dei loro numeri
    n2 = await pg.evaluate("()=>[2,3].map(i=>+document.querySelectorAll('#sezioni button')[i].querySelector('small').textContent.replace(/\\./g,''))")
    await pg.click("#sezioni button >> nth=2")
    await pg.click("#sezioni button >> nth=3")
    await pg.wait_for_timeout(300)
    r2 = await pg.evaluate("()=>[window.S.cat.size,SCORRI.lista().length]")
    if r2 != [2, sum(n2)]:
        errori.append(f"{nome}: doppia selezione: {r2} invece di [2, {sum(n2)}]")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-12-doppia.png")
    await pg.click("#sezioni button >> nth=0")
    # scorrimento
    if await pg.evaluate("matchMedia('(min-width:1100px) and (hover:hover)').matches"):
        # v17: sul PC il tocco su una scheda apre la scheda completa, senza Scorri
        await pg.click(".voce .cop >> nth=0")
        await pg.wait_for_timeout(1200)
        aperta = await pg.evaluate("!document.getElementById('scheda').hidden && !!document.querySelector('#scheda h2')")
        if not aperta:
            errori.append(f"{nome}: sul PC il tocco sulla scheda non apre la scheda completa")
        if await pg.evaluate("!document.getElementById('schermo').hidden"):
            errori.append(f"{nome}: sul PC si è aperto lo Scorri")
        await pg.screenshot(path=f"/tmp/scorri-{nome}-2-scheda-pc.png")
        await pg.evaluate("document.getElementById('scheda').hidden=true")
    else:
        await pg.click(".voce .cop >> nth=0")      # v13: lo Scorri parte toccando una scheda
        await pg.wait_for_timeout(1200)
        await spia("scorri")
        await pg.screenshot(path=f"/tmp/scorri-{nome}-2-scorri.png")
        await pg.keyboard.press("ArrowDown")
        await pg.wait_for_timeout(700)
        await pg.keyboard.press("Escape")
    # dentro il comune
    await pg.click(".voce .vcom >> nth=0")
    await pg.wait_for_timeout(1500)
    await spia("comune")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-3-comune.png")
    await pg.click("#lind")
    # Indietro e Azzera: categoria, poi un tipo; Indietro toglie il tipo, Azzera toglie tutto
    await pg.click("#sezioni button >> nth=4")
    await pg.wait_for_timeout(300)
    await pg.click("#filtri .chip >> nth=2")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-11-attivi.png")
    a = await pg.evaluate("()=>[SCORRI.stato.grp,[...window.S.cat],[...window.S.sub].length]")
    await pg.go_back()                          # v13: «Indietro» è la freccia del browser
    await pg.wait_for_timeout(300)
    b2 = await pg.evaluate("()=>[[...window.S.cat],[...window.S.sub].length]")
    if not (a[2] == 1 and b2[1] == 0 and b2[0] == a[1]):
        errori.append(f"{nome}: Indietro non torna al passo prima ({a} → {b2})")
    await pg.click(".attivi [data-azz]")
    await pg.wait_for_timeout(300)
    c3 = await pg.evaluate("()=>[window.S.cat.size,window.S.sub.size,!!document.querySelector('.attivi [data-azz]')]")
    if c3 != [0, 0, False]:
        errori.append(f"{nome}: Azzera tutto non azzera ({c3})")
    # la scheda completa, dall'elenco e dallo scorrimento
    await pg.evaluate("document.querySelector('.voce .apri').click()")      # 27/12/2026: nelle schede strette il tasto è nascosto (la card intera apre già)
    await pg.wait_for_timeout(900)
    await spia("scheda completa")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-7-scheda.png")
    t = await pg.evaluate("()=>[...document.querySelectorAll('#scheda [data-chiudi]')].map(b=>b.textContent)")
    if not any("Chiudi" in x for x in t) or not any("Torna indietro" in x for x in t):
        errori.append(f"{nome}: la scheda non ha Chiudi e Torna indietro scritti ({t})")
    await pg.keyboard.press("Escape")
    # tutti i tipi (il sottomenu completo)
    await pg.click("#filtrib")
    await pg.wait_for_timeout(400)
    await pg.click("#filtrifoglio [data-m=sub]")   # v13: i tipi stanno dentro «Filtri»
    await pg.wait_for_timeout(400)
    await spia("tutti i tipi")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-8-tipi.png")
    await pg.keyboard.press("Escape")
    # aggregatore: + fino alle province, poi dentro un riquadro
    await pg.evaluate("SCORRI.cambiaZona('provincia-bo')")
    await pg.click("#gruppob")              # v13: i livelli si scelgono dal menu centrale
    await pg.wait_for_timeout(300)
    await pg.click("#foglio [data-g=c]")
    await pg.wait_for_timeout(500)
    await spia("aggregato comuni")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-9-comuni.png")
    await pg.click(".acard .an >> nth=0")
    await pg.wait_for_timeout(500)
    r3 = await pg.evaluate("()=>[SCORRI.stato.vista,/-bo$/.test(SCORRI.stato.comAperto)]")      # 1/1/2027: toccare il riquadro apre la scheda del comune
    if r3 != ["luogo", True]:
        errori.append(f"{nome}: il riquadro non si apre ({r3})")
    await spia("dentro il riquadro")
    await pg.evaluate("window.S.cat.clear();SCORRI.stato.drill=[];SCORRI.tutto()")
    await pg.evaluate("SCORRI.cambiaZona('tutti');SCORRI.stato.grp='z';SCORRI.stato.drill=[];SCORRI.tutto()")
    await pg.wait_for_timeout(1200)
    await spia("zone")
    await pg.screenshot(path=f"/tmp/scorri-{nome}-10-zone.png")
    await pg.evaluate("SCORRI.stato.grp='p';SCORRI.stato.drill=[];SCORRI.cambiaZona('bologna-bo')")
    # filtri
    await pg.click("#filtrib")                    # v13: «Filtri» in alto apre il menu dei filtri
    await pg.wait_for_timeout(400)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-4-filtri.png")
    await spia("filtri")
    await pg.click("#filtrifoglio [data-m=sub]")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-4b-filtri-tipo.png")
    await pg.click("#filtrifoglio .fopz >> nth=0")
    await pg.wait_for_timeout(300)
    await pg.click("#filtrifoglio .fpiede [data-su]")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-4c-filtri-dopo.png")
    await spia("filtri dopo una scelta")
    await pg.click("#filtrifoglio .fpiede [data-azz]")
    await pg.keyboard.press("Escape")
    # zona: una provincia e tutta la guida
    await pg.click("#zonab")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-5-zona.png")
    await pg.keyboard.press("Escape")
    await pg.evaluate("SCORRI.cambiaZona('provincia-fi')")
    await pg.wait_for_timeout(800)
    await spia("Firenze")
    await pg.evaluate("SCORRI.cambiaZona('tutti')")
    await pg.wait_for_timeout(1500)
    await spia("tutta la guida")
    # mappa, che resta ferma cambiando categoria
    await pg.evaluate("SCORRI.cambiaZona('bologna-bo')")
    await pg.click("nav.basso button[data-v=mappa]")
    await pg.wait_for_timeout(2500)
    await pg.screenshot(path=f"/tmp/scorri-{nome}-6-mappa.png")
    c1 = await pg.evaluate("()=>document.querySelector('.leaflet-map-pane').style.transform")
    await pg.click("#sezioni button >> nth=3")
    await pg.wait_for_timeout(800)
    c2 = await pg.evaluate("()=>document.querySelector('.leaflet-map-pane').style.transform")
    if c1 != c2:
        errori.append(f"{nome}: la mappa si è spostata cambiando categoria")
    await pg.evaluate("SCORRI.stato.vista='comuni';SCORRI.tutto()")      # 29/12/2026: ai comuni si va da «Luoghi» (raggruppa) o dal link #comuni
    await pg.wait_for_timeout(500)
    await spia("comuni")
    await pg.click("#cercab")
    await pg.fill("#q", "castello")
    await pg.wait_for_timeout(600)
    await spia("cerca")
    await pg.close()


async def main():
    errori = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nome, (w, h) in MISURE.items():
            await giro(b, nome, w, h, errori)
        await b.close()
    for e in errori:
        print("KO", e)
    print(f"giro di prova: {len(errori)} problemi su {len(MISURE)} misure")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
