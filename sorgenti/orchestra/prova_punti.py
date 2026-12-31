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
import scegli as S
def y(n, com, l="s", ind=""):
    z = x(n, com, ind); z["l"] = l; z["punto"] = [44.0, 11.0, l]; return z
ok(S.scegli(y("Castello Suardi", "Bianzano"), [[0, 44.001, 11.0, "Castello Suardi", "historic=castle", "osm"]], None)[2] == "o", "stesso nome, vicino")
ok(S.scegli(y("Castello Suardi", "Bianzano"), [[0, 44.001, 11.0, "Cimitero del Castello Suardi", "landuse=cemetery", "osm"]], None) is None, "un'altra cosa col nome del luogo")
ok(S.scegli(y("Duomo Nuovo", "Brescia"), [[0, 44.001, 11.0, "Nuovo Eden", "amenity=cinema", "osm"]], None) is None, "nome diverso")
ok(S.scegli(y("Museo civico", "Boves"), [[0, 44.001, 11.0, "Piazza Borelli 6", "civico", "osm"]], None)[2] == "i", "numero civico unico")
ok(S.scegli(y("Museo civico", "Boves"), [[0, 44.001, 11.0, "Via Roma 6", "civico", "osm"], [0, 44.03, 11.0, "Via Roma 6", "civico", "osm"]], None) is None, "due vie con lo stesso nome: non si sceglie")
ok(S.scegli(y("Antiquarium", "Veleia"), [[0, 44.001, 11.0, "Strada Provinciale 14", "civico", "osm"]], None) is None, "il numero della strada provinciale non è un civico")
ok(S.scegli(y("Forte Exilles", "Exilles"), [[0, 44.0, 11.0, "Forte Exilles", "historic=fort", "osm"]], [44.02, 11.0, "categoria", 1, 1, "Forte_Exilles", "Forte Exilles"])[0] == "discordi", "motori non d'accordo")
print("prova punti: " + ("MALE " + "; ".join(male) if male else "tutto bene")); sys.exit(bool(male))
