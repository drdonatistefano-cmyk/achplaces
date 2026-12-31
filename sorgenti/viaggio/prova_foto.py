#!/usr/bin/env python3
"""Prova delle foto del viaggio (viaggio/foto.js, 26/12/2026): tasto «Foto» nella riga, tasti giustificati, foto dell'itinerario nel riepilogo.
Il tasto apre Google Immagini (27/12/2026): si prova il collegamento, non la rete. uso: python3 sorgenti/viaggio/prova_foto.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, sys, threading, urllib.parse
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0
GIRO = "#c=tuscania-vt&d=2026-12-27&g=2&m=a&r=pieno&k=5&n=Antica+Roma+%2B+Scavi+e+musei+archeologici&tm=romani.scavi" \
    "&t=tarquinia-vt--necropoli-dei-monterozzi~tarquinia-vt--museo-archeologico-nazionale-palazzo-vit~tarquinia-vt--ara-della-regina~tuscania-vt--necropoli-madonna-dell-olivo-grotta-dell~tuscania-vt--museo-archeologico-nazionale-di-tuscania|viterbo-vt--basilica-di-san-francesco-alla-rocca~viterbo-vt--necropoli-rupestre-di-castel-d-asso~vetralla-vt--necropoli-rupestre-di-norchia~vetralla-vt--santuario-di-demetra-a-macchia-delle-val~vetralla-vt--necropoli-di-grotta-porcina~tuscania-vt--centro-storico-piazza-basile-e-piazza-ba"          # tappe fisse: la prova non dipende dal calcolo del giorno
FILE = """(()=>{const f={};[...document.querySelectorAll('.r.ap .cmd :is(button,a)')].forEach(x=>{const r=x.getBoundingClientRect();(f[Math.round(r.top)]=f[Math.round(r.top)]||[]).push(r)});const L=document.querySelector('.r.ap .cmd').getBoundingClientRect();
  return Object.values(f).every(z=>Math.abs(z[0].left-L.left-14)<2&&Math.abs(z[z.length-1].right-L.right+14)<2&&Math.max(...z.map(b=>b.width))-Math.min(...z.map(b=>b.width))<2)&&[...document.querySelectorAll('.r.ap .cmd :is(button,a)')].every(x=>x.scrollWidth<=x.clientWidth+1)})()"""


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    chieste = []
    async def spia(r): chieste.append(r.request.url); await r.abort()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("basso", 360, 640), ("pc", 1366, 900)):
            for lang in ("it", "en"):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome != "pc", has_touch=nome != "pc", device_scale_factor=2); g = await c.new_page(); err = []; g.on("pageerror", lambda x: err.append(str(x))); st = g.evaluate; k = f"{nome} {lang}"
                for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                await c.route("**/commons.wikimedia.org/**", spia); await c.route("**/www.google.com/**", spia)
                await g.goto(f"{U}?lang={lang}{GIRO}"); await g.wait_for_function("window.V&&V.G"); await st("V.az.giorno(1)"); await g.wait_for_timeout(500)
                foto = lambda n: g.screenshot(path=f"{F}/{nome}-{lang}-{n}.png") if F else asyncio.sleep(0)
                prova(k + ": aprendo la pagina non si chiede niente a Commons", not chieste, chieste)
                ids = await st("V.G[1].righe.filter(r=>r.x.t==='luogo').map(r=>[r.x.id,!!V.foto(r.x)])"); con = [i for i, f in ids if f][0]
                # 31/12/2026: ora tutte le tappe fisse hanno la foto; il caso «senza» si fa togliendola all'ultima, così non dipende dai dati del giorno
                if all(f for _, f in ids): await st("i=>{V.D.id[i].foto=0;V.az.giorno(1)}", ids[-1][0]); await g.wait_for_timeout(300); ids[-1][1] = False
                senza = [i for i, f in ids if not f][0]
                for quale, i in (("con", con), ("senza", senza)):
                    await g.click(f'.lista [data-su="{i}"] .rt'); await g.wait_for_timeout(450)
                    prova(f"{k}, {quale}: «Foto» è l'ultimo tasto della riga", (await st("[...document.querySelectorAll('.r.ap .cmd :is(button,a)')].map(x=>x.textContent)"))[-2:] == (["Togli", "Foto"] if lang == "it" else ["Remove", "Photos"]))
                    prova(f"{k}, {quale}: tasti in file intere, larghi uguali, testo intero", await st(FILE)); await foto("riga-" + quale)
                    h_, n_, c_, tg = await st("(()=>{const a=document.querySelector('.r.ap .fpt'),x=V.D.id[document.querySelector('.r.ap').dataset.su];return [a.href,x.n,x.c,a.target]})()"); q_ = urllib.parse.parse_qs(urllib.parse.urlsplit(h_).query)
                    prova(f"{k}, {quale}: apre Google Immagini su nome e comune, in un'altra scheda", h_.startswith("https://www.google.com/search?") and q_["tbm"] == ["isch"] and q_["q"] == [f"{n_} {c_}"] and tg == "_blank", h_)
                prova(k + ": la pagina da sola non chiede niente a nessuno", not chieste, chieste)
                # il riepilogo
                att = await st("V.G.map(g=>g.righe.filter(r=>r.x.t==='luogo'&&V.foto(r.x)).length)"); await st("V.az.riepilogo()"); await g.wait_for_timeout(500)
                prova(k + ": il riepilogo è la scaletta: tutte le tappe con l'ora, niente foto sotto i giorni", await st("[...document.querySelectorAll('#riepilogo .rg')].every((x,i)=>x.querySelectorAll('li time').length===V.tappeOra(V.G[i]).length&&!x.querySelector('img')&&x.querySelectorAll('.n:not(.p):not(.d)').length===V.G[i].righe.filter(r=>r.x.t==='luogo').length&&x.querySelectorAll('[data-az=fototutte]').length===(V.fotoDi(i)[1]?1:0))"))
                prova(k + ": il tasto le conta tutte", (await g.inner_text(".ftutte b")) == str(sum(att)))
                prova(k + ": il bottone «Foto» di ogni giorno conta le sue; le colonne stanno nello schermo, larghe uguali", await st("V.G.map((g,i)=>V.fotoDi(i)[1])") == att and await st("(()=>{const w=[...document.querySelectorAll('#riepilogo .rg')].map(x=>x.getBoundingClientRect());return Math.max(...w.map(r=>r.width))-Math.min(...w.map(r=>r.width))<2&&w.every(r=>r.left>=0&&r.right<=innerWidth)})()")); await foto("riepilogo")
                if F and nome != "pc": await st("document.querySelector('#riepilogo .rg:nth-of-type(2)').scrollIntoView()"); await foto("riepilogo-2")
                j = att[0]; await st(f"V.az.fototutte({j})"); await g.wait_for_timeout(300); prova(k + ": le foto si aprono su quella chiesta", (await g.inner_text("#fn")).startswith(f"{j + 1} ") and (await g.inner_text("#fn")).endswith(f" {sum(att)}"), await g.inner_text("#fn")); prova(k + ": dice giorno, ora e numero", await st("(()=>{const l=document.querySelector('.fgiro'),x=l.children[Math.round(l.scrollLeft/l.clientWidth)].querySelector('.fquando').innerText;return /\\d\\d:\\d\\d/.test(x)&&/2/.test(x)})()")); await foto("tutte")
                await g.click(".fmini button >> nth=0"); await g.wait_for_timeout(1200); prova(k + ": dalle miniature si torna alla prima", (await g.inner_text("#fn")).startswith("1 ")); await g.click("[data-az=fotochiudi]"); prova(k + ": chiusa la foto si è ancora nel riepilogo", await st("document.querySelector('#riepilogo').open"))
                await g.keyboard.press("Escape"); await g.emulate_media(media="print"); await st("window.print=()=>{};V.az.stampa()"); prova(k + ": in stampa niente foto", await st("[...document.querySelectorAll('#carta-stampa .ftutte')].every(x=>getComputedStyle(x).display==='none')")); prova(k + ": nessun errore di pagina", not err, err[:3]); chieste.clear(); await c.close()
        # file giustificate con ogni numero di tasti: 1, 2 e 3 giorni; luoghi, ristoranti ed eventi
        for w in (360, 390, 1366):
            for lang in ("it", "en"):
                for n in (1, 2, 3, 4, 5, 6, 7):
                    c = await b.new_context(viewport={"width": w, "height": 800}, is_mobile=w < 900); g = await c.new_page()
                    for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                    await g.goto(f"{U}?lang={lang}#c=viterbo-vt&d=2026-12-27&g={n}&m=a&r=giusto&k=10"); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(300)
                    r = await g.evaluate("""F=>{const m=[];for(const t of ['giorno','luoghi','locali','eventi']){V.az.filtro(t);for(const i of [...document.querySelectorAll('.lista [data-su]')].map(x=>x.dataset.su).slice(0,8)){V.az.riga(i);if(!eval(F))m.push(t+' '+i);V.az.riga(i)}}return m}""", FILE); prova(f"{w} {lang}, {n} giorni: tasti giustificati in ogni riga", not r, r[:3]); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
