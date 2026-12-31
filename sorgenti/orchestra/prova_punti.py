#!/usr/bin/env python3
"""Prova di punti.py (Orchestra): indirizzi, nomi, candidati. Senza rete."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import punti as P, indice as O
male = []
def ok(c, t):
    if not c: male.append(t)
def x(n, com, ind=""):
    y = O.scheda_luogo(n, n, com, "XX", [44.0, 11.0], "alto", None); y["ind"] = ind; return y
ok(P.indirizzo("Via Cascinali 184, Ponzone") == (frozenset({"cascinali"}), "184"), "via e numero")
ok(P.indirizzo("Viale Vittorio Veneto, 25, Olevano Romano") == (frozenset({"vittorio", "veneto"}), "25"), "numero dopo la virgola")
ok(P.indirizzo("Via Appia 11/B, Terracina")[1] == "11b", "numero con lettera")
ok(P.indirizzo("Via Legnano, Rescaldina") is None and P.indirizzo("Dintorni di Agliano") is None, "senza numero")
ok(P.indirizzo("Via della Braida 63, 10063 Villar Perosa")[1] == "63", "il CAP non è il numero")
w = O.parole
ok(P.parla(x("Chiesa della Madonna delle Rose", "Roccagorga"), w("Chiesa Madonna delle Rose"), 1), "nome uguale")
ok(not P.parla(x("Castello Suardi", "Bianzano"), w("Agriturismo Suardi da Mario"), 1), "altra cosa con la stessa parola")
ok(not P.parla(x("Duomo", "Palmanova"), w("Bar Duomo Centrale"), 1), "bar del duomo")
C = P.Cerca([x("Museo X Salvi", "Y", "Via Roma 5, Y")]); C.civico(44.001, 11.001, "VIA ROMA", "5", "o"); C.civico(45.5, 11, "Via Roma", "5", "o"); C.nome(44.01, 11.01, ["Museo Salvi"], "tourism=museum", "osm")
ok(len(C.R["Museo X Salvi"]) == 2, "civico vicino sì, lontano no, nome sì: %r" % dict(C.R))
ok(P.CENTRO.search("Centro storico e mura") and P.CENTRO.search("Borgo di Dozza") and not P.CENTRO.search("Chiesa del borgo"), "centri storici")
ok(P.centro_geo({"coordinates": [[[11, 44], [13, 46]]]}) == (45, 12), "centro di una forma")
print("prova punti: " + ("MALE " + "; ".join(male) if male else "tutto bene")); sys.exit(bool(male))
