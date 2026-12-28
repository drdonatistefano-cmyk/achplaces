"""OpenStreetMap (ODbL), estratto Italia: spiagge, cale, laghi, cascate, punti di bagno, oasi e aree protette, col nome"""
import osmium, json
from osmium import geom
W = {'historic': {'castle','fort','tower','manor','palace','monument','city_gate','citywalls','bridge','building','church','monastery','memorial','aqueduct','ruins','archaeological_site','watermill','mine','lighthouse','yes','house','wayside_shrine'}, 'tourism': {'attraction','museum','viewpoint','gallery','zoo','aquarium'}, 'man_made': {'tower','lighthouse','watermill','windmill'}, 'amenity': {'theatre','monastery','fountain'}, 'building': {'castle','palace','cathedral','tower','church','chapel','monastery'}, 'waterway': {'waterfall'}, 'natural': {'cave_entrance','arch'}, 'place': {'square'}, 'leisure': {'garden'}}
T = 'castle_type tower:type man_made amenity building start_date religion historic site_type archaeological_site civilization heritage abandoned:place opening_hours fee name name:en alt_name description wikidata wikipedia website surface access swimming natural leisure boundary waterway water place tourism sport protect_class protection_title operator lifeguard nudism dog wheelchair supervised image wikimedia_commons ref:EUAP natura2000 ele height'.split()
R = []
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.f = geom.GeoJSONFactory()
    def buono(s, t):
        if not t.get('name') or not any(t.get(k) in v for k, v in W.items()): return False
        if not t.get('historic') in ('castle','fort','manor','palace','city_gate') and t.get('tourism') not in ('museum',): return bool(t.get('wikidata') or t.get('wikipedia') or t.get('website') or t.get('heritage') or t.get('historic') in ('tower','bridge','monastery','ruins','lighthouse','citywalls') or t.get('tourism') in ('attraction','viewpoint') or t.get('waterway') == 'waterfall')
        return True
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
