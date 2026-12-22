#!/usr/bin/env python3
"""Prova dei crediti e della foto grande per le foto che NON vengono da Wikimedia Commons (22/12/2026, Stefano «Sì» alle
foto dei siti dei Comuni con licenza CC BY 4.0). Prima il credito diceva sempre «Wikimedia Commons» e la foto grande si
chiedeva solo a Wikimedia: una foto di un Comune avrebbe avuto il credito sbagliato e sarebbe rimasta piccola e sfocata.

1. dati: ogni foto propria fuori da Commons ha autore, licenza, miniatura f/ e copia grande g/ (larga almeno 300 pixel);
2. pagina: fonteFoto e fotoGrande rispondono giusto per Commons, per un sito e per la foto del comune;
3. scheda vera: il credito di una foto di un Comune porta il nome del sito e non «Wikimedia Commons».

Uso: python3 sorgenti/scorri/prova_scorri_crediti.py   (legge i file dalla cartella di achplaces, nessun server)
Esce con 0 se tutto va, 1 altrimenti."""
import asyncio
import json
import pathlib
import sys

from PIL import Image
from playwright.async_api import async_playwright

RADICE = pathlib.Path(__file__).resolve().parents[2]
BASE = "http://prova.locale/scorri/index.html"


async def main():
    from prova_scorri_giro import dal_disco
    errori, fatte = [], 0
    man = json.loads((RADICE / "manifest.json").read_text())
    foto = json.loads((RADICE / man["foto"]).read_text())
    # le foto di un sito che non è Commons, Flickr o Mapillary (quelle due non hanno ancora la copia grande); le foto date
    # dall'ente stesso non hanno crediti per decisione di Stefano (20/11/2026) e qui non entrano
    fuori = {k: v for k, v in foto.items() if len(v) == 5 and (v[3] or "").startswith("http")
             and not any(x in v[3] for x in ("commons.wikimedia.org/", "flickr.com/", "mapillary.com/"))}
    cred = {}
    for nome in man.get("cr", {}).values():
        cred.update(json.loads((RADICE / nome).read_text()))
    for g in sorted((RADICE / "g").glob("*.webp")) if (RADICE / "g").exists() else []:
        c = cred.get(g.stem)
        if not c or len(c) < 5 or not c[4]:
            errori.append(f"dati: g/{g.name} senza il segno nei crediti (la pagina non la userebbe)")
    for k, v in fuori.items():
        if not str(v[1]).strip() or not str(v[2]).strip():
            errori.append(f"dati: {k} senza autore o licenza")
        if not (RADICE / "f" / (k + ".webp")).exists():
            errori.append(f"dati: {k} senza miniatura f/")
        g = RADICE / "g" / (k + ".webp")
        if not g.exists():
            errori.append(f"dati: {k} senza copia grande g/")
        elif Image.open(g).size[0] < 300:
            errori.append(f"dati: {k} copia grande troppo piccola")
    fatte += 1
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.route("**/*", dal_disco)
        pg.on("pageerror", lambda e: errori.append(f"pagina: errore JS {e}"))
        uno = sorted(fuori)[0] if fuori else ""
        await pg.goto(BASE + ("#luogo-" + uno if uno else ""))
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate("""()=>{var CRED=SCORRI.CRED(),fonteFoto=SCORRI.fonteFoto,fotoGrande=SCORRI.fotoGrande;CRED["zz-xx--sito"]=["Comune di Prova","CC BY 4.0","https://www.comune.prova.xx.it/it/luoghi/1","",1];
          CRED["zz-xx--flickr"]=["Sempronio","CC BY 2.0","https://www.flickr.com/photos/1/2"];
          CRED["zz-xx--commons"]=["Tizio","CC BY-SA 4.0","https://commons.wikimedia.org/wiki/File:Prova di foto.jpg",""];
          CRED["zz-xx--comune"]=["Caio","CC0","https://commons.wikimedia.org/wiki/File:Paese.jpg","Prova"];
          return [fonteFoto("https://commons.wikimedia.org/wiki/File:X.jpg"),fonteFoto("https://www.comune.prova.xx.it/a"),fonteFoto(""),
                  fotoGrande("zz-xx--sito"),fotoGrande("zz-xx--commons"),fotoGrande("zz-xx--comune"),
                  fotoGrande("zz-xx--flickr"),fonteFoto("https://www.flickr.com/photos/1/2"),fonteFoto("https://www.mapillary.com/app/?pKey=1")]}""")
        attesi = ["Wikimedia Commons", "comune.prova.xx.it", "Wikimedia Commons", "../g/zz-xx--sito.webp"]
        for i, a in enumerate(attesi):
            if r[i] != a:
                errori.append(f"pagina: caso {i} dà {r[i]!r}, atteso {a!r}")
        if not r[4].startswith("https://upload.wikimedia.org/wikipedia/commons/thumb/") or not r[4].endswith("/500px-Prova_di_foto.jpg"):
            errori.append(f"pagina: foto grande di Commons sbagliata {r[4]!r}")
        if r[6] != "" or r[7] != "Flickr" or r[8] != "Mapillary":
            errori.append(f"pagina: Flickr e Mapillary sbagliati {r[6:]!r}")
        if r[5] != "":
            errori.append("pagina: la foto del comune non deve avere la foto grande del luogo")
        fatte += 1
        if uno:
            sito = fuori[uno][3].split("/")[2].replace("www.", "")
            try:
                await pg.wait_for_selector(".fcred", timeout=15000)
                t = await pg.evaluate("()=>document.querySelector('.fcred').textContent")
                if sito not in t or "Wikimedia Commons" in t or fuori[uno][1] not in t:
                    errori.append(f"scheda: credito di {uno} sbagliato: {t!r}")
            except Exception as e:
                errori.append(f"scheda: credito di {uno} non comparso ({type(e).__name__})")
        fatte += 1
        await pg.close()
        await b.close()
    for e in errori[:20]:
        print("ERRORE", e)
    print(f"prova crediti Scorri: {fatte - len({e.split(':')[0] for e in errori})} su {fatte} riuscite ({len(fuori)} foto fuori da Commons)")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    sys.exit(asyncio.run(main()))
