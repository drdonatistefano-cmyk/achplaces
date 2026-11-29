#!/usr/bin/env python3
"""Pulsante «Eventi qui» nella scheda aperta (29/11/2026, Stefano: «su Places un bottone dentro la scheda che riconduca
direttamente agli eventi presenti per quel luogo»).

All'avvio la pagina legge /eventi-qui.json (lo scrive sorgenti/eventi_qui.py dai dati di Ach's Events). Se la scheda aperta
ci compare:
  - nella griglia dei pulsanti, per primo, «Eventi qui · N» che apre Ach's Events già filtrato su quel luogo
    (https://achevents.com/<città>/?luogo=<nome>; con &modo=m quando ci sono solo mostre);
  - nelle righe sotto, «Eventi»: per ogni luogo di Events, quante mostre e quanti spettacoli, ciascuno col suo link.
Se il file manca o non risponde, la scheda resta com'è (nessun errore).
Rilanciabile come fai.py: ogni sostituzione si fa una volta sola; se un pezzo atteso non c'è si ferma senza scrivere.
Uso: python3 sorgenti/eventi_qui_tasto.py [--prova]
"""
import os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)

FUNZ = r"""/* 29/11/2026 «Eventi qui»: /eventi-qui.json (sorgenti/eventi_qui.py) dice quali schede hanno eventi su Ach's Events */let EVQ={};try{fetch("/eventi-qui.json",{cache:"no-cache"}).then(r=>r.ok?r.json():{}).then(j=>{EVQ=j||{}}).catch(()=>{})}catch(e){}
const evqUrl=(x,m)=>"https://achevents.com/"+(x[0]?x[0]+"/":"")+"?luogo="+encodeURIComponent(x[1])+(m?"&modo="+m:"");
function evqBtn(p){const L=EVQ[p.id];if(!L||!L.length)return"";const tot=L.reduce((s,x)=>s+x[2]+x[3],0),x=L.slice().sort((a,b)=>(b[2]+b[3])-(a[2]+a[3]))[0],m=x[2]>=x[3]?"m":"s";return`<a class="sgb evq" href="${esc(evqUrl(x,m))}" target="_blank" rel="noopener" data-goatcounter-click="eventi-qui" aria-label="Eventi in questo luogo su Ach's Events: ${tot}"><span class="evqlogo"><svg viewBox="0 0 100 100" width="44" height="44" aria-hidden="true"><circle cx="50" cy="50" r="48" fill="#3d5f7d"/><circle cx="50" cy="50" r="44" fill="none" stroke="#f6efe4" stroke-width="1.6"/><circle cx="50" cy="50" r="33" fill="#f6efe4"/><g transform="translate(29 29) scale(.42)" stroke="#3d5f7d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M18 30h64v12a8 8 0 0 0 0 16v12H18V58a8 8 0 0 0 0-16Z"/><path d="M60 32v6M60 47v6M60 62v6"/></g></svg></span><span>Eventi qui · ${tot}</span></a>`}
function evqRow(p){const L=EVQ[p.id];if(!L||!L.length)return"";const v=L.map(x=>[x[2]?`<a class="flink" href="${esc(evqUrl(x,"m"))}" target="_blank" rel="noopener" data-goatcounter-click="eventi-qui-mostre">${x[2]} ${x[2]===1?"mostra":"mostre"} ↗</a>`:"",x[3]?`<a class="flink" href="${esc(evqUrl(x,"s"))}" target="_blank" rel="noopener" data-goatcounter-click="eventi-qui-spettacoli">${x[3]} ${x[3]===1?"spettacolo":"spettacoli"} ↗</a>`:""].filter(Boolean).join(" · ")+(L.length>1?` <span class="evqn">(${esc(x[1])})</span>`:"")).join("<br>");return`<div class="srow"><span>Eventi</span><div>${v}<br><span class="evqn">su Ach's Events, da oggi in poi</span></div></div>`}
"""
CSS = '.evqn{color:var(--muted,#6b6b6b);font-size:.92em}html body .sheet .sgb.evq{background:none!important;border:0!important;box-shadow:none!important;color:var(--ink)!important;gap:4px!important}html body .sheet .sgb.evq .evqlogo{display:grid;place-items:center;width:48px;height:48px;border-radius:50%;box-shadow:0 2px 8px rgba(0,0,0,.18);transition:transform .15s}html body .sheet .sgb.evq .evqlogo svg{display:block;width:48px;height:48px}html body .sheet .sgb.evq:hover .evqlogo,html body .sheet .sgb.evq:focus-visible .evqlogo{transform:scale(1.07)}html body .sheet .sgb.evq>span:last-child{color:#3d5f7d;font-weight:700}@media (prefers-color-scheme:dark){html body .sheet .sgb.evq>span:last-child{color:#a9c4dc}}html[data-theme="dark"] body .sheet .sgb.evq>span:last-child{color:#a9c4dc}'

PEZZI = [  # (pezzo che c'è oggi, pezzo nuovo); il nuovo contiene sempre «evq»
    ("const esc=s=>", FUNZ + "const esc=s=>"),  # dentro lo stesso blocco di esc() e della scheda
    ("const IC={", "const IC={cal:'<rect x=\"4\" y=\"5.5\" width=\"16\" height=\"14\" rx=\"2\"/><path d=\"M4 10h16M8.5 3.5v4M15.5 3.5v4\"/>',"),
    ('<div class="sgrid">${tk}', '<div class="sgrid">${evqBtn(p)}${tk}'),
    ('${p.fai?`<div class="srow"><span>FAI</span>', '${evqRow(p)}${p.fai?`<div class="srow"><span>FAI</span>'),
    ("</style>", CSS + "</style>"),
]


def applica(percorso, prova):
    t = open(percorso, encoding="utf-8").read()
    n = 0
    for vecchio, nuovo in PEZZI:
        segno = nuovo.replace(vecchio, "", 1)[:40] if vecchio != "</style>" else CSS
        if segno in t:
            continue  # già fatto
        if t.count(vecchio) < 1 or (vecchio != "</style>" and t.count(vecchio) != 1):
            raise SystemExit(f"FERMO: in {os.path.relpath(percorso, CASA)} il pezzo atteso c'è {t.count(vecchio)} volte: {vecchio[:60]}…")
        t = t.replace(vecchio, nuovo, 1); n += 1
    if n and not prova:
        open(percorso, "w", encoding="utf-8").write(t)
    print(f"{os.path.relpath(percorso, CASA)}: {n} modifiche{' (prova)' if prova else ''}")


def main():
    prova = "--prova" in sys.argv
    for p in (os.path.join(QUI, "template.html"), os.path.join(CASA, "index.html")):
        applica(p, prova)


if __name__ == "__main__":
    main()
