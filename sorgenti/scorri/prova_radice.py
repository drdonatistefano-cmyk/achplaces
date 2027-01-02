#!/usr/bin/env python3
"""Prova di radice.py (Scorri pagina principale, Stefano 3/12/2026 20:50; la guida classica non si pubblica più, 9/12/2026).

Fa una copia del sito in una cartella temporanea (i file grandi come collegamenti, mai scritti), ci lancia radice.py
e apre le pagine in un browser vero: pagina principale, vecchi link «/#comune», inglese in Scorri, vecchi indirizzi della
guida classica (/classica/, filtri.html, #metodo, #fonti), /scorri/.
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
    scritti = {"index.html", "sw.js", "coord.json", "coordc.json", "classica", "scorri", "filtri.html"}
    for x in RADICE.iterdir():
        if x.name.startswith(".") or x.name in ("sorgenti", "README.md") or x.name in scritti:
            continue
        os.symlink(x, d / x.name)
    shutil.copyfile(RADICE / "index.html", d / "index.html")
    shutil.copyfile(RADICE / "filtri.html", d / "filtri.html")   # radice.py la riscrive: mai un collegamento
    shutil.copytree(RADICE / "scorri", d / "scorri")
    return d


async def main():
    from playwright.async_api import async_playwright
    site = copia_sito()
    try:
        nuovo = radice.scambia(site)
        cl = (site / "classica" / "index.html").read_text(encoding="utf-8")
        fi = (site / "filtri.html").read_text(encoding="utf-8")
        testa = nuovo[:nuovo.index("</head>")]
        guida = (RADICE / "index.html").read_text(encoding="utf-8")
        tit = re.search(r"<title>.*?</title>", guida, re.S).group(0)
        prova("principale: è Scorri, con titolo e descrizione della guida", "SCORRI_T" in nuovo and tit in testa and 'name="description"' in testa)
        prova("principale: Google la può mostrare (niente noindex)", "noindex" not in testa)
        prova("principale: contatore delle visite della guida", "goatcounter" in testa and "gc.zgo.at/count.js" in testa)
        nomi = set(re.findall(r"[a-z]+(?:\.[a-z]+)*\.[0-9a-f]{10}\.(?:json|js)", nuovo))
        prova("principale: indica almeno 3 file dei dati, tutti esistenti (controllo della pubblicazione)",
              len(nomi) >= 3 and all((site / n).exists() for n in nomi), str(sorted(nomi)))
        prova("classica: non si pubblica più, rimanda a Scorri (non per Google)", 'content="noindex"' in cl and 'location.replace("/"+s+(h||""))' in cl and 'id="en-boot"' not in cl and len(cl) < 2000)
        prova("filtri.html (Mappa della classica): rimanda alla vista Mappa di Scorri", 'location.replace("/"+s+(h||"#mappa"))' in fi and len(fi) < 2000)
        import json as _j
        _m = _j.loads((RADICE / "manifest.json").read_text())
        _via = [k for k in radice.SOLO_CLASSICA if k in _m and not (site / _m[k]).exists()]
        _mp = _j.loads((site / "manifest.json").read_text())
        prova("file della sola classica non pubblicati (ricerca, testi, mappe, luoghi, meta, fonti)",
              {"cerca", "testi", "luoghi", "mappa", "meta", "fonti"} <= set(_via) and not any(k in _mp for k in _via)
              and all((site / _m[k]).exists() for k in ("dati", "fotom")), str(_via))
        prova("principale: inglese dentro Scorri (script della lingua e frasi di Scorri)", 'id="en-boot"' in nuovo and len(list(site.glob("enp.*.js"))) == 1 and "/classica/" not in testa)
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
            await pg.wait_for_function("document.documentElement.classList.contains('pronta')", timeout=90000)
            prova("principale in italiano: si apre Scorri, senza errori", "/" == await pg.evaluate("location.pathname") and not err, str(err[:2]))
            await ctx.close()
            # i vecchi link delle 17.000 pagine: /#comune apre il comune in Scorri
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/#bologna-bo")
            await pg.wait_for_function("window.SCORRI&&SCORRI.stato&&SCORRI.stato.vista==='luogo'", timeout=90000)
            prova("vecchio link /#bologna-bo: apre Bologna in Scorri", await pg.evaluate("location.pathname") == "/" and not err, str(err[:2]))
            await ctx.close()
            # /#metodo e /#fonti: le loro pagine (sorgenti/pagine_metodo.py)
            for h in ("metodo", "fonti"):
                ctx, pg, err = await pagina("it-IT", f"http://prova.locale/?lang=it#{h}")
                await pg.wait_for_url(f"**/{h}/?lang=it", timeout=30000)
                prova(f"vecchio link /#{h}: va alla pagina /{h}/", True)
                await ctx.close()
            # inglese: Scorri stessa, tradotta. Il browser di prova si dichiara automatico (navigator.webdriver) e per i
            # programmi automatici vale l'italiano, come per Google: qui l'inglese si chiede con ?lang=en
            ctx, pg, err = await pagina("en-US", "http://prova.locale/?lang=en")
            await pg.wait_for_function("document.documentElement.classList.contains('pronta')&&document.documentElement.lang==='en'", timeout=90000)
            await pg.wait_for_timeout(2500)
            nav = await pg.evaluate("[...document.querySelectorAll('nav.basso button')].map(b=>b.innerText.trim()).join('|')")
            prova("inglese: resta in Scorri (niente classica), pulsanti in inglese", await pg.evaluate("location.pathname") == "/" and "Guide" in nav and "Map" in nav and not err, f"{nav} {err[:2]}")
            prova("inglese: il tondo dice IT", await pg.evaluate("document.querySelector('#langbtn text').textContent") == "IT")
            await pg.click("#langbtn")
            await pg.wait_for_function("document.documentElement.lang!=='en'&&document.documentElement.classList.contains('pronta')", timeout=90000)
            prova("tondo IT: torna all'italiano sulla stessa pagina", await pg.evaluate("location.pathname") == "/" and await pg.evaluate("document.querySelector('#langbtn text').textContent") == "EN")
            await ctx.close()
            # vecchi indirizzi della guida classica
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/classica/#bologna-bo")
            await pg.wait_for_function("window.SCORRI&&SCORRI.stato&&SCORRI.stato.vista==='luogo'", timeout=90000)
            prova("/classica/#bologna-bo: rimanda a Scorri e apre Bologna", await pg.evaluate("location.pathname") == "/" and not err, str(err[:2]))
            await ctx.close()
            ctx, pg, err = await pagina("it-IT", "http://prova.locale/filtri.html")
            await pg.wait_for_function("window.SCORRI&&SCORRI.stato&&SCORRI.stato.vista==='mappa'", timeout=90000)
            prova("filtri.html: rimanda a Scorri, vista Mappa", await pg.evaluate("location.pathname") == "/" and not err, str(err[:2]))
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
    print(f"prova radice (Scorri pagina principale, senza classica): {ok} su {len(ESITI)} riuscite")
    return 0 if ok == len(ESITI) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
