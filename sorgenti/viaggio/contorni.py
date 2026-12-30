#!/usr/bin/env python3
"""I confini precisi per la cartina che si ingrandisce (Stefano 30/12/2026 11:11: «dovrebbe essere possibile zoomarla»). Quelli dell'indice vanno bene
per l'Italia intera; da vicino la costa verrebbe a spigoli. La pagina scarica questo file solo quando si ingrandisce.
Scrive viaggio/imposta/contorni.json: {r: le regioni nell'ordine dell'indice, p: le linee fra le province, n: i Paesi vicini fin sotto il confine}.
Fonte: confini amministrativi ISTAT, CC BY 4.0, dal pacchetto openpolis/geojson-italy; vicini: Natural Earth 1:10m, dominio pubblico (world-atlas).
Si rifà solo se cambiano i confini. uso: python3 sorgenti/viaggio/contorni.py limits_IT_provinces.geojson countries-10m.json"""
import json, os, sys
import shapely
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union, linemerge
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IMP = os.path.join(RAD, "viaggio", "imposta")
I = json.load(open(os.path.join(IMP, "indice.json"), encoding="utf-8")); (ax, bx), (ay, by), _ = I["px"]
TOL = .22                                                # un'unità è circa un chilometro
F = json.load(open(sys.argv[1]))["features"]
mio = lambda n: n.split("/")[0]                          # «Trentino-Alto Adige/Südtirol» → il nome della guida
P = [shapely.make_valid(shapely.transform(shape(f["geometry"]), lambda a: a * [ax, ay] + [bx, by])) for f in F]
P = list(shapely.coverage_simplify(P, TOL ** 2 * 2))     # insieme, così due province vicine restano combacianti
R = [unary_union([p for p, f in zip(P, F) if mio(f["properties"]["reg_name"]) == r[0]]) for r in I["regioni"]]
assert all(not r.is_empty for r in R), "una regione non ha confini"
def linea(c): 
    o, q = "", None
    for x, y in c:
        x, y = round(x * 10), round(y * 10)
        if q is None: o += f"M{x / 10:g} {y / 10:g}l"
        elif (x, y) == q: continue
        else: o += (f"{(x - q[0]) / 10:g} {(y - q[1]) / 10:g} ").replace("0.", ".")
        q = (x, y)
    return o.strip().replace(" -", "-")
def forma(g, minimo): return "".join(linea(list(a.coords)[:-1]) + "z" for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > minimo for a in [q.exterior] + [i for i in q.interiors if Polygon(i).area > .5])
interne = unary_union([p.boundary for p in P]).difference(unary_union([r.boundary for r in R]).buffer(.05)); interne = linemerge(interne) if interne.geom_type != "LineString" else interne
p = "".join(linea(l.coords) for l in getattr(interne, "geoms", [interne]) if l.length > 1)
# i vicini: gli stessi di intorno.svg, più precisi e solo attorno all'Italia
T = json.load(open(sys.argv[2])); (sx, sy), (tx, ty) = T["transform"]["scale"], T["transform"]["translate"]
def arco(a):
    x = y = 0; o = []
    for dx, dy in a: x += dx; y += dy; o.append((ax * (x * sx + tx) + bx, ay * (y * sy + ty) + by))
    return o
A = [arco(a) for a in T["arcs"]]; QUI = box(-420, -420, 1330, 1500); it = unary_union(R)
def anello(l):
    o = []
    for i in l: q = A[i] if i >= 0 else A[~i][::-1]; o += q[1:] if o else q
    return o
def paese(g):
    o = []
    for q in ([g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])):
        l = [x for x in map(anello, q) if len(x) > 3]
        if l:
            k = Polygon(l[0], l[1:])
            if k.envelope.intersects(QUI): o.append(k.buffer(0).intersection(QUI))
    return unary_union(o)
n = ""
for g in T["objects"]["countries"]["geometries"]:
    if g["properties"]["name"] == "Italy": continue
    q = paese(g)
    if q.is_empty: continue
    if q.distance(it) < 2: q = q.union(q.buffer(7).intersection(it.buffer(.6)))          # entra sotto l'Italia: niente striscia di mare al confine
    n += forma(q.simplify(.2 if q.distance(it) < 60 else 1), .3)
r = [forma(x, .02) for x in R]
json.dump({"fonte": "Confini ISTAT, CC BY 4.0 (openpolis/geojson-italy); Paesi vicini Natural Earth", "r": r, "p": p, "n": n}, open(os.path.join(IMP, "contorni.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("regioni", sum(map(len, r)) // 1024, "KB, province", len(p) // 1024, "KB, vicini", len(n) // 1024, "KB")
