"""OpenStreetMap (ODbL), estratto Italia: spiagge, cale, laghi, cascate, punti di bagno, oasi e aree protette, col nome"""
import osmium, json
from osmium import geom
W = {'natural': {'beach', 'bay', 'cape', 'hot_spring', 'wetland', 'cave_entrance', 'spring', 'arch', 'rock', 'stone', 'dune', 'cliff', 'gorge', 'shoal'}, 'leisure': {'nature_reserve', 'bathing_place', 'swimming_area', 'beach_resort', 'bird_hide'}, 'boundary': {'protected_area', 'national_park'}, 'waterway': {'waterfall'}, 'place': {'islet', 'island'}, 'tourism': {'viewpoint', 'picnic_site'}, 'water': {'lake', 'lagoon', 'pond', 'oxbow', 'reservoir', 'natural_pool'}, 'sport': {'swimming', 'diving', 'snorkeling'}}
T = 'name name:en alt_name description wikidata wikipedia website surface access swimming natural leisure boundary waterway water place tourism sport protect_class protection_title operator lifeguard nudism dog wheelchair supervised image wikimedia_commons ref:EUAP natura2000 ele height'.split()
R = []
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.f = geom.GeoJSONFactory()
    def buono(s, t):
        if not any(t.get(k) in v for k, v in W.items()) and t.get('natural') != 'water': return False
        if t.get('leisure') == 'beach_resort' or t.get('natural') in ('spring', 'cave_entrance', 'rock', 'stone', 'cliff') and not (t.get('wikidata') or t.get('wikipedia')): return False
        if t.get('tourism') in ('viewpoint', 'picnic_site') and not (t.get('wikidata') or t.get('wikipedia')): return False
        if t.get('leisure') in ('sports_centre', 'swimming_pool'): return False
        return bool(t.get('name') or t.get('natural') == 'beach' and t.get('wikidata') or t.get('leisure') in ('bathing_place', 'swimming_area'))
    def metti(s, k, i, t, q, area=None):
        if 35 < q[0] < 47.2 and 6.5 < q[1] < 18.7: R.append([k + str(i), round(q[0], 5), round(q[1], 5), area, {x: t[x] for x in T if x in t}])
    def node(s, n):
        if s.buono(n.tags): s.metti('n', n.id, n.tags, (n.location.lat, n.location.lon))
    def area(s, a):
        if not s.buono(a.tags): return
        la, lo, n = 0, 0, 0; b = [99, 99, -99, -99]
        for o in a.outer_rings():
            for p in o:
                if p.location.valid(): la += p.lat; lo += p.lon; n += 1; b = [min(b[0], p.lat), min(b[1], p.lon), max(b[2], p.lat), max(b[3], p.lon)]
        if n: s.metti('w' if a.from_way() else 'r', a.orig_id(), a.tags, (la / n, lo / n), [round(x, 4) for x in b])
    def way(s, w):
        if w.is_closed() or not s.buono(w.tags): return
        p = [x for x in w.nodes if x.location.valid()]
        if p: x = p[len(p) // 2]; s.metti('w', w.id, w.tags, (x.lat, x.lon))
H().apply_file('f.pbf', locations=True, idx='flex_mem'); print(len(R)); json.dump(R, open('out/osm.json', 'w'), ensure_ascii=False)
