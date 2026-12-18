#!/usr/bin/env python3
"""Cerca mappa per Places (9/12/2026, Stefano 20:46 e 21:02: «tutti i luoghi sulla mappa … crea uno strumento per cercare
agevolmente sulla mappa»; deroga alla REGOLA 1: indirizzo e punto di un luogo sono del luogo, nella fonte solo l'indirizzo).

Lo stesso strumento di Events (eventi-bologna/scripts/cerca_mappa.py): per i luoghi ancora senza punto preciso (né «o», «w»,
«n», «v») apre la ricerca della mappa in un browser vero, con calma, e legge nome, indirizzo e punto. Tiene il punto solo se il
nome è lo stesso (stesso() di overture_luoghi.py, le regole severe dei punti di Places) e il punto è dentro il raggio del comune.

Uscita: sorgenti/data/punti-cercati.json (anche i «visto ma scartato», per rivederli senza rete) e coord-luoghi.json con la
lettera «m». Uso: python3 sorgenti/cerca_mappa.py [--minuti M] [--max N]
"""
import datetime, json, re, sys, time, urllib.parse
from pathlib import Path

QUI = Path(__file__).resolve().parent
DATI = QUI / "data"
sys.path.insert(0, str(QUI))
import overture_luoghi as O

OUT = DATI / "punti-cercati.json"
RE_PUNTO = re.compile(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)")


def leggi_scheda(pg):
    m = RE_PUNTO.search(pg.url)
    if not m or "/place/" not in pg.url:
        return None
    try:
        nome = pg.locator("h1").first.inner_text(timeout=3000).strip()
    except Exception:  # noqa: BLE001
        nome = ""
    try:
        b = pg.locator('button[data-item-id="address"]').first
        ind = re.sub(r"^(Indirizzo|Address)\s*:\s*", "", (b.get_attribute("aria-label", timeout=3000) or "").strip())
    except Exception:  # noqa: BLE001
        ind = ""
    if nome.lower() in ("risultati", "results"):
        return None
    return {"lat": round(float(m.group(1)), 6), "lon": round(float(m.group(2)), 6), "nome": nome, "indirizzo": ind}


def cerca(pg, nome, comune):
    pg.goto("https://www.google.com/maps/search/" + urllib.parse.quote(f"{nome}, {comune}" if comune else nome) + "?hl=it", timeout=45000)
    for testo in ("Rifiuta tutto", "Reject all", "Accetta tutto", "Accept all"):
        try:
            b = pg.get_by_role("button", name=testo)
            if b.count():
                b.first.click(timeout=3000)
                pg.wait_for_timeout(1500)
                break
        except Exception:  # noqa: BLE001
            pass
    for _ in range(12):
        pg.wait_for_timeout(700)
        if RE_PUNTO.search(pg.url):
            break
    r = leggi_scheda(pg)
    if r:
        return r
    try:
        a = pg.locator('a[href*="/maps/place/"]').first
        if a.count():
            a.click(timeout=5000)
            for _ in range(14):
                pg.wait_for_timeout(700)
                r = leggi_scheda(pg)
                if r:
                    return r
    except Exception:  # noqa: BLE001
        pass
    return None


def accorciati(nome):
    """10/12/2026: nomi più corti per un secondo tentativo: «Chiesa e chiostro di San Francesco» → «Chiesa di San Francesco»,
    «Torre e palazzo Scuderini Rossi» → «Torre Scuderini Rossi» e «Palazzo Scuderini Rossi», «X (Y)» → «X», «X - Y» → «X»."""
    out = []
    base = re.split(r"\s*[(,]|\s+[-–—]\s+", nome)[0].strip()
    if base and base != nome: out.append(base)
    m = re.match(r"(?i)^(\w+) e (?:(?:il|la|lo|i|le|gli) )?(\w+)\s+(.*)$", base)
    if m:
        out += [f"{m.group(1)} {m.group(3)}", m.group(2).capitalize() + " " + m.group(3)]
    return [x for x in dict.fromkeys(out) if len(x) > 4 and x != nome]


def giusto(p, r):
    if not r or O.km((r["lat"], r["lon"]), p["c"]) > p["r"]:
        return False
    return any(O.stesso(v, r["nome"], p["com"]) or O.stesso(v, re.split(r"\s+[|–—-]\s+|\s*·\s*", r["nome"])[0], p["com"])
               for v in O.varianti(p["nome"]))


def giusto_ind(p, r):
    """18/12/2026 (Stefano 14:57 «usa Google Maps per il punto preciso… ci sono gli indirizzi»): per i luoghi ancora senza
    punto si cerca l'INDIRIZZO della scheda (fonte ufficiale): basta che la mappa dia un punto dentro il raggio del comune e che
    il suo indirizzo abbia la via o la piazza della scheda (o il comune). Lettera «i»: punto dell'indirizzo, non del luogo."""
    if not r or O.km((r["lat"], r["lon"]), p["c"]) > p["r"]:
        return False
    via = re.match(r"(?i)\s*((?:via|viale|piazza|piazzale|largo|corso|vicolo|contrada|località|loc\.|strada|frazione|salita|vico|lungomare|piazzetta)\s+[^,\d(]+)", p["ind"])
    testo = (r.get("indirizzo", "") + " " + r.get("nome", "")).lower()
    if via and O.norm(via.group(1)).split()[-1] in O.norm(testo).split():
        return True
    return O.norm(p["com"]) in O.norm(testo)


def unisci():
    """10/12/2026: le parti del giro (punti-cercati-p<K>.json, una per lavoro in parallelo) entrano in punti-cercati.json
    e i punti trovati in coord-luoghi.json con la lettera «m». Vince il risultato più recente."""
    fatti = json.loads(OUT.read_text()) if OUT.exists() else {}
    co = json.loads((DATI / "coord-luoghi.json").read_text())
    n = t = 0
    for f in sorted(DATI.glob("punti-cercati-p*.json")):
        for pid, r in json.loads(f.read_text()).items():
            if pid in fatti and fatti[pid].get("quando", "") > r.get("quando", ""):
                continue
            fatti[pid] = r; n += 1
            if r.get("lat"):
                co[pid] = [round(r["lat"], 5), round(r["lon"], 5), r.get("lettera", "m")]; t += 1
    OUT.write_text(json.dumps(dict(sorted(fatti.items())), ensure_ascii=False, indent=0))
    (DATI / "coord-luoghi.json").write_text(json.dumps(dict(sorted(co.items())), ensure_ascii=False, separators=(",", ":")))
    print(f"unione delle parti: {n} risultati, {t} punti trovati")


def main(argv):
    # 10/12/2026: l'unione gira su una macchina senza Playwright (il lavoro «unisci» era fallito per l'import)
    if "--unisci" in argv:
        return unisci()
    from playwright.sync_api import sync_playwright
    parte = argv[argv.index("--parte") + 1] if "--parte" in argv else ""   # «K/M»: solo i luoghi con indice % M == K
    minuti = float(argv[argv.index("--minuti") + 1]) if "--minuti" in argv else 100
    mx = int(argv[argv.index("--max") + 1]) if "--max" in argv else 10 ** 6
    fatti = json.loads(OUT.read_text()) if OUT.exists() else {}
    co = json.loads((DATI / "coord-luoghi.json").read_text())
    oggi = datetime.date.today()
    lista = []
    indir = "--indirizzi" in argv   # 18/12/2026: giro degli indirizzi (cerca-mappa-indirizzi.json)
    for p in (json.loads((DATI / "cerca-mappa-indirizzi.json").read_text()) if indir else O.da_fare()):
        if indir:
            if not (fatti.get(p["pid"]) or {}).get("lat"): lista.append(p)
            continue
        f = fatti.get(p["pid"])
        # 10/12/2026: con --riprova si rifanno i luoghi senza punto anche se provati da poco (coi nomi accorciati)
        if f and (f.get("lat") or "--riprova" not in argv) and (oggi - datetime.date.fromisoformat(f["quando"])).days < 30:
            continue
        lista.append(p)
    if parte:
        k, m = (int(x) for x in parte.split("/"))
        lista = [p for i, p in enumerate(lista) if i % m == k]
    lista = lista[:mx]
    print("da cercare:", len(lista), flush=True)
    out_p = DATI / f"punti-cercati-p{parte.split('/')[0]}.json" if parte else None
    miei = {}
    t0, si, no = time.time(), 0, 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_context(locale="it-IT", viewport={"width": 1280, "height": 900}).new_page()
        for n, p in enumerate(lista):
            if time.time() - t0 > minuti * 60:
                print("tempo finito", flush=True)
                break
            if indir:
                try:
                    r = cerca(pg, p["ind"], "")
                except Exception as ex:  # noqa: BLE001
                    r = None
                if giusto_ind(p, r):
                    r = {**r, "lettera": "i", "via": "indirizzo"}
                    fatti[p["pid"]] = miei[p["pid"]] = {**r, "quando": oggi.isoformat()}
                    co[p["pid"]] = [round(r["lat"], 5), round(r["lon"], 5), "i"]; si += 1
                else:
                    no += 1
                if out_p and n % 25 == 24:
                    out_p.write_text(json.dumps(dict(sorted(miei.items())), ensure_ascii=False, indent=0))
                    print(f"{n + 1}/{len(lista)}: {si} trovati, {no} no", flush=True)
                time.sleep(2.5)
                continue
            try:
                r = cerca(pg, p["nome"], p["com"])
            except Exception as ex:  # noqa: BLE001
                print("errore", p["pid"], str(ex)[:80], flush=True)
                r = None
            if not giusto(p, r):   # 10/12/2026: secondo tentativo coi nomi accorciati («Chiesa e chiostro di X» → «Chiesa di X»)
                for v in accorciati(p["nome"])[:2]:
                    try:
                        r2 = cerca(pg, v, p["com"])
                    except Exception:  # noqa: BLE001
                        r2 = None
                    if giusto(p, r2):
                        r = r2
                        break
                    time.sleep(1.5)
            if giusto(p, r):
                fatti[p["pid"]] = miei[p["pid"]] = {**r, "quando": oggi.isoformat()}
                co[p["pid"]] = [round(r["lat"], 5), round(r["lon"], 5), "m"]
                si += 1
            else:
                fatti[p["pid"]] = miei[p["pid"]] = {"quando": oggi.isoformat(), "visto": (r or {}).get("nome", ""),
                                   "scartato": [r["lat"], r["lon"], r.get("indirizzo", "")] if r else None}
                no += 1
            if out_p and n % 25 == 24:   # in parallelo ogni parte scrive solo il suo file (niente conflitti)
                out_p.write_text(json.dumps(dict(sorted(miei.items())), ensure_ascii=False, indent=0))
                print(f"{n + 1}/{len(lista)}: {si} trovati, {no} no", flush=True)
            elif n % 25 == 24:
                OUT.write_text(json.dumps(dict(sorted(fatti.items())), ensure_ascii=False, indent=0))
                (DATI / "coord-luoghi.json").write_text(json.dumps(dict(sorted(co.items())), ensure_ascii=False, separators=(",", ":")))
                print(f"{n + 1}/{len(lista)}: {si} trovati, {no} no", flush=True)
            time.sleep(2.5)
        b.close()
    if out_p:
        out_p.write_text(json.dumps(dict(sorted(miei.items())), ensure_ascii=False, indent=0))
        print(f"fine della parte {parte}: {si} trovati, {no} non trovati o diversi", flush=True)
        return
    OUT.write_text(json.dumps(dict(sorted(fatti.items())), ensure_ascii=False, indent=0))
    (DATI / "coord-luoghi.json").write_text(json.dumps(dict(sorted(co.items())), ensure_ascii=False, separators=(",", ":")))
    print(f"fine: {si} trovati, {no} non trovati o diversi", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
