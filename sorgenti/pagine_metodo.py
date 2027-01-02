#!/usr/bin/env python3
"""Pagine «Metodo e regole» (/metodo/), «Archivio delle fonti» (/fonti/) e «Manda una foto» (/manda-una-foto/) di Places.

9/12/2026 (Stefano: «La guida classica la devi cancellare definitivamente e devi farlo dopo aver fatto tutto quello
che serve su Scorri»): Metodo e Archivio fonti erano due viste della guida classica (/#metodo, /#fonti). Ora sono due
pagine normali del sito, come Chi siamo: il testo di Metodo è preso tale e quale dalla guida (index.html, sezione
view-metodo), le tabelle e l'archivio delle fonti dai file dei dati di ogni giorno (manifest.json → meta, fonti).
In inglese le traduce lo stesso script della lingua della guida (en-boot, sorgenti/traduci/en_build.py).

Gira a ogni pubblicazione (pubblica.yml, prima di copiare i file del sito) e si può lanciare a mano.
Uso: python3 sorgenti/pagine_metodo.py      Prova: python3 sorgenti/prova_pagine_metodo.py
"""
import html
import json
import pathlib
import re
import sys

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent
sys.path.insert(0, str(QUI / "scorri"))
from costruisci import lingua_a_parte   # lo script della lingua della guida, con i file inglesi in «../»

e = lambda s: html.escape(str(s), quote=True)
nf = lambda n: f"{n:,}".replace(",", ".")

RN = {"abruzzo": "Abruzzo", "basilicata": "Basilicata", "calabria": "Calabria", "campania": "Campania",
      "emilia-romagna": "Emilia-Romagna", "friuli-venezia-giulia": "Friuli-Venezia Giulia", "lazio": "Lazio",
      "liguria": "Liguria", "lombardia": "Lombardia", "marche": "Marche", "molise": "Molise", "piemonte": "Piemonte",
      "puglia": "Puglia", "sardegna": "Sardegna", "sicilia": "Sicilia", "toscana": "Toscana",
      "trentino-alto-adige": "Trentino-Alto Adige", "umbria": "Umbria", "valle-d-aosta": "Valle d'Aosta", "veneto": "Veneto"}
FT = [("tur", "Turismo, Regione e Province"), ("com", "Siti dei Comuni"), ("mus", "Musei, ville e castelli"),
      ("sac", "Diocesi, chiese e santuari"), ("nat", "Parchi e natura"), ("alt", "Altri enti e associazioni"),
      ("sec", "Fonti secondarie")]

# 9/12/2026 21:07 (Stefano: «una volta che sei entrato non si sa come uscire, quindi metti o un indietro o un bottone di
# chiusura»): ✕ in alto a destra (torna indietro se si arriva dal sito, se no alla guida); stile in pagine.css
CHIUDI = ('<a class="chiudi" href="/" aria-label="Chiudi e torna alla guida" title="Chiudi e torna alla guida" '
          'onclick="if(document.referrer.indexOf(location.host)>0&&history.length>1){history.back();return false}">✕</a>')

STILE = """<style>
.w table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}.w th,.w td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.w th{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--soft)}.tab{overflow-x:auto}
.qcp.ok{color:#1d7a4a;font-weight:700}.qcp.mid{color:#a66a00;font-weight:700}.qcp.low{color:#b3261e;font-weight:700}
.fbar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 6px}.fbar input,.fbar select{height:42px;border:1px solid var(--line);border-radius:12px;background:var(--paper);color:var(--ink);font:inherit;padding:0 12px}
.fbar input{flex:1 1 220px}.fbar select{max-width:100%;min-width:0}@media(min-width:760px){.fbar{flex-wrap:nowrap}.fbar input{min-width:0}}.conta{color:var(--soft);font-size:14px;margin:4px 0 10px}
details.fsec{background:var(--paper);border:1px solid var(--line);border-radius:14px;margin:10px 0;overflow:hidden}
details.fsec>summary{cursor:pointer;padding:12px 16px;font-weight:700;list-style:none}details.fsec>summary small{color:var(--soft);font-weight:500;margin-left:6px}
/* 30/12/2026: «luoghi» scritto una volta qui e non 3.000 volte nella pagina (e «1 luogo», non «1 luoghi») */
.fgrp b:not(.t)::after{content:" luoghi"}html[lang=en] .fgrp b:not(.t)::after{content:" places"}.fgrp b:empty::after{content:"1 luogo"!important}html[lang=en] .fgrp b:empty::after{content:"1 place"!important}
.fgrp{padding:0 16px 12px}.fgrp h4{margin:10px 0 4px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--acc-ink)}
.fgrp p{display:flex;flex-wrap:wrap;gap:0 10px;align-items:baseline;margin:0;padding:8px 0;border-top:1px solid var(--line);font-size:14.5px;line-height:1.5}.fgrp p a{flex:1 1 0;min-width:55%;overflow-wrap:anywhere}
.fgrp i{flex:0 0 100%;font-style:normal;color:var(--soft);font-size:13px}.fgrp p>b{color:var(--soft);font-size:13px;font-weight:400;white-space:nowrap}
.fgrp p[hidden],.fgrp[hidden],details.fsec[hidden]{display:none}
.btn{display:inline-block;padding:12px 20px;border-radius:14px;border:1.5px solid var(--acc);background:var(--acc-soft);color:var(--acc-ink);font-weight:700;text-decoration:none}
</style>"""


def indirizzo(d):
    """2/1/2027: il sito di un ente segue le correzioni dei link (sorgenti/data/link_correzioni.json); se è sparito si va alla copia d'archivio, quando c'è"""
    global LC
    try: LC
    except NameError:
        f = RADICE / "sorgenti" / "data" / "link_correzioni.json"; LC = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"rotti": {}, "rid": {}, "archivio": {}}   # le prove girano in una cartella vuota
    for u in ("https://" + d, "https://www." + d, "https://" + d + "/"):
        if u in LC["rotti"]: return LC["archivio"].get(u, "https://" + d)
        if u in LC["rid"] and LC["rid"][u].split("/")[2].endswith(d): return "/".join(LC["rid"][u].split("/")[:3]) + "/"
    return "https://" + d


def pezzi_guida():
    """Dalla guida: lo script della lingua, il contatore delle visite, il testo di Metodo."""
    g = (RADICE / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<script>\s*/\* statistiche \(GoatCounter.*?</script>", g, re.S)
    if not m:
        raise SystemExit("pagine_metodo: nella guida non trovo il contatore delle visite (GoatCounter)")
    a = g.find('<section class="wrap view" id="view-metodo"')
    b = g.find("</section>", a)
    if a < 0 or b < 0 or 'id="arch"' not in g[a:b] or 'id="qc"' not in g[a:b]:
        raise SystemExit("pagine_metodo: nella guida la sezione Metodo è cambiata (view-metodo, arch, qc)")
    corpo = g[g.index(">", a) + 1:b]
    return lingua_a_parte(g, RADICE / "scorri", "../scorri/"), m.group(0), corpo


def testa(titolo, descr, url, boot, conta):
    return (f'<!doctype html><html lang="it"><head><meta charset="utf-8">\n{boot}\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titolo)} | Ach\'s Places Guide</title>'
            f'<meta name="description" content="{e(descr)}"><link rel="canonical" href="https://achplaces.com/{url}">'
            f'<link rel="icon" href="/icona-192.png"><link rel="stylesheet" href="../pagine.css">{STILE}\n{conta}</head>\n'
            '<body>' + CHIUDI + '<header class="top"><div class="w"><a class="marchio" href="/">Ach\'s Places Guide</a>'
            '<nav class="guide ach-guide" aria-label="Le guide di Ach"><a href="https://achevents.com">Eventi</a>'
            '<a href="https://achdinners.com">Osterie</a><a class="torna" href="/">‹ Torna alla guida</a></nav></div></header><main class="w">\n')


PIEDE = ('</main><footer><div class="w"><p>Ach\'s Places Guide fa parte delle guide di Ach: <a href="https://achplaces.com">Places</a> · '
         '<a href="https://achdinners.com">Dinners</a> · <a href="https://achevents.com">Events</a>.</p><p>'
         '<a href="/metodo/">Metodo e regole</a> · <a href="/fonti/">Archivio delle fonti</a> · '
         '<a href="/chi-siamo/">Chi siamo e come lavoriamo</a> · <a href="/privacy/">Privacy</a> · '
         '<a href="/sostenitori/">Sostenitori</a> · <a href="/manda-una-foto/">Manda una foto</a> · '
         '<a href="/">Guida</a></p></div></footer></body></html>\n')


def tabella_arch(A):
    t = {k: sum(r[k] for r in A) for k in ("n", "sito", "micl")}
    righe = "".join(f"<tr><td>{e(RN.get(r['r'], r['r']))}</td><td>{r['n']}</td><td>{r['sito']}</td><td>{r['mic']}</td>"
                    f"<td>{r['micl']}</td><td>{r['guida']}</td></tr>" for r in A)
    return (f"<p><b>{nf(t['n'])} comuni</b> in {len(A)} regioni, ognuno con il sito istituzionale ({nf(t['sito'])} trovati) "
            f"e l'elenco dei luoghi della cultura censiti dal Ministero ({nf(t['micl'])} luoghi). È la lista di partenza per "
            "cercare i luoghi comune per comune.</p><div class=\"tab\"><table><thead><tr><th>Regione</th><th>Comuni</th>"
            "<th>Sito ufficiale</th><th>Comuni con luoghi MiC</th><th>Luoghi MiC</th><th>Comuni già in guida</th></tr></thead>"
            f"<tbody>{righe}</tbody></table></div><p>Fonti dell'archivio: ISTAT (elenco comuni al 21 febbraio 2026), Indice PA di "
            "AgID (siti istituzionali), banca dati Luoghi della cultura del Ministero della Cultura. Per ogni regione sono "
            "registrati anche portale turistico, elenchi Borghi e Bandiere e portali provinciali, da riconfermare all'avvio "
            "della regione.</p>")


def tabella_qc(Q):
    pct = lambda v: f'<span class="qcp {"ok" if v >= 90 else "mid" if v >= 60 else "low"}">{v}%</span>'
    righe = "".join(f"<tr><td>{e(r['name'])} ({e(r['prov'])})</td><td>{r['comuni']}/{r['comuniTot']}</td><td>{r['places']}</td>"
                    f"<td>{pct(r['official'])}</td><td>{pct(r['paidOk'])}</td><td>{r['unk']}</td><td>{r['avvisi']}</td></tr>" for r in Q)
    senza = " ".join(f"Senza schede ({e(r['prov'])}): {e(', '.join(r['missing']))}." for r in Q if r.get("missing"))
    return ('<div class="tab"><table><thead><tr><th>Provincia</th><th>Comuni</th><th>Luoghi</th><th>Fonte 🟢</th>'
            "<th>Link precisi biglietti e orari*</th><th>❔ ingresso da verificare</th><th>Avvisi</th></tr></thead>"
            f"<tbody>{righe}</tbody></table></div><small>* sui luoghi a pagamento. I luoghi della città di Bologna sono "
            f"contati nel totale ma non nelle percentuali. {senza}</small>")


def frow(v, reg, tipo_nel_gruppo=False):
    cs = ""
    # 28/12/2026 (3.037 enti): «Comune di Offanengo · Comune: Offanengo» diceva due volte la stessa cosa
    if v.get("c") and not (v.get("nc", 0) <= 1 and v["n"].endswith(" " + v["c"][0]) and v["n"].startswith(("Comune di ", "Comune d", "Città di "))):
        altri = f" e altri {v['nc'] - len(v['c'])}" if v.get("nc", 0) > len(v["c"]) else ""
        cs = f'<i>{"Comuni: " if v.get("nc", 0) > 1 else "Comune: "}{e(", ".join(v["c"]))}{altri}</i>'
    n = ((str(v['l']) if v['l'] != 1 else "") if v.get("l") else "scheda del comune") if reg else f"{nf(v['nc'])} comuni · {v['nr']} regioni"
    sec = "" if v.get("u") else ' <span class="fsecd">🟠 secondaria</span>'
    # 16/12/2026 (Cobra: pagina oltre 400 KB): niente data-q (la ricerca lo ricava dal nome, dal dominio del link e dai
    # comuni scritti nella riga), niente rel="noopener" (i browser lo mettono da soli con target=_blank), data-t solo dove
    # la riga non sta già in un gruppo del suo tipo (nazionali).
    # 28/12/2026 (431 Comuni nuovi, 683 KB): target=_blank lo mette CERCA al clic, il conto sta in <b>: circa 90 KB in meno.
    dt = "" if tipo_nel_gruppo else f' data-t="{e(v["t"])}"'
    # 29/12/2026 (3.201 enti, 650 KB): la riga è un solo <p>, il nome non ha più una scatola sua
    return f'<p{dt}><a href="{e(indirizzo(v["d"]))}">{e(v["n"])}</a>{sec}<b{"" if n.isdigit() or not n else " class=t"}>{n}</b>{cs}'   # </p> lo mette il browser


def gruppi(L, reg):
    return "".join(f'<div class="fgrp" data-t="{k}"><h4>{e(l)} · {len(g)}</h4>{"".join(frow(v, reg, True) for v in g)}</div>'
                   for k, l in FT for g in [[v for v in L if v["t"] == k]] if g)


CERCA = """<script>/* filtri dell'archivio: testo, regione, tipo */
(function(){var q=document.getElementById("srcq"),r=document.getElementById("srcr"),t=document.getElementById("srct"),c=document.getElementById("srccount");
var fold=function(s){return s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"")};
/* 16/12/2026: tipo dalla riga o dal suo gruppo; testo cercato = nome, dominio del link e comuni (come il vecchio data-q) */
var tipo=function(x){return x.dataset.t!=null?x.dataset.t:(x.parentNode.dataset.t||"")};
var testo=function(x){if(x._q==null){var a=x.querySelector("a"),c=x.querySelector("i");x._q=fold((a?a.textContent+" "+a.hostname:"")+" "+(c?c.textContent:""))}return x._q};
function va(){var Q=fold(q.value.trim()),R=r.value,T=t.value,n=0;
 document.querySelectorAll("details.fsec").forEach(function(d){var ok=!R||d.dataset.r===R||(!d.dataset.r&&!R);var m=0;
  d.querySelectorAll(".fgrp p").forEach(function(x){var s=ok&&(!T||tipo(x)===T)&&(!Q||testo(x).indexOf(Q)>=0);x.hidden=!s;if(s)m++});
  d.querySelectorAll(".fgrp").forEach(function(g){g.hidden=!g.querySelector("p:not([hidden])")});
  d.hidden=!m;if(Q||R)d.open=m>0;n+=m});
 c.textContent=(Q||R||T)?n.toLocaleString("it")+" enti trovati":c.dataset.tutti}
document.addEventListener("click",function(x){var a=x.target.closest&&x.target.closest(".fgrp p a");if(a){a.target="_blank"}},true);
c.dataset.tutti=c.textContent;q.oninput=r.onchange=t.onchange=va;})();</script>"""


def main():
    boot, conta, corpo = pezzi_guida()
    man = json.loads((RADICE / "manifest.json").read_text(encoding="utf-8"))
    meta = json.loads((RADICE / man["meta"]).read_text(encoding="utf-8"))
    F = json.loads((RADICE / man["fonti"]).read_text(encoding="utf-8"))

    # Metodo: il testo della guida tale e quale, con le due tabelle già scritte
    c = corpo.replace('<h2 id="m-title">', '<p class="briciole"><a href="/">Italia</a> › Metodo e regole</p>\n<h1 id="m-title">', 1)
    c = c.replace("</h2>", "</h1>", 1)
    c = c.replace('<div id="arch"></div>', '<div id="arch">' + tabella_arch(meta["a"]) + "</div>", 1)
    c = c.replace('<div class="mcard" id="qc"></div>', '<div class="mcard" id="qc">' + tabella_qc(meta["q"]) + "</div>", 1)
    for p in ("chi-siamo", "privacy", "sostenitori"):
        c = c.replace(f'href="{p}/"', f'href="/{p}/"')
    c += '\n<p>Gli enti citati nelle schede sono nell\'<a href="/fonti/">Archivio delle fonti</a>.</p>\n'
    pag = (testa("Metodo e regole", "Come Ach's Places Guide sceglie, verifica e pubblica i luoghi: fonti ufficiali, regole "
                 "uguali per ogni comune, controlli di qualità.", "metodo/", boot, conta) + c + PIEDE)
    (RADICE / "metodo").mkdir(exist_ok=True)
    (RADICE / "metodo" / "index.html").write_text(pag, encoding="utf-8")

    # Archivio delle fonti: tutto scritto nella pagina, con i filtri della guida
    regs = sorted(F["reg"].items(), key=lambda x: RN.get(x[0], x[0]))
    nr = sum(len(L) for _, L in regs)
    h = ('<p class="briciole"><a href="/">Italia</a> › Archivio delle fonti</p>\n<h1>Archivio delle fonti</h1>\n'
         "<p>Gli enti citati nelle schede della guida, raggruppati: prima quelli nazionali, poi regione per regione, divisi "
         "per tipo. Ogni scheda riporta i link precisi alle pagine usate.</p>\n<p>Come si scelgono le fonti: "
         "<a href=\"/metodo/\">Metodo e regole</a>.</p>\n"
         '<div class="fbar"><input id="srcq" type="search" placeholder="Cerca un ente o un comune…" aria-label="Cerca una fonte">'
         '<select id="srcr" aria-label="Regione"><option value="">Tutte le regioni</option>'
         + "".join(f'<option value="{e(r)}">{e(RN.get(r, r))}</option>' for r, _ in regs) + "</select>"
         '<select id="srct" aria-label="Tipo di fonte"><option value="">Tutti i tipi</option>'
         + "".join(f'<option value="{k}">{e(l)}</option>' for k, l in FT) + "</select></div>\n"
         f'<p class="conta" id="srccount">{nf(len(F["naz"]) + nr)} enti su {nf(F["tot"])}: {len(F["naz"])} nazionali, '
         f'{nf(nr)} regionali e locali · {len(F["lav"])} da consultare o scartate</p>\n')
    h += (f'<details class="fsec" open><summary>🇮🇹 Fonti nazionali <small>{len(F["naz"])}</small></summary>'
          f'<div class="fgrp">{"".join(frow(v, False) for v in F["naz"])}</div></details>\n')
    for r, L in regs:
        nc = len({x for v in L for x in (v.get("c") or [])})
        h += (f'<details class="fsec" data-r="{e(r)}"><summary>🗺️ {e(RN.get(r, r))} <small>{len(L)} enti · {nc} comuni</small>'
              f"</summary>{gruppi(L, True)}</details>\n")
    if F["lav"]:
        righe = "".join(f'<p data-t=""><a href="{e(s["h"])}">{e(s["n"])}</a><i>'
                        f'{"🔜 da consultare" if s["uso"] == "da consultare" else "👁️ consultata, non usata"}'
                        f'{" · " + e(s["note"]) if s.get("note") else ""}</i></p>' for s in F["lav"])
        h += (f'<details class="fsec" data-r="-"><summary>🗂️ Da consultare o scartate <small>{len(F["lav"])}</small></summary>'
              f'<div class="fgrp">{righe}</div></details>\n')
    pag = (testa("Archivio delle fonti", "Gli enti ufficiali citati nelle schede di Ach's Places Guide, regione per regione: "
                 "turismo, Comuni, musei, diocesi, parchi.", "fonti/", boot, conta) + h + CERCA + PIEDE)
    (RADICE / "fonti").mkdir(exist_ok=True)
    (RADICE / "fonti" / "index.html").write_text(pag, encoding="utf-8")
    senza = manda_foto(boot, conta, man)
    print(f"pagine_metodo: metodo/, fonti/ e manda-una-foto/ scritte ({len(F['naz']) + nr} enti, {len(regs)} regioni; "
          f"{senza} luoghi senza foto propria)")



# 10/12/2026 (Stefano 10/12 21:44 «fai tutto da 1 in poi», punto 3 del passaggio di consegne: pagina «Manda una foto»;
# strada nuova per le foto proposta il 6/12: le foto dei lettori). Il sito è statico e i servizi non ricevono file:
# la foto arriva per email a redazione@achplaces.com (lo stesso indirizzo di Chi siamo), con il testo già pronto.
MAIL = "redazione@achplaces.com"


def manda_foto(boot, conta, man):
    """/manda-una-foto/: come mandare una foto propria di un luogo, con la licenza scritta nella mail."""
    import urllib.parse as up
    F = json.loads((RADICE / man["foto"]).read_text(encoding="utf-8"))
    tot = sum(r["places"] for r in json.loads((RADICE / man["meta"]).read_text(encoding="utf-8"))["q"])
    senza = max(tot - sum(1 for v in F.values() if len(v) != 7), 0)
    corpo = ("Luogo (nome e comune, o il link della scheda): \n\nNome da scrivere sotto la foto: \n\n"
             "Dichiaro di essere l'autore della foto allegata e la concedo ad Ach's Places Guide con licenza "
             "Creative Commons Attribuzione - Condividi allo stesso modo 4.0 (CC BY-SA 4.0).\n")
    href = "mailto:" + MAIL + "?" + up.urlencode({"subject": "Una foto per Ach's Places Guide", "body": corpo},
                                                 quote_via=up.quote)
    h = ('<p class="briciole"><a href="/">Italia</a> › Manda una foto</p>\n<h1>Manda una foto</h1>\n'
         f"<p>Su {nf(tot)} luoghi della guida, <b>{nf(senza)}</b> non hanno ancora una foto propria: al suo posto c'è un "
         "disegno o nessuna immagine. Usiamo solo foto libere, con l'autore scritto sotto, e per molti luoghi una foto "
         "libera non esiste. Se ne avete scattata una, potete regalarla alla guida.</p>\n"
         "<h2>Come fare</h2>\n<ol>"
         "<li>Scrivete a <a href=\"" + e(href) + "\">" + MAIL + "</a> (il pulsante qui sotto prepara la mail).</li>"
         "<li>Allegate la foto: in formato JPEG, larga almeno 1200 pixel, che mostri il luogo e si riconosca.</li>"
         "<li>Indicate il luogo (nome e comune, oppure il link della sua scheda) e il nome da scrivere sotto la foto.</li>"
         "<li>Lasciate nella mail la frase della licenza: la foto resta vostra, ma chiunque potrà riusarla citando "
         "voi come autori (<a href=\"https://creativecommons.org/licenses/by-sa/4.0/deed.it\" target=\"_blank\" "
         "rel=\"noopener\">CC BY-SA 4.0</a>).</li></ol>\n"
         "<p><a class=\"btn\" href=\"" + e(href) + "\">✉️ Scrivi la mail con la foto</a></p>\n"
         "<h2>Quali foto</h2>\n<ul><li>Solo foto scattate da voi: niente immagini prese dal web, da libri o da cartoline."
         "</li><li>Il luogo deve essere quello della scheda: la facciata, l'interno se si può fotografare, il paesaggio.</li>"
         "<li>Niente persone riconoscibili in primo piano e niente targhe leggibili.</li></ul>\n"
         "<h2>Che cosa succede dopo</h2>\n<p>Guardiamo ogni foto prima di metterla in guida: se è del luogo giusto e "
         "rispetta le regole, compare nella scheda con il vostro nome e la licenza. Il vostro indirizzo email non viene "
         "pubblicato né usato per altro (<a href=\"/privacy/\">Privacy</a>).</p>\n")
    pag = (testa("Manda una foto", "Regala una foto di un luogo ad Ach's Places Guide: come mandarla, quali foto, con "
                 "quale licenza.", "manda-una-foto/", boot, conta) + h + PIEDE)
    (RADICE / "manda-una-foto").mkdir(exist_ok=True)
    (RADICE / "manda-una-foto" / "index.html").write_text(pag, encoding="utf-8")
    return senza

if __name__ == "__main__":
    main()
