#!/usr/bin/env python3
"""Prova di radice.py (Scorri pagina principale, guida di prima in /classica/; Stefano 3/12/2026 20:50).

Fa una copia del sito in una cartella temporanea (i file grandi come collegamenti, mai scritti), ci lancia radice.py
e apre le pagine in un browser vero: pagina principale, vecchi link «/#comune», inglese, guida classica, /scorri/.
Uso: python3 sorgenti/scorri/prova_radice.py      Esce con 1 se qualcosa non va.
"""
import asyncio
import mimetypes
import os
import pathlib
import re
import shutil
import sys
import tempfile

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent.parent
sys.path.insert(0, str(QUI))
import radice  # noqa: E402

ESITI = []


def prova(nome, cond, det=""):
    ESITI.append((bool(cond), nome, det))
    if not cond:
        print(f"  NO  {nome}  {det}")


def copia_sito():
    d = pathlib.Path(tempfile.mkdtemp(prefix="radice-"))
    scritti = {"index.html", "sw.js", "coord.json", "classica", "scorri"}
    for x in RADICE.iterdir():
        if x.name.startswith(".") or x.name in ("sorgenti", "README.md") or x.name in scritti:
            continue
        os.symlink(x, d / x.name)
    shutil.copyfile(RADICE / "index.html", d / "index.html")
    shutil.copytree(RADICE / "scorri", d / "scorri")
    return d


async def main():
    from playwright.async_api import async_playwright
    site = copia_sito()
    try:
        nuovo, cl = radice.scambia(site)
        testa = nuovo[:nuovo.index("</head>")]
        guida = (RADICE / "index.html").read_text(encoding="utf-8")
        tit = re.search(r"<title>.*?</title>", guida, re.S).group(0)
        prova("principale: è Scorri, con titolo e descrizione della guida", "SCORRI_T" in nuovo and tit in testa and 'name="description"' in testa)
        prova("principale: Google la può mostrare (niente noindex)", "noindex" not in testa)
        prova("principale: contatore delle visite della guida", "goatcounter" in testa and "gc.zgo.at/count.js" in testa)
        nomi = set(re.findall(r"[a-z]+(?:\.[a-z]+)*\.[0-9a-f]{10}\.(?:json|js)", nuovo))
        prova("principale: indica almeno 3 file dei dati, tutti esistenti (controllo della pubblicazione)",
              len(nomi) >= 3 and all((site / n).exists() for n in nomi), str(sorted(nomi)))
        prova("classica: archiviata, non per Google, file alla radice", '<base href="/">' in cl and 'content="noindex"' in cl and 'id="en-boot"' in cl)
        prova("memoria locale e posizioni alla radice", (site / "sw.js").read_text() == (RADICE / "scorri" / "sw.js").read_text() and (site / "coord.json").exists())
        try:
            radice.scambia(site)
            prova("lanciato due volte si ferma", False)
        except SystemExit:
            prova("lanciato due volte si ferma", True)

        async def servi(route):
            u = route.request.url
            if not u.startswith("http://prova.locale/"):
                return await route.fulfill(status=204, body=b"")
            rel = u.split("http://prova.locale/", 1)[1].split("?")[0].split("#")[0]
            f = site / rel if rel else site / "index.html"
            if f.is_dir():
                f = f / "index.html"
            if not f.exists():
                return await route.fulfill(status=404, body=b"")
            await route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")

        async with async_playwright() as p:
            b = await p.chromium.launch()

            async def pagina(lingua, url):
                ctx = await b.new_context(locale=lingua, viewport={"width": 390, "height": 844})
                pg = await ctx.new_page()
                err = []
                pg.on("pageerror", lambda e: err.append(str(e)))
                await pg.route("**/*", servi)
                await pg.goto(url)
                return ctx, pg, err

            # italiano: la pagina principale è Scorri
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/")
            await pg.wait_for_function("document.querySelectorAll('.voce').length>0", timeout=90000)
            prova("principale in italiano: si apre Scorri, senza errori", "/" == await pg.evaluate("location.pathname") and not err, str(err[:2]))
            await ctx.close()
            # i vecchi link delle 17.000 pagine: /#comune apre il comune in Scorri
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/#bologna-bo")
            await pg.wait_for_function("window.SCORRI&&SCORRI.stato&&SCORRI.stato.vista==='luogo'", timeout=90000)
            prova("vecchio link /#bologna-bo: apre Bologna in Scorri", await pg.evaluate("location.pathname") == "/" and not err, str(err[:2]))
            await ctx.close()
            # /#metodo e /#fonti: pagine della guida classica
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/#metodo")
            await pg.wait_for_url("**/classica/#metodo", timeout=30000)
            prova("vecchio link /#metodo: va alla guida classica", True)
            await ctx.close()
            # inglese: guida classica (tradotta). Il browser di prova si dichiara automatico (navigator.webdriver) e per i
            # programmi automatici vale l'italiano, come per Google: qui l'inglese si chiede con ?lang=en
            ctx, pg, err = await pagina("en-US", "http://prova.locale/?lang=en")
            await pg.wait_for_url("**/classica/?lang=en", timeout=30000)
            await pg.wait_for_function("document.documentElement.lang==='en'", timeout=60000)
            prova("telefono in inglese: va alla guida classica, in inglese", not err, str(err[:2]))
            await ctx.close()
            # guida classica in italiano: si apre, e un link «#comune» resta in /classica/
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/classica/")
            await pg.wait_for_timeout(6000)
            # un link «#…» della pagina (es. «Come lavoriamo», #metodo) e il cambio di comune (#bologna-bo) restano qui
            a = await pg.evaluate("(()=>{const a=[...document.querySelectorAll('a[href^=\"#\"]')].find(x=>x.getAttribute('href').length>1&&x.offsetParent);return a?a.getAttribute('href'):''})()")
            if a:
                await pg.click(f"a[href='{a}']:visible")
                await pg.wait_for_timeout(1200)
            dove = await pg.evaluate("location.pathname+location.hash")
            prova("guida classica: si apre senza errori", not err, str(err[:3]))
            prova("guida classica: un link «#…» della pagina resta in /classica/", bool(a) and dove == "/classica/" + a, f"{a} → {dove}")
            await pg.evaluate("location.hash='bologna-bo'")
            await pg.wait_for_timeout(2500)
            prova("guida classica: aprire un comune (#bologna-bo) resta in /classica/", await pg.evaluate("location.pathname") == "/classica/" and not err, str(err[:2]))
            await pg.evaluate("history.replaceState(null,'','#prova-xx')")
            prova("guida classica: gli indirizzi «#…» restano in /classica/", await pg.evaluate("location.pathname") == "/classica/")
            await ctx.close()
            # il vecchio indirizzo /scorri/ rimanda alla principale, col comune
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/scorri/#bologna-bo")
            await pg.wait_for_function("window.SCORRI&&SCORRI.stato&&SCORRI.stato.vista==='luogo'", timeout=90000)
            prova("/scorri/#bologna-bo: rimanda alla principale e apre Bologna", await pg.evaluate("location.pathname") == "/")
            await ctx.close()
            await b.close()
    finally:
        shutil.rmtree(site, ignore_errors=True)
    ok = sum(1 for e in ESITI if e[0])
    print(f"prova radice (Scorri pagina principale): {ok} su {len(ESITI)} riuscite")
    return 0 if ok == len(ESITI) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
