#!/usr/bin/env python3
"""Tutti i nomi di OpenStreetMap d'Italia col loro punto (27/12/2026, Stefano: «usa qualsiasi cosa ma risolvi» i luoghi senza punto).
Legge da stdin le righe GeoJSON di «osmium export» e scrive righe: nome <tab> tipo <tab> lat <tab> lon <tab> altri nomi. Le vie dello stesso
nome vicine (stesso centesimo di grado) si tengono una volta. © OpenStreetMap contributors, ODbL."""
import json, sys
TIPI = ("historic", "tourism", "place", "natural", "waterway", "man_made", "leisure", "amenity", "boundary", "route", "mountain_pass", "building", "landuse", "railway",
        "geological", "water", "craft", "shop", "bridge", "tunnel", "ruins", "highway")


def punto(g):
    t, c = g["type"], g["coordinates"]
    if t == "Point": return c
    if t == "LineString": return c[len(c) // 2]
    if t == "MultiLineString": m = max(c, key=len); return m[len(m) // 2]
    an = c[0] if t == "Polygon" else max((p[0] for p in c), key=len)
    a = x = y = 0; x0, y0 = an[0]      # baricentro dell'anello più grande
    for (x1, y1), (x2, y2) in zip(an, an[1:]):
        x1 -= x0; x2 -= x0; y1 -= y0; y2 -= y0; k = x1 * y2 - x2 * y1; a += k; x += (x1 + x2) * k; y += (y1 + y2) * k
    return [x0 + x / (3 * a), y0 + y / (3 * a)] if abs(a) > 1e-14 else an[0]


visti, n = set(), 0
for r in sys.stdin:
    r = r.strip("\x1e\n ")
    if not r: continue
    f = json.loads(r); p = f["properties"]; nome = p.get("name")
    if not nome: continue
    k = next((k for k in TIPI if p.get(k)), "?"); tipo = f"{k}={p.get(k)}"
    try: x, y = punto(f["geometry"])
    except (ValueError, IndexError, ZeroDivisionError): continue
    if k == "highway":
        q = (nome, round(y, 2), round(x, 2))
        if q in visti: continue
        visti.add(q)
    altri = "|".join(dict.fromkeys(v for c in ("alt_name", "old_name", "name:it", "official_name", "loc_name", "short_name", "name:de") if (v := p.get(c)) and v != nome))
    print("\t".join(s.replace("\t", " ").replace("\n", " ") for s in (nome, tipo, f"{y:.5f}", f"{x:.5f}", altri))); n += 1
print("nomi", n, file=sys.stderr)
