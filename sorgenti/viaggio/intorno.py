#!/usr/bin/env python3
"""La terra attorno all'Italia per la cartina dei giri pronti in vista Scorri (Stefano 29/12/2026 14:53: «terra, mare, costa e confini che si vedono bene»).
Senza, Svizzera, Austria, Slovenia, San Marino e Corsica sembrerebbero mare. Scrive viaggio/imposta/intorno.svg, disegnato sotto le regioni.
Confini: Natural Earth 1:10m, dominio pubblico (pacchetto npm world-atlas, countries-10m.json). I confini non cambiano: si rifà solo se cambia la proiezione.
uso: python3 sorgenti/viaggio/intorno.py /percorso/countries-10m.json"""
import json, os, sys
from shapely.geometry import shape, box, Polygon
from shapely.ops import unary_union
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IMP = os.path.join(RAD, "viaggio", "imposta")
T = json.load(open(sys.argv[1])); (ax, bx), (ay, by), _ = json.load(open(os.path.join(IMP, "indice.json")))["px"]
(sx, sy), (tx, ty) = T["transform"]["scale"], T["transform"]["translate"]
def arco(a):
    x = y = 0; o = []
    for dx, dy in a: x += dx; y += dy; o.append((ax * (x * sx + tx) + bx, ay * (y * sy + ty) + by))
    return o
A = [arco(a) for a in T["arcs"]]
def anello(l):
    o = []
    for i in l: p = A[i] if i >= 0 else A[~i][::-1]; o += p[1:] if o else p
    return o
LARGO = box(-1500, -500, 2400, 1700)
def paese(g):
    P = [g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", []); o = []
    for p in P:
        l = [x for x in map(anello, p) if len(x) > 3]
        if not l: continue
        q = Polygon(l[0], l[1:])
        if q.envelope.intersects(LARGO): o.append(q.buffer(0).intersection(LARGO))
    return unary_union(o)
G = T["objects"]["countries"]["geometries"]; nome = lambda g: g["properties"]["name"]
italia = paese(next(g for g in G if nome(g) == "Italy")); d = ""; n = 0
for g in G:
    if nome(g) == "Italy": continue
    p = paese(g)
    if p.is_empty: continue
    # al confine il disegno entra un po' sotto le regioni: le due linee non combaciano al metro e fra loro si vedrebbe una striscia di mare
    p = p.union(p.buffer(7).intersection(italia)); vicino = p.distance(italia) < 1
    p = p.simplify(.5 if vicino else 2)
    for q in getattr(p, "geoms", [p]):
        if q.geom_type != "Polygon" or q.area < (1 if vicino else 25): continue
        for r in [q.exterior] + [i for i in q.interiors if Polygon(i).area > 25]: d += "M" + "L".join(f"{x:.1f},{y:.1f}".replace(".0", "") for x, y in list(r.coords)[:-1]) + "Z"
    n += 1
open(os.path.join(IMP, "intorno.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg"><path id="intorno" vector-effect="non-scaling-stroke" fill-rule="evenodd" d="' + d + '"/></svg>\n')
print(n, "Paesi,", len(d) // 1024, "KB")
