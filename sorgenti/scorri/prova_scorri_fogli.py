#!/usr/bin/env python3
"""Prova dei fogli di Scorri sul telefono (7/12/2026, Stefano 10:56 con foto dall'iPhone: «non c'è modo di mostrare i
risultati … fai una verifica che questo non accada in tutti i filtri»).

Su tre schermi di telefono (iPhone grande, iPhone con la barra di Safari, iPhone SE), per ogni foglio e ogni livello
(Dove: Italia, regione, provincia; Filtri: menu e le sue 7 scelte; Tipi; Raggruppa) controlla che:
- il foglio stia tutto nello schermo;
- l'ultima voce si raggiunga scorrendo;
- il tasto «Mostra» ci sia e si veda in fondo, e toccandolo il foglio si chiuda mostrando i luoghi.
Uso: python3 sorgenti/scorri/prova_scorri_fogli.py   (dalla cartella di achplaces)
"""
import functools
import http.server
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


MISURA = """(id)=>{const F=document.getElementById(id);if(!F||F.hidden)return {aperto:false};const H=innerHeight,S=F.firstElementChild.getBoundingClientRect();
 const C=F.querySelector('.fcorpo'),P=F.querySelector('.fpiede'),M=F.querySelector('.fpiede .fvedi');const r={aperto:true,dentro:S.top>=0&&S.bottom<=H+1};
 if(C){C.scrollTop=1e9;const cr=C.getBoundingClientRect(),k=C.querySelectorAll('button');const u=k[k.length-1];
   r.ultimo=!u||(u.getBoundingClientRect().bottom<=Math.min(cr.bottom,H)+1&&u.getBoundingClientRect().top>=0);C.scrollTop=0}
 r.mostra=!!M&&(()=>{const b=M.getBoundingClientRect();return b.top>=0&&b.bottom<=H+1&&b.height>20})();r.testo=M?M.textContent:'';return r}"""


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=str(RADICE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/scorri/"
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in ((393, 793), (393, 659), (375, 548)):
            c = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers="block")
            pg = c.new_page()
            pg.route("**/f/**", lambda r: r.abort())
            pg.route("**/c/**", lambda r: r.abort())
            pg.goto(url)
            pg.wait_for_function("document.documentElement.classList.contains('pronta')", timeout=120000)
            s = f"{w}x{h}"

            def guarda(id_, nome, mostra=True):
                r = pg.evaluate(MISURA, id_)
                prova(f"{s} {nome}: foglio aperto e tutto nello schermo", r.get("aperto") and r.get("dentro"), r)
                prova(f"{s} {nome}: l'ultima voce si raggiunge", r.get("ultimo"), r)
                if mostra:
                    prova(f"{s} {nome}: tasto «Mostra» visibile in fondo", r.get("mostra"), r)
                return r

            # Dove: Italia → regione → provincia, poi «Mostra» della provincia
            pg.tap("#zonab")
            guarda("zonafoglio", "Dove (Italia)")
            pg.locator("#zonafoglio [data-r]", has_text="Emilia").first.tap()
            guarda("zonafoglio", "Dove (Emilia-Romagna)")
            r = pg.evaluate(MISURA, "zonafoglio")
            prova(f"{s} Dove (Emilia-Romagna): «Mostra» dice i luoghi della regione", r.get("testo", "").startswith("Mostra ") and any(ch.isdigit() for ch in r.get("testo", "")), r)
            pg.tap('#zonafoglio [data-p="BO"]')
            r = guarda("zonafoglio", "Dove (provincia di Bologna)")
            n = int("".join(ch for ch in r.get("testo", "") if ch.isdigit()) or 0)
            pg.tap("#zonafoglio .fpiede .fvedi")
            pg.wait_for_timeout(500)
            prova(f"{s} Dove: «Mostra» chiude il foglio", pg.evaluate("document.getElementById('zonafoglio').hidden"))
            prova(f"{s} Dove: «Mostra» porta alla provincia di Bologna", pg.evaluate("String(window.CUR&&window.CUR.length)") == str(n), n)
            # Dove con la ricerca: niente «Mostra», resta «Chiudi»
            pg.tap("#zonab")
            pg.fill("#zq", "bolo")
            r = pg.evaluate(MISURA, "zonafoglio")
            prova(f"{s} Dove (ricerca): senza «Mostra» ma con «Chiudi»", not r.get("mostra") and pg.locator("#zonafoglio .fpiede [data-chiudi]").count() == 1, r)
            pg.tap("#zonafoglio .fpiede [data-chiudi]")
            # Filtri: menu e ogni scelta
            pg.evaluate("apriFiltriProva()") if False else pg.evaluate("""(()=>{const b=document.querySelector('.tipib')||[...document.querySelectorAll('button')].find(x=>/Filtri/.test(x.textContent)&&x.offsetParent);b.click()})()""")
            guarda("filtrifoglio", "Filtri (menu)")
            for m in ("cat", "sub", "price", "ideal", "time", "near", "grp"):
                pg.evaluate(f"document.querySelector('#filtrifoglio [data-m=\"{m}\"]').click()")
                guarda("filtrifoglio", f"Filtri ({m})")
                pg.evaluate("document.querySelector('#filtrifoglio .ftesta [data-su]').click()")
            pg.tap("#filtrifoglio .fpiede .fvedi")
            prova(f"{s} Filtri: «Mostra» chiude il foglio", pg.evaluate("document.getElementById('filtrifoglio').hidden"))
            # Raggruppa (tasto della riga dei filtri)
            if not pg.evaluate("!!document.querySelector('#gruppob')"):
                pg.evaluate("(()=>{const b=document.getElementById('lind')||document.querySelector('[data-vista=\"elenco\"]');b&&b.click()})()")
                pg.wait_for_timeout(400)
            prova(f"{s} Raggruppa: il tasto c'è", pg.evaluate("!!document.querySelector('#gruppob')"))
            if pg.evaluate("!!document.querySelector('#gruppob')"):
                pg.evaluate("document.querySelector('#gruppob').click()")
                guarda("foglio", "Raggruppa")
                pg.tap("#foglio .fpiede .fvedi")
                prova(f"{s} Raggruppa: «Mostra» chiude il foglio", pg.evaluate("document.getElementById('foglio').hidden"))
            c.close()
        b.close()
    print(f"prova fogli Scorri: {ok} su {tot} riuscite")
    return 0 if ok == tot else 1


if __name__ == "__main__":
    sys.exit(main())
