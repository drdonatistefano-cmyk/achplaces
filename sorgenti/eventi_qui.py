#!/usr/bin/env python3
"""«Eventi qui» (29/11/2026, Stefano: «su Places un bottone dentro la scheda che riconduca direttamente agli eventi
presenti per quel luogo»).

Legge i dati pubblici di Achs Events (spettacoli e mostre di tutte le città), trova per ogni luogo di Events la scheda
di Places che gli corrisponde e scrive /eventi-qui.json nella radice del sito:
    {"<id della scheda>": [["<cartella città>", "<nome del luogo in Events>", <mostre>, <spettacoli>], ...], ...}
Contano solo gli eventi in corso o futuri (fine >= oggi). La pagina di Places legge questo file all'avvio e, se la scheda
aperta ci compare, mostra il pulsante «Eventi qui» che apre Events già filtrato su quel luogo
(https://achevents.com/<città>/?luogo=<nome>&modo=m|s).

Come si abbina un luogo di Events a una scheda:
  1. data/eventi-luoghi.json, scritto a mano: "Comune|Luogo di Events": ["id", ...] (lista vuota = non ha una scheda);
  2. altrimenti da solo, nello stesso comune: nome uguale (senza accenti, maiuscole, punteggiatura) oppure uno dei due nomi
     è l'inizio dell'altro seguito da « e », « – », « - », « (» o «,» (es. «MAMbo» → «MAMbo e Museo Morandi»).
I luoghi di Events senza scheda finiscono in fondo alla stampa, così si vede che cosa manca.

Uso: python3 sorgenti/eventi_qui.py [--events CARTELLA] [--oggi AAAA-MM-GG] [--prova]
  --events  cartella di una copia di eventi-bologna; senza, i file si leggono da GitHub (repository pubblico).
  --prova   stampa soltanto, non scrive eventi-qui.json né link-da-fare.json.
Scrive anche /link-da-fare.json: i luoghi di Events con mostre e senza scheda, che la chat Places vede all'avvio
(strumenti/avvio.py di ristoranti-archivio) finché non li sistema.
"""
import json, os, re, sys, glob, unicodedata, urllib.request, datetime

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)
D = os.path.join(QUI, "data")
RAW = "https://raw.githubusercontent.com/drdonatistefano-cmyk/eventi-bologna/main/"
CITTA = ["", "milano", "ferrara", "firenze", "modena", "ravenna", "forli-cesena"]  # riserva, se l'elenco di Events non si legge
# 9/12/2026 (Stefano: «quando si va su luoghi di Places che hanno eventi compaia regolarmente per tutte le province …
# fondamentali le visite guidate»): l'elenco fisso delle prime 7 città lasciava fuori Roma, Napoli, Torino, Palermo e le
# altre; ora le città vengono da dati/citta_pubbliche.json di Events (le accese). E non solo mostre e spettacoli: anche
# visite guidate, incontri e serate. Voce: [cartella, luogo, mostre, altri appuntamenti, sezione principale degli altri].
SEZIONI = [("eventi.js", "eventi", "s"), ("visite.js", "visite", "v"), ("incontri.js", "incontri", "i"), ("serate.js", "serate", "k")]


def citta_events():
    try:
        if arg("--events"):
            c = json.load(open(os.path.join(arg("--events"), "dati", "citta_pubbliche.json"), encoding="utf-8"))["citta"]
        else:
            with urllib.request.urlopen(RAW + "dati/citta_pubbliche.json", timeout=60) as r:
                c = json.loads(r.read().decode("utf-8"))["citta"]
        out = [v[1] for v in c.values()]
        if "" in out and len(out) >= len(CITTA):
            return out
    except Exception as e:
        print(f"  (elenco delle città di Events non letto: {e}; uso le {len(CITTA)} di riserva)")
    return CITTA


def arg(nome, val=None):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else val


def slugify(s):  # come build.py
    s = s.lower().replace("'", "-").replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def n(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("’", "'"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def leggi_js(testo):
    i = testo.index("=")
    return json.loads(testo[i + 1:].rstrip().rstrip(";"))


def carica(cartella, nome):
    rel = (cartella + "/" if cartella else "") + nome
    try:
        if arg("--events"):
            p = os.path.join(arg("--events"), rel)
            if not os.path.exists(p):
                return {}
            return leggi_js(open(p, encoding="utf-8").read())
        with urllib.request.urlopen(RAW + rel, timeout=60) as r:
            return leggi_js(r.read().decode("utf-8"))
    except Exception as e:
        print(f"  (non letto {rel}: {e})")
        return {}


def schede():
    """Indice per comune: {comune normalizzato: [(id, nomi normalizzati)]}."""
    idx = {}
    for f in glob.glob(os.path.join(D, "spec-*.txt")):
        com = prov = None
        for l in open(f, encoding="utf-8"):
            if l.startswith("@ "):
                c = [x.strip() for x in l[2:].split("|")]
                com, prov = c[0], c[2]
            elif l.startswith("- ") and com:
                c = [x.strip() for x in l[2:].split(" | ")]
                ex = c[8] if len(c) > 8 else ""
                alt = re.search(r"(?:^| ; )nome=([^;]+)", ex)
                pid = slugify(com) + "-" + prov.lower() + "--" + slugify(c[0])[:40]
                idx.setdefault(n(com), []).append((pid, {n(c[0])} | ({n(alt.group(1))} if alt else set())))
    t = open(os.path.join(D, "places-bologna.js"), encoding="utf-8").read()
    for m in re.finditer(r'\{id:"([^"]+)",name:"([^"]+)"', t):
        idx.setdefault("bologna", []).append((m.group(1), {n(m.group(2))}))
    return idx


SEP = (" e ", " ", "  ")

# 9/12/2026: Events scrive il comune col nome ufficiale ISTAT, Places a volte col nome d'uso: senza questo elenco
# i luoghi di Reggio Emilia (Chiostri di San Pietro, Palazzo dei Musei…) non trovavano la loro scheda.
COMUNI_UGUALI = {"reggio nell emilia": "reggio emilia"}


def com_places(com):
    k = n(com)
    return COMUNI_UGUALI.get(k, k)


def auto(luogo, cand):
    v = n(luogo)
    if len(v) < 4:
        return []
    uguali = [pid for pid, nomi in cand if v in nomi]
    if uguali:
        return uguali
    out = []
    for pid, nomi in cand:
        for x in nomi:
            corto, lungo = (v, x) if len(v) <= len(x) else (x, v)
            if len(corto) >= 6 and lungo.startswith(corto + " ") and corto.count(" ") >= 0:
                # «palazzo» da solo non basta: il pezzo corto deve avere almeno una parola oltre a quelle generiche
                if set(corto.split()) - GENERICHE:
                    out.append(pid)
                    break
    return out if len(out) == 1 else []


GENERICHE = set("palazzo museo musei chiesa teatro galleria spazio sala casa villa piazza centro biblioteca castello parco "
                "torre fondazione civico comunale nazionale di del della dei delle e la il lo le".split())


def main():
    oggi = arg("--oggi") or datetime.date.today().isoformat()
    mano = json.load(open(os.path.join(D, "eventi-luoghi.json"), encoding="utf-8"))
    mano = {k: v for k, v in mano.items() if not k.startswith("_")}
    idx = schede()
    tutti = {pid for v in idx.values() for pid, _ in v}
    for k, v in mano.items():
        for pid in v:
            if pid not in tutti:
                raise SystemExit(f"FERMO: in eventi-luoghi.json «{k}» punta a una scheda che non c'è: {pid}")
    conta = {}  # (cartella, comune, luogo) -> [mostre, altri, {sezione: numero}]
    for cart in citta_events():
        for m in carica(cart, "mostre.js").get("mostre", []):
            if (m.get("fine") or "") >= oggi and m.get("sede"):
                conta.setdefault((cart, m.get("citta") or "", m["sede"].strip()), [0, 0, {}])[0] += 1
        for nome, lista, sz in SEZIONI:
            for e in carica(cart, nome).get(lista, []):
                if (e.get("fino") or e.get("data") or "") >= oggi and e.get("luogo"):
                    c = conta.setdefault((cart, e.get("citta") or "", e["luogo"].strip()), [0, 0, {}])
                    c[1] += 1; c[2][sz] = c[2].get(sz, 0) + 1
    out, senza = {}, []
    for (cart, com, luogo), (nm, ns, per) in sorted(conta.items()):
        chiave = f"{com}|{luogo}"
        if chiave in mano:
            ids = mano[chiave]
            if not ids:
                continue  # luogo senza scheda per scelta (eventi-luoghi.json)
        else:
            ids = auto(luogo, idx.get(com_places(com), []))
        if not ids:
            senza.append((cart or "bologna", com, luogo, nm, ns))
            continue
        for pid in ids:
            v = [cart, luogo, nm, ns]
            if ns: v.append(max(per, key=lambda k: (per[k], k == "s")))   # la sezione con più appuntamenti (a parità, spettacoli)
            out.setdefault(pid, []).append(v)
    print(f"eventi qui: {sum(1 for _ in conta)} luoghi di Events con eventi da oggi ({oggi}); {len(out)} schede di Places con il pulsante")
    mostre_senza = [s for s in senza if s[3]]
    print(f"  luoghi con mostre senza scheda: {len(mostre_senza)}")
    for s in mostre_senza:
        print("   M", s)
    if "--tutti" in sys.argv:
        for s in senza:
            if not s[3]:
                print("   S", s)
    if "--prova" not in sys.argv:
        f = os.path.join(CASA, "eventi-qui.json")
        open(f, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        print("scritto", os.path.relpath(f, CASA), os.path.getsize(f), "byte")
        scrivi_da_fare(senza, oggi)


DA_FARE = os.path.join(CASA, "link-da-fare.json")


def voci_da_fare(senza, prima, oggi):
    """29/11/2026 (Stefano: «un meccanismo che possa aggiornare Places quando entrano nuove location in Events … vale
    per tutti i link incrociati tra i siti»). Ogni luogo di Events con mostre in corso o future e senza scheda su Places
    diventa una voce «da fare» per la chat Places; «dal» resta la data in cui la voce è comparsa la prima volta.
    I luoghi con soli spettacoli (teatri, locali) non entrano: sono tanti e si decidono a parte.
    Formato comune a tutti i link incrociati (coordinamento/REGOLE.md, «Link incrociati tra i siti»)."""
    dal = {v["chiave"]: v.get("dal", oggi) for v in prima if v.get("link") == "events-places"}
    voci = []
    for cart, com, luogo, nm, ns in senza:
        if not nm:
            continue
        chiave = f"{com}|{luogo}"
        voci.append({"link": "events-places", "chat": "places", "cosa": "luogo di Events senza scheda su Places",
                     "chiave": chiave, "dettaglio": f"{nm} mostra/e" + (f", {ns} spettacolo/i" if ns else ""),
                     "dal": dal.get(chiave, oggi),
                     "vedi": "https://achevents.com/" + ("" if cart == "bologna" else cart + "/") + "?luogo="
                             + urllib.request.quote(luogo) + "&modo=m",
                     "come": "creare la scheda (fonti ufficiali) oppure scrivere il luogo in sorgenti/data/eventi-luoghi.json "
                             "(id della scheda, o lista vuota se non è un luogo da Places)"})
    return voci


def scrivi_da_fare(senza, oggi):
    try:
        prima = json.load(open(DA_FARE, encoding="utf-8")).get("voci", [])
    except Exception:
        prima = []
    altre = [v for v in prima if v.get("link") != "events-places"]   # le voci degli altri link restano come sono
    voci = altre + voci_da_fare(senza, prima, oggi)
    open(DA_FARE, "w", encoding="utf-8").write(json.dumps({"voci": voci}, ensure_ascii=False, indent=1) + "\n")
    print("scritto link-da-fare.json:", len(voci), "voci")


if __name__ == "__main__":
    main()
