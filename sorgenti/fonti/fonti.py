#!/usr/bin/env python3
"""Mappa delle fonti di Places (29/11/2026, Stefano: «come per Events fai una mappa delle fonti affinché sia possibile
fare aggiornamenti incrementali o per differenza senza spendere con officina in modo agevole ed organizzato»).

Le fonti stanno nelle schede (sorgenti/data/spec-*.txt: src=, off=, orari=, biglietti=, hours=, book= e le righe src: dei
comuni; sorgenti/data/places-bologna.js per Bologna). Questo programma le raccoglie, le divide nelle famiglie di
sorgenti/fonti/famiglie.json (scritto a mano) e dice, per ogni pagina, quali schede la usano e per che cosa.
Il flusso «Sentinella delle fonti» (sentinella.py, gratis su GitHub) salva ogni settimana un'impronta di ogni pagina nel
ramo «fonti»: --novita dice quali pagine sono cambiate e quali schede ricontrollare, così l'officina rilegge solo quelle.

Uso:
  python3 sorgenti/fonti/fonti.py                 riepilogo per famiglia e per regione
  python3 sorgenti/fonti/fonti.py --regione lombardia   (oppure --provincia MI, --comune "Milano") dettaglio
  python3 sorgenti/fonti/fonti.py --famiglia mic  le pagine di una famiglia, con le schede
  python3 sorgenti/fonti/fonti.py --scheda milano-mi--palazzo-reale   fonti di una scheda
  python3 sorgenti/fonti/fonti.py --novita [--tutte] [--regione X]   pagine cambiate all'ultima sentinella (prima le
                                                  importanti: orari, prezzi, chiusure) con le schede da ricontrollare
  python3 sorgenti/fonti/fonti.py --url [...]     come --novita ma solo gli indirizzi, uno per riga (per leggi_online.py)
  python3 sorgenti/fonti/fonti.py --officina      pagine che GitHub non legge (bloccate o senza testo), per l'officina
  python3 sorgenti/fonti/fonti.py --scadenze      schede con avviso da ricontrollare (rev=AAAA-MM arrivato)
  python3 sorgenti/fonti/fonti.py --md            riscrive sorgenti/fonti/FONTI.md (la mappa da leggere)
  python3 sorgenti/fonti/fonti.py --controlla     mappa in ordine (famiglie valide, ogni pagina in una famiglia); c'è nelle prove
Le novità si leggono dal ramo «fonti» del repository (git, o da GitHub se il ramo non c'è nella copia locale).
"""
import collections, datetime, glob, hashlib, html, json, os, re, subprocess, sys, urllib.request
from urllib.parse import urlparse

QUI = os.path.dirname(os.path.abspath(__file__))
SORG = os.path.dirname(QUI)
CASA = os.path.dirname(SORG)
D = os.path.join(SORG, "data")
RAW = "https://raw.githubusercontent.com/drdonatistefano-cmyk/achplaces/fonti/"
CAMPI_SPEC = ("off", "orari", "biglietti", "hours", "book")  # oltre a src=


def slugify(s):  # come build.py e eventi_qui.py: dà l'id della scheda
    s = s.lower().replace("'", "-").replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def famiglie():
    F = json.load(open(os.path.join(QUI, "famiglie.json"), encoding="utf-8"))
    for f in F["famiglie"]:
        f["_re"] = [re.compile(x) for x in f["siti"]]
    return F


def famiglia_di(host, F):
    host = (host or "").lower()
    for f in F["famiglie"]:
        if any(r.search(host) for r in f["_re"]):
            return f["id"]
    return "siti-ufficiali"


def regioni():
    try:
        P = json.load(open(os.path.join(D, "province.json"), encoding="utf-8"))
        R = {k: v.get("region", "?") for k, v in P.items()}
    except Exception:
        R = {}
    # 29/11/2026: le province dell'Emilia-Romagna e Siena mancano in province.json
    R.update({x: "emilia-romagna" for x in ("BO", "FC", "FE", "MO", "PC", "PR", "RA", "RE", "RN")})
    R.update({"FI": "toscana", "SI": "toscana"})
    return R


def inventario():
    """Ogni fonte delle schede: lista di dict {url, scheda, nome, comune, prov, campo}. scheda = id della pagina del luogo,
    oppure «comune:<slug>» per le fonti della presentazione del comune. Più rev: {scheda: (AAAA-MM, nome, comune, nota)}."""
    voci, rev = [], {}
    for f in sorted(glob.glob(os.path.join(D, "spec-*.txt"))):
        com = prov = None
        for riga in open(f, encoding="utf-8"):
            if riga.startswith("@ "):
                c = [x.strip() for x in riga[2:].split("|")]
                com, prov = c[0], c[2]
                cslug = slugify(com) + "-" + prov.lower()
            elif riga.startswith("src:") and com:
                p = riga[4:].split("^")
                if len(p) > 1 and p[1].strip().startswith("http"):
                    voci.append(dict(url=p[1].strip(), scheda="comune:" + cslug, nome=com, comune=com, prov=prov, campo="comune"))
            elif riga.startswith("- ") and com:
                c = [x.strip() for x in riga[2:].split("|")]   # come build.py
                pid = cslug + "--" + slugify(c[0])[:40]
                if len(c) <= 8:
                    continue
                for e in c[8].split(" ; "):
                    k, _, v = e.partition("=")
                    k, v = k.strip(), v.strip()
                    if k == "src":
                        p = v.split("^")
                        u = p[1].strip() if len(p) > 1 else ""
                    elif k in CAMPI_SPEC:
                        u = v
                    elif k == "rev":
                        nota = re.search(r"(?:^| ; )note=([^;]*)", c[8])
                        rev[pid] = (v, c[0], com, (nota.group(1).strip() if nota else ""))
                        continue
                    else:
                        continue
                    if u.startswith("http"):
                        voci.append(dict(url=u, scheda=pid, nome=c[0], comune=com, prov=prov, campo=k))
    # 27/12/2026: le pagine da cui abbiamo letto gli orari (viaggio/orari.json): se cambiano, l'orario non si mostra più
    try:
        for k, e in json.load(open(os.path.join(SORG, "viaggio", "orari.json"), encoding="utf-8"))["orari"].items():
            if e.get("f"):
                cs = k.split("--")[0]
                voci.append(dict(url=e["f"], scheda=k, nome=k.split("--")[1].replace("-", " "), comune=cs[:-3], prov=cs[-2:].upper(), campo="orari"))
    except FileNotFoundError:
        pass
    # Bologna: places-bologna.js (oggetti {id:"...",name:"...", ... sources:[[nome,url,liv],...], official:"..."})
    try:
        t = open(os.path.join(D, "places-bologna.js"), encoding="utf-8").read()
        pezzi = re.split(r"\n\{id:", t)
        for pz in pezzi[1:]:
            m = re.match(r'"([^"]+)",name:"([^"]+)"', pz)
            if not m:
                continue
            pid, nome = m.group(1), m.group(2)
            for chiave, u in re.findall(r'(\w+):"(https?://[^"]+)"', pz):
                voci.append(dict(url=u, scheda=pid, nome=nome, comune="Bologna", prov="BO", campo=chiave))
            for u in re.findall(r'\["[^"]*","(https?://[^"]+)"', pz):
                voci.append(dict(url=u, scheda=pid, nome=nome, comune="Bologna", prov="BO", campo="src"))
    except FileNotFoundError:
        pass
    return voci, rev


def per_url(voci):
    U = collections.defaultdict(list)
    for v in voci:
        if v not in U[v["url"]]:
            U[v["url"]].append(v)
    return U


# ---------- impronta di una pagina (la usa sentinella.py) ----------
CHIAVE_PAROLE = re.compile(r"orari|orario|apert|chius|bigliett|ingress|tariff|prezz|€|euro\b|gratuit|gratis|prenot|festiv|"
                           r"restaur|lavori|inagibil|opening|closed|tickets?\b|admission|price|free entry|booking", re.I)
# un giorno della settimana conta solo insieme a un orario («martedì-domenica 9-18», «sabato 10:00»): così i paragrafi
# degli orari scritti senza la parola «orari» si vedono, e una semplice data di un evento no
GIORNO_ORA = re.compile(r"(lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica|monday|tuesday|wednesday|thursday|"
                        r"friday|saturday|sunday).*\b\d{1,2}(?:[.:]\d{2}|\s*[-–]\s*\d{1,2})\b", re.I)


class _Chiave:
    def search(self, b):
        return CHIAVE_PAROLE.search(b) or GIORNO_ORA.search(b)


CHIAVE = _Chiave()
TOGLI = re.compile(r"<(script|style|noscript|svg|template|iframe|nav|footer|header|form|select|button)\b.*?</\1\s*>|<!--.*?-->", re.S | re.I)
BLOCCO = re.compile(r"</?(p|div|li|ul|ol|h[1-6]|tr|td|th|table|section|article|main|aside|br|dd|dt|dl|blockquote)\b[^>]*>", re.I)
VARIABILE = re.compile(r"\b(cookie|©|copyright|newsletter|condividi|share|seguici|follow us|accetta|accept)\b", re.I)


def blocchi(testo_html):
    """Il testo visibile della pagina in blocchi (paragrafi, voci di elenco, righe di tabella), ripuliti e in minuscolo.
    Via script, stili, menu, testata, piè di pagina, moduli e i blocchi tipici che cambiano da soli (cookie, copyright)."""
    t = TOGLI.sub(" ", testo_html)
    t = BLOCCO.sub("\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    out = []
    for b in t.split("\n"):
        b = re.sub(r"\s+", " ", b).strip().lower()
        if len(b) >= 25 and not VARIABILE.search(b):
            out.append(b)
    return out


def h(s, n=12):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:n]


def impronta(testo_html):
    """{t: impronta di tutto il testo, k: impronte dei blocchi su orari/prezzi/chiusure (al massimo 80), n: numero di blocchi}."""
    bl = blocchi(testo_html)
    k = sorted({h(b, 8) for b in bl if CHIAVE.search(b)})[:80]
    return {"t": h("\n".join(bl)), "k": k, "n": len(bl)}


def confronta(prima, dopo):
    """Che cosa è cambiato fra due impronte: None (niente o pagina non letta), «importante» (blocchi su orari, prezzi,
    chiusure), «testo» (solo altro testo), «letta» (prima non era stata letta)."""
    if not dopo or "t" not in dopo:
        return None
    if not prima or "t" not in prima:
        return "letta"
    if prima["t"] == dopo["t"]:
        return None
    if set(prima.get("k", [])) != set(dopo.get("k", [])):
        return "importante"
    return "testo"


# ---------- novità dal ramo «fonti» ----------
def leggi_ramo(nome):
    try:
        r = subprocess.run(["git", "-C", CASA, "show", "origin/fonti:" + nome], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return json.loads(r.stdout)
    except Exception:
        pass
    try:
        with urllib.request.urlopen(RAW + nome, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def novita():
    """Unisce novita-<gruppo>.json del ramo fonti: [{u, tipo, giorno}]; None se il ramo non c'è ancora."""
    subprocess.run(["git", "-C", CASA, "fetch", "-q", "--depth", "1", "origin", "+fonti:refs/remotes/origin/fonti"],
                   capture_output=True, timeout=120)
    tutto, trovato, giro = [], False, set()
    NOVITA_ALTRO.clear()
    for g in range(5):
        n = leggi_ramo(f"novita-{g}.json")
        if n is None:
            continue
        trovato = True
        giro.add(n.get("settimana", "?"))
        tutto += n.get("cambiate", [])
        for k in ("non_lette", "senza_testo", "instabili"):
            NOVITA_ALTRO.setdefault(k, []).extend(n.get(k, []))
    return (tutto, sorted(giro)) if trovato else (None, [])


NOVITA_ALTRO = {}   # pagine che GitHub non ha letto (non_lette) o lette senza testo (senza_testo): restano all'officina


# ---------- stampa ----------
def filtra(voci, a):
    R = regioni()
    if "--regione" in a:
        x = a[a.index("--regione") + 1].lower()
        voci = [v for v in voci if R.get(v["prov"], "?") == x]
    if "--provincia" in a:
        x = a[a.index("--provincia") + 1].upper()
        voci = [v for v in voci if v["prov"] == x]
    if "--comune" in a:
        x = a[a.index("--comune") + 1].lower()
        voci = [v for v in voci if v["comune"].lower() == x]
    return voci


def riepilogo(voci, F, a):
    U = per_url(voci)
    fam = collections.Counter(famiglia_di(urlparse(u).hostname, F) for u in U)
    sch = collections.defaultdict(set)
    for v in voci:
        sch[famiglia_di(urlparse(v["url"]).hostname, F)].add(v["scheda"])
    siti = collections.defaultdict(set)
    for u in U:
        siti[famiglia_di(urlparse(u).hostname, F)].add(urlparse(u).hostname)
    print(f"Fonti di Places: {len(U)} pagine su {len({urlparse(u).hostname for u in U})} siti, "
          f"usate da {len({v['scheda'] for v in voci})} schede e presentazioni dei comuni.\n")
    print(f"{'famiglia':22s} {'pagine':>7s} {'siti':>6s} {'schede':>7s}  lettura")
    for f in F["famiglie"]:
        i = f["id"]
        if fam[i]:
            print(f"{i:22s} {fam[i]:7d} {len(siti[i]):6d} {len(sch[i]):7d}  {f['lettura']}")
    if not any(x in a for x in ("--regione", "--provincia", "--comune")):
        R = regioni()
        pr = collections.Counter()
        for u, vs in U.items():
            for r in {R.get(v["prov"], "?") for v in vs}:
                pr[r] += 1
        print("\nPagine per regione: " + ", ".join(f"{r} {n}" for r, n in sorted(pr.items())))
    print("\nNovità dell'ultima sentinella: --novita  ·  pagine di una famiglia: --famiglia ID  ·  mappa da leggere: FONTI.md")


def stampa_novita(voci, F, a, solo_url=False):
    cam, giro = novita()
    if cam is None:
        print("Nel ramo «fonti» non ci sono ancora risultati della sentinella (primo giro: mercoledì notte, o a mano dal flusso "
              "«Sentinella delle fonti»).")
        return
    U = per_url(voci)
    tutte = "--tutte" in a
    ord_t = {"importante": 0, "testo": 1, "letta": 2}
    righe = []
    for c in cam:
        if c["u"] not in U or (c["tipo"] == "letta" and not tutte) or (c["tipo"] == "testo" and not tutte):
            continue
        vs = U[c["u"]]
        righe.append((ord_t.get(c["tipo"], 3), c, vs))
    righe.sort(key=lambda x: (x[0], -len(x[2]), x[1]["u"]))
    if solo_url:
        for _, c, _ in righe:
            print(c["u"])
        return
    if "--officina" in a:
        for k, nome in (("non_lette", "non lette da GitHub"), ("senza_testo", "senza testo nemmeno col browser"),
                        ("instabili", "cambiano da sole a ogni lettura (contatori, liste del giorno): si guardano solo se serve")):
            us = [u for u in NOVITA_ALTRO.get(k, []) if u in U]
            print(f"\n{nome}: {len(us)}")
            for u in sorted(us, key=lambda u: -len(U[u])):
                print(f"  {len(U[u]):3d} schede  {u}")
        return
    nimp = sum(1 for c in cam if c["tipo"] == "importante")
    print(f"Sentinella {', '.join(giro)}: {len(cam)} pagine cambiate, {nimp} su orari, prezzi o chiusure."
          + ("" if tutte else " Qui solo quelle importanti (tutte: --tutte).")
          + f" Non lette da GitHub: {len(NOVITA_ALTRO.get('non_lette', []))}, senza testo: "
          f"{len(NOVITA_ALTRO.get('senza_testo', []))}, instabili: {len(NOVITA_ALTRO.get('instabili', []))} "
          "(elenchi: --officina).")
    for _, c, vs in righe:
        fam = famiglia_di(urlparse(c["u"]).hostname, F)
        print(f"\n[{c['tipo']}] {c['u']}  ({fam}, {c.get('giorno', '')})")
        for v in vs[:8]:
            print(f"   - {v['nome']} ({v['comune']}, {v['prov']}) · {v['campo']} · scheda {v['scheda']}")
        if len(vs) > 8:
            print(f"   … e altre {len(vs) - 8}")


def stampa_scadenze(rev):
    oggi = datetime.date.today().strftime("%Y-%m")
    sc = sorted((r[0], pid, r) for pid, r in rev.items() if r[0] <= oggi)
    prossime = sum(1 for r in rev.values() if r[0] > oggi)
    print(f"Avvisi da ricontrollare (rev= arrivato, {oggi}): {len(sc)}; in arrivo più avanti: {prossime}.")
    for m, pid, r in sc:
        print(f"  {m}  {r[1]} ({r[2]}) · {pid}" + (f" · {r[3][:90]}" if r[3] else ""))


def md(voci, rev, F):
    U = per_url(voci)
    fam = collections.defaultdict(list)
    for u, vs in U.items():
        fam[famiglia_di(urlparse(u).hostname, F)].append((u, vs))
    oggi = datetime.date.today()
    L = ["# Mappa delle fonti di Places", "",
         f"Scritta da `python3 sorgenti/fonti/fonti.py --md` il {oggi.strftime('%d/%m/%Y')}: non si corregge a mano. "
         "Le famiglie e i flussi stanno in `sorgenti/fonti/famiglie.json`; le pagine nelle schede (`sorgenti/data/spec-*.txt`, "
         "`places-bologna.js`).", "",
         "## Come si aggiorna, senza spendere", "",
         "1. **Mercoledì notte** il flusso «Sentinella delle fonti» (GitHub, gratis: il repository è pubblico) legge ogni pagina "
         "delle famiglie «sentinella» e ne salva l'impronta nel ramo `fonti`.",
         "2. `python3 sorgenti/fonti/fonti.py --novita` dice quali pagine sono cambiate **su orari, prezzi o chiusure** e "
         "quali schede le usano (`--tutte` anche gli altri cambiamenti di testo).",
         "3. Si rileggono **solo quelle pagine** (WebFetch, o `strumenti/leggi_online.py` dell'officina con `--url`) e si "
         "corregge la riga della scheda in `spec-*.txt`, su un ramo `claude/…` con anteprima.",
         "4. Le pagine che GitHub non raggiunge (famiglie «officina», siti che bloccano i server) si rileggono solo quando "
         "una scheda lo chiede: avviso in scadenza (`--scadenze`), segnalazione, giro mirato su una regione (`--regione`).",
         "5. I dati in blocco si confrontano per differenza con i loro flussi (tabella «Flussi» qui sotto).", "",
         "## Famiglie", "",
         "| Famiglia | Pagine | Siti | Schede | Lettura | Note |", "|---|---:|---:|---:|---|---|"]
    for f in F["famiglie"]:
        ps = fam.get(f["id"], [])
        if not ps:
            continue
        L.append(f"| {f['nome']} (`{f['id']}`) | {len(ps)} | {len({urlparse(u).hostname for u, _ in ps})} | "
                 f"{len({v['scheda'] for _, vs in ps for v in vs})} | {f['lettura']} | {f.get('note', '')} |")
    L += ["", "## Flussi che aggiornano per differenza", "", "| Flusso | File | Quando | Che cosa | Differenza |", "|---|---|---|---|---|"]
    for x in F["flussi"]:
        L.append(f"| {x['nome']} | `{x['file']}` | {x['quando']} | {x['che_cosa']} | {x['differenza']} |")
    L += ["", "## Siti più usati per famiglia", ""]
    for f in F["famiglie"]:
        ps = fam.get(f["id"], [])
        if not ps:
            continue
        c = collections.Counter(urlparse(u).hostname for u, _ in ps)
        L.append(f"- **{f['nome']}**: " + ", ".join(f"{s} ({n})" for s, n in c.most_common(12))
                 + (f", e altri {len(c) - 12} siti" if len(c) > 12 else ""))
    oggi_m = oggi.strftime("%Y-%m")
    sc = sum(1 for r in rev.values() if r[0] <= oggi_m)
    L += ["", "## Avvisi con data di revisione", "",
          f"{len(rev)} schede hanno un avviso con `rev=AAAA-MM`; {sc} sono già da ricontrollare. Elenco: `--scadenze`.", ""]
    open(os.path.join(QUI, "FONTI.md"), "w", encoding="utf-8").write("\n".join(L))
    print("scritto sorgenti/fonti/FONTI.md")


def controlla(voci, F):
    male = []
    ids = [f["id"] for f in F["famiglie"]]
    if len(ids) != len(set(ids)):
        male.append("famiglie con lo stesso id")
    if ids[-1] != "siti-ufficiali":
        male.append("l'ultima famiglia deve essere «siti-ufficiali» (raccoglie il resto)")
    for f in F["famiglie"]:
        for k in ("id", "nome", "tipo", "siti", "lettura"):
            if k not in f:
                male.append(f"famiglia {f.get('id')}: manca «{k}»")
        if f.get("lettura") not in ("sentinella", "officina", "esclusa"):
            male.append(f"famiglia {f.get('id')}: lettura «{f.get('lettura')}» non valida")
    for x in F.get("flussi", []):
        for p in x["file"].split(", "):
            p = p if "/" in p else ".github/workflows/" + p
            if not os.path.exists(os.path.join(CASA, p)):
                male.append(f"flusso «{x['nome']}»: il file {p} non c'è")
    U = per_url(voci)
    if len(U) < 10000:
        male.append(f"troppo poche pagine fonte: {len(U)} (le schede non sono state lette bene?)")
    senza = [u for u in U if not urlparse(u).hostname]
    if senza:
        male.append(f"{len(senza)} fonti senza sito, per esempio {senza[0]}")
    return male


def main():
    a = sys.argv[1:]
    F = famiglie()
    voci, rev = inventario()
    if "--controlla" in a:
        m = controlla(voci, F)
        print(f"mappa delle fonti: {len(per_url(voci))} pagine, {len(m)} problemi")
        for x in m:
            print("  -", x)
        sys.exit(1 if m else 0)
    if "--md" in a:
        return md(voci, rev, F)
    if "--scadenze" in a:
        return stampa_scadenze(rev)
    voci = filtra(voci, a)
    if "--scheda" in a:
        x = a[a.index("--scheda") + 1]
        for v in voci:
            if v["scheda"] == x:
                print(f"{v['campo']:10s} {famiglia_di(urlparse(v['url']).hostname, F):18s} {v['url']}")
        return
    if "--famiglia" in a:
        x = a[a.index("--famiglia") + 1]
        U = per_url(voci)
        for u, vs in sorted(U.items(), key=lambda kv: -len(kv[1])):
            if famiglia_di(urlparse(u).hostname, F) == x:
                print(f"{len(vs):4d} schede  {u}")
        return
    if "--novita" in a or "--url" in a or "--officina" in a:
        return stampa_novita(voci, F, a, solo_url="--url" in a)
    riepilogo(voci, F, a)


if __name__ == "__main__":
    main()
