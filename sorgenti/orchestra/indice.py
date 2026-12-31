#!/usr/bin/env python3
"""Orchestra, motore «indice intero» (Stefano 31/12/2026 14:30: «usa Orchestra, potenzialo… salvalo per i futuri utilizzi»).

Prima si chiedeva a Wikimedia Commons luogo per luogo (una domanda al secondo, i primi 10-15 risultati, blocchi 429). Qui si
scarica UNA volta l'elenco intero di Commons (tutti i titoli di file e categorie, tutte le coordinate) e il confronto con
tutti i luoghi si fa in casa: nessun limite di domande, nessun risultato perso oltre i primi, lo stesso giro serve a foto e punti.

Passi (cartella di lavoro = primo argomento, circa 10 GB di spazio):
  scarica   all-titles, geo_tags, page da dumps.wikimedia.org (gratis, pubblici; edizione nuova ogni mese)
  titoli    legge tutti i titoli e tiene quelli che parlano di un luogo della guida → titoli.jsonl
  geo       coordinate dentro l'Italia col loro titolo → geo.tsv
  foto      candidati per i luoghi senza foto propria → coda-indice.json (formato di actions_commonstesto.py MODO=piste/file)
  prendi G/N  scarica quei candidati (serve la rete libera: officina «orchestra-foto.yml»), poi si guardano a vista
  alto      viste dall'alto da fare o da rifare dopo aver cambiato i punti
  punti     punti proposti per i luoghi senza punto preciso → punti-indice.json (da guardare, non entrano da soli)
Uso: python3 sorgenti/orchestra/indice.py CARTELLA passo [passo…]      Prova: sorgenti/orchestra/prova_indice.py"""
import collections, glob, gzip, json, math, os, re, subprocess, sys, unicodedata
from multiprocessing import Pool
from pathlib import Path
RAD = Path(__file__).resolve().parents[2]
for d in ("sorgenti", "sorgenti/foto", "sorgenti/scorri"): sys.path.insert(0, str(RAD / d))
from actions_commonstesto import BRUTTI, GENERICHE, STOP, TIPI, norm  # noqa: E402
BASE = "https://dumps.wikimedia.org/commonswiki/latest/commonswiki-latest-"
FILE = ("all-titles.gz", "geo_tags.sql.gz", "page.sql.gz")
PRECISE = set("owmvn i".replace(" ", ""))          # lettere dei punti sul luogo; c = centro del paese, s = via, l = località, - = manca
TIPI2 = TIPI | set("nuraghe menhir dolmen spiaggia cala baia isola scoglio monte valle riserva pozzo domus tomba tombe villaggio cascate grotte "
                   "sentiero bosco pineta foresta oasi laguna laghetto gola gole forra masseria trullo borgo faro forte bastione acquedotto terme "
                   "sorgente fonte miniera miniere archeologica rupestre cimitero sacrario memoriale ossario anfiteatro".split())
SEP = re.compile(r"[^a-z0-9]+")
CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")


def parole(t):
    """le parole di un titolo, in fretta (150 milioni di righe)"""
    if not t.isascii():
        t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
    return set(SEP.split(CAMEL.sub(" ", t).lower()))


def km(a, b, c, d):
    p = math.radians
    return 2 * 6371 * math.asin(math.sqrt(math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2))


def scheda_luogo(pid, nome, com, prov, centro, foto, punto):
    c = [w for w in norm(com).split() if w not in STOP]
    n = [w for w in norm(nome).split() if w not in STOP]
    d = list(dict.fromkeys(w for w in n if w not in GENERICHE and w not in c and len(w) > 1))
    return {"p": pid, "n": nome, "com": com, "prov": prov, "centro": centro, "foto": foto, "punto": punto, "c": c, "d": d,
            "t": [w for w in n if w in TIPI2]}


def luoghi():
    """tutti i luoghi della guida, con lo stato della foto (propria, alto, comune, niente) e del punto (lettera)"""
    from leggi_dati import righe
    from costruisci import _slug
    m = json.load(open(RAD / "manifest.json")); D = righe(json.load(open(RAD / m["dati"]))); F = json.load(open(RAD / m["foto"]))
    K = json.load(open(RAD / "sorgenti/data/coord-luoghi.json")); out = []
    for c in D["c"]:
        for p in c["places"]:
            pid = c["slug"] + "--" + (_slug(p[1]) if p[0] == 0 else p[0]); v = F.get(pid); k = K.get(pid)
            f = "niente" if not v else "comune" if len(v) == 7 else "alto" if len(v) == 5 and len(v[4] or "") == 4 else "propria"
            out.append(scheda_luogo(pid, p[1], c["name"], c["prov"], [float(c["lat"]), float(c["lng"])] if c.get("lat") else None, f, k))
    return out


def lettera(x): return x["punto"][2] if x["punto"] and len(x["punto"]) > 2 else "-"


def serve(x): return x["foto"] != "propria" or lettera(x) not in PRECISE


def tutte(d): return len(d) if len(d) <= 2 else -(-2 * len(d) // 3)


def voto(x, w, vicino=False):
    """quanto un titolo (insieme di parole) parla del luogo x: 0 = no. Servono le parole distintive e il comune (o la vicinanza);
    se il nome ha solo parole generiche («Museo civico») servono il comune e tutte le parole del tipo."""
    com = bool(x["c"]) and all(a in w for a in x["c"])
    if not (com or vicino): return 0
    if not x["d"]:
        return 2 if com and x["t"] and all(a in w for a in x["t"]) else 0
    n = sum(a in w for a in x["d"])
    if n < tutte(x["d"]): return 0
    if len(x["d"]) == 1 and x["t"] and not any(a in w for a in x["t"]) and not (com and vicino): return 1
    return 2 + (com and vicino) + any(a in w for a in x["t"])


def raro(x, w):
    """nome senza il comune («Nuraghe Tittiriola 1.jpg»): tutte le parole distintive, almeno due o una lunga, e il tipo di luogo.
    Vale poco (voto 1): sono i nomi comuni a tutta l'Italia a sporcare, e chi ne trova più di TETTO si butta (vedi _lotto)."""
    return (len(x["d"]) >= 2 or bool(x["d"]) and len(x["d"][0]) >= 8) and all(a in w for a in x["d"]) and any(a in w for a in x["t"])


TETTO = 40


# ------------------------------------------------------------------ passi
def scarica(L):
    for f in FILE:
        subprocess.run(["curl", "-sSf", "-C", "-", "--retry", "20", "--retry-delay", "10", "-o", str(L / f), BASE + f], check=True)
        subprocess.run(["gzip", "-t", str(L / f)], check=True); print("scaricato", f, flush=True)


def _prepara():
    """indice per parola rara: ogni luogo si raggiunge dalla sua parola più rara, così si confrontano pochi luoghi per titolo"""
    X = [x for x in luoghi() if serve(x)]; n = collections.Counter(w for x in X for w in set(x["d"] or x["c"]))
    I = collections.defaultdict(list)
    for x in X:
        k = x["d"] or x["c"]
        # con tre o più parole distintive ne bastano due terzi: servono tante porte quante ne possono mancare, più una
        for w in sorted(set(k), key=lambda w: n[w])[:(len(k) - tutte(k) + 1) if x["d"] else 1]: I[w].append(x)
    return dict(I)


def _lotto(righe):
    out = []
    for r in righe:
        try: ns, t = r.decode("utf-8", "replace").rstrip("\n").split("\t", 1)
        except ValueError: continue
        w = parole(t)
        if w.isdisjoint(CHIAVI): continue
        visti = set()
        for k in w & CHIAVI:
            for x in I[k]:
                if x["p"] in visti: continue
                v = voto(x, w)
                if not v and raro(x, w):
                    RARI[x["p"]] += 1; v = 1 if RARI[x["p"]] <= TETTO + 1 else 0
                if v: visti.add(x["p"]); out.append((x["p"], int(ns), t, v))
    return out


def _avvia():
    global I, CHIAVI, RARI
    I = _prepara(); CHIAVI = set(I); RARI = collections.Counter()


def _lotti(f):
    b = []
    for r in f:
        if r[:2] == b"6\t" or r[:3] == b"14\t": b.append(r)
        if len(b) >= 200000: yield b; b = []
    if b: yield b


def titoli(L):
    n = k = 0
    p = subprocess.Popen(["zcat", str(L / FILE[0])], stdout=subprocess.PIPE, bufsize=1 << 24)
    with Pool(os.cpu_count(), _avvia) as P, open(L / "titoli.jsonl", "w") as o:
        for out in P.imap(_lotto, _lotti(p.stdout)):
            n += 1
            for r in out: o.write(json.dumps(r, ensure_ascii=False) + "\n"); k += 1
            if n % 50 == 0: print(f"titoli letti {n * 0.2:.0f} milioni, trovati {k}", flush=True)
    if p.wait(): raise SystemExit("elenco dei titoli letto a metà: riscaricare")
    print("titoli trovati", k)


GEO = re.compile(rb"^\((\d+),(\d+),'earth',(\d),(-?[\d.]+),(-?[\d.]+),")
PAG = re.compile(rb"^\((\d+),(\d+),'((?:[^'\\]|\\.)*)'")


def geo(L):
    G = {}
    p = subprocess.Popen(["zcat", str(L / FILE[1])], stdout=subprocess.PIPE, bufsize=1 << 24)
    for r in p.stdout:
        m = GEO.match(r)
        if not m: continue
        a, b = float(m.group(4)), float(m.group(5))
        if 35.4 < a < 47.2 and 6.5 < b < 18.7:
            i = int(m.group(2))
            if i not in G or m.group(3) == b"1": G[i] = (a, b)
    if p.wait(): raise SystemExit("coordinate lette a metà: riscaricare")
    print("pagine con coordinate in Italia", len(G), flush=True); k = 0
    p = subprocess.Popen(["zcat", str(L / FILE[2])], stdout=subprocess.PIPE, bufsize=1 << 24)
    with open(L / "geo.tsv", "w") as o:
        for r in p.stdout:
            if r[:1] != b"(": continue
            c = r.find(b",")
            if int(r[1:c]) not in G: continue
            m = PAG.match(r)
            if m and m.group(2) in (b"6", b"14"):
                t = re.sub(rb"\\(.)", rb"\1", m.group(3)).decode("utf-8", "replace"); a, b = G[int(m.group(1))]
                o.write(f"{m.group(2).decode()}\t{a:.5f}\t{b:.5f}\t{t}\n"); k += 1
    if p.wait(): raise SystemExit("elenco delle pagine letto a metà: riscaricare")
    print("file e categorie con coordinate e titolo", k)


def griglia(L):
    H = collections.defaultdict(list)
    for r in open(L / "geo.tsv"):
        ns, a, b, t = r.rstrip("\n").split("\t", 3); a, b = float(a), float(b)
        H[int(a * 50), int(b * 50)].append((int(ns), a, b, t))
    return H


def vicini(H, q, raggio):
    """(distanza in km, ns, lat, lon, titolo) entro il raggio (km)"""
    s = int(raggio / 1.5) + 1; i, j = int(q[0] * 50), int(q[1] * 50); out = []
    for a in range(i - s, i + s + 1):
        for b in range(j - s, j + s + 1):
            for ns, y, z, t in H.get((a, b), ()):
                d = km(q[0], q[1], y, z)
                if d <= raggio: out.append((d, ns, y, z, t))
    return sorted(out)


def gia_visti():
    """file già guardati a vista nei giri passati, luogo per luogo: non si riguardano"""
    no = collections.defaultdict(set)
    for f in glob.glob(str(RAD / "sorgenti/foto/coda*.json")):
        d = json.load(open(f))
        for x in d if isinstance(d, list) else []:
            if isinstance(x, dict) and "p" in x: no[x["p"]] |= {v.lower().replace("_", " ") for v in x.get("no", [])}
    for f in glob.glob(str(RAD / "sorgenti/foto/r*/meta-*.json")):
        for p, v in json.load(open(f)).items():
            if isinstance(v, list) and len(v) > 5 and v[5]: no[p.split("~")[0]].add(v[5].lower().replace("_", " "))
    for f in glob.glob(str(RAD / "sorgenti/foto/r*/guardate-scartate.json")):
        for p, v in json.load(open(f)).items(): no[p] |= {t.lower().replace("_", " ") for t in v}
    return no


def carica_titoli(L):
    T = collections.defaultdict(list)
    for r in open(L / "titoli.jsonl"):
        p, ns, t, v = json.loads(r); T[p].append((ns, t, v))
    for p, L1 in T.items():     # nome senza comune trovato troppe volte: è un nome comune a tutta l'Italia, non è un indizio
        if sum(v == 1 for _, _, v in L1) > TETTO: T[p] = [a for a in L1 if a[2] != 1]
    return T


def altrove(x, t, NOMI):
    """il titolo nomina un altro Comune («Museo del castagno di Zocca» per Fagnano Castello): non è questo luogo"""
    w = parole(t)
    if x["c"] and all(a in w for a in x["c"]): return False
    mie = set(x["c"]) | set(norm(x["n"]).split())
    return any(all(a in w for a in c) and not set(c) <= mie for k in w for c in NOMI.get(k, ()))


def nomi_comuni():
    N = collections.defaultdict(set)
    for r in luoghi():
        if r["c"] and (len(r["c"]) > 1 or len(r["c"][0]) > 3): N[r["c"][0]].add(tuple(r["c"]))
    return N


def foto(L):
    T, H, NO = carica_titoli(L), griglia(L), gia_visti(); C = []; cont = collections.Counter(); NOMI = nomi_comuni()
    for x in luoghi():
        if x["foto"] == "propria": continue
        S = {}; cat = {}
        for ns, t, v in T.get(x["p"], ()):
            if altrove(x, t, NOMI): continue
            if ns == 14: cat[t] = max(cat.get(t, 0), v)
            else: S[t] = max(S.get(t, 0), v)
        if lettera(x) in PRECISE:
            for d, ns, a, b, t in vicini(H, x["punto"], 1.0 if "/" in x["n"] else 0.5):
                v = voto(x, parole(t), True)
                if v and ns == 14: cat[t] = max(cat.get(t, 0), v + 1)
                elif v: S[t] = max(S.get(t, 0), v + 1)
                elif ns == 6 and d <= 0.04 and lettera(x) in "own": S.setdefault(t, 0.5)     # scattata proprio lì, titolo muto
        no = NO.get(x["p"], ())
        F = [t for t in sorted(S, key=lambda t: (-S[t], len(t))) if re.search(r"\.(jpe?g|png)$", t, re.I) and not BRUTTI.search(t.replace("_", " ")) and t.lower().replace("_", " ") not in no]
        K = [t for t in sorted(cat, key=lambda t: (-cat[t], len(t))) if not BRUTTI.search(t.replace("_", " "))]
        cont["luoghi"] += 1; cont["con categoria"] += bool(K); cont["con file"] += bool(F); cont["con qualcosa"] += bool(F or K)
        cont["con voto pieno"] += bool(K or any(S[t] >= 2 for t in F))
        if F or K:
            C.append({"p": x["p"], "n": x["n"], "com": x["com"], "xy": (x["punto"] or [None])[:2] if x["punto"] else None, "files": F[:8 if S and S[F[0]] > 0.5 else 3] if F else [],
                      "voti": [S[t] for t in F[:8]], "cat": ["Category:" + t for t in K[:3]], "no": sorted(no)})
    json.dump(C, open(L / "coda-indice.json", "w"), ensure_ascii=False); print("foto", dict(cont))


def prendi(L, gruppo="0/1"):
    """dove c'è rete libera (officina di GitHub): scarica i candidati di coda-indice.json, con autore e licenza, 50 file per domanda.
    Fino a 6 per luogo, file diversi; scrive meta-indice<g>.json, img/ (168) e grande/ (800) nel formato di integra13.py"""
    import time, requests
    from io import BytesIO
    from PIL import Image
    from actions_commonstesto import API, UA, buona, nome_img, pulisci
    g, n = map(int, gruppo.split("/")); C = json.load(open(L / "coda-indice.json"))[g::n]; S = requests.Session(); S.headers.update(UA)
    for d in ("img", "grande"): (L / d).mkdir(exist_ok=True)

    def get(u, **k):
        for i in range(6):
            try: r = S.get(u, timeout=60, **k)
            except requests.RequestException: time.sleep(5 * i + 3); continue
            if r.status_code == 200: return r
            if r.status_code in (400, 404): return None
            time.sleep(int(r.headers.get("retry-after") or 0) + 4 * (i + 1))
        print("rinuncio:", u[:90], flush=True)
    api = lambda **k: (lambda r: r.json() if r else {})(get(API, params=dict(k, action="query", format="json", formatversion=2, maxlag=5)))
    for x in C:                                             # le categorie: i primi file, in coda ai file col nome giusto
        no = set(x["no"]); x["da"] = {t.replace("_", " "): "indice-file" for t, v in zip(x["files"], x["voti"]) if v > 1}
        for c in x["cat"]:
            for m in api(list="categorymembers", cmtitle=c, cmtype="file", cmlimit=15).get("query", {}).get("categorymembers", []):
                t = m["title"][5:]
                if re.search(r"\.(jpe?g|png)$", t, re.I) and not BRUTTI.search(t) and t.lower() not in no: x["da"].setdefault(t, c[9:])
            time.sleep(0.3)
        for t in x["files"]: x["da"].setdefault(t.replace("_", " "), "indice-largo")
        x["da"] = dict(list(x["da"].items())[:14])
    T = sorted({t for x in C for t in x["da"]}); I = {}
    for i in range(0, len(T), 50):
        q = api(prop="imageinfo", titles="|".join("File:" + t for t in T[i:i + 50]), iiprop="url|size|extmetadata", iiurlwidth=960,
                iiextmetadatafilter="Artist|LicenseShortName").get("query", {})
        for p in q.get("pages", []):
            if p.get("imageinfo"): I[p["title"][5:]] = p["imageinfo"][0]
        time.sleep(0.5)
    M = {}; print("luoghi", len(C), "file", len(T), "con dati", len(I), flush=True)
    for z, x in enumerate(C):
        k = 0
        for t, da in x["da"].items():
            ii = I.get(t)
            if k >= 6 or not ii: continue
            em = ii.get("extmetadata") or {}; lic = pulisci((em.get("LicenseShortName") or {}).get("value"))
            if not buona(t, ii.get("width", 0), lic): continue
            r = get(ii.get("thumburl") or ii["url"]); time.sleep(0.4)
            try: im = Image.open(BytesIO(r.content)).convert("RGB")
            except Exception as e: print("immagine non letta", t, repr(e)[:80]); continue
            k += 1; ch = f"{x['p']}~{k}"; fn = nome_img(ch); w, h = im.size; s2 = min(w, h)
            gr = im.copy(); gr.thumbnail((800, 800), Image.LANCZOS); gr.save(L / "grande" / fn, "WEBP", quality=80, method=6)
            q = im.crop(((w - s2) // 2, (h - s2) // 2, (w - s2) // 2 + s2, (h - s2) // 2 + s2)).resize((168, 168), Image.LANCZOS)
            q.save(L / "img" / fn, "WEBP", quality=72, method=6)
            M[ch] = [fn, pulisci((em.get("Artist") or {}).get("value"))[:120] or "vedi pagina del file", lic, ii.get("descriptionurl", ""),
                     "#%02x%02x%02x" % q.resize((1, 1)).getpixel((0, 0)), t, da, "", ""]
        if z % 20 == 19: print(z + 1, "luoghi", len(M), "foto", flush=True)
    json.dump(M, open(L / f"meta-indice{g}.json", "w"), ensure_ascii=False, separators=(",", ":")); print("foto", len(M))


def centro_gruppo(P, raggio=0.2):
    """il punto più circondato e quanti gli stanno entro il raggio: (lat, lon, quanti, totale)"""
    P = P[:200]; best = max(P, key=lambda a: sum(km(a[0], a[1], b[0], b[1]) <= raggio for b in P))
    g = [b for b in P if km(best[0], best[1], b[0], b[1]) <= raggio]
    return sorted(b[0] for b in g)[len(g) // 2], sorted(b[1] for b in g)[len(g) // 2], len(g), len(P)


def punti(L):
    H = griglia(L); R = {}; cont = collections.Counter(); U = collections.Counter(tuple(r.split("\t", 3)[1:3]) for r in open(L / "geo.tsv"))
    # coordinate «di comodo»: tante foto con lo stesso identico punto (il centro del comune messo a tutte): il 31/12/2026 il Faro
    # della Vittoria e la Spiaggia Rosa finivano in città. Non valgono, e degli scatti contano solo i punti diversi fra loro.
    comodo = lambda a, b: U["%.5f" % a, "%.5f" % b] > 25
    for x in luoghi():
        if lettera(x) in PRECISE or not x["centro"]: continue
        cont["luoghi"] += 1; cat, fil = [], []
        for d, ns, a, b, t in vicini(H, x["centro"], 15):
            w = parole(t); v = voto(x, w, d <= 4 or bool(x["c"]) and all(c in w for c in x["c"]))
            if v >= 2 and not comodo(a, b): (cat if ns == 14 else fil).append((a, b, t))
        fil = list({(round(a, 4), round(b, 4)): (a, b, t) for a, b, t in fil}.values())
        if cat:      # le coordinate di una categoria sono quelle del luogo
            a, b, n, tot = centro_gruppo(cat); R[x["p"]] = [a, b, "categoria", n, tot, cat[0][2]]
        elif fil:    # quelle di un file sono di chi fotografa: servono più scatti d'accordo
            a, b, n, tot = centro_gruppo(fil); R[x["p"]] = [a, b, "scatti", n, tot, fil[0][2]]
        if x["p"] in R: R[x["p"]] += [x["n"], x["com"], lettera(x), round(km(a, b, *x["punto"][:2]), 2) if x["punto"] else None]; cont[R[x["p"]][2]] += 1
    json.dump(R, open(L / "punti-indice.json", "w"), ensure_ascii=False, indent=0); print("punti", dict(cont))


def alto(L):
    """viste dall'alto da fare (luoghi senza niente o con la foto del comune) o da rifare (punto spostato di oltre 100 m rispetto a
    main): coda-alto.json per l'officina «orchestra-alto.yml»; poi integra_aeree.py CARTELLA --rifai L/rifai.json"""
    from actions_aeree import metri
    V = json.loads(subprocess.check_output(["git", "-C", str(RAD), "show", "origin/main:sorgenti/data/coord-luoghi.json"])); C, R = [], []
    for x in luoghi():
        if x["foto"] == "propria" or not x["punto"]: continue
        v = V.get(x["p"]); sposta = not v or km(*x["punto"][:2], *v[:2]) > 0.1
        if x["foto"] == "alto" and not sposta: continue
        z = lettera(x) not in PRECISE
        C.append(dict(p=x["p"], n=x["n"], xy=x["punto"][:2], m=max(metri(x["n"]), 420 if z else 0), **({"zona": 1} if z else {})))
        if x["foto"] == "alto": R.append(x["p"])
    json.dump(C, open(RAD / "sorgenti/orchestra/coda-alto.json", "w"), ensure_ascii=False); json.dump(R, open(L / "rifai.json", "w")); print("viste dall'alto", len(C), "di cui da rifare", len(R))


if __name__ == "__main__":
    lavoro = Path(sys.argv[1]); lavoro.mkdir(parents=True, exist_ok=True)
    if sys.argv[2] == "prendi": prendi(lavoro, *sys.argv[3:]); sys.exit()
    for passo in sys.argv[2:]:
        {"scarica": scarica, "titoli": titoli, "geo": geo, "foto": foto, "punti": punti, "alto": alto}[passo](lavoro)
