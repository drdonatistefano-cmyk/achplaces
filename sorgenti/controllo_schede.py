#!/usr/bin/env python3
"""Controllo puntuale delle schede prima di pubblicarle (17/12/2026, Stefano 10:14: «ogni scheda pubblicata deve superare un
puntuale ed attento controllo di qualità su foto, fonti, indirizzo geografico, posizionamento su mappa, funzionamento link,
corretto indirizzo dei link, biglietti, interazione con altri siti»).

Apre ogni scheda in Scorri come la vede chi visita il sito (browser vero, telefono 390 px) e guarda:
  foto       c'è una foto propria (non quella del comune) con autore e licenza nei crediti
  mappa      il punto è preciso (lettere o, w, v, m, n di coord-luoghi.json); i punti fuori comune non vanno sulla mappa (avviso)
  indirizzo  non è solo il nome del comune
  fonti      almeno una fonte, tutte https; con --esiti, ogni pagina è stata letta davvero (Xweb: «pagina | url»)
  link       i tasti Orari, Tariffe, Sito/Portale non portano alla pagina generica del comune quando la scheda ne ha una propria
  data       «verificate il» porta la data della riga (ver=) o quella generale
  errori     nessun errore JavaScript aprendo la scheda
Ogni voce è OK, AVVISO (si pubblica ma va migliorata: per esempio senza foto) o NO (non si pubblica).
Uso: python3 sorgenti/controllo_schede.py ID [ID ...] [--esiti FILE_XWEB.json] [--porta 8765]
Scrive il rapporto su schermo; esce con 1 se una scheda ha un NO. Serve il server locale del sito (python3 -m http.server).
"""
import json, re, sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
RAD = QUI.parent
PRECISI = set("owvmn")


def giudica(s, punto, fuori, esiti):
    """s: dati letti dalla scheda nel browser. Restituisce {voce: (esito, nota)}."""
    r = {}
    r["foto"] = ("OK", s["foto"][:60]) if s.get("foto") else ("AVVISO", "senza foto propria")
    if not punto:
        r["mappa"] = ("AVVISO", "senza punto: sulla mappa al centro del comune")
    elif fuori:
        # costruisci.py non mette sulla mappa i punti fuori comune (luoghi omonimi altrove): il luogo resta sul centro del comune
        r["mappa"] = ("AVVISO", "punto trovato fuori dal comune, scartato: sulla mappa al centro del comune")
    else:
        r["mappa"] = ("OK", "%.5f %.5f (%s)" % (punto[0], punto[1], punto[2])) if punto[2] in PRECISI else ("AVVISO", "punto non preciso (%s)" % punto[2])
    ind = (s.get("indirizzo") or "").strip()
    r["indirizzo"] = ("OK", ind[:50]) if ind and ind.lower() != (s.get("comune") or "").lower() else ("AVVISO", "solo il comune")
    fonti = s.get("fonti") or []
    if not fonti:
        r["fonti"] = ("NO", "nessuna fonte")
    elif any(not u.startswith("https://") for u in fonti):
        r["fonti"] = ("NO", "fonte non https")
    elif esiti is not None:
        rotte = [u for u in fonti if esiti.get(u) is False]
        ignote = [u for u in fonti if u not in esiti]
        r["fonti"] = ("NO", "non si apre: " + rotte[0][:60]) if rotte else (("AVVISO", "%d non controllate" % len(ignote)) if ignote else ("OK", "%d lette" % len(fonti)))
    else:
        r["fonti"] = ("AVVISO", "%d fonti, non controllate" % len(fonti))
    tasti = s.get("tasti") or {}
    import link_scheda as LS
    propria = LS.pagina_del_luogo([["", u, "uff"] for u in fonti], "", s.get("nome") or "")   # la pagina del luogo, se c'è
    generici = [k for k, u in tasti.items() if propria and u != propria and k != "Portale turistico" and u != tasti.get("Sito ufficiale")
                and not any(LS._parole(s.get("nome") or "") & LS._parole(u.split("/", 3)[-1]) for _ in [0])]
    r["link"] = ("AVVISO", "portano al comune: " + ", ".join(generici)) if generici else ("OK", ", ".join(sorted(tasti))[:50] or "nessun tasto")
    if esiti is not None:
        rotti = [k for k, u in tasti.items() if esiti.get(u) is False]
        if rotti:
            r["link"] = ("NO", "tasto rotto: " + ", ".join(rotti))
    r["data"] = ("OK", s.get("data") or "") if s.get("data") else ("AVVISO", "senza data di verifica")
    r["errori"] = ("NO", s["errori"][0][:60]) if s.get("errori") else ("OK", "")
    return r


JS = """id=>{const s=[...document.querySelectorAll('.sch')].filter(e=>e.offsetParent).pop();if(!s)return null;
 const a=[...s.querySelectorAll('a[href]')].map(x=>[x.innerText.trim(),x.href]);const t=s.innerText;
 const v=(re)=>{const m=t.match(re);return m?m[1].trim():''};
 return {testo:t.slice(0,200),a:a,img:[...s.querySelectorAll('img')].map(i=>i.currentSrc||i.src).filter(u=>!/comun|@/.test(u)),
   indirizzo:v(/INDIRIZZO\\n([^\\n]+)/),comune:v(/COMUNE\\n([^·\\n]+)/),data:v(/verificate il ([^\\n]+)/),
   cred:v(/(©[^\\n]+|CC [^\\n]+|Pubblico dominio[^\\n]*)/)}}"""


def leggi(ids, porta):
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 390, "height": 844})
        err = []
        pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(f"http://127.0.0.1:{porta}/scorri/index.html")
        pg.wait_for_timeout(2500)
        for i in ids:
            err.clear()
            pg.evaluate("i=>SCORRI.apriScheda(i)", i)
            pg.wait_for_timeout(1300)
            d = pg.evaluate(JS, i) or {}
            a = d.get("a", [])
            fonti = [u for t, u in a if not t and u.startswith("http") and "achplaces" not in u]
            tasti = {t.replace(" ↗", ""): u for t, u in a if t in ("Orari", "Tariffe", "Sito ufficiale", "Portale turistico", "Biglietti", "Info sul portale turistico ↗")}
            com = [u for t, u in a if not t]
            out[i] = {"nome": (d.get("testo") or "").split("\n")[2] if (d.get("testo") or "").count("\n") > 2 else "", "foto": "", "indirizzo": d.get("indirizzo"), "comune": d.get("comune"),
                      "data": d.get("data"), "fonti": fonti, "tasti": tasti, "errori": list(err),
                      "pagina_comune": com[-1] if com else ""}
        b.close()
    return out


def main(argv):
    porta = int(argv[argv.index("--porta") + 1]) if "--porta" in argv else 8765
    esiti = None
    if "--esiti" in argv:
        esiti = {}
        for x in json.load(open(argv[argv.index("--esiti") + 1])):
            note = " ".join(x.get("note") or [])
            # rotta solo se il sito non esiste o la pagina non c'è più; gli errori del lettore restano «da ricontrollare»
            if "non letta" not in note:
                esiti[x["domanda"]] = True
            elif re.search(r"Name or service not known|HTTP Error 40[34]|HTTP Error 410|\b404\b|\b410\b", note):
                esiti[x["domanda"]] = False
    ids = [a for a in argv if "--" in a and not a.startswith("--")]
    co = json.loads((QUI / "data" / "coord-luoghi.json").read_text())
    fu = json.loads((QUI / "data" / "coord-fuori-comune.json").read_text()).get("punti", {})
    lette = leggi(ids, porta)
    man = json.loads((RAD / "manifest.json").read_text())
    foto = json.loads((RAD / man["foto"]).read_text()) if man.get("foto") else {}
    for i in ids:   # la foto propria si legge dai dati delle foto (autore e licenza compresi), non dall'immagine sullo schermo
        v = foto.get(i)
        lette[i]["foto"] = ("%s · %s" % (v[1], v[2])) if v and len(v) > 2 and v[1] and v[2] else ""
    no = 0
    for i in ids:
        r = giudica(lette[i], co.get(i), i in fu, esiti)
        peggio = "NO" if any(e == "NO" for e, _ in r.values()) else ("AVVISO" if any(e == "AVVISO" for e, _ in r.values()) else "OK")
        no += peggio == "NO"
        print(f"{peggio:6} {i}")
        for k, (e, n) in r.items():
            if e != "OK":
                print(f"         {k}: {e} {n}")
    print(f"schede {len(ids)}, da non pubblicare {no}")
    return 1 if no else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
