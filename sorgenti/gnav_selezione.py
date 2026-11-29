#!/usr/bin/env python3
"""«‹ Precedente · N di M · Successivo ›» nella scheda segue la selezione che si vede (filtri compresi), non tutta la
guida (29/11/2026, Stefano: «aggiusta tutto»; con il filtro Beni FAI la scheda diceva «825 di 17.092» e passava a luoghi
non FAI). La lista che si vede è ULTIMA (renderGrid); se il luogo non c'è (aperto da ricerca o mappa) resta CUR.
Scrive template.html e index.html; rilanciabile; si ferma senza scrivere se il pezzo atteso manca.
Uso: python3 sorgenti/gnav_selezione.py
"""
import os
QUI = os.path.dirname(os.path.abspath(__file__)); CASA = os.path.dirname(QUI)
V = ('function gnav(id){const i=CUR.findIndex(x=>x.id===id);if(i<0||CUR.length<2)return "";return `<nav class="gnav" aria-label="Luoghi della selezione"><button type="button" data-gnav="${i?esc(CUR[i-1].id):""}"${i?"":" disabled"}>‹ Precedente</button><span>${(i+1).toLocaleString("it-IT")} di ${CUR.length.toLocaleString("it-IT")}</span><button type="button" data-gnav="${i<CUR.length-1?esc(CUR[i+1].id):""}"${i<CUR.length-1?"":" disabled"}>Successivo ›</button></nav>`;}')
N = ('function gnav(id){const L=(typeof ULTIMA!=="undefined"&&ULTIMA&&ULTIMA.length&&ULTIMA.some(x=>x.id===id))?ULTIMA:CUR;const i=L.findIndex(x=>x.id===id);if(i<0||L.length<2)return "";return `<nav class="gnav" aria-label="Luoghi della selezione"><button type="button" data-gnav="${i?esc(L[i-1].id):""}"${i?"":" disabled"}>‹ Precedente</button><span>${(i+1).toLocaleString("it-IT")} di ${L.length.toLocaleString("it-IT")}</span><button type="button" data-gnav="${i<L.length-1?esc(L[i+1].id):""}"${i<L.length-1?"":" disabled"}>Successivo ›</button></nav>`;}')
for p in (os.path.join(QUI, "template.html"), os.path.join(CASA, "index.html")):
    t = open(p, encoding="utf-8").read()
    if N in t:
        print(os.path.relpath(p, CASA), "già così"); continue
    if t.count(V) != 1:
        raise SystemExit(f"FERMO: pezzo atteso non trovato una volta sola in {p}")
    open(p, "w", encoding="utf-8").write(t.replace(V, N, 1)); print(os.path.relpath(p, CASA), "fatto")
