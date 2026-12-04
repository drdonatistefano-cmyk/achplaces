#!/usr/bin/env python3
"""Prova del disegno (v27: alone di colore della foto + gesso bianco) al posto della foto sfocata in Scorri (v24; Stefano 4/12/2026 08:07 «un disegno stilizzato anziché
una foto sfocata», 08:18 «Pubblica»).

Le foto della guida sono 168×168: a tutto schermo erano sfocate. Controlla, in un browser vero (telefono e PC):
- l'elenco: ogni scheda ha il disegno (.dis) e nessuna foto allargata come sfondo; dove c'è la foto, sta nel tondo;
- lo scorrimento (.carta): disegno nello sfondo, nessun url('../f/…') come sfondo, foto nel tondo;
- la scheda completa (.shero): disegno, nessuna foto come sfondo;
- ogni tipo di disegno usato esiste (nessun DIS[...] vuoto) e i tipi di luogo principali hanno il disegno giusto.
Uso: python3 sorgenti/scorri/prova_scorri_disegno.py   (legge i file dalla cartella di achplaces, nessun server)
"""
import asyncio
import pathlib
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prova_scorri_giro import dal_disco  # noqa: E402

URL = "http://prova.locale/scorri/index.html"
ATTESI = {"Castelli": "castello", "Torri": "torre", "Chiese": "chiesa", "Duomi": "chiesa", "Teatri": "teatro",
          "Ponti": "ponte", "Laghi": "acqua", "Spiagge": "mare", "Montagna": "monte", "Pittura": "museo",
          "Palazzi": "palazzo", "Borghi": "borgo", "Romani": "rovine", "Parchi": "verde"}
CAT = {"Castelli": "mon", "Torri": "mon", "Chiese": "sacro", "Duomi": "sacro", "Teatri": "mon", "Ponti": "mon",
       "Laghi": "nat", "Spiagge": "nat", "Montagna": "nat", "Pittura": "musei", "Palazzi": "mon", "Borghi": "mon",
       "Romani": "arch", "Parchi": "nat"}


async def misura(b, nome, w, h, esiti):
    pg = await b.new_page(viewport={"width": w, "height": h})
    await pg.route("**/*", dal_disco)
    errori = []
    pg.on("pageerror", lambda e: errori.append(str(e)))
    await pg.goto(URL)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(2000)

    def ok(cond, testo):
        esiti.append((bool(cond), f"{nome}: {testo}"))

    # tipi di disegno
    for sub, atteso in ATTESI.items():
        t = await pg.evaluate(f"SCORRI.tipoDis({{tipo:{sub!r},k:{CAT[sub]!r}}})")
        ok(t == atteso, f"«{sub}» → disegno {t} (atteso {atteso})")
    vuoti = await pg.evaluate("Object.keys(SCORRI.DIS).filter(k=>!SCORRI.DIS[k]||SCORRI.DIS[k].length<40)")
    ok(not vuoti, f"tutti i disegni hanno un contenuto {vuoti or ''}")

    # il tondo della foto non deve toccare i tondi delle altre guide in testa (classe «tondo», 4/12: sovrapposti)
    pos = await pg.evaluate("[...document.querySelectorAll('.guide a.tondo')].map(a=>getComputedStyle(a).position)")
    ok(pos and "absolute" not in pos, f"i tondi delle altre guide restano al loro posto {pos[:3]}")

    # v27 (Stefano 4/12 09:18 «la F, colori della foto»): la foto c'è solo come alone sfocato, il disegno è bianco
    r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.voce .cop')].slice(0,12);const b=c.map(x=>x.querySelector('.fblur')).filter(Boolean);
      return {n:c.length,aloni:b.length,sfocati:b.filter(x=>/blur\\((2\\d|[3-9]\\d)px\\)/.test(getComputedStyle(x).filter)).length,
              bianco:c.filter(x=>{const g=x.querySelector('svg.dis g[stroke]');return g&&g.getAttribute('stroke')==='#fff'}).length}}""")
    ok(r["aloni"] > 0 and r["sfocati"] == r["aloni"], f"alone della foto molto sfocato ({r['sfocati']} su {r['aloni']})")
    ok(r["bianco"] == r["n"], f"disegno bianco ({r['bianco']} su {r['n']})")

    # elenco
    r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.voce .cop')].slice(0,30);
      return {n:c.length, dis:c.filter(x=>x.querySelector('svg.dis')).length,
              grandi:c.filter(x=>x.querySelector(':scope>img')).length,
              sfondo:c.filter(x=>/url\\(/.test(x.getAttribute('style')||'')).length}}""")
    ok(r["n"] > 0 and r["dis"] == r["n"], f"elenco: disegno in {r['dis']} schede su {r['n']}")
    ok(r["grandi"] == 0 and r["sfondo"] == 0, f"elenco: nessuna foto allargata ({r['grandi']} img, {r['sfondo']} sfondi)")

    # scorrimento
    if w < 700:
        await pg.click(".voce .play >> nth=0")
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.carta')].slice(0,5);
          return {n:c.length, dis:c.filter(x=>x.querySelector('.sfondo svg.dis')).length,
                  foto:c.filter(x=>/url\\(/.test(x.querySelector('.sfondo').getAttribute('style')||'')).length,
                  tondi:c.filter(x=>x.querySelector('.ftondo img')).length}}""")
        ok(r["n"] > 0 and r["dis"] == r["n"], f"scorrimento: disegno in {r['dis']} schede su {r['n']}")
        ok(r["foto"] == 0, f"scorrimento: nessuna foto come sfondo ({r['foto']})")
        await pg.screenshot(path=f"/tmp/scorri-disegno-{nome}-carta.png")
        esiti.append((True, f"{nome}: scorrimento, {r['tondi']} foto nel tondo su {r['n']}"))
        await pg.keyboard.press("Escape")
        await pg.goto(URL)
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(1500)

    # scheda completa
    await pg.click(".voce .apri >> nth=0")
    await pg.wait_for_timeout(1200)
    r = await pg.evaluate("""()=>{const h=document.querySelector('#scheda .shero');if(!h)return null;
      return {dis:!!h.querySelector('svg.dis'),foto:/url\\(/.test(h.getAttribute('style')||''),
              chiudi:getComputedStyle(h.querySelector('.sx')).position}}""")
    ok(r and r["dis"] and not r["foto"], f"scheda completa: disegno e nessuna foto come sfondo ({r})")
    ok(r and r["chiudi"] == "absolute", "scheda completa: il tasto Chiudi resta al suo posto")
    await pg.screenshot(path=f"/tmp/scorri-disegno-{nome}-scheda.png")
    ok(not errori, f"nessun errore JavaScript {errori[:2] if errori else ''}")
    await pg.close()


async def main():
    esiti = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await misura(b, "telefono", 390, 844, esiti)
        await misura(b, "pc", 1440, 900, esiti)
        await b.close()
    for buono, t in esiti:
        if not buono:
            print("NO ", t)
    n = sum(1 for e in esiti if e[0])
    print(f"prova disegno Scorri: {n} su {len(esiti)} riuscite")
    sys.exit(0 if n == len(esiti) else 1)


if __name__ == "__main__":
    asyncio.run(main())
