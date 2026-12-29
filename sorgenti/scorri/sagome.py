#!/usr/bin/env python3
"""Le sagome di regioni e province per scegliere il posto (Stefano 29/12/2026 21:50, davanti alle regioni in fila: «questo non si può vedere, devi ordinare in modo molto elegante»).
Dai confini dei comuni (ISTAT, licenza CC BY, nella versione GeoJSON di openpolis) unisce, semplifica e scrive sagome.json {r:{nome regione: tracciato}, p:{sigla: tracciato}}, 48×48.
costruisci.py ne fa scorri/sagome.IMPRONTA.js, che si scarica solo quando serve.  Uso: python3 sorgenti/scorri/sagome.py comuni.geojson"""
import json, math, sys
from collections import defaultdict
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely import affinity
QUI = Path(__file__).resolve().parent
NOMI = {"Valle d'Aosta/Vallée d'Aoste": "Valle d'Aosta", 'Trentino-Alto Adige/Südtirol': 'Trentino-Alto Adige'}


def traccia(gg):
    g = unary_union([x.buffer(.0008) for x in gg]); lat = g.centroid.y; g = affinity.scale(g, math.cos(math.radians(lat)), -1, origin=(0, 0))
    tt = sorted(getattr(g, 'geoms', [g]), key=lambda p: -p.area); m = tt[0]; w = max(m.bounds[2] - m.bounds[0], m.bounds[3] - m.bounds[1])
    g = unary_union([p for p in tt if p is m or p.distance(m) < .3 * w and p.area > .012 * m.area])   # le isole lontane (Lampedusa, Pantelleria) rimpicciolirebbero tutto
    x0, y0, x1, y1 = g.bounds; k = 46 / max(x1 - x0, y1 - y0); g = affinity.affine_transform(g, [k, 0, 0, k, 24 - k * (x0 + x1) / 2, 24 - k * (y0 + y1) / 2])
    pp, d = sorted(getattr(g, 'geoms', [g]), key=lambda p: -p.area), ''
    for p in pp:
        q = p.buffer(.6).buffer(-.9).buffer(.3).simplify(.5); q = max(getattr(q, 'geoms', [q]), key=lambda z: z.area); c = [(round(a, 1), round(b, 1)) for a, b in q.exterior.coords[:-1]]
        d += 'M' + 'L'.join(f'{a:g} {b:g}' for a, b in c) + 'z'
    return d


def main():
    r, p = defaultdict(list), defaultdict(list)
    # la guida usa le cinque province sarde di prima del 2025: Sud Sardegna = Carbonia-Iglesias, Medio Campidano e il Cagliaritano fuori dalla città metropolitana
    METRO = set("Assemini,Cagliari,Capoterra,Decimomannu,Elmas,Maracalagonis,Monserrato,Pula,Quartu Sant'Elena,Quartucciu,Sarroch,Selargius,Sestu,Settimo San Pietro,Sinnai,Uta,Villa San Pietro".split(','))
    for f in json.load(open(sys.argv[1]))['features']:
        q = f['properties']; g = shape(f['geometry']).buffer(0); r[NOMI.get(q['reg_name'], q['reg_name'])].append(g); k = q['prov_acr']
        p[{'CI': 'SU', 'VS': 'SU', 'OG': 'NU', 'OT': 'SS'}.get(k, 'SU' if k == 'CA' and q['name'] not in METRO else k)].append(g)
    out = {'r': {k: traccia(v) for k, v in sorted(r.items())}, 'p': {k: traccia(v) for k, v in sorted(p.items())}}
    (QUI / 'sagome.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); print(len(out['r']), 'regioni', len(out['p']), 'province', (QUI / 'sagome.json').stat().st_size, 'byte')


main()
