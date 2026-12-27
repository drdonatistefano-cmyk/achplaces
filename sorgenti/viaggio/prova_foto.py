#!/usr/bin/env python3
"""Prova delle foto del viaggio (viaggio/foto.js, 26/12/2026): tasto «Foto» nella riga, tasti giustificati, foto dell'itinerario nel riepilogo.
Commons è finto: qui si prova la pagina, non la rete. uso: python3 sorgenti/viaggio/prova_foto.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, sys, threading, urllib.parse
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0
GIRO = "#c=tuscania-vt&d=2026-12-27&g=2&m=a&r=pieno&k=5&n=Antica+Roma+%2B+Scavi+e+musei+archeologici&tm=romani.scavi" \
    "&t=tarquinia-vt--necropoli-dei-monterozzi~tarquinia-vt--museo-archeologico-nazionale-palazzo-vit~tarquinia-vt--ara-della-regina~tuscania-vt--necropoli-madonna-dell-olivo-grotta-dell~tuscania-vt--museo-archeologico-nazionale-di-tuscania|viterbo-vt--basilica-di-san-francesco-alla-rocca~viterbo-vt--necropoli-rupestre-di-castel-d-asso~vetralla-vt--necropoli-rupestre-di-norchia~vetralla-vt--santuario-di-demetra-a-macchia-delle-val~vetralla-vt--necropoli-di-grotta-porcina~tuscania-vt--centro-storico-piazza-basile-e-piazza-ba"          # tappe fisse: la prova non dipende dal calcolo del giorno
FILE = """(()=>{const f={};[...document.querySelectorAll('.r.ap .cmd button')].forEach(x=>{const r=x.getBoundingClientRect();(f[Math.round(r.top)]=f[Math.round(r.top)]||[]).push(r)});const L=document.querySelector('.r.ap .cmd').getBoundingClientRect();
  return Object.values(f).every(z=>Math.abs(z[0].left-L.left-14)<2&&Math.abs(z[z.length-1].right-L.right+14)<2&&Math.max(...z.map(b=>b.width))-Math.min(...z.map(b=>b.width))<2)&&[...document.querySelectorAll('.r.ap .cmd button')].every(x=>x.scrollWidth<=x.clientWidth+1)})()"""


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    def pagina(i, titolo, largo=2000): return {"index": i, "title": titolo, "imageinfo": [{"mime": "image/jpeg", "width": largo, "thumburl": f"{U}../f/{['viterbo-vt--palazzo-dei-papi', 'tarquinia-vt--tarquinia-lido'][i % 2]}.webp?{i}", "descriptionurl": f"https://commons.wikimedia.org/wiki/File:{i}", "extmetadata": {"Artist": {"value": "<a href=x>Prova <img src=x onerror=window.rotto=1></a>"}, "LicenseShortName": {"value": "CC BY-SA 4.0"}}}]}
    piene = {"query": {"pages": {str(i): pagina(i, f"File:Foto {i}.jpg") for i in range(1, 15)} | {"90": pagina(0, "File:Mappa del posto.jpg"), "91": pagina(0, "File:Piccola.jpg", 300)}}}
    chieste = []; stato = {"modo": "pieno"}
    async def finto(r):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(r.request.url).query)["gsrsearch"][0]; chieste.append(q)
        if stato["modo"] == "rotto": return await r.abort()
        vuoto = stato["modo"] == "vuoto" or stato["modo"] == "solo-nome" and not q.startswith('"')
        await r.fulfill(json={"batchcomplete": ""} if vuoto else piene, headers={"access-control-allow-origin": "*"})
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("basso", 360, 640), ("pc", 1366, 900)):
            for lang in ("it", "en"):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome != "pc", has_touch=nome != "pc", device_scale_factor=2); g = await c.new_page(); err = []; g.on("pageerror", lambda x: err.append(str(x))); st = g.evaluate; k = f"{nome} {lang}"
                for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                await c.route("**/commons.wikimedia.org/w/api.php**", finto)
                await g.goto(f"{U}?lang={lang}{GIRO}"); await g.wait_for_function("window.V&&V.G"); await st("V.az.giorno(1)"); await g.wait_for_timeout(500)
                foto = lambda n: g.screenshot(path=f"{F}/{nome}-{lang}-{n}.png") if F else asyncio.sleep(0)
                prova(k + ": aprendo la pagina non si chiede niente a Commons", not chieste, chieste)
                ids = await st("V.G[1].righe.filter(r=>r.x.t==='luogo').map(r=>[r.x.id,!!V.foto(r.x)])"); con = [i for i, f in ids if f][0]; senza = [i for i, f in ids if not f][0]
                for quale, i in (("con", con), ("senza", senza)):
                    stato["modo"] = "pieno"; chieste.clear(); await g.click(f'.lista [data-su="{i}"] .rt'); await g.wait_for_timeout(450)
                    prova(f"{k}, {quale}: «Foto» è l'ultimo tasto della riga", (await st("[...document.querySelectorAll('.r.ap .cmd button')].map(x=>x.textContent)"))[-2:] == (["Togli", "Foto"] if lang == "it" else ["Remove", "Photos"]))
                    prova(f"{k}, {quale}: tasti in file intere, larghi uguali, testo intero", await st(FILE)); await foto("riga-" + quale)
                    await g.click(".r.ap [data-az=foto]"); await g.wait_for_timeout(600); n = await st("document.querySelectorAll('.fpst>button').length"); prova(f"{k}, {quale}: al massimo 10 foto, la nostra per prima", n == 10 and await st("!!document.querySelector('.fpst img').dataset.mini") == (quale == "con"), n)
                    prova(f"{k}, {quale}: niente mappe né foto piccole", not await st("[...document.querySelectorAll('.fpst img')].some(x=>x.src.endsWith('?0'))"))
                    prova(f"{k}, {quale}: la pagina dice che non le abbiamo controllate", ("non controllate" if lang == "it" else "not checked") in await g.inner_text(".fpdice"))
                    prova(f"{k}, {quale}: tasti e foto interi, dallo stesso bordo", await st("(()=>{const m=document.querySelector('.mani').getBoundingClientRect().bottom,n=innerWidth<960?document.querySelector('nav.basso').getBoundingClientRect().top:innerHeight,p=document.querySelector('.fpst').getBoundingClientRect(),i=document.querySelector('.fpst button').getBoundingClientRect(),B=[...document.querySelectorAll('.r.ap .cmd button')].map(x=>x.getBoundingClientRect());return B.every(r=>r.bottom<=m+1||r.top>=m-1)&&i.top>=m-1&&i.bottom<=n+1&&Math.abs(i.left-B[0].left)<2})()")); await foto("foto-" + quale)
                    await g.click(".fpst button >> nth=1"); await g.wait_for_timeout(300); prova(f"{k}, {quale}: a schermo intero dalla seconda, con autore e licenza", (await g.inner_text("#fn")).startswith("2 ") and "CC BY-SA 4.0" in await g.inner_text(".fgiro figure >> nth=1")); await foto("grande-" + quale)
                    await g.keyboard.press("ArrowRight"); await g.wait_for_timeout(700); prova(f"{k}, {quale}: si scorre", (await g.inner_text("#fn")).startswith("3 ")); await g.keyboard.press("Escape"); prova(f"{k}, {quale}: Esc chiude solo la foto", not await st("document.querySelector('#fotone').open") and await st("!!document.querySelector('.fpst')"))
                    n_ = len(chieste); await g.click(".r.ap [data-az=foto]"); prova(f"{k}, {quale}: ritoccato si richiude", not await st("!!document.querySelector('.fpst')")); await g.click(".r.ap [data-az=foto]"); prova(f"{k}, {quale}: la seconda volta non richiede niente", len(chieste) == n_ and await st("!!document.querySelector('.fpst')")); await g.click(".r.ap [data-az=foto]")
                prova(k + ": il nome dell'autore non porta codice nella pagina", not await st("!!window.rotto"))
                senza2 = [i for i, f in ids if not f][1]; stato["modo"] = "vuoto"; chieste.clear(); await g.click(f'.lista [data-su="{senza2}"] .rt'); await g.click(".r.ap [data-az=foto]"); await g.wait_for_timeout(600); prova(k + ": senza nessuna foto lo dice e dà il link", await st("!!document.querySelector('.fpno a')"), chieste); await foto("nessuna"); await g.click(".r.ap [data-az=foto]")
                senza3 = [i for i, f in ids if not f][2]; stato["modo"] = "rotto"; await g.click(f'.lista [data-su="{senza3}"] .rt'); await g.click(".r.ap [data-az=foto]"); await g.wait_for_timeout(600); prova(k + ": se Commons non risponde lo dice", ("riprova" if lang == "it" else "try again") in await g.inner_text(".fpno"))
                # il riepilogo
                att = await st("V.G.map(g=>g.righe.filter(r=>r.x.t==='luogo'&&V.foto(r.x)).length)"); await st("V.az.riepilogo()"); await g.wait_for_timeout(500)
                prova(k + ": il riepilogo ha le foto di ogni giorno", await st("[...document.querySelectorAll('#riepilogo .rg')].map(x=>x.querySelectorAll('.fgiorno button').length)") == att, att)
                prova(k + ": il tasto le conta tutte", (await g.inner_text(".ftutte b")) == str(sum(att)))
                prova(k + ": file di foto giustificate e alte uguali", await st("[...document.querySelectorAll('.fgiorno')].every(d=>{const L=d.getBoundingClientRect(),f={};[...d.children].forEach(x=>{const r=x.getBoundingClientRect();(f[Math.round(r.top)]=f[Math.round(r.top)]||[]).push(r)});return Object.values(f).every(z=>Math.abs(z[0].left-L.left)<2&&Math.abs(z[z.length-1].right-L.right)<2&&z.length<=3)&&new Set([...d.children].map(x=>Math.round(x.getBoundingClientRect().height))).size===1})")); await foto("riepilogo")
                if F and nome != "pc": await st("document.querySelector('#riepilogo .rg:nth-of-type(2)').scrollIntoView()"); await foto("riepilogo-2")
                await st("document.querySelector('.fgiorno').scrollIntoView({block:'center'})"); j = att[0]; await g.click(".fgiorno >> nth=1 >> button >> nth=0"); await g.wait_for_timeout(300); prova(k + ": la prima foto del giorno 2 apre tutte le foto, su quella", (await g.inner_text("#fn")).startswith(f"{j + 1} ") and (await g.inner_text("#fn")).endswith(f" {sum(att)}"), await g.inner_text("#fn")); prova(k + ": dice giorno, ora e numero", await st("(()=>{const l=document.querySelector('.fgiro'),x=l.children[Math.round(l.scrollLeft/l.clientWidth)].querySelector('.fquando').innerText;return /\\d\\d:\\d\\d/.test(x)&&/2/.test(x)})()")); await foto("tutte")
                await g.click(".fmini button >> nth=0"); await g.wait_for_timeout(1200); prova(k + ": dalle miniature si torna alla prima", (await g.inner_text("#fn")).startswith("1 ")); await g.click("[data-az=fotochiudi]"); prova(k + ": chiusa la foto si è ancora nel riepilogo", await st("document.querySelector('#riepilogo').open"))
                await g.keyboard.press("Escape"); await g.emulate_media(media="print"); await st("window.print=()=>{};V.az.stampa()"); prova(k + ": in stampa niente foto", await st("[...document.querySelectorAll('#carta-stampa .fgiorno,#carta-stampa .ftutte')].every(x=>getComputedStyle(x).display==='none')")); prova(k + ": nessun errore di pagina", not err, err[:3]); chieste.clear(); await c.close()
        # file giustificate con ogni numero di tasti: 1, 2 e 3 giorni; luoghi, ristoranti ed eventi
        for w in (360, 390, 1366):
            for lang in ("it", "en"):
                for n in (1, 2, 3):
                    c = await b.new_context(viewport={"width": w, "height": 800}, is_mobile=w < 900); g = await c.new_page()
                    for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                    await g.goto(f"{U}?lang={lang}#c=viterbo-vt&d=2026-12-27&g={n}&m=a&r=giusto&k=10"); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(300)
                    r = await g.evaluate("""F=>{const m=[];for(const t of ['giorno','luoghi','locali','eventi']){V.az.filtro(t);for(const i of [...document.querySelectorAll('.lista [data-su]')].map(x=>x.dataset.su).slice(0,8)){V.az.riga(i);if(!eval(F))m.push(t+' '+i);V.az.riga(i)}}return m}""", FILE); prova(f"{w} {lang}, {n} giorni: tasti giustificati in ogni riga", not r, r[:3]); await c.close()
        # la domanda a Commons: il nome senza il comune solo per scavi e natura
        c = await b.new_context(viewport={"width": 390, "height": 844}); g = await c.new_page(); await c.route("**/commons.wikimedia.org/w/api.php**", finto); stato["modo"] = "vuoto"
        for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
        await g.goto(U + GIRO); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(300)
        for i, attese in (("vetralla-vt--necropoli-rupestre-di-norchia", ["Necropoli rupestre Norchia Vetralla", '"Norchia"']), ("vetralla-vt--necropoli-di-grotta-porcina", ["Necropoli Grotta Porcina Vetralla", "nearcoord:250m", '"Grotta Porcina"']), ("viterbo-vt--palazzo-dei-papi", ["Palazzo Papi Viterbo"])):
            chieste.clear(); await g.evaluate("i=>{V.az.filtro('luoghi');V.az.foto(i)}", i); await g.wait_for_timeout(700); q = [x.replace(" filetype:bitmap", "") for x in chieste]; prova("domande a Commons per " + i.split("--")[1], len(q) == len(attese) and all(a.startswith(z) for a, z in zip(q, attese)), q)
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
