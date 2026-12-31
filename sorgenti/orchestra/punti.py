#!/usr/bin/env python3
"""Orchestra, secondo motore (Stefano 31/12/2026 14:30): punti dei luoghi dai dati INTERI d'Italia, confrontati in casa.
  1. tutti gli oggetti con un nome di OpenStreetMap (anche nomi vecchi, locali, ufficiali): non solo i monumenti, come prima;
  2. tutti i numeri civici: Overture «addresses» (gli archivi pubblici dei Comuni) e OpenStreetMap: via e numero → porta esatta;
  3. i luoghi di Overture «places», edizione nuova.
Non sceglie da solo: scrive i candidati, con distanza, nome e tipo, e li guarda la chat.
  prepara   (qui) elenco dei luoghi col punto impreciso o mancante, con l'indirizzo → sorgenti/orchestra/luoghi-punti.json
  cerca     (officina «orchestra-punti.yml») → CARTELLA/candidati.json
Uso: python3 sorgenti/orchestra/punti.py prepara | cerca CARTELLA     Prova: prova_punti.py"""
import collections, glob, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import indice as O
ELENCO = O.RAD / "sorgenti/orchestra/luoghi-punti.json"
# il centro del paese È il posto giusto per questi: non si cercano
CENTRO = re.compile(r"^(il |l'|antico |antica )?(centro (storico|abitato|antico)|borgo|citt[aà] (vecchia|alta|murata)|paese|rione|quartiere|nucleo|abitato|murales)\b", re.I)
VIA = re.compile(r"^(via|viale|piazza|piazzale|piazzetta|corso|largo|vicolo|strada|contrada|localita|frazione|borgo|salita|lungomare|calle|rue|str|fraz|loc|v|p zza|piaz)\b")
NO_TIPO = re.compile(r"^(shop|office|craft|highway|public_transport|route|power|railway=(stop|halt)|amenity=(restaurant|bar|cafe|pub|fast_food|bank|pharmacy|parking|school|fuel)|tourism=(hotel|guest_house|apartment|chalet|hostel|camp_site|information))")


def prepara():
    A = {}
    for f in glob.glob(str(O.RAD / "det.*.json")):
        for v in json.load(open(f)).values():
            for p, x in v.items():
                if isinstance(x, dict): A[p] = x.get("address") or ""
    R = []
    for x in O.luoghi():
        l = O.lettera(x)
        if l in O.PRECISE or (l == "c" and CENTRO.search(x["n"])) or not x["centro"]: continue
        x.update(ind=A.get(x["p"], ""), l=l); x.pop("foto"); R.append(x)
    json.dump(R, open(ELENCO, "w"), ensure_ascii=False, separators=(",", ":")); print("luoghi da cercare", len(R), collections.Counter(x["l"] for x in R))


def indirizzo(t):
    """«Via Cascinali 184, Ponzone» → ({'cascinali'}, '184'); None senza via e numero"""
    for pezzo in re.split(r"[,;(]", re.sub(r",\s*(?:n\.?\s*)?(\d{1,4}(?:\s?/?\s?[a-zA-Z])?)\b(?=\s*(?:,|$))", r" \1", t or "")):
        n = O.norm(pezzo); m = re.search(r"\b(\d{1,4})(?: ?([a-z]))?$", n)
        if m and VIA.match(n):
            v = [w for w in VIA.sub("", n[:m.start()]).split() if w not in O.STOP]
            if v: return frozenset(v), m.group(1) + (m.group(2) or "")
    return None


def parla(x, w, d):
    """il nome dell'oggetto parla del luogo: tutte le parole distintive (due terzi se sono tre o più) e il tipo, o quasi solo quelle parole"""
    if not x["d"]:
        return bool(x["t"]) and all(a in w for a in x["t"]) and d < 4 and len(w - set(x["t"]) - set(x["c"]) - O.STOP - {""}) <= 1
    n = sum(a in w for a in x["d"])
    if n < O.tutte(x["d"]): return False
    if x["t"] and any(a in w for a in x["t"]): return True
    return len(w - set(x["d"]) - set(x["c"]) - set(x["t"]) - O.STOP - {""}) <= 1


class Cerca:
    def __init__(s, X):
        s.X = X; s.R = collections.defaultdict(list); s.G = collections.defaultdict(list); s.A = collections.defaultdict(list)
        for x in X:
            i, j = int(x["centro"][0] * 5), int(x["centro"][1] * 5)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1): s.G[i + a, j + b].append(x)
            q = indirizzo(x["ind"])
            if q: s.A[q].append(x)

    def nome(s, a, b, nomi, tipo, fonte):
        for x in s.G.get((int(a * 5), int(b * 5)), ()):
            for n in nomi:
                w = O.parole(n)
                if x["d"] and x["d"][0] not in w and len(x["d"]) < 3: continue
                d = O.km(a, b, *x["centro"])
                if d < 15 and parla(x, w, d): s.R[x["p"]].append([round(d, 2), round(a, 6), round(b, 6), n[:90], tipo, fonte]); break

    def civico(s, a, b, via, num, fonte):
        v = frozenset(w for w in VIA.sub("", O.norm(via)).split() if w not in O.STOP); k = O.norm(str(num)).replace(" ", "")
        for x in s.A.get((v, k), ()):
            d = O.km(a, b, *x["centro"])
            if d < 12: s.R[x["p"]].append([round(d, 2), round(a, 6), round(b, 6), f"{via} {num}", "civico", fonte])


def centro_geo(g):
    P = []
    def giu(c):
        if isinstance(c[0], (int, float)): P.append(c)
        else: [giu(z) for z in c]
    giu(g["coordinates"]); xs, ys = [c[0] for c in P], [c[1] for c in P]
    return (min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2


def cerca(L):
    L = Path(L); L.mkdir(exist_ok=True); C = Cerca(json.load(open(ELENCO))); sh = lambda c: subprocess.run(c, shell=True, check=True)
    # due server: il 31/12/2026 Geofabrik non rispondeva
    sh(" || ".join(f"curl -sSfL --retry 4 --retry-all-errors --retry-delay 20 -o {L}/i.pbf {u}" for u in
       ("https://download.geofabrik.de/europe/italy-latest.osm.pbf", "https://download.openstreetmap.fr/extracts/europe/italy-latest.osm.pbf")))
    sh(f"osmium tags-filter {L}/i.pbf nwr/name nwr/addr:housenumber -o {L}/n.pbf --overwrite && rm {L}/i.pbf")
    p = subprocess.Popen(f"osmium export {L}/n.pbf -f geojsonseq -x print_record_separator=false", shell=True, stdout=subprocess.PIPE); n = 0
    for r in p.stdout:
        try: g = json.loads(r)
        except ValueError: continue
        t = g["properties"]; a, b = centro_geo(g["geometry"]); n += 1
        if t.get("addr:street") and t.get("addr:housenumber"): C.civico(a, b, t["addr:street"], t["addr:housenumber"], "osm")
        nomi = list(dict.fromkeys(v for k, v in t.items() if k in ("name", "name:it", "alt_name", "old_name", "loc_name", "official_name", "short_name")))
        if not nomi: continue
        tipo = next((f"{k}={t[k]}" for k in ("historic", "tourism", "amenity", "natural", "leisure", "building", "man_made", "place", "waterway", "boundary", "landuse", "shop", "office", "craft", "highway", "railway", "route", "public_transport", "power") if k in t), "?")
        if not NO_TIPO.match(tipo): C.nome(a, b, nomi, tipo, "osm")
    if p.wait(): raise SystemExit("OpenStreetMap letto a metà")
    print("oggetti OpenStreetMap", n, "luoghi con candidati", len(C.R), flush=True)
    import duckdb
    rel = re.findall(r"release/(\d{4}-[\d.\-]+)/", subprocess.run("aws s3 ls --no-sign-request s3://overturemaps-us-west-2/release/ | awk '{print \"release/\"$2}'", shell=True, capture_output=True, text=True).stdout)[-1]
    q = duckdb.connect(); q.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';"); print("Overture", rel, flush=True)
    base = f"s3://overturemaps-us-west-2/release/{rel}/theme="; dove = "bbox.xmin BETWEEN 6.6 AND 18.6 AND bbox.ymin BETWEEN 35.4 AND 47.1"
    # il campo del tipo di luogo ha cambiato nome più volte: si prende quello che c'è nell'edizione di oggi
    col = {r[0] for r in q.execute(f"DESCRIBE SELECT * FROM read_parquet('{base}places/type=place/*') LIMIT 1").fetchall()}
    tipo = next((v for k, v in (("categories", "categories.primary"), ("basic_category", "basic_category"), ("taxonomy", "taxonomy.primary")) if k in col), "''")
    for che, sql, fa in (("addresses", f"SELECT bbox.ymin, bbox.xmin, street, number FROM read_parquet('{base}addresses/type=address/*') WHERE {dove} AND country='IT' AND number IS NOT NULL", lambda r: C.civico(*r, "overture")),
                         ("places", f"SELECT bbox.ymin, bbox.xmin, names.primary, {tipo} FROM read_parquet('{base}places/type=place/*') WHERE {dove} AND names.primary IS NOT NULL", lambda r: C.nome(r[0], r[1], [r[2]], str(r[3]), "overture"))):
        n = 0
        try:
            cur = q.execute(sql)
            while z := cur.fetchmany(100000):
                for r in z:
                    if all(v is not None for v in r[:3]): fa(r); n += 1
        except Exception as e: print("ERRORE Overture", che, repr(e)[:300], flush=True)     # si dice e si va avanti: gli altri dati restano buoni
        print("Overture", che, n, "luoghi con candidati", len(C.R), flush=True)
    json.dump({p: sorted(v)[:40] for p, v in C.R.items()}, open(L / "candidati.json", "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    prepara() if sys.argv[1] == "prepara" else cerca(sys.argv[2])
