#!/usr/bin/env python3
"""Prova di indice.py (Orchestra, indice intero): regole di confronto, lettura degli archivi, punti dal gruppo di scatti. Senza rete."""
import gzip, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import indice as O
male = []
def ok(c, t):
    if not c: male.append(t)
def x(n, com): return O.scheda_luogo("p", n, com, "XX", [44, 11], "alto", None)
P = O.parole
ok(O.voto(x("Chiesa di San Rocco", "Travo"), P("Chiesa_di_San_Rocco_(Travo).jpg")) >= 2, "chiesa giusta")
ok(not O.voto(x("Chiesa di San Rocco", "Travo"), P("Chiesa_di_San_Rocco_(Venezia).jpg")), "omonimo di un altro comune")
ok(not O.voto(x("Chiesa di San Rocco", "Travo"), P("Travo_panorama.jpg")), "solo il comune non basta")
ok(O.voto(x("Museo civico", "Bassano"), P("Museo_civico_Bassano.jpg")) == 2, "nome generico col comune")
ok(not O.voto(x("Museo civico", "Bassano"), P("Bassano_ponte.jpg")), "nome generico senza tipo")
ok(O.voto(x("Castello Malaspina", "Fosdinovo"), P("CastelloMalaspinaFosdinovo.JPG")) >= 2, "parole attaccate")
ok(O.voto(x("Castello di Bardi", "Bardi"), P("Castello_di_Bardi_01.jpg")) == 2, "nome fatto dal comune")
ok(O.voto(x("Cascata del Perino", "Bettola"), P("Perino_cascata_2.jpg"), True) >= 2, "vicino al punto, senza comune")
ok("e" in P("Città_è") and "citta" in P("Città_è"), "accenti")
ok(O.raro(x("Nuraghe Tittiriola", "Bolotana"), P("Nuraghe_Tittiriola_1.JPG")), "nome raro senza comune")
ok(not O.raro(x("Chiesa di San Rocco", "Travo"), P("Chiesa_di_San_Rocco.jpg")), "nome comune senza comune")
N = {"zocca": {("zocca",)}}
ok(O.altrove(x("Museo del Castagno", "Fagnano Castello"), "Museo_del_castagno_di_Zocca", N) and not O.altrove(x("Museo del Castagno", "Zocca"), "Museo_del_castagno_di_Zocca", N), "titolo di un altro Comune")
a, b, n, t = O.centro_gruppo([(44.0, 11.0), (44.0001, 11.0001), (44.0002, 11.0), (44.2, 11.3)])
ok(n == 3 and t == 4 and abs(a - 44.0001) < 1e-6, "gruppo di scatti")
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    gzip.open(d / O.FILE[1], "wt").write("INSERT INTO `geo_tags` VALUES\n(1,10,'earth',1,44.50000000,11.30000000,NULL),\n(2,11,'earth',1,7.0,0.0,NULL),\n(3,12,'moon',1,44.5,11.3,NULL),\n(4,13,'earth',0,45.1,9.2,NULL);\n")
    gzip.open(d / O.FILE[2], "wt").write("(9,6,'No.jpg',0),\n(10,6,'L\\'Aquila_(x),_y.jpg',0),\n(13,14,'Torre',0),\n(12,6,'Luna.jpg',0);\n")
    O.geo(d); r = (d / "geo.tsv").read_text().splitlines()
    ok(r == ["6\t44.50000\t11.30000\tL'Aquila_(x),_y.jpg", "14\t45.10000\t9.20000\tTorre"], "lettura degli archivi: %r" % r)
    ok(len(O.vicini(O.griglia(d), (44.5005, 11.3), 0.2)) == 1, "vicini")
print("prova indice: " + ("MALE " + "; ".join(male) if male else "tutto bene")); sys.exit(bool(male))
