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


async def carica_di_nuovo(pg):
    await pg.goto(URL)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(1500)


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

    # v28 (Stefano 4/12 09:27): l'elenco resta con le foto, niente disegno
    r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.voce .cop')].slice(0,30);
      return {n:c.length, dis:c.filter(x=>x.querySelector('svg.dis')).length, foto:c.filter(x=>x.querySelector(':scope>img')).length}}""")
    ok(r["n"] > 0 and r["dis"] == 0, f"elenco: nessun disegno ({r['dis']} su {r['n']})")
    ok(r["foto"] > 0, f"elenco: le foto ci sono ({r['foto']} su {r['n']})")

    # v29b (Stefano 4/12 10:15): senza foto, nell'elenco e nella scheda completa il disegno a carboncino
    sid = await pg.evaluate("SCORRI.senzaFoto()")
    ok(sid, f"c'è un luogo senza foto per la prova ({sid})")
    if sid:
        h = await pg.evaluate(f"SCORRI.voce({sid!r})")
        ok("svg class=\"dis\"" in h and "<img" not in h, "elenco: senza foto c'è il disegno")
        await pg.evaluate(f"SCORRI.apriScheda({sid!r})")
        await pg.wait_for_timeout(800)
        r = await pg.evaluate("(()=>{const h=document.querySelector('#scheda .shero');return h?{dis:!!h.querySelector('svg.dis'),senza:h.classList.contains('senzafoto')}:null})()")
        ok(r and r["dis"] and r["senza"], f"scheda completa: senza foto c'è il disegno ({r})")
        await pg.evaluate("document.getElementById('scheda').hidden=true")

    # v31 (Stefano 4/12 10:34 «non più foto identiche di rito, un ritratto del luogo in carboncino»)
    ic, ip = await pg.evaluate("[SCORRI.fotoComune1(),SCORRI.fotoPropria1()]")
    hc = await pg.evaluate(f"SCORRI.voce({ic!r})")
    hp = await pg.evaluate(f"SCORRI.voce({ip!r})")
    ok(ic and "<img" not in hc and 'class="dis"' in hc and "/f/@" not in hc, f"elenco: con la sola foto del comune c'è il ritratto a carboncino ({ic})")
    ok(ip and "<img" in hp, f"elenco: con la foto sua il luogo la tiene ({ip})")

    # 29/12/2026 (prototipo «Elenco»): nell'elenco solo foto, cuore, nome, comune e una riga; il tasto «Foto» è nella scheda (sotto)
    r = await pg.evaluate("""()=>{const v=[...document.querySelectorAll('.voce')].slice(0,30);
      return {n:v.length,giuste:v.filter(x=>x.querySelectorAll('button').length===3&&!x.querySelector('a')&&x.querySelector('.salva')&&x.querySelector('h4 .apri').textContent&&x.querySelector('.vcom').textContent&&x.querySelector('.vd').textContent).length}}""")
    ok(r["n"] > 0 and r["giuste"] == r["n"], f"elenco: schede con foto, cuore, nome, comune e una riga ({r['giuste']} su {r['n']})")

    # v33 (Stefano 4/12 15:24 «il bottoncino delle foto dappertutto… e non c'è nemmeno dentro»)
    await pg.evaluate("SCORRI.apriComune('napoli-na')")
    await pg.wait_for_timeout(1500)
    r = await pg.evaluate("(()=>{const t=[...document.querySelectorAll('.ctile')];return {n:t.length,f:t.filter(x=>{const a=x.querySelector('a.cfoto');return a&&/tbm=isch/.test(a.href)}).length}})()")
    ok(r["n"] > 0 and r["f"] == r["n"], f"pagina del comune: tasto Foto in tutti i riquadri ({r['f']} su {r['n']})")
    await pg.click(".ctile .cfoto >> nth=0", modifiers=[]) if False else None
    await pg.click(".ctile .cinf >> nth=0")
    await pg.wait_for_timeout(900)
    r = await pg.evaluate("!!document.querySelector('#scheda a.sgb.sfoto[href*=\"tbm=isch\"]')")
    ok(r, "scheda completa: tasto Foto")
    await carica_di_nuovo(pg)

    # v35 (Stefano 4/12 18:08 «foto più a fuoco»): indirizzo della foto grande su Commons, senza rete
    u = await pg.evaluate("SCORRI.caricaCred('rm').then(()=>SCORRI.fotoGrande('roma-rm--colosseo-anfiteatro-flavio'))")
    ok(u == "https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/Colosseo_2020.jpg/500px-Colosseo_2020.jpg", f"foto grande da Commons: indirizzo giusto ({u})")

    # scorrimento
    if w < 700:
        await pg.click(".voce .cop >> nth=0")
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.carta')].slice(0,5);
          return {n:c.length, dis:c.filter(x=>x.querySelector('.sfondo svg.dis, .sfondo canvas.schizzo')).length,
                  foto:c.filter(x=>/url\\(/.test(x.querySelector('.sfondo').getAttribute('style')||'')).length,
                  tondi:c.filter(x=>x.querySelector('.ftondo img')).length}}""")
        ok(r["n"] > 0 and r["dis"] == r["n"], f"scorrimento: disegno in {r['dis']} schede su {r['n']}")
        ok(r["foto"] == 0, f"scorrimento: nessuna foto come sfondo ({r['foto']})")
        nf = await pg.evaluate("[...document.querySelectorAll('.carta')].slice(0,5).filter(c=>c.querySelector('.rotaia a.tasto[href*=\"tbm=isch\"]')).length")
        ok(nf == r["n"], f"scorrimento: tasto Foto in tutte le schede ({nf} su {r['n']})")
        r2 = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.carta')].slice(0,5);const b=c.map(x=>x.querySelector('.fblur')).filter(Boolean);
          return {aloni:b.length, chiari:b.filter(x=>{const s=getComputedStyle(x),f=s.filter;const m=/brightness\\(([\\d.]+)\\)/.exec(f),z=/blur\\(([\\d.]+)px/.exec(f),k=/matrix\\(([\\d.]+)/.exec(s.transform);
                    /* 9/12/2026 (velocità): l'alone si disegna in piccolo e si ingrandisce (scale 8, blur 3.75px): conta la sfocatura vista, blur × scala */
                    return m&&+m[1]>=1.1&&z&&(+z[1])*(k?+k[1]:1)>=20}).length,
                  scuro:c.filter(x=>{const g=x.querySelector('svg.dis g[stroke]');return g&&g.getAttribute('stroke')!=='#fff'}).length, n:c.length}}""")
        ok(r2["aloni"] > 0 and r2["chiari"] == r2["aloni"], f"scorrimento: colori della foto chiari e sfocati ({r2['chiari']} su {r2['aloni']})")
        nsvg = await pg.evaluate("document.querySelectorAll('.carta .sfondo svg.dis').length")
        ok(r2["scuro"] == nsvg, f"scorrimento: disegno scuro ({r2['scuro']} su {nsvg})")
        # v29 (Stefano 4/12 10:10 «carboncino»): schizzo ricavato dalla foto, disegnato davvero (pixel scuri) e visibile
        await pg.wait_for_timeout(800)
        r3 = await pg.evaluate("""()=>[...document.querySelectorAll('.carta canvas.schizzo')].slice(0,5).map(cv=>{
            const d=cv.getContext('2d').getImageData(0,0,168,168).data;let sc=0;for(let i=0;i<d.length;i+=4)if(d[i]<150)sc++;
            return {scuri:sc/(168*168),pronto:cv.classList.contains('pronto'),op:+getComputedStyle(cv).opacity}})""")
        ok(r3, f"scorrimento: schizzi dalla foto presenti ({len(r3)})")
        ok(all(x["pronto"] and x["op"] > .5 for x in r3), f"scorrimento: schizzi pronti e visibili {r3[:2]}")
        ok(all(.02 < x["scuri"] < .45 for x in r3), f"scorrimento: schizzi con tratti, né vuoti né pieni {[round(x['scuri'],3) for x in r3]}")
        tipi = await pg.evaluate("[SCORRI.usaSchizzo({tipo:'Laghi',k:'nat'},'x.webp'),SCORRI.usaSchizzo({tipo:'Castelli',k:'mon'},'x.webp'),SCORRI.usaSchizzo({tipo:'Castelli',k:'mon'},'')]")
        ok(tipi == [False, True, False], f"scorrimento: paesaggi e luoghi senza foto tengono il disegno per tipo {tipi}")
        await pg.screenshot(path=f"/tmp/scorri-disegno-{nome}-carta.png")
        esiti.append((True, f"{nome}: scorrimento, {r['tondi']} foto nel tondo su {r['n']}"))
        await pg.keyboard.press("Escape")
        await pg.goto(URL)
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(1500)

    # scheda completa
    # 27/12/2026: nelle card strette (due per riga sul telefono) il tasto «Apri» è nascosto apposta: lì la scheda si apre per nome
    if await pg.locator(".voce .apri").first.is_visible():
        await pg.locator(".voce .apri").first.click()
    else:
        await pg.evaluate("SCORRI.apriScheda(document.querySelector('.voce').dataset.pid)")
    await pg.wait_for_timeout(1200)
    r = await pg.evaluate("""()=>{const h=document.querySelector('#scheda .shero');if(!h)return null;
      return {dis:!!h.querySelector('svg.dis'),foto:/url\\(/.test(h.getAttribute('style')||''),
              chiudi:getComputedStyle(h.querySelector('.sx')).position}}""")
    ok(r and not r["dis"], f"scheda completa: niente disegno, la foto come prima ({r})")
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
