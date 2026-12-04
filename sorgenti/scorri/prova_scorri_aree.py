#!/usr/bin/env python3
"""Prova delle aree in Scorri (v30; Stefano 4/12/2026 10:30: «se sono nella scheda della Tuscia… ok vedere i comuni, ma
poi voglio vedere anche rapidamente tutte le attrazioni della Tuscia. Se dalla scheda della Tuscia clicco mappa mi aspetto
la mappa della Tuscia e invece vado su tutta Italia. Correggi su tutta la guida»).

Per una zona tradizionale (Tuscia, Langhe), una provincia (Viterbo) e una regione (Lazio):
- dalla scheda, «Vedi i luoghi»: elenco dei luoghi (attrazioni) di quell'area, con il nome dell'area in «Dove»;
- il tasto «Comuni» resta dentro l'area;
- dalla scheda, «Mappa»: la mappa inquadra l'area, non tutta l'Italia, e mostra solo i suoi luoghi;
- dall'elenco per zone/regioni, entrare in un riquadro apre la vista vera dell'area (i «Luoghi» e la mappa restano lì).
Uso: python3 sorgenti/scorri/prova_scorri_aree.py   (legge i file dalla cartella di achplaces, nessun server)
"""
import asyncio
import pathlib
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prova_scorri_giro import dal_disco  # noqa: E402

URL = "http://prova.locale/scorri/index.html"
AREE = ["z:tuscia", "z:langhe", "v:VT", "r:lazio"]


async def main():
    esiti = []

    def ok(c, t):
        esiti.append((bool(c), t))

    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.route("**/*", dal_disco)
        errori = []
        pg.on("pageerror", lambda e: errori.append(str(e)))

        async def carica():
            await pg.goto(URL)
            await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
            await pg.wait_for_timeout(1200)

        async def scheda(cod):
            await pg.evaluate(f"(()=>{{const a=document.createElement('button');a.dataset.area={cod!r};document.body.appendChild(a);a.click();a.remove()}})()")
            await pg.wait_for_timeout(700)

        await carica()
        for cod in AREE:
            info = await pg.evaluate(f"(()=>{{const A=SCORRI.areaTutta({cod!r});const la=A.ps.map(p=>p.lat).filter(Boolean),lo=A.ps.map(p=>p.lng).filter(Boolean);"
                                     f"return {{n:A.ps.length,nome:A.nome,b:[Math.min(...la),Math.min(...lo),Math.max(...la),Math.max(...lo)]}}}})()")
            await scheda(cod)
            await pg.click("#scheda [data-av=elenco]")
            await pg.wait_for_timeout(1200)
            r = await pg.evaluate("({n:CUR.length,g:SCORRI.stato.grp,dove:(document.querySelector('.dove b, [data-dove] b')||{}).textContent||document.body.innerText.slice(0,200)})")
            ok(r["n"] == info["n"], f"{cod}: «Vedi i luoghi» mostra solo i {info['n']} luoghi dell'area ({r['n']})")
            ok(r["g"] == "p", f"{cod}: si vedono i luoghi, le attrazioni ({r['g']})")
            ok(info["nome"].split()[0] in r["dove"] or info["nome"] in await pg.evaluate("document.body.innerText"), f"{cod}: «Dove» dice {info['nome']}")
            lv = await pg.evaluate("SCORRI.LVv()")
            ok("c" in lv, f"{cod}: c'è il tasto Comuni dentro l'area {lv}")
            await scheda(cod)
            await pg.click("#scheda [data-av=mappa]")
            await pg.wait_for_timeout(2500)
            m = await pg.evaluate("(()=>{const c=SCORRI.carta();if(!c)return null;const B=c.getBounds();return [B.getSouth(),B.getWest(),B.getNorth(),B.getEast()]})()")
            bb = info["b"]
            ok(m is not None, f"{cod}: la mappa si apre")
            if m:
                largo = (m[2] - m[0]) < 6 and (m[3] - m[1]) < 6
                dentro = m[0] <= bb[0] + .05 and m[2] >= bb[2] - .05 and m[1] <= bb[1] + .05 and m[3] >= bb[3] - .05
                ok(largo, f"{cod}: la mappa inquadra l'area, non l'Italia ({[round(x, 2) for x in m]})")
                ok(dentro, f"{cod}: tutti i luoghi dell'area stanno nella mappa")
            await carica()

        # dall'elenco per zone: entrare nella Tuscia
        await pg.evaluate("SCORRI.stato.zona='tutti';SCORRI.stato.grp='z';SCORRI.stato.drill=[];SCORRI.stato.vista='elenco'")
        await pg.evaluate("(()=>{const b=[...document.querySelectorAll('[data-lvl]')].find(x=>x.dataset.lvl==='z');if(b)b.click()})()")
        await pg.wait_for_timeout(1200)
        t = await pg.evaluate("(()=>{const a=[...document.querySelectorAll('.acard')].find(x=>/Tuscia/.test(x.textContent));if(!a)return false;a.querySelector('h4,b,h3')?a.click():a.click();return true})()")
        ok(t, "elenco per zone: c'è il riquadro della Tuscia")
        await pg.wait_for_timeout(1200)
        r = await pg.evaluate("({z:SCORRI.stato.zona,g:SCORRI.stato.grp,n:CUR.length})")
        tus = await pg.evaluate("SCORRI.areaTutta('z:tuscia').ps.length")
        ok(r["n"] == tus and r["g"] == "c", f"entrando nella Tuscia si vedono i suoi comuni e la vista è la Tuscia ({r['g']}, {r['n']} luoghi)")
        await pg.evaluate("(()=>{const b=[...document.querySelectorAll('[data-lvl]')].find(x=>x.dataset.lvl==='p');if(b)b.click()})()")
        await pg.wait_for_timeout(800)
        r = await pg.evaluate("({g:SCORRI.stato.grp,n:CUR.length})")
        ok(r["g"] == "p" and r["n"] == tus, f"poi «Luoghi»: tutte le attrazioni della Tuscia ({r['n']})")
        # v36 (Stefano 4/12 19:30 «non c'è modo di uscire da questa pagina, Azzera filtri non funziona»)
        tot = await pg.evaluate("SCORRI.areaTutta('tutti')?0:0") if False else None
        for cod, come in (("v:SU", "azzera"), ("z:tuscia", "chip")):
            await carica()
            await scheda(cod)
            await pg.click("#scheda [data-av=elenco]")
            await pg.wait_for_timeout(1000)
            dentro = await pg.evaluate("CUR.length")
            ha = await pg.evaluate("!!document.querySelector('.attivi [data-af=zona]')")
            ok(ha, f"{cod}: nella barra dei filtri c'è l'area con la ✕")
            if come == "azzera":
                await pg.click(".attivi [data-azz]")
            else:
                await pg.click(".attivi [data-af=zona]")
            await pg.wait_for_timeout(1000)
            r = await pg.evaluate("({z:SCORRI.stato.zona,n:CUR.length})")
            ok(r["z"] == "tutti" and r["n"] > dentro, f"{cod}: con «{come}» si esce e si torna a tutta la guida ({r})")
            # anche dal pannello Filtri
            await scheda(cod)
            await pg.click("#scheda [data-av=elenco]")
            await pg.wait_for_timeout(800)
            await pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Filtri/.test(x.textContent)&&x.offsetParent);if(b)b.click()})()")
            await pg.wait_for_timeout(600)
            fatto = await pg.evaluate("(()=>{const b=[...document.querySelectorAll('[data-azz]')].find(x=>x.offsetParent&&/Azzera tutto/.test(x.textContent));if(!b)return false;b.click();return true})()")
            await pg.wait_for_timeout(800)
            r = await pg.evaluate("SCORRI.stato.zona")
            ok(fatto and r == "tutti", f"{cod}: «Azzera tutto» nel pannello Filtri esce dall'area ({fatto}, {r})")
        ok(not errori, f"nessun errore JavaScript {errori[:2]}")
        await b.close()
    for buono, t in esiti:
        if not buono:
            print("NO ", t)
    n = sum(1 for e in esiti if e[0])
    print(f"prova aree Scorri: {n} su {len(esiti)} riuscite")
    sys.exit(0 if n == len(esiti) else 1)


if __name__ == "__main__":
    asyncio.run(main())
