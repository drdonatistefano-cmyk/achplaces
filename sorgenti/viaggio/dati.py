#!/usr/bin/env python3
"""I dati della sezione «Organizza il viaggio» (25/12/2026, Stefano 16:17: «prova a fare un prototipo con una sezione dedicata su Places»).

Mette insieme le quattro guide, una provincia per file, così il telefono scarica solo la zona scelta:
  viaggio/comuni.json   [nome, provincia, indirizzo, lat, lng, luoghi] di ogni comune con luoghi da visitare
  viaggio/d/<PV>.json   {l: luoghi, r: ristoranti segnalati, p: piatti, e: eventi, mostre e visite}
Nessun dato di Google: i punti dei luoghi sono scorri/coord.json, quelli dei locali Overture e OpenStreetMap.
uso: python3 sorgenti/viaggio/dati.py --dinners LOCALI.json --cartella-dinners achdinners.com --events eventi-bologna \
     --dishes RICETTE.json --cartella-dishes achdishes [--solo FE,BO] [--oggi 2026-12-25]
LOCALI.json: l'elenco L della pagina scorri di Dinners (come scripts/esporta_punti_dinners.py); RICETTE.json: i dati di d/dati.js."""
import datetime, glob, json, os, re, subprocess, sys, unicodedata, collections, hashlib, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "traduci"))
from estrai import en_k      # l'impronta dei testi già tradotti della guida
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(os.path.dirname(QUI))
A = dict(zip(sys.argv[1::2], sys.argv[2::2]))
OGGI = A.get("--oggi") or datetime.date.today().isoformat()
FINO = (datetime.date.fromisoformat(OGGI) + datetime.timedelta(days=150)).isoformat()
SOLO = set(A["--solo"].split(",")) if A.get("--solo") else None
MINUTI = {"30-45 minuti": 45, "1-1,5 ore": 75, "2 ore e oltre": 120, "Almeno 3 ore": 180}
CARTELLE = {"MB": "monza-brianza", "PU": "pesaro-urbino", "VB": "verbania", "AO": "aosta"}
PORTATE = {"Primo", "Secondo", "Piatto unico", "Antipasto", "Dolce", "Pane e lievitati"}


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def minuti(t):
    """La durata della scheda in minuti: le tre fasce della guida, o quella scritta a mano per Bologna («30 min»)."""
    if t in MINUTI: return MINUTI[t]
    ore = re.search(r"(\d+(?:[.,]\d+)?)(?:\s*-\s*(\d+(?:[.,]\d+)?))?\s*(ore|ora|h\b)", t or "")
    if ore: return int(float((ore.group(2) or ore.group(1)).replace(",", ".")) * 60)
    m = re.search(r"(\d+)(?:\s*-\s*(\d+))?\s*min", t or "")
    return int(m.group(2) or m.group(1)) if m else 60


# foto sbagliate nella guida, già corrette qui (guardate una a una); si tolgono quando la guida ha la foto giusta
CORRETTE = {"bologna-bo--santo-stefano": ["0/0c/BO-Santostefano.jpg/500px-BO-Santostefano.jpg", "Paolo Carboni, CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:BO-Santostefano.jpg"]}

DA_RIFARE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foto-da-rifare.json"), encoding="utf-8"))["foto"]


def foto_grande(v, g):
    """[indirizzo della copia da 500 px, autore e licenza, pagina della foto]: Commons, come fa Scorri, o la nostra copia in g/"""
    cr = re.sub(r"\s+", " ", re.sub(r"No machine-readable author provided\.?|assumed|\(based on copyright claims\)\.?|~commonswiki", "", v[1] or "")).strip(" .")[:60]; cr = (cr + ", " if cr else "") + (v[2] or "")
    if g: return ["", cr, v[3]]
    if "commons.wikimedia.org/wiki/File:" not in v[3]: return None
    n = urllib.parse.unquote(v[3].split("/wiki/File:")[1]).replace(" ", "_"); n = n[:1].upper() + n[1:]
    if re.search(r"\.(svg|tiff?|pdf|djvu)$", n, re.I): return None
    m = hashlib.md5(n.encode()).hexdigest(); e = urllib.parse.quote(n, safe="!*'(),-._~")
    return [f"{m[0]}/{m[:2]}/{e}/500px-{e}", cr, v[3]]


def elenco(cartella, sotto):
    """I nomi dentro una cartella di un'altra guida, anche se la copia è leggera (git ls-tree)."""
    f = os.path.join(cartella, sotto)
    r = subprocess.run(["git", "-C", cartella, "ls-tree", "--name-only", "HEAD", sotto + "/"], capture_output=True, text=True)
    return {x.rsplit("/", 1)[-1] for x in r.stdout.split("\n") if x} or set(os.listdir(f))


def corto(s, n=170):
    s = re.sub(r"\s+", " ", s or "").strip()
    if len(s) <= n: return s
    t = s[:n + 1]; f = max(t.rfind(". "), t.rfind("; "))
    return t[:f + 1].rstrip(";") if f > 70 else t[:t.rfind(" ")].rstrip(" ,;:") + "…"


def guida():
    """I comuni coi loro luoghi, letti dallo stesso lettore delle pagine (sorgenti/pagine.py, fino a «Letti N comuni»)."""
    t = open(os.path.join(RADICE, "sorgenti", "pagine.py"), encoding="utf-8").read()
    v, argv = {"__name__": "lettura", "__file__": os.path.join(RADICE, "sorgenti", "pagine.py")}, sys.argv
    sys.argv = ["pagine.py"]
    exec(compile(t[:t.index('\nprint(f"Letti ')], "pagine.py", "exec"), v)
    sys.argv = argv
    return v


def leggi_js(f):
    if not os.path.exists(f): return {}
    m = re.search(r"=\s*(\{.*\})\s*;?\s*$", open(f, encoding="utf-8").read(), re.S)
    return json.loads(m.group(1)) if m else {}


def eventi(cart, citta, centri):
    """Eventi, mostre e visite di una provincia, da oggi a cinque mesi: [tipo, titolo, luogo, comune, dal, al, ora, link, lat, lng, date]."""
    base = os.path.join(cart, citta); punti = leggi_js(os.path.join(base, "mappa.js")); fuori = []
    for f, tipo in (("eventi", "s"), ("mostre", "m"), ("visite", "v")):
        for x in leggi_js(os.path.join(base, f + ".js")).get(f, []):
            dal = x.get("data") or x.get("inizio") or ""; al = x.get("fino") or x.get("fine") or dal
            if not dal or al < OGGI or dal > FINO: continue
            luogo = x.get("luogo") or x.get("sede") or ""; com = x.get("citta") or ""
            p = punti.get(luogo + "|" + com) or [None, None]
            date = x.get("date") if isinstance(x.get("date"), list) else None
            fuori.append([tipo, x.get("artista") or x.get("titolo") or "", luogo, com, dal, al, x.get("ora") or "",
                          x.get("fonte") or x.get("sito") or "", p[0], p[1], [d for d in (date or []) if isinstance(d, str)] or 0] + (centri.get(slug(com)) or [] if p[0] is None else []))      # senza punto: il centro del comune, solo per la distanza
    return fuori


NOTA_CHIUSO = re.compile(r"chius|sospes|inagib|interdett|riallest|restaur|lavori|non (è )?(al momento |attualmente )?(visitabil|agib|access)", re.I)


def main():
    G = guida(); COORD = json.load(open(os.path.join(RADICE, "scorri", "coord.json"), encoding="utf-8")); D = G["D"]
    # rk: posto di ogni luogo nell'ordine della guida (1 = il più noto); prima i luoghi di Bologna, poi gli altri in fila
    BO = len(D["rk"]) - sum(D["k"]["n"])
    comuni, prov, nomi = [], collections.defaultdict(lambda: {"l": [], "r": [], "p": [], "e": []}), {}
    pos = 0; en, inglesi, grandi = {}, {}, {}
    # i luoghi da non perdere (sorgenti/notorieta/scegli.py): 1 = i più famosi d'Italia, 2 = famosi, 3 = il primo del suo comune
    fd = os.path.join(RADICE, "sorgenti", "data", "da-non-perdere.json"); DNP = json.load(open(fd, encoding="utf-8"))["l"] if os.path.exists(fd) else {}
    for c in G["comuni"]:
        bologna = c["slug"] == "bologna-bo"; pv = c.get("prov") or c["slug"][-2:].upper(); dove = COORD.get(c["slug"], {}); n = 0
        nomi[pv] = c.get("provName") or ("Bologna" if pv == "BO" else pv)
        for j, p in enumerate(c["places"]):
            rk = D["rk"][j if bologna else BO + pos]; pos += 0 if bologna else 1
            if p["stato"] == "closed": continue
            corta = p["id"].split("--", 1)[1]
            q = dove.get(corta) or ([p["lat"], p["lng"]] if p.get("lat") else None); vero = 1 if q else 0
            q = q or [c.get("lat"), c.get("lng")]
            if not q[0]: continue
            foto = 0
            if os.path.exists(os.path.join(RADICE, "g", p["id"] + ".webp")): foto = 2
            elif os.path.exists(os.path.join(RADICE, "f", p["id"] + ".webp")): foto = 1
            elif bologna and os.path.exists(os.path.join(RADICE, "f", corta + ".webp")): foto = 3      # Bologna: file senza il comune davanti
            if p["id"] in DA_RIFARE: foto = 0
            n += 1
            tr = en.get(pv)
            if tr is None:
                nome_en = G["M"].get("en", {}).get("det", {}).get(pv); tr = en[pv] = json.load(open(os.path.join(RADICE, nome_en), encoding="utf-8")) if nome_en else {}
            if foto:
                v = G["FOTO"].get(corta if foto == 3 else p["id"]); b = foto_grande(v, foto == 2) if v else None
                b = CORRETTE.get(p["id"], b)
                if b: grandi.setdefault(pv, {})[p["id"]] = b
            ita, nota = p.get("why") or p.get("desc") or "", p.get("statusNote") or ""
            inglesi.setdefault(pv, {})[p["id"]] = [corto(tr.get(en_k(ita), "")), corto(tr.get(en_k(nota), "") if nota else "", 200)]
            prov[pv]["l"].append([p["id"], p["name"], c["name"], round(q[0], 5), round(q[1], 5), vero, G["CAT"].index(p["cat"]), p["sub"],
                                  minuti(p.get("duration") or p["tempo"]), rk, (1 if p["unesco"] else 0) | (2 if p["gratis"] else 0) | (4 if p["stato"] == "warn" else 0) | (8 if p["coperto"] else 0) | (DNP.get(p["id"], [0])[0] << 4),
                                  foto, corto(p.get("why") or p.get("desc")), corto(p.get("statusNote") or "", 200), p.get("hoursUrl") or p.get("official") or "", (p.get("price") or "")[:80]])
        if n: comuni.append([c["name"], pv, c["slug"], round(c["lat"], 4), round(c["lng"], 4), n])
    # Dinners: solo i locali segnalati dalle guide gastronomiche
    cd = elenco(A["--cartella-dinners"], "locale"); ric = elenco(A["--cartella-dishes"], "r")
    for x in json.load(open(A["--dinners"], encoding="utf-8")):
        if not x.get("s") or not x.get("la"): continue
        s = slug(x["n"]) + "-" + slug(x["c"]); s = s if s in cd else slug(x["n"])
        prov[x["p"]]["r"].append([x["n"], x["c"], round(x["la"], 5), round(x["lo"], 5), x["s"], x.get("cu") or "", 1 if x.get("pz") else 0,
                                  x.get("g2") or [], s if s in cd else "", x.get("st") or "", (x.get("ns") or 0) + (x.get("nb") or 0)])
    # Dishes: i piatti legati a un comune o alla provincia, con la pagina della ricetta
    for x in json.load(open(A["--dishes"], encoding="utf-8")):
        if not x.get("prov") or x.get("amb") not in ("comune", "zona", "provincia") or x.get("portata") not in PORTATE: continue
        s = x["id"] or slug(x["nome"])
        if s + ".html" not in ric: continue
        for pv in (x["prov"] if isinstance(x["prov"], list) else [x["prov"]]):
            prov[pv]["p"].append([x["nome"], x.get("com") or "", s, x["portata"], [r for r in (x.get("ric") or []) if isinstance(r, str)][:2], 1 if x["id"] else 0, corto(x.get("desc"), 190), corto(x.get("vino"), 60)])
    # Events: una cartella per provincia
    cart = A["--events"]; citta = {}; centri = {slug(c["name"]): [round(c["lat"], 4), round(c["lng"], 4)] for c in G["comuni"] if c.get("lat")}
    for nome in os.listdir(cart):
        if os.path.exists(os.path.join(cart, nome, "eventi.js")): citta[nome] = 1
    citta["bologna"] = 1
    for pv, nm in nomi.items():
        s = CARTELLE.get(pv) or slug(nm)
        if s not in citta: print("  Events: nessuna cartella per", pv, nm); continue
        prov[pv]["e"] = eventi(cart, "" if s == "bologna" else s, centri); prov[pv]["ev"] = s      # Bologna sta nella radice
    # orari ufficiali già letti (per ora Ferrara): il calcolo salta i giorni di chiusura
    ORARI = json.load(open(os.path.join(QUI, "orari.json"), encoding="utf-8"))["orari"]; trovati = 0
    from orari_abbina import fidato
    IMP = {}      # impronte della Sentinella delle fonti (ramo «fonti», le mette rifai.sh): senza, vale solo l'età
    for f in glob.glob(os.path.join(os.environ.get("IMPRONTE") or "/nessuna", "impronte-*.json")): IMP.update(json.load(open(f, encoding="utf-8")))
    scaduti = [k for k, e in ORARI.items() if not fidato(e, IMP, OGGI)]; print("orari letti da noi:", len(ORARI), "da rileggere:", len(scaduti), scaduti[:20])
    for v in prov.values():
        v["o"] = {k: ORARI[k] for k in [x[0] for x in v["l"]] + [f"r:{x[0]}@{x[1]}" for x in v["r"]] if k in ORARI}; trovati += len(v["o"])
    ap = os.path.join(QUI, "orari-aperti.json")      # Ministero della Cultura e OpenStreetMap (orari_abbina.py); l'ufficiale vince
    AP = json.load(open(ap, encoding="utf-8"))["orari"] if os.path.exists(ap) else {}
    for v in prov.values():
        for k in [x[0] for x in v["l"]] + [f"r:{x[0]}@{x[1]}" for x in v["r"]]:
            if k in AP and k not in v["o"]: v["o"][k] = AP[k]
    for v in prov.values():
        for k in scaduti: v["o"].pop(k, None) if v["o"].get(k) is ORARI[k] else None
        for k in scaduti:
            if k in AP and any(x[0] == k for x in v["l"]): v["o"][k] = AP[k]
    # chiusure (27/12/2026: 65 schede con la nota «chiuso per lavori» mostravano l'orario come se fossero aperte): i periodi scritti in
    # orari.json valgono sempre; un orario contraddetto dalla nota, o con una nota di chiusura che nessuno ha ancora letto, non si mostra
    OJ = json.load(open(os.path.join(QUI, "orari.json"), encoding="utf-8")); CH, LETTI = OJ.get("chiusure", {}), set(OJ.get("letti", [])); INC = set(OJ.get("incerti", [])); da_leggere = []
    for c in G["comuni"]:
        for p in c["places"]:
            if p["stato"] == "warn" and p["id"] not in CH and p["id"] not in LETTI and NOTA_CHIUSO.search(p.get("statusNote") or ""):
                if p["id"] not in INC and any(p["id"] in v["o"] for v in prov.values()): da_leggere.append(p["id"])
                INC.add(p["id"])
    for v in prov.values():
        for k in INC: v["o"].pop(k, None)
        for x in v["l"]:
            if x[0] in CH: v["o"][x[0]] = dict(v["o"].get(x[0]) or {"s": []}, x=CH[x[0]])
    print("chiusure:", len(CH), "- orari nascosti perché la nota dice chiuso:", len(INC), "- note nuove da leggere:", da_leggere)
    print("orari:", sum(len(v["o"]) for v in prov.values()))
    if trovati != len(ORARI): raise SystemExit(f"orari.json: {len(ORARI) - trovati} nomi non trovati")
    out = os.path.join(RADICE, "viaggio"); os.makedirs(os.path.join(out, "d"), exist_ok=True); os.makedirs(os.path.join(out, "en"), exist_ok=True); os.makedirs(os.path.join(out, "foto"), exist_ok=True); peso = 0
    os.makedirs(os.path.join(out, "orari"), exist_ok=True)
    for pv, v in prov.items():      # solo i luoghi: li legge la scheda della guida quando si apre
        if not SOLO or pv in SOLO: json.dump({k: e for k, e in v["o"].items() if k[:2] != "r:"}, open(os.path.join(out, "orari", pv + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    comuni = [c for c in comuni if not SOLO or c[1] in SOLO]
    json.dump({"agg": OGGI, "fino": FINO, "province": nomi, "comuni": comuni}, open(os.path.join(out, "comuni.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for pv, v in sorted(prov.items()):
        if SOLO and pv not in SOLO: continue
        f = os.path.join(out, "d", pv + ".json"); json.dump(v, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); peso += os.path.getsize(f)
        json.dump(grandi.get(pv, {}), open(os.path.join(out, "foto", pv + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        json.dump(inglesi.get(pv, {}), open(os.path.join(out, "en", pv + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    con = sum(1 for v in inglesi.values() for x in v.values() if x[0]); print(f"testi inglesi: {con} su {sum(len(v) for v in inglesi.values())}")
    tot = {k: sum(len(v[k]) for v in prov.values()) for k in "lrpe"}
    print(f"comuni {len(comuni)}, province {len(prov)}, luoghi {tot['l']}, locali {tot['r']}, piatti {tot['p']}, eventi {tot['e']}; {peso/1e6:.1f} MB")


if __name__ == "__main__": main()
