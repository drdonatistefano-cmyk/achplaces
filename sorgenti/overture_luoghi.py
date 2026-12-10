#!/usr/bin/env python3
"""Punti precisi da Overture Maps per i luoghi di Places rimasti al centro del comune o su una via (9/12/2026, Stefano 20:46:
«su Places, tutti i locali che non hanno una localizzazione precisa … colloca tutto sulla mappa»).

Overture Maps Foundation (Linux Foundation) pubblica gratis, con licenza aperta, i luoghi di tutto il mondo: un elenco
diverso da OpenStreetMap e Wikipedia, che hanno già dato i punti «o» e «w». Si scarica una volta la parte italiana (DuckDB
sui file pubblici di Overture, solo nome, punto, comune) e si abbina in casa, con le regole di sorgenti/geolocalizza.py:
tutte le parole forti del nome, al più una parola forte in più, dentro il raggio del comune, un posto solo.

Ingresso: dati.<impronta>.json (manifest.json) e sorgenti/data/coord-luoghi.json. Uscita: coord-luoghi.json con la lettera
«v» (Overture) per i luoghi senza punto o col punto della sola via («s») o località («l»), e
sorgenti/data/overture-esito.json (conti per provincia e i primi abbinamenti, da controllare a occhio).

Uso: python3 sorgenti/overture_luoghi.py scarica /tmp/it.parquet   (su GitHub: rete)
     python3 sorgenti/overture_luoghi.py abbina /tmp/it.parquet    (scrive coord-luoghi.json)
"""
import json, math, re, subprocess, sys, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
DATI = QUI / "data"
sys.path.insert(0, str(QUI))

VUOTE = set("il lo la i gli le l un una uno di del della dello dei degli delle d da dal dalla dai dagli dalle in nel nella nei "
            "negli nelle con su sul sulla per tra fra e ed o a al alla allo ai agli alle san santa santo santi s ss "
            "the of and de des du le la".split())
TIPI = {"teatro", "museo", "castello", "chiesa", "basilica", "duomo", "cattedrale", "palazzo", "villa", "parco", "giardino",
        "rocca", "torre", "abbazia", "pieve", "santuario", "convento", "monastero", "oratorio", "cappella", "piazza",
        "fontana", "ponte", "porta", "mura", "lago", "monte", "grotta", "cascata", "riserva", "oasi", "galleria",
        "pinacoteca", "biblioteca", "archivio", "cimitero", "certosa", "eremo", "fortezza", "forte", "anfiteatro",
        "necropoli", "tempio", "terme", "faro", "spiaggia", "isola", "borgo", "casa", "mulino"}
GENERICHE = TIPI | {"antico", "antica", "vecchio", "vecchia", "nuovo", "nuova", "grande", "piccolo", "civico", "civica",
                    "comunale", "nazionale", "regionale", "parrocchiale", "storico", "storica", "centro", "area", "sito",
                    "archeologico", "archeologica", "naturale", "collezione", "raccolta", "complesso", "resti"}


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def parole(t):
    return [w for w in norm(t).split() if w not in VUOTE]


def forti(t):
    return [w for w in parole(t) if w not in GENERICHE and (len(w) >= 3 or w.isdigit())]


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def varianti(nome):
    v = [nome, re.split(r"\s*[(:–—]|\s+-\s+|\s+e\s+(?=[A-Z])", nome)[0]]
    v += re.findall(r"\(([^)]+)\)", nome)
    return [x for x in dict.fromkeys(v) if forti(x)]


COMMERCIO = {"bar", "caffe", "cafe", "ristorante", "pizzeria", "trattoria", "osteria", "hotel", "albergo", "residence", "bed",
             "breakfast", "agriturismo", "pub", "shop", "store", "negozio", "farmacia", "parcheggio", "parking", "consorzio",
             "immobiliare", "srl", "spa", "snc", "sas", "apartment", "apartments", "appartamento", "camere", "rooms", "b"}


def stesso(nome, altro, comune=""):
    """Tutte le parole forti di nome sono in altro, altro ne ha al più una in più; con una sola parola forte deve
    coincidere anche il tipo (Chiesa di San Rocco ≠ Bar San Rocco). Un bar, un albergo, un parcheggio non sono il luogo
    (Teatro comunale di Carpi ≠ Caffè Teatro Carpi); se la sola parola forte è il nome del comune, il nome deve essere
    uguale."""
    p1, p2 = set(parole(nome)), set(parole(altro))
    if (p2 & COMMERCIO) - p1:
        return False
    f1, f2 = set(forti(nome)), set(forti(altro))
    if not f1 or not f1 <= p2 or len(f2 - f1) > 1:
        return False
    if comune and not (f1 - set(forti(comune))) and norm(nome) != norm(altro):
        return False
    if len(f1) == 1:
        t1 = set(parole(nome)) & TIPI
        if t1 and not t1 & p2:
            return False
        if not t1 and len(f2) != 1:
            return False
    return True


def _slug(s):
    if re.search(r"[^\x00-\x7f]", s):
        s = re.sub(r"[̀-ͯ]", "", unicodedata.normalize("NFD", s))
    s = re.sub(r"[^a-z0-9]+", "-", s.lower())
    s = re.sub(r"^-+|-+$", "", s)[:40]
    return re.sub(r"-+$", "", s)


def da_fare():
    import leggi_dati as L
    man = json.loads((RADICE / "manifest.json").read_text())
    D = L.righe(json.loads((RADICE / man["dati"]).read_text(encoding="utf-8")))
    co = json.loads((DATI / "coord-luoghi.json").read_text())
    n_com = Counter(c["name"] for c in D["c"] for _ in c["places"])
    out = []
    for c in D["c"]:
        for p in c["places"]:
            pid = c["slug"] + "--" + (_slug(p[1]) if p[0] == 0 else p[0])
            v = co.get(pid)
            if (not v or v[2] in ("s", "l")) and c.get("lat"):
                cat = p[5] if len(p) > 5 else ""
                r = 30 if cat == "N" else (18 if c["name"] == "Roma" else (12 if n_com[c["name"]] >= 20 else 8))
                out.append({"pid": pid, "nome": p[1], "com": c["name"], "prov": c["prov"], "c": [c["lat"], c["lng"]], "r": r})
    return out


def scarica(dest):
    rel = subprocess.run("aws s3 ls --no-sign-request s3://overturemaps-us-west-2/release/ | awk '{print $2}' | sort | tail -1",
                         shell=True, capture_output=True, text=True).stdout.strip().strip("/")
    print("Overture, edizione", rel, flush=True)
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
    con.execute(f"""COPY (SELECT names.primary AS nome, bbox.ymin AS lat, bbox.xmin AS lon,
                   addresses[1].locality AS comune
                 FROM read_parquet('s3://overturemaps-us-west-2/release/{rel}/theme=places/type=place/*', hive_partitioning=1)
                 WHERE bbox.xmin BETWEEN 6.6 AND 18.6 AND bbox.ymin BETWEEN 35.4 AND 47.1 AND names.primary IS NOT NULL)
                 TO '{dest}' (FORMAT PARQUET)""")
    print("righe:", con.execute(f"SELECT count(*) FROM '{dest}'").fetchone()[0], flush=True)


def abbina(src):
    import duckdb
    L = da_fare()
    serve = {w for p in L for v in varianti(p["nome"]) for w in forti(v)}
    ind = defaultdict(list)
    cur = duckdb.connect().execute(f"SELECT nome, lat, lon, comune FROM '{src}'")
    while True:
        righe = cur.fetchmany(200000)
        if not righe:
            break
        for nome, lat, lon, com in righe:
            fw = set(forti(nome)) & serve
            if fw:
                o = (nome, lat, lon, com or "")
                for w in fw:
                    ind[w].append(o)
    co = json.loads((DATI / "coord-luoghi.json").read_text())
    pc = DATI / "punti-cercati.json"     # 9/12/2026: i punti di Cerca mappa (lettera «m») restano anche ripartendo da main
    if pc.exists():
        for pid, v in json.loads(pc.read_text()).items():
            if v.get("lat") and (co.get(pid) or [0, 0, ""])[2] not in ("o", "w", "n"):
                co[pid] = [round(v["lat"], 5), round(v["lon"], 5), "m"]
    conti, per_prov, esempi = Counter(), defaultdict(Counter), []
    for p in L:
        q = None
        for v in varianti(p["nome"]):
            fw = forti(v)
            raro = min(fw, key=lambda x: len(ind.get(x, ())) or 10 ** 9)   # la parola forte più rara: pochi candidati
            cand = set(ind.get(raro, ())) if all(ind.get(x) for x in fw) else set()
            buoni = [o for o in cand if stesso(v, o[0], p["com"]) and km((o[1], o[2]), p["c"]) <= p["r"]]
            if buoni and all(km((a[1], a[2]), (buoni[0][1], buoni[0][2])) < 0.35 for a in buoni):
                q = buoni[0]
                break
        if q:
            co[p["pid"]] = [round(q[1], 5), round(q[2], 5), "v"]
            conti["v"] += 1
            per_prov[p["prov"]]["v"] += 1
            if len(esempi) < 300:
                esempi.append([p["pid"], p["nome"], q[0], q[3]])
        else:
            conti["resta"] += 1
            per_prov[p["prov"]]["resta"] += 1
    (DATI / "coord-luoghi.json").write_text(json.dumps(dict(sorted(co.items())), ensure_ascii=False, separators=(",", ":")))
    esito = {"quando": time.strftime("%Y-%m-%d %H:%M"), "cercati": len(L), "conti": dict(conti),
             "per_provincia": {k: dict(v) for k, v in sorted(per_prov.items())}, "esempi": esempi}
    (DATI / "overture-esito.json").write_text(json.dumps(esito, ensure_ascii=False, indent=1))
    print(json.dumps({k: esito[k] for k in ("cercati", "conti")}, ensure_ascii=False))


if __name__ == "__main__":
    {"scarica": scarica, "abbina": abbina}[sys.argv[1]](sys.argv[2])
