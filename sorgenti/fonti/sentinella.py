#!/usr/bin/env python3
"""Sentinella delle fonti di Places (29/11/2026, Stefano: aggiornamenti «incrementali o per differenza senza spendere con
officina»). Gira su GitHub Actions (repository pubblico: minuti gratuiti), flusso .github/workflows/sentinella-fonti.yml,
il mercoledì notte, in 5 lavori: ogni sito sta in un solo lavoro, come nel controllo dei link.

Per ogni pagina fonte delle famiglie «sentinella» e «officina» (sorgenti/fonti/famiglie.json) legge il testo e ne salva
l'impronta (sorgenti/fonti/fonti.py, impronta()): tutto il testo e, a parte, i paragrafi su orari, prezzi e chiusure.
Confronta con l'impronta della settimana prima e scrive nel ramo «fonti» (cartella out/ del flusso):
  impronte-<gruppo>.json  {url: {t, k, n, c: codice HTTP, v: giorno dell'ultima lettura, d: giorno dell'ultimo cambiamento}}
  novita-<gruppo>.json    {settimana, giorno, cambiate: [{u, tipo, giorno}], non_lette: [url, ...]}
tipo: «importante» (cambiati i paragrafi su orari, prezzi, chiusure) o «testo» (altro testo); la prima lettura di una
pagina non è una novità e si conta soltanto.
Una pagina che non si legge tiene la sua impronta vecchia e finisce in «non_lette» (si rilegge dall'officina se serve).
Non scrive mai nelle schede: le novità si guardano con  python3 sorgenti/fonti/fonti.py --novita.

Uso nel flusso:  python3 sorgenti/fonti/sentinella.py <gruppo 0-4> [--max N]
Prova senza rete:  sorgenti/prova_fonti.py (usa le funzioni con pagine finte).
"""
import collections, datetime, json, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import fonti as FO  # noqa: E402

GRUPPI = 5
UA = {"User-Agent": "Mozilla/5.0 (compatible; AchsPlacesGuide-sentinella/1.0; +https://achplaces.com)",
      "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.5", "Accept-Language": "it,en;q=0.5"}
MAX_BYTE = 3_000_000
PAUSA_SITO = 1.0          # secondi fra due pagine dello stesso sito (gentilezza verso i siti pubblici)
ERR_SITO = ("ConnectTimeout", "ConnectionError", "SSLError", "ReadTimeout")


def pagine_da_leggere():
    F = FO.famiglie()
    voci, _ = FO.inventario()
    U = FO.per_url(voci)
    lett = {f["id"]: f["lettura"] for f in F["famiglie"]}
    return sorted(u for u in U if lett.get(FO.famiglia_di(urlparse(u).hostname, F)) in ("sentinella", "officina"))


def dividi(urls, g, n=GRUPPI):
    """Ogni sito in un solo gruppo: siti dal più grande al più piccolo, ognuno al gruppo meno carico (stabile)."""
    per = collections.Counter(urlparse(u).hostname or "" for u in urls)
    carico, gruppo = [0] * n, {}
    for h, k in sorted(per.items(), key=lambda x: (-x[1], x[0])):
        i = carico.index(min(carico)); gruppo[h] = i; carico[i] += k
    return [u for u in urls if gruppo[urlparse(u).hostname or ""] == g]


def impronta_risposta(contenuto, tipo):
    """Impronta da un contenuto scaricato (byte). Un PDF (orari, tariffe) si confronta per intero: ogni cambiamento conta."""
    if "pdf" in (tipo or "").lower() or contenuto[:5] == b"%PDF-":
        t = FO.h(contenuto.decode("latin-1"))
        return {"t": t, "k": [t[:8]], "n": 1}
    for cod in ("utf-8", "latin-1"):
        try:
            testo = contenuto.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    return FO.impronta(testo)


def aggiorna(prima, letto, oggi):
    """Unisce l'impronta della settimana prima con la lettura di oggi. letto = None (non letta) o {t,k,n,c}.
    Restituisce (voce nuova, tipo del cambiamento o None)."""
    if letto is None or letto.get("t") is None:
        voce = dict(prima or {})
        if letto is not None:
            voce["c"] = letto.get("c", 0)
        return voce, None
    tipo = FO.confronta(prima, letto)
    voce = {"t": letto["t"], "k": letto["k"], "n": letto["n"], "c": letto.get("c", 200), "v": oggi,
            "d": oggi if tipo else (prima or {}).get("d", oggi)}
    return voce, tipo


def main():
    g = int(sys.argv[1])
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
    import requests, urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    oggi = datetime.date.today().isoformat()
    settimana = "%d-W%02d" % datetime.date.today().isocalendar()[:2]
    os.makedirs("out", exist_ok=True)
    FI, FN = f"out/impronte-{g}.json", f"out/novita-{g}.json"
    vecchie = json.load(open(FI)) if os.path.exists(FI) else {}
    nov = json.load(open(FN)) if os.path.exists(FN) else {}
    if nov.get("settimana") != settimana:  # giro nuovo: le novità della settimana prima si ripartono da zero
        nov = {"settimana": settimana, "giorno": oggi, "cambiate": [], "non_lette": []}
    fatti = {c["u"] for c in nov["cambiate"]} | set(nov["non_lette"]) | {u for u, v in vecchie.items() if v.get("v", "")[:10] >= nov["giorno"]}
    mie = dividi(pagine_da_leggere(), g)
    lav = [u for u in mie if u not in fatti][: mx]
    print(f"gruppo {g}: {len(mie)} pagine, da leggere {len(lav)}", flush=True)
    blocchi, ultimo, falliti, bloccati = collections.defaultdict(threading.Lock), {}, collections.Counter(), set()

    def leggi(u):
        host = urlparse(u).hostname or ""
        with blocchi[host]:
            if host in bloccati:
                return u, None
            attesa = PAUSA_SITO - (time.time() - ultimo.get(host, 0))
            if attesa > 0:
                time.sleep(attesa)
            try:
                for verifica in (True, False):
                    try:
                        r = requests.get(u, headers=UA, timeout=20, allow_redirects=True, stream=True, verify=verifica)
                        break
                    except requests.exceptions.SSLError:
                        if not verifica:
                            raise
                c = r.status_code
                if c >= 400:
                    r.close(); falliti[host] = 0
                    return u, {"t": None, "c": c}
                dati = r.raw.read(MAX_BYTE, decode_content=True); r.close()
                falliti[host] = 0
                imp = impronta_risposta(dati, r.headers.get("content-type", ""))
                imp["c"] = c
                return u, imp
            except Exception as e:
                if type(e).__name__ in ERR_SITO:
                    falliti[host] += 1
                    if falliti[host] >= 4:
                        bloccati.add(host)
                        print("sito non raggiungibile da GitHub, lo lascio stare:", host, flush=True)
                return u, None
            finally:
                ultimo[host] = time.time()

    ult_salvo = [time.time()]

    def salva(forza=False):
        if not forza and time.time() - ult_salvo[0] < 900:
            return
        ult_salvo[0] = time.time()
        json.dump(vecchie, open(FI, "w"), sort_keys=True, separators=(",", ":"))
        json.dump(nov, open(FN, "w"), ensure_ascii=False, indent=0)
        if os.path.isdir("out/.git") or os.path.exists("out/.git"):
            sh = lambda *a: subprocess.run(["git", "-C", "out"] + list(a), capture_output=True, text=True)
            sh("add", os.path.basename(FI), os.path.basename(FN)); sh("commit", "-q", "-m", f"Sentinella, gruppo {g}: in corso")
            for k in range(5):
                sh("pull", "--rebase", "-q", "origin", "fonti")
                if sh("push", "-q", "origin", "HEAD:fonti").returncode == 0:
                    break
                time.sleep(5 + 5 * k)

    conta = collections.Counter()
    with ThreadPoolExecutor(12) as ex:
        for i, (u, letto) in enumerate(ex.map(leggi, lav)):
            voce, tipo = aggiorna(vecchie.get(u), letto, oggi)
            if voce:
                vecchie[u] = voce
            if letto is None or letto.get("t") is None:
                nov["non_lette"].append(u); conta["non lette"] += 1
            elif tipo == "letta":
                conta["prima lettura"] += 1      # la prima volta non è una novità: si conta e basta
            elif tipo:
                nov["cambiate"].append({"u": u, "tipo": tipo, "giorno": oggi}); conta[tipo] += 1
            else:
                conta["uguali"] += 1
            if i % 200 == 0:
                print(i, dict(conta), flush=True)
            salva()
    # le pagine che non sono più nelle schede si tolgono dalle impronte
    tutte = set(mie)
    for u in [u for u in vecchie if u not in tutte]:
        del vecchie[u]
    salva(forza=True)
    print("fine gruppo", g, dict(conta), flush=True)


if __name__ == "__main__":
    main()
