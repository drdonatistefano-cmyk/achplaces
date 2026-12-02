#!/usr/bin/env python3
"""Prova del prototipo «Scorri» di Places (MODELLO-SCORRI 2.7 e 5.4-5.5).

1. I pezzi copiati dalla guida sono ancora uguali all'index.html pubblicato (se la guida cambia, si rilancia costruisci.py).
2. I numeri sono quelli della guida vera: si apre la guida (index.html con #zona) e il prototipo nello stesso browser e si
   confrontano, zona per zona, i numeri di ogni categoria, dell'ingresso, di «ideale per» e del tempo.
3. Ogni scheda vera (luogo/, comune/) a cui il prototipo manda esiste nella mappa del sito; i tondini delle guide e il piè di
   pagina ci sono.

Il browser legge i file dalla cartella di achplaces (nessun server). Uso: python3 sorgenti/scorri/prova_scorri.py
"""
import asyncio
import mimetypes
import pathlib
import re
import sys

from playwright.async_api import async_playwright

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent.parent
sys.path.insert(0, str(QUI))
import costruisci  # noqa: E402

ZONE = ["bologna-bo", "provincia-bo", "imola-bo", "provincia-fi", "firenze-fi", "provincia-rm", "provincia-ca", "provincia-na",
        "provincia-to+provincia-cn", "tutti"]
BASE = "http://prova.locale/"
GRUPPI = [("g-cat", "cat", ["arch", "mon", "sacro", "musei", "nat", "trad"]), ("g-price", "price", None),
          ("g-ideal", "ideal", None), ("g-time", "time", ["short", "mid", "long"])]

ok = tot = 0


def prova(nome, cond, dettaglio=""):
    global ok, tot
    tot += 1
    ok += bool(cond)
    if not cond:
        print("KO", nome, dettaglio)


async def dal_disco(route):
    u = route.request.url
    if not u.startswith(BASE):
        return await route.fulfill(status=204, body=b"")   # niente rete: tessere, statistiche, biglietti esterni
    rel = u[len(BASE):].split("?")[0].split("#")[0] or "index.html"
    f = RADICE / rel
    if f.is_dir():
        f = f / "index.html"
    if not f.exists():
        return await route.fulfill(status=404, body=b"")
    await route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")


def numero(t):
    t = re.sub(r"[^\d]", "", t or "")
    return int(t) if t else 0


async def numeri_guida(b, zona):
    pg = await b.new_page(viewport={"width": 1280, "height": 900})
    await pg.route("**/*", dal_disco)
    await pg.goto(BASE + "index.html#" + zona)
    await pg.wait_for_function("document.querySelectorAll('#g-cat .qc').length===6&&document.querySelectorAll('#g-time .qc').length===3", timeout=60000)
    await pg.wait_for_timeout(1200)
    r = await pg.evaluate("""()=>{const o={};for(const id of ['g-cat','g-price','g-ideal','g-time'])
        o[id]=[...document.querySelectorAll('#'+id+' .qc')].map(b=>[b.querySelector('.t.lg').textContent,b.querySelector('small').textContent]);
        o.kick=document.getElementById('kicktxt').textContent;return o}""")
    await pg.close()
    return r


async def main():
    guida = (RADICE / "index.html").read_text(encoding="utf-8")
    pagina = (RADICE / "scorri" / "index.html").read_text(encoding="utf-8")
    # 1. pezzi uguali
    for nome, testo in costruisci.pezzi(guida):
        prova(f"pezzo «{nome}» uguale alla guida", testo in pagina, "(rilanciare sorgenti/scorri/costruisci.py)")
    prova("pagina con noindex", 'name="robots" content="noindex' in pagina)
    for g in ("achevents.com", "achdinners.com", "achdishes.com"):
        prova(f"tondino {g}", f'href="https://{g}/"' in pagina)
    for l in ("/chi-siamo/", "/privacy/", "/sostenitori/"):
        prova(f"piè di pagina {l}", l in pagina)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pr = await b.new_page(viewport={"width": 1280, "height": 900})
        errori = []
        pr.on("pageerror", lambda e: errori.append(str(e)))
        await pr.route("**/*", dal_disco)
        await pr.goto(BASE + "scorri/index.html")
        await pr.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=60000)
        for zona in ZONE:
            g = await numeri_guida(b, zona)
            n = await pr.evaluate(f"""()=>{{SCORRI.cambiaZona({zona!r});const N=SCORRI.contaFiltri();
                return {{N,ID:IDEAL.map(x=>[x[0],x[2]]),PR:PRICE.map(x=>[x[0],x[2]]),tot:SCORRI.lista().length,nome:SCORRI.V0().name,
                  tab:+((document.querySelector('#sezioni button.on small')||{{}}).textContent||'0').replace(/\\./g,'')}}}}""")
            somma = 0
            for idg, campo, chiavi in GRUPPI:
                righe = g[idg]
                if chiavi is None:
                    nomi = {t: k for k, t in (n["ID"] if campo == "ideal" else n["PR"])}
                    chiavi = [nomi.get(t, t) for t, _ in righe]
                prova(f"{zona}: stesse voci in {campo}", len(chiavi) == len(righe), f"{chiavi} / {righe}")
                for (t, num), k in zip(righe, chiavi):
                    mio = n["N"][campo].get(k, 0)
                    prova(f"{zona}: {campo} «{t}»", mio == numero(num), f"guida {numero(num)}, prototipo {mio}")
                    if campo == "cat":
                        somma += mio
            prova(f"{zona}: «Tutto» = somma delle categorie", n["tab"] == somma == n["tot"], f"linguetta {n['tab']}, somma {somma}, elenco {n['tot']}")
            print(f"  {zona:28s} guida «{g['kick'].replace('Ach' + chr(39) + 's Places Guide · ', '')}» · prototipo «{n['nome']}»: {n['tot']} luoghi")
        # 3. schede vere: ogni link luogo/ e comune/ del prototipo è nella mappa del sito
        await pr.evaluate("SCORRI.cambiaZona('provincia-bo');SCORRI.tutto()")
        await pr.wait_for_timeout(2500)
        sitemap = (RADICE / "sitemap-1.xml").read_text(encoding="utf-8")
        link = await pr.evaluate("()=>[...document.querySelectorAll('a[href*=\"achplaces.com/\"]')].map(a=>a.href)")
        schede = [u for u in link if "/luogo/" in u or "/comune/" in u]
        prova("ci sono schede vere nell'elenco", len(schede) > 0)
        mancano = [u for u in schede if f"<loc>{u}</loc>" not in sitemap]
        prova("le schede vere esistono", not mancano, str(mancano[:5]))
        prova("nessun link all'anteprima", not any("servizi.achplaces.com" in u for u in link))
        prova("nessun errore JavaScript", not errori, str(errori[:3]))
        await b.close()
    print(f"prova scorri Places: {ok} su {tot} riuscite")
    return 0 if ok == tot else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
