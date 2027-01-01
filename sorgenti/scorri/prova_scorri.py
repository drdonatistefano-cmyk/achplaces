#!/usr/bin/env python3
"""Prova del prototipo «Scorri» di Places (MODELLO-SCORRI 2.7 e 5.4-5.5).

1. I pezzi copiati dalla guida sono ancora uguali all'index.html pubblicato (se la guida cambia, si rilancia costruisci.py).
2. I numeri sono quelli della guida vera: si apre la guida (index.html con #zona) e il prototipo nello stesso browser e si
   confrontano, zona per zona, i numeri di ogni categoria, dell'ingresso, di «ideale per» e del tempo.
3. Ogni scheda vera (luogo/, comune/) a cui il prototipo manda esiste nella mappa del sito; i tondini delle guide e il piè di
   pagina ci sono.

Il browser legge i file dalla cartella di achplaces (nessun server). Uso: python3 sorgenti/scorri/prova_scorri.py
"""
import json, asyncio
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
    if "/viaggio/orari/" in route.request.url: return await route.fulfill(status=404, body="")   # 27/12/2026: gli orari nella scheda non ci sono nella guida, li prova prova_scorri_orari.py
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


LEGGI_SCHEDA = """()=>{const S=document.querySelector('#sheet'),t=q=>[...S.querySelectorAll(q)].map(e=>e.textContent.replace(/\\s+/g,' ').trim());
  return {titolo:t('h2')[0]||'',lead:t('.lead')[0]||'',why:t('.why')[0]||'',note:t('.cnote').map(x=>x.replace(/^[^A-Za-zÀ-ÿ0-9«]+/,'')),
    righe:[...S.querySelectorAll('.srow')].filter(r=>r.querySelector('span').textContent!=='Comune'&&r.querySelector('span').textContent!=='Ingresso').map(r=>r.querySelector('span').textContent+': '+r.querySelector('div').textContent.replace(/\\s+/g,' ').trim()),
    fonti:[...S.querySelectorAll('.srcd li a')].map(a=>a.href),
    tasti:[...S.querySelectorAll('.sgb')].map(b=>(b.querySelector('span:not(.waic):not(.evqlogo)')||b).firstChild.textContent.trim())}}"""


async def schede_guida(b, zona, ids):
    pg = await b.new_page(viewport={"width": 1280, "height": 900})
    await pg.route("**/*", dal_disco)
    await pg.goto(BASE + "index.html#" + zona)
    await pg.wait_for_function("document.querySelectorAll('#g-cat .qc').length===6&&typeof window.APRI_LUOGO==='function'", timeout=60000)
    await pg.wait_for_timeout(3000)
    o = {}
    for pid in ids:
        await pg.evaluate(f"APRI_LUOGO({pid!r})")
        await pg.wait_for_timeout(250)
        o[pid] = await pg.evaluate(LEGGI_SCHEDA)
    await pg.close()
    return o


async def aggregati_guida(b, zona, liv):
    pg = await b.new_page(viewport={"width": 1280, "height": 900})
    await pg.route("**/*", dal_disco)
    await pg.goto(BASE + "index.html#" + zona)
    await pg.wait_for_function("document.querySelectorAll('#g-cat .qc').length===6", timeout=60000)
    await pg.wait_for_timeout(1500)
    await pg.evaluate(f"document.querySelector('.topnav .aggr .agg[data-grp={liv}]').click()")
    await pg.wait_for_timeout(800)
    r = await pg.evaluate("()=>[...document.querySelectorAll('#grid .acard')].slice(0,30).map(a=>[a.querySelector('.an').textContent,a.querySelector('.ac b').textContent.replace('.','')])")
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
            # v11: i riconoscimenti in prima fila mostrano gli stessi numeri del filtro «Ideale per» della guida
            ric = await pr.evaluate("()=>{SCORRI.tutto();return Object.fromEntries([...document.querySelectorAll('#sezioni .ric')].map(b=>[b.dataset.ric,+b.querySelector('small').textContent.replace(/\\./g,'')]))}")
            for k, v in ric.items():
                prova(f"{zona}: riconoscimento {k}", v == n["N"]["ideal"].get(k, 0), f"bolla {v}, filtro {n['N']['ideal'].get(k, 0)}")
            prova(f"{zona}: UNESCO e FAI sempre in prima fila", "unesco" in ric and "fai" in ric, str(ric))
            print(f"  {zona:28s} guida «{g['kick'].replace('Ach' + chr(39) + 's Places Guide · ', '')}» · prototipo «{n['nome']}»: {n['tot']} luoghi")
        # v11: le coordinate dei singoli luoghi (scorri/coord.json) appartengono a luoghi veri e cadono vicino al loro comune
        co = {a + "--" + b: q for a, gg in json.loads((RADICE / "scorri" / "coord.json").read_text()).items() for b, q in gg.items()}
        # 10/12/2026: un punto oltre 35 km va bene se il confine ISTAT del comune lo contiene (punti_fuori_comune.py: è in
        # coord-luoghi e non fra i «punti» fuori): Filicudi e Alicudi sono comune di Lipari a 43 km dal municipio.
        _cl = json.loads((RADICE / "sorgenti" / "data" / "coord-luoghi.json").read_text())
        _fu = json.loads((RADICE / "sorgenti" / "data" / "coord-fuori-comune.json").read_text()).get("punti", {})
        dentro = [k for k in co if k in _cl and k not in _fu]
        lont = await pr.evaluate("""([co,dentro])=>{const D=new Set(dentro);const G=SCORRI.G(),P={};G.COMUNI.forEach(c=>c.places.forEach(p=>P[p.id]=p));let ignoti=0,lontani=[];
            const km=(a,b)=>{const r=Math.PI/180,x=(b[1]-a[1])*r*Math.cos((a[0]+b[0])*r/2),y=(b[0]-a[0])*r;return 6371*Math.hypot(x,y)};
            for(const [id,q] of Object.entries(co)){const p=P[id];if(!p){ignoti++;continue}if(p.clat!=null&&km(q,[p.clat,p.clng])>36&&!D.has(id))lontani.push(id)}return {ignoti,lontani:lontani.slice(0,5),n:lontani.length}}""", [co, dentro])
        prova("coordinate: tutte di luoghi della guida", lont["ignoti"] == 0, str(lont))
        prova("coordinate: tutte entro 35 km dal comune o dentro il suo confine", lont["n"] == 0, str(lont))
        # v11: la mappa di un comune mostra i luoghi distribuiti (un punto per luogo con coordinate), non un punto solo
        per_com = {}
        for pid in co:
            per_com[pid.split("--")[0]] = per_com.get(pid.split("--")[0], 0) + 1
        if per_com:
            slug = max(per_com, key=per_com.get)
            await pr.evaluate(f"SCORRI.mappaComune({slug!r})")
            await pr.wait_for_function("SCORRI.punti()>0", timeout=30000)
            np = await pr.evaluate("SCORRI.punti()")
            prova(f"mappa del comune {slug}: luoghi distribuiti", np >= min(per_com[slug], 5), f"{np} punti, {per_com[slug]} luoghi con coordinate")
            await pr.evaluate("SCORRI.stato.vista='elenco';SCORRI.tutto()")
        # v17: le schede di regioni, province e zone (Stefano 3/12 18:09)
        aree = json.loads((QUI / "aree.json").read_text(encoding="utf-8")); aree.pop("_nota", None)
        # 16/12/2026: «st:<area>» (cenni storici) e «fn:<area>» (fonti) non sono aree: si controllano a parte
        storia = {k: v for k, v in aree.items() if k[:3] in ("st:", "fn:")}
        aree = {k: v for k, v in aree.items() if k[:3] not in ("st:", "fn:")}
        prova("aree: cenni storici solo per aree che esistono, ognuno con le sue fonti ufficiali",
              all(k[3:] in aree for k in storia) and all(("fn:" + k[3:]) in storia and storia["fn:" + k[3:]] for k in storia if k.startswith("st:")),
              str([k for k in storia if k[3:] not in aree]))
        en_aree = json.loads((QUI / "aree_en.json").read_text(encoding="utf-8"))
        senza_en = [k for k in list(aree) + [k for k in storia if k.startswith("st:")] if not en_aree.get(k)]
        senza_en += [k for k in storia if k.startswith("fn:") and len(en_aree.get(k) or []) != len(storia[k])]
        prova("aree: ogni descrizione e ogni cenno storico ha l'inglese (aree_en.json)", not senza_en, str(senza_en[:5]))
        ai = await pr.evaluate("""(cc)=>Object.fromEntries(cc.map(c=>[c,SCORRI.areaInfo(c)]))""", list(aree))
        vuote = [c for c, v in ai.items() if not v["desc"]]
        # 16/12/2026: le zone sono quelle dell'elenco comune alle guide (sorgenti/zone/zone-recipes.json, da guida_trasparente):
        # ognuna deve avere la sua scheda; il numero non è più fisso (169 fino al 16/12, poi 175 con 6 zone nuove)
        zid = {"z:" + z["id"] for z in json.loads((QUI.parent / "zone" / "zone-recipes.json").read_text(encoding="utf-8"))}
        prova("aree: tutte con la descrizione, e una scheda per ogni zona dell'elenco comune", len(ai) == len(aree) >= 175 and not vuote
              and zid == {k for k in aree if k.startswith("z:")}, str(vuote[:5]) + str(zid ^ {k for k in aree if k.startswith("z:")}))
        senza = [c for c, v in ai.items() if not v["n"]]
        print(f"  aree senza luoghi nella guida (non compaiono fra i riquadri): {senza}")
        tutta = await pr.evaluate("(SCORRI.cambiaZona('tutti'), SCORRI.lista().length)")   # 3/12: non più 17162 fisso (luoghi MiC aggiunti)
        tot_r = sum(v["n"] for c, v in ai.items() if c.startswith("r:"))
        tot_v = sum(v["n"] for c, v in ai.items() if c.startswith("v:"))
        prova("aree: le regioni sommano quanto le province (tutta la guida)", tot_r == tot_v == tutta, f"regioni {tot_r}, province {tot_v}, guida {tutta}")
        for liv in "rvz":
            t = await pr.evaluate(f"""async()=>{{SCORRI.cambiaZona('tutti');SCORRI.stato.grp='{liv}';SCORRI.stato.drill=[];SCORRI.tutto();
                const b=document.querySelector('.acard .ainfo');if(!b)return null;const n=b.closest('.acard').querySelector('.an').textContent;b.click();
                await new Promise(r=>setTimeout(r,400));const h=document.querySelector('.ptesta h1,.ptesta h2');return [n,h&&h.textContent]}}""")
            prova(f"aree: il tasto Scheda sui riquadri «{liv}» apre la scheda giusta", bool(t) and t[1] and (t[0] in t[1] or t[1] in t[0]), str(t))
        await pr.evaluate("SCORRI.stato.grp='p';SCORRI.stato.drill=[];SCORRI.tutto()")
        # v17: «Qui anche · Ristoranti» porta alla città su Dinners se c'è, altrimenti alla provincia; nessun link breve («/…»)
        await pr.evaluate("SCORRI.apriComune('bologna-bo')"); await pr.wait_for_timeout(1200)
        h1 = await pr.evaluate("(document.querySelector('.pguide a')||{}).href")
        await pr.evaluate("SCORRI.apriComune('dozza-bo')"); await pr.wait_for_timeout(1200)
        h2 = await pr.evaluate("(document.querySelector('.pguide a')||{}).href")
        # 13/12/2026 (Stefano 18:47 «collegamenti perfetti»): il comune nella guida nuova di Dinners, col punto per i comuni senza locali
        prova("Dinners dal comune: il comune nella guida nuova, col punto", h1.startswith("https://achdinners.com/#bologna-bo@44.49") and h2.startswith("https://achdinners.com/#dozza-bo@44.3"), f"{h1} · {h2}")
        brevi = await pr.evaluate("[...document.querySelectorAll('a[href^=\"/\"]')].map(a=>a.getAttribute('href'))")
        prova("nessun link breve che nell'anteprima andrebbe nel posto sbagliato", not brevi, str(brevi[:5]))
        await pr.evaluate("SCORRI.stato.vista='elenco';SCORRI.tutto()")
        # v19: la mappa si allarga a tutto schermo lasciando il filtro e «Vicino a me», e torna normale
        await pr.evaluate("SCORRI.stato.vista='mappa';SCORRI.tutto()")
        await pr.wait_for_function("document.getElementById('mgrande')", timeout=30000)
        await pr.click("#mgrande"); await pr.wait_for_timeout(400)
        mg = await pr.evaluate("""(()=>{const c=document.getElementById('carta').getBoundingClientRect();return [Math.round(c.width)===innerWidth&&Math.round(c.height)===innerHeight,
            getComputedStyle(document.querySelector('header')).display,!!document.querySelector('#mfil')&&!document.querySelector('#mseg'),getComputedStyle(document.getElementById('vicino')).display]})()""")
        prova("mappa grande: tutto schermo, via la testata, restano filtro e Vicino a me", mg[0] and mg[1] == "none" and mg[2] and mg[3] != "none", str(mg))
        await pr.click("#mgrande"); await pr.wait_for_timeout(300)
        prova("mappa grande: si torna alla vista normale", await pr.evaluate("!document.body.classList.contains('mappagrande')"))
        # v21 (Stefano 3/12 19:37 «restano videate e banner quando ti sposti»): immagini chieste anche col dito in movimento,
        # crediti su una riga sola (niente «Leaflet»), sotto la mappa il colore della carta e non il grigio
        mv = await pr.evaluate("""(()=>{let t=null;window.SCORRI&&0;const a=document.querySelector('.leaflet-control-attribution');
            return [a?a.textContent.trim():'',a?Math.round(a.getBoundingClientRect().height):99,getComputedStyle(document.getElementById('carta')).backgroundColor]})()""")
        html_ = (RADICE / "scorri" / "index.html").read_text()
        prova("mappa: immagini chieste mentre ci si sposta, crediti su una riga, fondo color carta",
              "updateWhenIdle:false" in html_ and "keepBuffer:6" in html_ and mv[0] == "© OpenStreetMap" and mv[1] <= 16 and mv[2] == "rgb(242, 239, 233)", str(mv))
        await pr.evaluate("SCORRI.stato.vista='elenco';SCORRI.tutto()")
        # v20: memoria locale — i file fissi si conservano, coord e sitemap si aggiornano dietro, la pagina viene sempre dalla rete
        sw = (RADICE / "scorri" / "sw.js").read_text()
        fisso = re.compile(re.search(r"const FISSO = /(.*)/;", sw).group(1).replace("\\/", "/"))
        aggiorna = re.compile(re.search(r"const AGGIORNA = /(.*)/;", sw).group(1).replace("\\/", "/"))
        casi = {"/anteprima/x/dati.212e04e505.json": "F", "/det.bo.d2213d7635.json": "F", "/f/abc.webp": "F", "/lib/mappa/leaflet.js": "F",
                "/scorri/coord.json": "A", "/sitemap-1.xml": "A", "/manifest.json": "-", "/scorri/index.html": "-"}
        sbagli = [p for p, att in casi.items() if ("F" if fisso.search(p) else "A" if aggiorna.search(p) else "-") != att]
        prova("memoria locale: la pagina si chiede sempre al sito (no-cache), mai una copia vecchia", 'cache: "no-cache"' in sw)
        prova("memoria locale: ogni file trattato nel modo giusto", not sbagli and 'serviceWorker.register("sw.js")' in (RADICE / "scorri" / "index.html").read_text(), str(sbagli))
        # 4. aggregatore: per ogni livello, gli stessi riquadri della guida (nome e numero), nello stesso ordine
        for zona, livelli in [("provincia-bo", "cvzra"), ("tutti", "vzra"), ("provincia-fi", "cz")]:
            for liv in livelli:
                g = await aggregati_guida(b, zona, liv)
                m = await pr.evaluate(f"""()=>{{SCORRI.cambiaZona({zona!r});SCORRI.stato.grp={liv!r};SCORRI.stato.drill=[];SCORRI.stato.tanti=30;SCORRI.tutto();
                    return [...document.querySelectorAll('.acard')].map(a=>[a.querySelector('.an').textContent,a.querySelector('.ac b').textContent.replace('.','')])}}""")
                if liv == "v": g = [[re.sub(r"^(Provincia|Città metropolitana) di ", "", x[0]), x[1]] for x in g]      # 1/1/2027 (Stefano 22:33): il nome senza «Provincia di» ripetuto
                prova(f"aggregatore {zona} {liv}: stessi riquadri della guida", m[:len(g)] == g and len(g) > 0, f"guida {g[:4]} · prototipo {m[:4]}")
        await pr.evaluate("SCORRI.stato.grp='p';SCORRI.stato.drill=[];SCORRI.tutto()")
        # 5. la scheda completa: le stesse informazioni della scheda della guida, luogo per luogo
        campioni = await pr.evaluate("""()=>{const G=SCORRI.G(),o=[];for(const pr of ['BO','FI','RM','CA','NA','PG','TO']){
            const cs=G.COMUNI.filter(c=>c.prov===pr);const ps=cs.flatMap(c=>c.places);for(const i of [0,7,23])if(ps[i])o.push([pr,ps[i].id])}return o}""")
        per = {}
        for prov, pid in campioni:
            per.setdefault(prov, []).append(pid)
        for prov, ids in per.items():
            gs = await schede_guida(b, "provincia-" + prov.lower(), ids)
            for pid in ids:
                await pr.evaluate(f"SCORRI.apriScheda({pid!r})")
                await pr.wait_for_function("document.querySelector('#scheda .lead')&&document.querySelector('#scheda .lead').textContent.length>0", timeout=20000)
                await pr.wait_for_timeout(300)
                await pr.evaluate(f"SCORRI.apriScheda({pid!r})")
                m = await pr.evaluate(LEGGI_SCHEDA.replace("#sheet", "#scheda"))
                g = gs[pid]
                for campo in ("titolo", "lead", "why", "note", "righe", "fonti"):
                    prova(f"scheda {pid}: {campo} uguale alla guida", g[campo] == m[campo], f"\n   guida     {g[campo]}\n   prototipo {m[campo]}")
                manca = [x for x in g["tasti"] if x not in m["tasti"]]
                prova(f"scheda {pid}: tutti i tasti della guida", not manca, f"mancano {manca}")
        await pr.evaluate("document.getElementById('scheda').hidden=true")
        # 3. schede vere: ogni link luogo/ e comune/ del prototipo è nella mappa del sito
        # la mappa del sito arriva solo quando serve (v9): si aprono un comune e alcune schede e si raccolgono i link
        await pr.evaluate("SCORRI.cambiaZona('provincia-bo');SCORRI.tutto()")
        sitemap = (RADICE / "sitemap-1.xml").read_text(encoding="utf-8")
        link = []
        for pid, _ in [(x[1], 0) for x in campioni[:6]]:
            await pr.evaluate(f"SCORRI.apriScheda({pid!r})")
            await pr.wait_for_function("document.querySelector('#scheda .lead')", timeout=20000)
            await pr.wait_for_timeout(200)
            link += await pr.evaluate("()=>[...document.querySelectorAll('#scheda a[href*=\"achplaces.com/\"]')].map(a=>a.href)")
        await pr.evaluate("document.getElementById('scheda').hidden=true")
        await pr.evaluate("SCORRI.apriComune('bologna')")
        await pr.wait_for_timeout(1500)
        link += await pr.evaluate("()=>[...document.querySelectorAll('a[href*=\"achplaces.com/\"]')].map(a=>a.href)")
        schede = [u for u in link if "/luogo/" in u or "/comune/" in u]
        # 18/12/2026 (Stefano 13:18): tolto dalla scheda il link «Pagina del luogo su achplaces.com», che ripeteva la scheda;
        # restano da controllare gli altri link alle pagine vere (comuni), che devono essere nella mappa del sito
        prova("nessun link «Pagina del luogo» doppio nella scheda", not [u for u in schede if "/luogo/" in u])
        mancano = [u for u in schede if f"<loc>{u}</loc>" not in sitemap]
        prova("le schede vere esistono", not mancano, str(mancano[:5]))
        prova("nessun link all'anteprima", not any("/anteprima/" in u for u in link))
        prova("nessun errore JavaScript", not errori, str(errori[:3]))
        await b.close()
    print(f"prova scorri Places: {ok} su {tot} riuscite")
    return 0 if ok == tot else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
