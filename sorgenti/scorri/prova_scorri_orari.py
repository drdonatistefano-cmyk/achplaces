#!/usr/bin/env python3
"""Prova degli orari nella scheda (27/12/2026): il testo di oggi, le stagioni, i giorni che la fonte non dice, i festivi, italiano e
inglese; poi schede vere nel browser, con e senza orari. uso: python3 sorgenti/scorri/prova_scorri_orari.py [cartella per le immagini]"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" and not ok else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=R)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/scorri/index.html"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for nome, w, h, q in (("telefono", 390, 844, ""), ("telefono-en", 390, 844, "?lang=en"), ("pc", 1280, 860, "")):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
            await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
            await g.goto(U + q + "#luogo=cremona-cr--torrazzo-e-museo-verticale"); await g.wait_for_selector(".orst", timeout=20000); await g.wait_for_timeout(500)
            if nome == "telefono":
                T = lambda o, d, en=False: g.evaluate("([o,d,en])=>{const x=document.createElement('div');x.innerHTML=ACH_ORARI.testo(o,d,en);return x.textContent}", [o, d, en])
                o = {"w": [[], None] + [[[600, 780], [870, 1080]]] * 5, "f": "https://www.x.it/a", "l": "2026-12-27"}
                a = await T(o, "2027-01-05"); prova("martedì aperto, con le due fasce", a.startswith("Oggi 10:00–13:00, 14:30–18:00"), a); prova("giorni uguali su una riga, fonte e data", "mar–sab 10:00" in a and "x.it, letto il 27/12/2026" in a, a)
                prova("domenica chiuso", (await T(o, "2027-01-10")).startswith("Oggi chiuso")); prova("lunedì la fonte non lo dice", (await T(o, "2027-01-11")).startswith("Oggi: non indicato"))
                s_ = {"s": [[401, 1031, [[[540, 1140]]] * 7], [1101, 331, [[]] * 6 + [[[600, 960]]]]], "t": "mo"}
                a = await T(s_, "2027-01-09"); prova("stagione a cavallo dell'anno, prima quella di oggi", a.startswith("Oggi 10:00–16:00") and a.index("Dal 1 nov al 31 mar") < a.index("Dal 1 apr al 31 ott"), a); prova("fonti aperte nominate", "Ministero della Cultura, © OpenStreetMap" in a, a)
                q_ = {"s": [[501, 930, [[[540, 600]]] * 7]], "t": "o"}; prova("fuori stagione: chiuso se lo dice la fonte, se no non indicato", (await T(q_, "2027-01-09")).startswith("Orario di questo periodo non indicato") and (await T(dict(q_, f="https://x.it/", l="2026-12-27"), "2027-01-09")).startswith("Chiuso in questo periodo"))
                col = json.load(open(os.path.join(R, "viaggio", "orari", "RM.json"), encoding="utf-8"))["roma-rm--colosseo-anfiteatro-flavio"]; a = await T(col, "2027-01-01"); prova("Colosseo chiuso a Capodanno, giorni soli in fondo", a.startswith("Oggi chiuso") and "Chiuso: 1 gen, 25 dic" in a, a); prova("data chiusa", (await T(dict(o, no=["2027-01-05"]), "2027-01-05")).startswith("Oggi chiuso"))
                prova("festivi", await g.evaluate("['2027-01-01','2027-03-28','2027-03-29','2026-04-05'].every(ACH_ORARI.festivo)&&!ACH_ORARI.festivo('2027-03-30')")); prova("sempre aperto", (await T({"w": [[[0, 1440]]] * 7, "t": "o"}, "2027-01-09")).startswith("Sempre aperto")); prova("inglese", (await T(o, "2027-01-05", True)).startswith("Today 10:00–13:00"))
                x_ = dict(o, x=[["2026-01-01", "2027-12-31"]]); a = await T(x_, "2027-01-05"); prova("chiuso per lavori senza data: lo dice e non dice «aperto»", a.startswith("Per ora è chiuso") and "Oggi 10" not in a, a)
                x_ = dict(o, x=[[1101, 331]]); a = await T(x_, "2027-01-05"); b_ = await T(x_, "2027-07-06"); prova("pausa invernale a cavallo dell'anno", a.startswith("Chiuso fino al 31 mar") and b_.startswith("Oggi 10:00") and "dal 1 nov al 31 mar" in b_, [a, b_])
                x_ = {"s": [], "x": [["2026-12-14", "2027-02-28"]]}; prova("chiusura senza orari", (await T(x_, "2027-01-05")).startswith("Chiuso fino al 28 feb 2027") and (await T(x_, "2027-01-05", True)).startswith("Closed until 28 Feb 2027") and await T(x_, "2027-05-05") == "")
                import glob
                tutti = {k: e for f in glob.glob(os.path.join(R, "viaggio", "orari", "*.json")) for k, e in json.load(open(f, encoding="utf-8")).items()}
                m = await g.evaluate("D=>Object.entries(D).filter(([k,o])=>['2027-01-05','2027-07-11'].some(d=>[false,true].some(en=>{const t=ACH_ORARI.testo(o,d,en);return !t&&!(o.s&&!o.s.length)||/undefined|NaN/.test(t)}))).map(x=>x[0])", tutti); prova(f"tutti i {len(tutti)} orari si scrivono, in inverno e in estate, italiano e inglese", len(tutti) > 1500 and not m, m[:5])
            x = await g.evaluate("(()=>{const b=document.querySelector('.orok');return [b.textContent,b.querySelector('.orlink a')!=null]})()"); prova(f"{nome}: Torrazzo con orari e collegamento", x[1] and ("Tutti gli orari" in x[0] or "All hours" in x[0]), x)
            if F: await g.screenshot(path=f"{F}/orari-{nome}-chiusa.png")
            await g.click(".ortutti summary"); await g.wait_for_timeout(200); prova(f"{nome}: la settimana si apre e non esce dallo schermo", await g.evaluate("(()=>{const r=document.querySelector('.ortutti ul').getBoundingClientRect();return r.height>40&&r.right<=innerWidth&&document.documentElement.scrollWidth<=innerWidth+1})()"))
            prova(f"{nome}: lingua giusta", ("All hours" in x[0]) == (nome.endswith("en")), x[0])
            if F: await g.screenshot(path=f"{F}/orari-{nome}-aperta.png")
            await g.goto("about:blank"); await g.goto(U + q + "#luogo=fenis-ao--castello-di-fenis"); await g.wait_for_selector(".sfatti", timeout=20000); await g.wait_for_timeout(900)
            sa = "fenis-ao--castello-di-fenis" in json.load(open(os.path.join(R, "viaggio", "orari", "AO.json"), encoding="utf-8")); prova(f"{nome}: Fénis {'con' if sa else 'senza'} orari, come nei dati", (await g.locator(".orst").count() == 1) == sa and await g.locator(".sfatti .flink").count() == 1)
            prova(f"{nome}: nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
