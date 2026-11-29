"""29/11/2026 prova senza rete della nona ricerca foto (actions_foto9.py): con punti OSM e risposte finte controlla
l'abbinamento per nome, lo scarto degli ambigui, l'ordine delle fonti della foto (etichetta OSM, Wikidata, Commons vicino)
e che una foto vicina valga solo se il titolo ha le parole del luogo. Uso, dalla radice del sito: python3 sorgenti/foto/prova_foto9.py"""
import os, sys, importlib.util, json, tempfile
os.environ['NO_PUSH'] = '1'
q = os.path.join(tempfile.mkdtemp(), 'coda.json'); json.dump([], open(q, 'w')); os.environ['CODA'] = q
sys.argv = ['actions_foto9.py', '0']
spec = importlib.util.spec_from_file_location('f9', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'actions_foto9.py'))
f9 = importlib.util.module_from_spec(spec); spec.loader.exec_module(f9)
CASI = []
def ok(nome, cond):
    CASI.append(bool(cond)); print(('ok    ' if cond else 'ERRORE ') + nome)
def pt(n, lat, lon, **tags):
    return {'n': n, 'nomi': [n], 'lat': lat, 'lon': lon, 'id': 'node/1', 'tags': dict(name=n, historic='castle', **tags)}
x0 = {'p': 'soragna-pr--rocca-meli-lupi', 'n': 'Rocca Meli Lupi', 'com': 'Soragna', 'clat': 44.926, 'clng': 10.122}
# abbinamento
ok('nome giusto abbinato', f9.abbina(dict(x0), [pt('Rocca Meli Lupi', 44.92, 10.12), pt('Chiesa di San Giacomo', 44.93, 10.13)])['n'] == 'Rocca Meli Lupi')
ok('nome diverso non abbinato', f9.abbina(dict(x0), [pt('Castello di Torrechiara', 44.92, 10.12)]) is None)
ok('due punti lontani: ambiguo', f9.abbina(dict(x0), [pt('Rocca Meli Lupi', 44.92, 10.12), pt('Rocca Meli Lupi', 44.95, 10.15)]) is None)
ok('due punti vicini (stesso luogo): abbinato', f9.abbina(dict(x0), [pt('Rocca Meli Lupi', 44.92, 10.12), pt('Rocca Meli Lupi', 44.9201, 10.1201)]) is not None)
# file da etichette
ok('etichetta image di Commons', f9.file_commons('https://commons.wikimedia.org/wiki/File:Rocca_Meli_Lupi.jpg') == 'Rocca Meli Lupi.jpg')
ok('etichetta con stemma scartata', f9.file_commons('File:Stemma Meli Lupi.jpg') is None)
ok('immagine fuori da Commons scartata', f9.file_commons('https://www.sito.it/foto/rocca.jpg') is None)
# ordine delle fonti
f9.file_della = lambda cat, x: 'Dalla categoria.jpg'
f9.p18 = lambda q, x: ('Da Wikidata.jpg', 'osm-wikidata-P18', '')
f9.vicine = lambda la, lo, x: 'Vicina.jpg'
def foto(tags):
    x = dict(x0); f9.cerca(x, [pt('Rocca Meli Lupi', 44.92, 10.12, **tags)]); return x.get('file'), x.get('via')
ok('prima l\'etichetta image', foto({'image': 'File:Rocca Meli Lupi 2.jpg', 'wikidata': 'Q1'}) == ('Rocca Meli Lupi 2.jpg', 'osm-foto'))
ok('poi la categoria di Commons', foto({'wikimedia_commons': 'Category:Rocca Meli Lupi', 'wikidata': 'Q1'}) == ('Dalla categoria.jpg', 'osm-categoria'))
ok('poi Wikidata', foto({'wikidata': 'Q1'}) == ('Da Wikidata.jpg', 'osm-wikidata-P18'))
ok('infine la foto vicina', foto({}) == ('Vicina.jpg', 'commons-vicino'))
x = dict(x0); f9.cerca(x, [pt('Castello di Torrechiara', 44.92, 10.12)])
ok('senza abbinamento nessuna foto', 'file' not in x and '_osm' not in x)
# foto vicina: il titolo deve avere le parole del luogo
importlib.reload  # (niente)
f9b = importlib.util.module_from_spec(spec); spec.loader.exec_module(f9b)
class R:
    def __init__(s, d): s.d = d
    def json(s): return s.d
f9b.get = lambda url, **kw: R({'query': {'geosearch': [{'title': 'File:Piazza Garibaldi.jpg'}, {'title': 'File:Stemma Meli Lupi.jpg'},
                                                       {'title': 'File:Soragna - Rocca Meli Lupi facciata.jpg'}]}})
ok('foto vicina col nome del luogo', f9b.vicine(44.92, 10.12, dict(x0)) == 'Soragna - Rocca Meli Lupi facciata.jpg')
f9b.get = lambda url, **kw: R({'query': {'geosearch': [{'title': 'File:Piazza Garibaldi.jpg'}]}})
ok('foto vicina senza il nome del luogo scartata', f9b.vicine(44.92, 10.12, dict(x0)) is None)
ok('luogo dal nome generico: niente foto vicina', f9b.vicine(44.92, 10.12, dict(x0, n='Chiesa parrocchiale')) is None)
# giro largo: la foto più vicina che non sia stemma, mappa o foto storica
f9b.get = lambda url, **kw: R({'query': {'geosearch': [{'title': 'File:Stemma Vecchio.svg', 'dist': 3}, {'title': 'File:IMG 1234.jpg', 'dist': 12},
                                                       {'title': 'File:Altra.jpg', 'dist': 30}]}})
ok('giro largo: la più vicina utile', f9b.vicina_largo(44.92, 10.12) == 'IMG 1234.jpg')
f9b.get = lambda url, **kw: R({'query': {'geosearch': [{'title': 'File:Mappa del borgo.jpg', 'dist': 5}]}})
ok('giro largo: solo mappe, niente foto', f9b.vicina_largo(44.92, 10.12) is None)
# estratto OSM locale (osmium export, GeoJSON una riga per luogo): punto, poligono, senza nome
fo = os.path.join(tempfile.mkdtemp(), 'luoghi.geojsonseq')
with open(fo, 'w') as f:
    f.write('\x1e' + json.dumps({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [10.12, 44.92]}, 'properties': {'@type': 'node', '@id': 1, 'name': 'Rocca Meli Lupi', 'historic': 'castle'}}) + '\n')
    f.write('\x1e' + json.dumps({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [[[10.13, 44.93], [10.14, 44.93], [10.14, 44.94], [10.13, 44.93]]]}, 'properties': {'@type': 'way', '@id': 2, 'name': 'Parco della Rocca', 'leisure': 'park'}}) + '\n')
    f.write('\x1e' + json.dumps({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [12.5, 41.9]}, 'properties': {'@type': 'node', '@id': 3, 'name': 'Colosseo', 'historic': 'yes'}}) + '\n')
    f.write('\x1e' + json.dumps({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [10.12, 44.92]}, 'properties': {'@type': 'node', '@id': 4, 'historic': 'yes'}}) + '\n')
ok('estratto OSM: 3 luoghi con nome caricati', f9.carica_osm(fo) == 3)
vic = f9.osm_vicino(44.926, 10.122)
ok('vicini entro 12 km: Rocca e Parco, non il Colosseo', sorted(o['n'] for o in vic) == ['Parco della Rocca', 'Rocca Meli Lupi'])
ok('id e centro del poligono', any(o['id'] == 'way/2' and abs(o['lat'] - 44.9325) < 0.01 for o in vic))
ok('abbinamento dal file locale', (f9.abbina(dict(x0), vic) or {}).get('id') == 'node/1')
print(f'{sum(CASI)} su {len(CASI)} casi giusti')
sys.exit(0 if all(CASI) else 1)
