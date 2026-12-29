#!/usr/bin/env python3
"""Prova del pulsante «Eventi qui» sulle slide di Scorri (9/12/2026, Stefano: «il pulsante di Events se ci sono eventi
nel luogo che si sta scorrendo», in alto a destra).

Su Bologna (telefono 393x793) controlla che:
- ogni slide di un luogo con eventi (eventi-qui.json) abbia il pulsante, e una sola volta;
- le slide dei luoghi senza eventi non lo abbiano;
- il link porti a Events sulla sezione con più eventi (come il pulsante della scheda);
- il pulsante sia grande (almeno 46 px) e stia sotto la foto, allineato a sinistra con la foto (Stefano 12:26);
  su schermi bassi, se lì coprirebbe il testo, accanto alla foto, e in ogni caso non copra il testo né i tasti.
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
    global LARGO
    for LARGO in (False, True):
        uno()
    print(f"prova eventi sulle slide di Scorri: {ok} su {tot} riuscite (caratteri normali e larghi)")
    return 0 if ok == tot else 1


LARGO = False


def uno():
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
        if LARGO:   # caratteri senza Georgia, come su Android e sulla macchina delle prove notturne
            def _largo(route):
                r = route.fetch()
                t = r.text().replace('--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif', '--serif:"DejaVu Serif",serif')
                route.fulfill(response=r, body=t, headers={**r.headers, "content-type": "text/html; charset=utf-8"})
            pg.route("**/scorri/", _largo)
        pg.goto(f"http://127.0.0.1:{srv.server_port}/scorri/#bologna-bo")
        pg.wait_for_function("document.documentElement.classList.contains('pronta')", timeout=120000)
        pg.get_by_text("Sfoglia", exact=True).first.click()   # 9/12/2026: il pulsante non si chiama più «Scorri» (Stefano: «Non la chiamare più scorri»)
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
        # posizione: una foto finta al posto di quella vera (qui le foto non si scaricano), poi tre schermi
        i = next(k for k, s in enumerate(schede) if s["id"] in evq)
        for w, h in ((393, 793), (430, 900), (375, 667)):
            pg.set_viewport_size({"width": w, "height": h})
            pg.wait_for_timeout(300)
            r = pg.evaluate("""()=>{const out=[];for(const c of document.querySelectorAll('section.carta')){const a=c.querySelector('.evqS');if(!a)continue;
                if(!c.querySelector('.ftondo')){const f=document.createElement('span');f.className='ftondo';c.insertBefore(f,a)}}
                dispatchEvent(new Event('resize'));
                for(const c of document.querySelectorAll('section.carta')){const a=c.querySelector('.evqS');if(!a)continue;
                const b=a.getBoundingClientRect(),f=c.querySelector('.ftondo').getBoundingClientRect(),ct=c.getBoundingClientRect();
                const sopra=(p,z)=>!(p.right<=z.left||p.left>=z.right||p.bottom<=z.top||p.top>=z.bottom);
                const testo=[...c.querySelectorAll('.testo > *, .tasto')].map(e=>e.getBoundingClientRect()).filter(e=>e.width);
                const alto=testo.length?Math.min(...testo.map(e=>e.top))-ct.top:999;
                let giu=false;if(a.className!=='evqS'){const k=a.className,l=a.style.left;a.className='evqS';a.style.left='';
                  const g=a.getBoundingClientRect();giu=testo.some(e=>sopra(g,e));a.className=k;a.style.left=l}
                out.push({id:c._p.id,cls:a.className,h:Math.round(b.height),sotto:b.top>=f.bottom&&Math.abs(b.left-f.left)<=2,giu:giu,
                  dentro:b.left>=ct.left&&b.right<=ct.right&&b.top>=ct.top,copre:testo.some(e=>sopra(b,e)),pieno:alto<64})}return out}""")
            s = f"{w}x{h}"
            for x in r:
                if w >= 393:
                    # 12/12/2026 (chat Cobra): sotto la foto; accanto SOLO se sotto coprirebbe il testo. Con caratteri più larghi
                    # (telefoni Android, macchina delle prove notturne: niente Georgia) il testo sale e la pagina mette
                    # giustamente il pulsante accanto: prima la prova lo dava per guasto solo di notte.
                    prova(f"{s} {x['id']}: sotto la foto e allineato (accanto solo se sotto coprirebbe il testo)",
                          (x["sotto"] and x["cls"] == "evqS") or (x["cls"] != "evqS" and x["giu"]), x)
                    prova(f"{s} {x['id']}: grande", x["h"] >= 46, x)
                prova(f"{s} {x['id']}: dentro la slide", x["dentro"], x)
                if not x["pieno"]:   # slide col testo fino in cima (titolo lunghissimo): non c'è posto libero
                    prova(f"{s} {x['id']}: non copre il testo né i tasti", not x["copre"], x)
        prova("nessun errore nella pagina", not err, err)
        b.close()


if __name__ == "__main__":
    sys.exit(main())
