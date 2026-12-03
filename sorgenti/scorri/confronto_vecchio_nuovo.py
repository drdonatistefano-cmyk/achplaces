#!/usr/bin/env python3
"""Confronto vecchio / nuovo prima di mettere Scorri come pagina principale (Stefano 3/12/2026 21:00: «fai una verifica
con link luoghi ed altre numeriche tra vecchio e nuovo, se tutto torna poi procedi»).

Sulla copia del sito già scambiata da radice.py (guida di prima in /classica/, Scorri alla radice) confronta:
  1. i dati: stessi comuni, stessi luoghi in ogni comune (identificativo, nome, categoria), stesso totale;
  2. i numeri che si vedono: per «Tutta la guida», per tutte le 107 province e per i comuni più grandi, i numeri di
     ogni filtro della guida (categorie, ingresso, ideale per, tempo) contro quelli di Scorri;
  3. i link: i «/#comune» delle pagine dei luoghi e dei comuni aprono un comune che Scorri conosce; i link delle schede
     di Scorri verso achplaces.com (pagina del luogo, del comune, della regione) esistono nella copia del sito.
Uso: python3 sorgenti/scorri/confronto_vecchio_nuovo.py CARTELLA_DEL_SITO_SCAMBIATO
"""
import asyncio
import mimetypes
import pathlib
import random
import re
import sys

ESITI = []
GRUPPI = [("g-cat", "cat", ["arch", "mon", "sacro", "musei", "nat", "trad"]), ("g-price", "price", None),
          ("g-ideal", "ideal", None), ("g-time", "time", ["short", "mid", "long"])]


def prova(nome, cond, det=""):
    ESITI.append(bool(cond))
    if not cond:
        print(f"  NO  {nome}  {det}")


def numero(t):
    t = re.sub(r"[^\d]", "", t or "")
    return int(t) if t else 0


async def main(site):
    from playwright.async_api import async_playwright
    site = pathlib.Path(site)
    if "ACH-RADICE-SCORRI" not in (site / "index.html").read_text(encoding="utf-8"):
        raise SystemExit("la cartella non è stata scambiata da radice.py")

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
        ctx = await b.new_context(locale="it-IT", viewport={"width": 1280, "height": 900})
        await ctx.route("**/*", servi)
        vec, nuo = await ctx.new_page(), await ctx.new_page()
        errori = []
        for pg, n in ((vec, "vecchio"), (nuo, "nuovo")):
            pg.on("pageerror", lambda e, n=n: errori.append(f"{n}: {e}"))
        await vec.goto("http://prova.locale/classica/#tutti")
        await nuo.goto("http://prova.locale/")
        await vec.wait_for_function("document.querySelectorAll('#g-cat .qc').length===6", timeout=90000)
        await nuo.wait_for_function("window.SCORRI&&SCORRI.V0&&SCORRI.V0()", timeout=90000)
        await vec.wait_for_timeout(2000)

        # 1. dati: ogni comune di Scorri esiste nella guida di prima con lo stesso nome (NOME_COM è della guida)
        dn = await nuo.evaluate("Object.fromEntries(SCORRI.G().COMUNI.map(c=>[c.slug,[c.name,c.prov,c.places.map(p=>p.id)]]))")
        nomi_v = await vec.evaluate("(ss)=>ss.map(s=>NOME_COM(s))", list(dn))
        diversi = [s for s, nv in zip(dn, nomi_v) if nv != dn[s][0]]
        prova("ogni comune di Scorri c'è nella guida di prima, con lo stesso nome", not diversi, str(diversi[:5]))
        print(f"  comuni: {len(dn)} in Scorri, tutti presenti nella guida di prima con lo stesso nome: {not diversi}")
        # 2. numeri che si vedono
        prov = sorted({v[1] for v in dn.values()})
        grandi = sorted(dn, key=lambda s: -len(dn[s][2]))[:15]
        random.seed(7)
        piccoli = random.sample(sorted(set(dn) - set(grandi)), 300)
        zone = ["tutti"] + ["provincia-" + x.lower() for x in prov] + grandi + piccoli
        luoghi_ok = luoghi_tot = 0
        nz = 0
        for zona in zone:
            kick0 = await vec.evaluate("document.getElementById('kicktxt').textContent")
            await vec.evaluate(f"location.hash={zona!r}")
            if zona != "tutti":
                try:
                    await vec.wait_for_function("k=>document.getElementById('kicktxt').textContent!==k", arg=kick0, timeout=20000)
                except Exception:
                    pass
            await vec.wait_for_timeout(500)
            g = await vec.evaluate("""()=>{const o={};for(const id of ['g-cat','g-price','g-ideal','g-time'])
                o[id]=[...document.querySelectorAll('#'+id+' .qc')].map(b=>[b.querySelector('.t.lg').textContent,b.querySelector('small').textContent]);
                o.kick=document.getElementById('kicktxt').textContent;return o}""")
            n = await nuo.evaluate(f"""()=>{{SCORRI.cambiaZona({zona!r});const N=SCORRI.contaFiltri();
                return {{N,ID:IDEAL.map(x=>[x[0],x[2]]),PR:PRICE.map(x=>[x[0],x[2]]),tot:SCORRI.lista().length,nome:SCORRI.V0().name}}}}""")
            somma = 0
            for idg, campo, chiavi in GRUPPI:
                righe = g[idg]
                if chiavi is None:
                    nomi = {t: k for k, t in (n["ID"] if campo == "ideal" else n["PR"])}
                    chiavi = [nomi.get(t, t) for t, _ in righe]
                prova(f"{zona}: stesse voci in {campo}", len(chiavi) == len(righe), f"{chiavi} / {righe}")
                for (t, num), k in zip(righe, chiavi):
                    mio = n["N"][campo].get(k, 0)
                    prova(f"{zona}: {campo} «{t}»", mio == numero(num), f"vecchio {numero(num)}, nuovo {mio}")
                    if campo == "cat":
                        somma += mio
            prova(f"{zona}: totale = somma delle categorie", somma == n["tot"], f"{somma} / {n['tot']}")
            # nei comuni: gli stessi luoghi, uno per uno (le schede della guida di prima contro l'elenco di Scorri)
            if zona in dn:
                pv = await vec.evaluate("[...document.querySelectorAll('#grid article.card[data-pid]')].map(a=>a.dataset.pid)")
                pn = await nuo.evaluate("SCORRI.lista().map(p=>p.id)")
                uguali = set(pv) == set(pn) if len(pv) == n["tot"] else set(pv) <= set(pn)
                prova(f"{zona}: stessi luoghi", uguali and len(pn) == n["tot"], f"vecchio {len(pv)}, nuovo {len(pn)}, diversi {sorted(set(pv) ^ set(pn))[:4]}")
                luoghi_tot += len(pv)
                luoghi_ok += len(set(pv) & set(pn))
            if zona == "tutti":
                print(f"  Tutta la guida: {n['tot']} luoghi in Scorri, {somma} sommando le categorie della guida di prima")
            nz += 1
        print(f"  numeri: {nz} zone confrontate (Tutta la guida, {len(prov)} province, {len(grandi)} comuni grandi, {len(piccoli)} comuni a caso)")
        print(f"  luoghi confrontati uno per uno nei comuni: {luoghi_ok} uguali su {luoghi_tot}")

        # 3. link
        vecchi = set()
        for d in ("luogo", "comune"):
            for f in (site / d).glob("*/index.html"):
                vecchi.update(re.findall(r'href="/#([^"]+)"', f.read_text(encoding="utf-8", errors="ignore")))
        ignoti = sorted(h for h in vecchi if h not in dn and h not in ("metodo", "fonti"))
        prova("i «/#…» delle pagine dei luoghi e dei comuni aprono un comune di Scorri (o #metodo)", not ignoti, f"{len(ignoti)}: {ignoti[:5]}")
        print(f"  link «/#…» nelle pagine del sito: {len(vecchi)} diversi, sconosciuti a Scorri: {len(ignoti)}")
        random.seed(3)
        ids = [x for v in dn.values() for x in v[2]]
        campione = random.sample(ids, 300)
        link = set()
        for pid in campione:
            await nuo.evaluate(f"SCORRI.apriScheda({pid!r})")
            await nuo.wait_for_function("!document.getElementById('scheda').hidden", timeout=20000)
            await nuo.wait_for_timeout(120)
            link.update(await nuo.evaluate("[...document.querySelectorAll('#scheda a[href*=\"achplaces.com/\"]')].map(a=>a.href).filter(h=>new URL(h).hostname==='achplaces.com')"))
            await nuo.evaluate("document.getElementById('scheda').hidden=true")
        rotti = []
        for u in sorted(link):
            rel = u.split("achplaces.com/", 1)[1].split("#")[0].split("?")[0]
            f = site / rel
            if rel and not (f / "index.html").exists() and not f.is_file():
                rotti.append(u)
        prova("link delle schede verso achplaces.com: la pagina esiste", not rotti, f"{len(rotti)}: {rotti[:5]}")
        print(f"  schede aperte: {len(campione)}, link verso achplaces.com: {len(link)}, mancanti: {len(rotti)}")
        prova("nessun errore nelle pagine", not errori, str(errori[:3]))
        await b.close()
    ok = sum(ESITI)
    print(f"confronto vecchio/nuovo: {ok} su {len(ESITI)} riusciti")
    return 0 if ok == len(ESITI) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(asyncio.run(main(sys.argv[1])))
