#!/usr/bin/env python3
"""Prova dei link diretti del nuovo sito (Scorri), 3/12/2026 (Stefano 20:09: «adesso c'è il nuovo sito, rivedi tutti i
link»). Le lettere mandano a achplaces.com/scorri/#<comune> o #luogo-<id>: la pagina deve aprirsi lì, senza errori;
un link sconosciuto apre la pagina come sempre.

Uso: python3 sorgenti/scorri/prova_scorri_link.py   (legge i file dalla cartella di achplaces, nessun server)
Esce con 0 se tutto va, 1 altrimenti.
"""
import asyncio
import sys

from playwright.async_api import async_playwright

from prova_scorri_giro import dal_disco

BASE = "http://prova.locale/scorri/index.html"
COMUNE = "san-giovanni-in-persiceto-bo"


async def apri(b, frammento, errori, nome):
    pg = await b.new_page(viewport={"width": 390, "height": 844})
    await pg.route("**/*", dal_disco)
    pg.on("pageerror", lambda e: errori.append(f"{nome}: errore JS {e}"))
    await pg.goto(BASE + frammento)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(2500)
    return pg


async def main():
    errori = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1. comune
        pg = await apri(b, "#" + COMUNE, errori, "comune")
        st = await pg.evaluate("()=>({v:SCORRI.stato.vista,c:SCORRI.stato.comAperto})")
        if st["v"] != "luogo" or st["c"] != COMUNE:
            errori.append(f"comune: la pagina non si apre su {COMUNE} (vista {st['v']}, comune {st['c']})")
        testo = await pg.evaluate("()=>document.getElementById('vista').innerText")
        if "Persiceto" not in testo:
            errori.append("comune: il nome del comune non compare nella pagina")
        await pg.screenshot(path="/tmp/scorri-link-comune.png")
        # un luogo dello stesso comune, preso dai dati della pagina
        lid = await pg.evaluate(f"()=>{{const c=SCORRI.G().COMUNI.find(x=>x.slug==='{COMUNE}');return c&&c.places.length?String(c.places[0].id):''}}")
        nome_luogo = await pg.evaluate(f"()=>{{const c=SCORRI.G().COMUNI.find(x=>x.slug==='{COMUNE}');return c&&c.places.length?c.places[0].name:''}}")
        await pg.close()
        # 2. luogo
        if not lid:
            errori.append("luogo: nessun luogo nel comune di prova")
        else:
            pg = await apri(b, "#luogo-" + lid, errori, "luogo")
            await pg.wait_for_timeout(1500)
            vis = await pg.evaluate("()=>{const s=document.getElementById('scheda');if(!s)return false;const r=s.getBoundingClientRect();return r.height>100&&getComputedStyle(s).display!=='none'&&s.innerText.length>0}")
            testo = await pg.evaluate("()=>{const s=document.getElementById('scheda');return s?s.innerText:''}")
            if not vis or nome_luogo.split(":")[0].split("(")[0].strip()[:20] not in testo:
                errori.append(f"luogo: la scheda di {lid} ({nome_luogo}) non si apre")
            await pg.screenshot(path="/tmp/scorri-link-luogo.png")
            await pg.close()
        # 3. luogo che il nuovo sito non ha: si apre il comune
        pg = await apri(b, "#luogo-bologna-bo--luogo-che-non-c-e", errori, "vecchio")
        st = await pg.evaluate("()=>({v:SCORRI.stato.vista,c:SCORRI.stato.comAperto})")
        if st["c"] != "bologna-bo":
            errori.append(f"vecchio: un luogo della guida di prima non apre il suo comune ({st})")
        # 27/12/2026: tutti i luoghi di Bologna si aprono anche col nome intero, come li scrivono il viaggio e le altre guide
        male = await pg.evaluate("""async()=>{const c=SCORRI.G().COMUNI.find(x=>x.slug==='bologna-bo'),m=[];for(const p of c.places){location.hash='#luogo-bologna-bo--'+p.id;await new Promise(r=>setTimeout(r,60));
          const h=document.querySelector('#scheda .shero h2');if(document.getElementById('scheda').hidden||!h||h.textContent.trim()!==p.name)m.push(p.id)}return [c.places.length,m]}""")
        if male[0] < 70 or male[1]:
            errori.append(f"Bologna: {len(male[1])} schede su {male[0]} non si aprono dal link: {male[1][:4]}")
        await pg.close()
        # 4. link sconosciuto: pagina normale, nessun errore
        pg = await apri(b, "#comune-che-non-esiste-xx", errori, "sconosciuto")
        v = await pg.evaluate("()=>SCORRI.stato.vista")
        if v == "luogo":
            errori.append("sconosciuto: un link sbagliato apre un comune")
        await pg.close()
        await b.close()
    # 27/12/2026: le schede di Bologna scritte nella pagina sono quelle del sorgente
    import pathlib
    q = pathlib.Path(__file__).resolve().parents[2]; bl = lambda s: s[s.index("const PLACES = ["):s.index("\n];", s.index("const PLACES = ["))]
    if bl((q / "index.html").read_text(encoding="utf-8")) != bl((q / "sorgenti/data/places-bologna.js").read_text(encoding="utf-8")): errori.append("Bologna: index.html ha schede vecchie (python3 sorgenti/porta.py)")
    for e in errori:
        print("ERRORE", e)
    print(f"prova_scorri_link: {4 - len({e.split(':')[0] for e in errori})} su 4 riuscite")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
    sys.exit(asyncio.run(main()))
