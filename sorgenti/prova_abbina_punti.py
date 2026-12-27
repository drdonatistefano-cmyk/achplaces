#!/usr/bin/env python3
"""Prova di sorgenti/osm/abbina_punti.py e di cerca_mappa.voci (27/12/2026): il punto di un luogo si prende solo se il nome è
proprio il suo e il punto è dentro il comune. Gli errori veri trovati a occhio sono casi fissi. uso: python3 sorgenti/prova_abbina_punti.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "osm")]
import abbina_punti as A, cerca_mappa as M

err = []
def ok(c, t):
    if not c: err.append(t)

L = lambda nome, com="Prova", ind="": {"nome": nome, "com": com, "prov": "BO", "ind": ind or com}
dentro = lambda a, b: 44 < a < 45
def m(nome, dom, *r, com="Prova"): return A.scegli_mappa(L(nome, com), [[dom + f", {com} BO", [list(x) for x in r]]], dentro)

ok(m("Chiesa di San Rocco", "Chiesa di San Rocco", ("Chiesa di San Rocco", 44.5, 11))[2] == "m", "stesso nome nel comune: preso")
ok(m("Chiesa di San Rocco", "Chiesa di San Rocco", ("Chiesa di San Rocco", 46, 11)) is None, "stesso nome fuori comune: mai")
ok(m("Chiesa di San Rocco", "Chiesa di San Rocco", ("Bar San Rocco", 44.5, 11)) is None, "un bar non è la chiesa")
ok(m("Chiesa di San Rocco", "Chiesa di San Rocco", ("Chiesa di San Rocco", 44.5, 11), ("Chiesa di San Rocco", 44.6, 11)) is None, "due omonimi lontani: nessuna scelta")
ok(m("Resti del castello", "Resti del castello", ("Ristorante Castello", 44.5, 11)) is None, "un ristorante non è il castello")
ok(m("Museo civico", "Museo civico", ("Prova", 44.5, 11)) is None, "il comune non è il museo")
ok(m("Torre civica", "Torre civica", ("Torre Civica di Prova", 44.5, 11)) is not None, "nome comune più il paese: preso")
r = A.scegli_mappa(L("Museo del sale", ind="Via Roma 5, Prova"), [["Via Roma 5, Prova", [["Via Roma, 5", 44.5, 11]]]], dentro)
ok(r and r[2] == "s", "la via dell'indirizzo: punto di strada")
ok(A.scegli_mappa(L("Museo del sale", ind="Via Roma 5, Prova"), [["Via Roma 5, Prova", [["Prova", 44.5, 11]]]], dentro) is None, "l'indirizzo che dà solo il paese non è un punto")
ok(not A.tag_ok("mus", "amenity=parking") and not A.tag_ok("sacro", "amenity=bar") and A.tag_ok("sacro", "amenity=place_of_worship"), "tipo coerente")
ok("Monte Autore" in A.pezzi("Monte Autore, Monte Tarino e sentieri dei Simbruini"), "i pezzi del nome")
ok(A.CENTRO.match("Centro storico e murales") and not A.CENTRO.match("Chiesa del Borgo"), "solo i luoghi che sono il centro")
ok(M.voci(["https://www.google.com/maps/place/San+Rocco/data=!3m1!8m2!3d44.1!4d11.2", "https://x/maps/place/A/"]) == [["San Rocco", 44.1, 11.2]], "lettura dei risultati")
print("abbina_punti:", "tutto a posto" if not err else "ERRORI: " + " · ".join(err)); sys.exit(bool(err))
