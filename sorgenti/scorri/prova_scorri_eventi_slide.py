#!/usr/bin/env python3
"""Prova del pulsante «Eventi qui» sulle slide di Scorri (9/12/2026, Stefano: «il pulsante di Events se ci sono eventi
nel luogo che si sta scorrendo», in alto a destra).

Su Bologna (telefono 393x793) controlla che:
- ogni slide di un luogo con eventi (eventi-qui.json) abbia il pulsante, e una sola volta;
- le slide dei luoghi senza eventi non lo abbiano;
- il link porti a Events sulla sezione con più eventi (come il pulsante della scheda);
- il pulsante stia in alto a destra, dentro lo schermo, senza coprire il marchio né i tasti di destra.
Uso: python3 sorgenti/scorri/prova_scorri_eventi_slide.py   (dalla cartella di achplaces)
"""
import functools
import http.server
import json
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

RADICE = pathlib.Path(__file__).resolve().parent.parent.parent
ok = tot = 0


def prova(nome, vero, nota=""):
    global ok, tot
    tot += 1
    ok += bool(vero)
    if not vero:
        print("FALLITA:", nome, nota)


class Muto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    evq = json.loads((RADICE / "eventi-qui.json").read_text(encoding="utf-8"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=str(RADICE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        c = b.new_context(viewport={"width": 393, "height": 793}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers="block")
        pg = c.new_page()
        pg.route("**/f/**", lambda r: r.abort())
        pg.route("**/c/**", lambda r: r.abort())
        err = []
        pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/scorri/#bologna-bo")
        pg.wait_for_function("document.getElementById('carica').hidden", timeout=120000)
        pg.get_by_text("Scorri", exact=True).first.click()
        pg.wait_for_function("document.querySelectorAll('section.carta').length>3", timeout=30000)
        pg.wait_for_timeout(1500)
        schede = pg.evaluate("""()=>[...document.querySelectorAll('section.carta')].map(x=>({id:x._p&&x._p.id,n:x.querySelectorAll('.evqS').length,
            href:(x.querySelector('.evqS')||{}).href||''}))""")
        con = [s for s in schede if s["id"] in evq]
        prova("tra le slide di Bologna ci sono luoghi con eventi", len(con) >= 3, len(con))
        for s in schede:
            if s["id"] in evq:
                prova(f"{s['id']}: pulsante una volta", s["n"] == 1, s)
                L = sorted(evq[s["id"]], key=lambda x: -(x[2] + x[3]))[0]
                m = "m" if L[2] >= L[3] else (L[4] if len(L) > 4 else "s")
                prova(f"{s['id']}: link a Events, sezione {m}", "achevents.com" in s["href"] and f"modo={m}" in s["href"], s["href"])
            else:
                prova(f"{s['id']}: senza eventi, niente pulsante", s["n"] == 0, s)
        # posizione sulla prima slide con eventi
        i = next(k for k, s in enumerate(schede) if s["id"] in evq)
        pg.evaluate(f"document.querySelectorAll('section.carta')[{i}].scrollIntoView()")
        pg.wait_for_timeout(600)
        r = pg.evaluate(f"""()=>{{const c=document.querySelectorAll('section.carta')[{i}],b=c.querySelector('.evqS').getBoundingClientRect(),
            t=c.querySelector('.tasto')?c.querySelector('.tasto').getBoundingClientRect():null,W=innerWidth,H=innerHeight;
            const lo=[...document.querySelectorAll('.marchio')].map(x=>x.getBoundingClientRect()).filter(x=>x.width&&x.bottom>0&&x.top<H);
            const sopra=(a,z)=>!(a.right<=z.left||a.left>=z.right||a.bottom<=z.top||a.top>=z.bottom);
            return {{dentro:b.left>=0&&b.right<=W&&b.top>=0&&b.bottom<=H,destra:b.right>W-30&&b.top<H*0.25,
              marchio:lo.some(z=>sopra(b,z)),tasti:t?sopra(b,t):false}}}}""")
        prova("pulsante dentro lo schermo", r["dentro"], r)
        prova("pulsante in alto a destra", r["destra"], r)
        prova("non copre il marchio", not r["marchio"], r)
        prova("non copre i tasti di destra", not r["tasti"], r)
        prova("nessun errore nella pagina", not err, err)
        b.close()
    print(f"prova eventi sulle slide di Scorri: {ok} su {tot} riuscite")
    return 0 if ok == tot else 1


if __name__ == "__main__":
    sys.exit(main())
