#!/usr/bin/env python3
"""Prova di «Chiedi ad Ach» (Stefano 29/12/2026 18:24): dal posto o da quello che piace, ogni risposta è un filtro vero della guida, i numeri sono quelli
dell'elenco, le frasi scritte si capiscono, e il viaggio si apre in «Imposta il viaggio» col posto e i temi già scelti.
Uso: python3 sorgenti/scorri/prova_chiedi_ach.py [cartella immagini]   (MOTORE=webkit: Safari)"""
import asyncio, functools, http.server, json, os, sys, threading, pathlib
from playwright.async_api import async_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import prima
R = prima.R; male = 0; F = sys.argv[1] if len(sys.argv) > 1 else ""
FRASI = {"castelli in Toscana, gratis": ("Toscana", ["mon|Castelli"], ["free"]), "musei a Bologna": ("Bologna", ["musei"], []), "spiagge in Sardegna": ("Sardegna", ["nat|Spiagge"], []), "abbazie in provincia di Siena": ("Provincia di Siena", ["sacro|Abbazie"], []),
 "etruschi nella Tuscia": ("Tuscia", ["arch|Etruschi"], []), "terme": (None, ["trad|Terme"], []), "cosa vedere se piove a Torino": ("Torino", [], ["rain"]), "borghi nelle Langhe": ("Langhe", ["mon|Borghi"], []), "laghi e cascate in Trentino-Alto Adige": ("Trentino-Alto Adige", ["nat|Laghi", "nat|Cascate"], []),
 "chiese a Matera": ("Matera", ["sacro|Chiese"], []), "unesco in Sicilia": ("Sicilia", [], ["unesco"]), "Roma": ("Roma", [], []), "un sentiero facile sul Gargano": ("Gargano", ["nat|Sentieri"], []), "scavi archeologici a Pompei": ("Pompei", ["arch"], []), "cantine nel Chianti": ("Chianti", ["trad|Sapori"], []), "Reggio nell'Emilia": ("Reggio nell'Emilia", [], [])}
FUORI = "()=>[...document.querySelectorAll('#ach button,#ach a,#ach input')].filter(e=>e.offsetParent).map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.right>innerWidth+1||r.left<-1||r.height<44&&!e.closest('.achF')).map(([e,r])=>e.textContent.slice(0,20)+' '+Math.round(r.height)).slice(0,4)"


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if not ok else ""))



def da_rifare(r):
    """30/12/2026 (Cobra; caduta ogni notte dopo ogni comune nuovo): i dati del viaggio si rifanno a ogni pubblicazione e non si salvano nel
    repository, quindi qui i comuni aggiunti dopo l'ultimo salvataggio mancano sempre. Nel cancello, coi dati appena rifatti
    (VIAGGIO_RIFATTO=1), devono esserci tutti; altrove si dicono e basta, se sono comuni (non regioni o zone) e meno del 10%."""
    if os.environ.get("VIAGGIO_RIFATTO") or not r or len(r) > 450 or any(" citta " not in f" {x} " for x in r):
        return r[:9]
    print(f"nota {len(r)} comuni nuovi non sono ancora nel viaggio di questa copia: li mette la pubblicazione"); return []

async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(prima.Zitto, directory=str(R))); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{s.server_port}/"
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get("MOTORE", "chromium")).launch()
        for w, h, q in ((320, 640, "it"), (390, 780, "it"), (390, 780, "en"), (820, 1180, "it"), (1470, 800, "it"), (1280, 720, "en")):
            n = f"{w} {q}: "; c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT", geolocation={"latitude": 43.318, "longitude": 11.331}, permissions=["geolocation"]); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:160]))
            await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
            num = lambda t: int("".join(x for x in t if x.isdigit()) or 0); quanti = lambda: g.evaluate("SCORRI.lista().length")
            await g.goto(B + "scorri/index.html?lang=" + q); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(900)
            async def guarda(che): x = await g.evaluate(FUORI); prova(n + che + ": tutto dentro e comodo da toccare", not x, x); F and await g.screenshot(path=f"{F}/ach-{w}-{q}-{che}.png")
            r = await g.evaluate("(()=>{const r=document.getElementById('chiediAch').getBoundingClientRect();return [innerWidth-r.right,innerHeight-r.bottom,r.height]})()"); prova(n + "il tasto è in basso a destra", 0 < r[0] < 40 and 0 < r[1] < 100 and r[2] >= 48, r)
            await g.click("#chiediAch"); await g.wait_for_selector("#ach h2"); await guarda("inizio")
            # da quello che piace: categoria, tipo, dove, parte, preferenze, risultato
            await g.click(".achR >> nth=1"); await g.click(".achG button >> nth=1"); await guarda("tipi"); a = num(await g.inner_text(".achC button >> nth=0")); await g.click(".achC button >> nth=0"); prova(n + "il numero sul tipo è quello dell'elenco", a == await quanti() == num(await g.inner_text(".achV")), a)
            await g.click(".achV .pr"); await g.wait_for_timeout(200); await guarda("dove"); t = g.locator(".achC button >> nth=2"); a = num(await t.inner_text()); await t.click(); prova(n + "il numero della regione è giusto", a == await quanti(), a); await g.click(".achC button >> nth=0"); await guarda("preferenze")
            a = await quanti(); await g.click(".achC button >> nth=0"); prova(n + "una preferenza stringe, e il tasto dice quanti", 0 < await quanti() <= a and num(await g.inner_text(".achV")) == await quanti()); await g.click(".achV .pr"); await g.wait_for_selector(".achW"); await guarda("risultato")
            if q == "en":   # 31/12/2026 (Cobra): la traduzione arriva un attimo dopo il testo; col computer carico si leggeva prima (stesso contenuto bocciato e promosso)
                try: await g.wait_for_function("()=>{const t=document.getElementById('ach').innerText;return t.includes('Shall we make a trip')&&!t.includes('Ne facciamo')&&!t.includes('giorni')}", timeout=5000)
                except Exception: pass   # muto: se resta in italiano lo dice la riga qui sotto
            t = await g.inner_text("#ach"); prova(n + "tutto nella lingua giusta", ("Shall we make a trip" in t and "Ne facciamo" not in t and "giorni" not in t) if q == "en" else "Ne facciamo un viaggio?" in t, t[-300:])
            await g.click(".achW [data-g='1']"); u = await g.get_attribute(".achW a", "href"); prova(n + "i giorni passano al viaggio", ".3." in u, u)
            await g.click(".achI"); prova(n + "Indietro torna alle preferenze", await g.locator(".achW").count() == 0); await g.click(".achV .pr"); await g.click(".achL button >> nth=0"); await g.wait_for_selector("#scheda .stx", timeout=20000); await g.wait_for_timeout(400); prova(n + "una proposta apre la sua scheda sopra l'assistente", await g.evaluate("(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);return !!e.closest('#scheda')})()")); await g.evaluate("document.getElementById('scheda').hidden=true")
            k = await quanti(); await g.click(".achV .pr"); await g.wait_for_timeout(1500); prova(n + "«Mostra» lascia la guida già filtrata", await g.evaluate("document.getElementById('ach').hidden") and num(await g.inner_text("#pconta")) == k and await g.locator(".voce").count() > 0)
            # dal posto, scritto
            await g.click("#chiediAch"); prova(n + "si può ripartire dai filtri di adesso", await g.locator(".achR").count() == 4); await g.click(".achR >> nth=0"); await g.fill("#ach .achF input", "Ravenna"); await g.click("#ach .achR >> nth=0"); prova(n + "il posto scritto diventa la zona", await g.evaluate("SCORRI.V0().name") in ("Ravenna", "Provincia di Ravenna")); await g.click(".achG button >> nth=0"); prova(n + "poi chiede che cosa", await g.locator(".achC button").count() > 0)
            await g.keyboard.press("Escape"); prova(n + "Esc chiude", await g.evaluate("document.getElementById('ach').hidden"))
            await g.click("#chiediAch"); await g.click(".achR >> nth=2"); await g.wait_for_selector(".achG", timeout=30000); prova(n + "vicino a me: i luoghi intorno", 20 < await quanti() < 900, await quanti()); await g.keyboard.press("Escape")
            if w == 390 and q == "it":
                for f, (dove, cosa, det) in FRASI.items():
                    r = await g.evaluate("f=>{const r=ACH_CHIEDI.leggi(f);return [r.dove&&r.dove.n,r.cat,r.sub,r.det.map(d=>d[1])]}", f); prova(f"si capisce «{f}»", r[0] == dove and (sorted(r[2]) == sorted(cosa) if cosa and "|" in cosa[0] else r[1] == cosa) and r[3] == det, r)
                await g.click("#chiediAch"); await g.fill("#ach .achF input", "castelli in Toscana, gratis"); await g.keyboard.press("Enter"); await g.wait_for_selector(".achW"); u = await g.get_attribute(".achW a", "href"); prova("la frase porta dritta al risultato", ".achL" and await quanti() == 11 or await quanti() > 3, await quanti())
                x = await g.evaluate("()=>{const S=window.S;S.ideal.add('fai');S.ideal.add('rain');S.time.add('long');S.sub.clear();S.sub.add('mon|Portici');return SCORRI.lista().length}"); await g.evaluate("ACH_CHIEDI.chiudi()"); await g.click("#chiediAch"); await g.click(".achR >> nth=3"); prova("se non resta niente propone che cosa togliere", x == 0 and await g.locator(".achW").count() == 0 and await g.locator("#ach .achB .achR").count() >= 1); await g.click("#ach .achB .achR >> nth=0"); prova("e togliendolo qualcosa c'è", await quanti() > 0)
                await g.evaluate("ACH_CHIEDI.chiudi()"); await g.click("#chiediAch"); await g.fill("#ach .achF input", "Garisenda"); await g.keyboard.press("Enter"); await g.wait_for_selector(".risultato", timeout=20000); prova("un nome si cerca", "Garisenda" in await g.evaluate("document.getElementById('vista').innerText"))
                P = await g.evaluate("ACH_CHIEDI.posti().map(p=>[p.n,...p.v])"); T = await g.evaluate("[...new Set([...Object.values(ACH_CHIEDI.TEMI),...Object.values(ACH_CHIEDI.TEMIC).flat(),'unesco','borghi'])]")
                await g.goto(B + "scorri/" + u); await g.wait_for_function("window.N&&N.pronto", timeout=60000); r = await g.evaluate("[N.nome(),N.chiavi().map(N.voce),N.S.g,document.querySelector('.cr .crea').disabled]"); prova("il viaggio si apre col posto, il tema e i giorni", r[0] == "Toscana" and r[1] == ["Castelli e fortezze"] and r[2] == 2 and not r[3], r)
                r = await g.evaluate("P=>P.filter(p=>N.trova(p[1],p[2])==null).map(p=>p.join(' '))", P); r = da_rifare(r); prova(f"tutti i {len(P)} posti esistono nel configuratore dei viaggi", len(P) > 4000 and not r, r); r = await g.evaluate("T=>T.filter(t=>N.vk[t]==null)", T); prova("tutti i temi esistono nel configuratore", not r, r)
            prova(n + "nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
