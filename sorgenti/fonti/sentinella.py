#!/usr/bin/env python3
"""Sentinella delle fonti di Places (29/11/2026, Stefano: aggiornamenti «incrementali o per differenza senza spendere con
officina»). Gira su GitHub Actions (repository pubblico: minuti gratuiti), flusso .github/workflows/sentinella-fonti.yml,
il mercoledì notte, in 5 lavori: ogni sito sta in un solo lavoro, come nel controllo dei link.

Per ogni pagina fonte delle famiglie «sentinella» e «officina» (sorgenti/fonti/famiglie.json) legge il testo e ne salva
l'impronta (sorgenti/fonti/fonti.py, impronta()): tutto il testo e, a parte, i paragrafi su orari, prezzi e chiusure.
Confronta con l'impronta della settimana prima e scrive nel ramo «fonti» (cartella out/ del flusso):
  impronte-<gruppo>.json  {url: {t, k, n, c: codice HTTP, v: giorno dell'ultima lettura, d: giorno dell'ultimo cambiamento}}
  novita-<gruppo>.json    {settimana, giorno, cambiate: [{u, tipo, giorno}], non_lette: [url, ...], senza_testo: [url, ...]}
Le pagine che arrivano quasi senza testo (si costruiscono nel browser, per esempio in-lombardia.it) si rileggono con un
browser vero (Playwright, gratis su GitHub); «b»: 1 nell'impronta. senza_testo = nemmeno il browser trova testo.
Ogni pagina cambiata si rilegge una seconda volta a fine giro: se è di nuovo diversa va in «instabili» (cambia da sola).
tipo: «importante» (cambiati i paragrafi su orari, prezzi, chiusure) o «testo» (altro testo); la prima lettura di una
pagina non è una novità e si conta soltanto.
Una pagina che non si legge tiene la sua impronta vecchia e finisce in «non_lette» (si rilegge dall'officina se serve).
Non scrive mai nelle schede: le novità si guardano con  python3 sorgenti/fonti/fonti.py --novita.

Uso nel flusso:  python3 sorgenti/fonti/sentinella.py <gruppo 0-4> [--max N] [--rileggi]
Prova senza rete:  sorgenti/prova_fonti.py (usa le funzioni con pagine finte).
"""
import collections, datetime, json, os, re, subprocess, sys, threading, time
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


STAMPA = re.compile(r"\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\D{0,12}\d{1,2}[:.]\d{2}|\b(stampat[oa]|generat[oa] il|printed|"
                    r"data di stampa)\b|^\s*(pag(ina)?\.?|page)\s*\d+\s*(di|/|of)\s*\d+\s*$", re.I)


def testo_pdf(contenuto):
    """Righe di testo di un PDF, senza quelle con data e ora di stampa (29/11/2026: i PDF che i siti rifanno a ogni
    richiesta, come le schede del catalogo dell'Emilia-Romagna, cambiano solo per quelle). None se non si legge."""
    try:
        import io, logging
        logging.getLogger("pypdf").setLevel(logging.CRITICAL)   # niente avvisi sui PDF rotti nel registro
        from pypdf import PdfReader
        righe = []
        for pg in PdfReader(io.BytesIO(contenuto)).pages[:40]:
            for r in (pg.extract_text() or "").splitlines():
                r = re.sub(r"\s+", " ", r).strip().lower()
                if r and not STAMPA.search(r):
                    righe.append(r)
        return righe
    except Exception:
        return None


def impronta_risposta(contenuto, tipo):
    """Impronta da un contenuto scaricato (byte). Un PDF (orari, tariffe) si confronta sul testo, per intero: ogni
    cambiamento del testo conta come importante. Se il testo non si estrae, sul file senza date e identificativi interni."""
    if "pdf" in (tipo or "").lower() or contenuto[:5] == b"%PDF-":
        righe = testo_pdf(contenuto)
        if righe:
            t = FO.h("\n".join(righe))
            return {"t": t, "k": [t[:8]], "n": len(righe), "p": 1}
        grezzo = re.sub(rb"/(CreationDate|ModDate)\s*\([^)]*\)|/ID\s*\[[^\]]*\]|<xmp:[A-Za-z]*Date>[^<]*<", b"", contenuto)
        t = FO.h(grezzo.decode("latin-1"))
        return {"t": t, "k": [t[:8]], "n": 1, "p": 1}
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
    # 29/11/2026 (prova vera): alcuni siti a volte rispondono con una pagina quasi vuota (controllo anti-robot, errore
    # temporaneo) e la volta dopo con quella vera. Una lettura molto più povera della precedente non vale: la pagina
    # resta «non letta» con l'impronta buona. Una prima lettura povera seguita da quella vera non è una novità.
    if povera(prima, letto):
        return dict(prima), "sospetta"
    tipo = "letta" if (prima and not prima.get("p") and (prima.get("n") or 0) <= 1 and (letto.get("n") or 0) >= 5) else FO.confronta(prima, letto)
    voce = {"t": letto["t"], "k": letto["k"], "n": letto["n"], "c": letto.get("c", 200), "v": oggi,
            "d": oggi if tipo else (prima or {}).get("d", oggi)}
    if tipo == "importante" or (prima or {}).get("o"):
        voce["o"] = oggi if tipo == "importante" else prima["o"]   # 27/12/2026: ultimo cambiamento su orari, prezzi, chiusure
    for x in ("b", "p"):
        if letto.get(x):
            voce[x] = 1
    if (prima or {}).get("i"):
        voce["i"] = 1
    return voce, tipo


def povera(prima, letto):
    """Vero se la lettura nuova ha molto meno testo di quella buona di prima (meno di un terzo, almeno 5 paragrafi prima)."""
    if not prima or prima.get("p") or letto.get("p") or "t" not in prima:
        return False
    n0, n1 = prima.get("n") or 0, letto.get("n") or 0
    return n0 >= 5 and n1 < max(2, n0 / 3)


def poco_testo(letto):
    """Pagina letta ma quasi senza testo (si costruisce nel browser): va riletta con un browser vero. I PDF no."""
    return bool(letto) and letto.get("t") is not None and not letto.get("p") and (letto.get("n") or 0) <= 1


def scegli(grezza, browser, prima):
    """29/11/2026: quale lettura tenere fra quella del programma (grezza) e quella del browser.
    - se la volta prima la pagina era stata letta col browser, vale solo il browser (altrimenti l'impronta cambierebbe per
      il solo cambio di lettore); se il browser non ce la fa, la pagina resta «non letta» con l'impronta vecchia;
    - altrimenti vale il browser solo se trova più testo."""
    if (prima or {}).get("b"):
        return dict(browser, b=1) if browser and browser.get("t") is not None else None
    if browser and browser.get("t") is not None and browser.get("n", 0) > (grezza or {}).get("n", 0):
        return dict(browser, b=1)
    return grezza


def apri_browser():
    """Un browser vero (Playwright, gratis), se c'è; altrimenti None e la seconda lettura si salta."""
    try:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        br = pw.chromium.launch()
        pg = br.new_page(user_agent=UA["User-Agent"], locale="it-IT")
        return pw, br, pg
    except Exception as e:
        print("browser non disponibile, seconda lettura saltata:", type(e).__name__, flush=True)
        return None


def leggi_browser(pg, u):
    try:
        r = pg.goto(u, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(2500)
        c = r.status if r else 200
        if c >= 400:
            return {"t": None, "c": c}
        imp = FO.impronta(pg.content())
        imp["c"] = c
        return imp
    except Exception:
        return None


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
    # --rileggi (prova): rilegge le prime pagine anche se già lette questa settimana, per misurare i falsi cambiamenti
    lav = (mie if "--rileggi" in sys.argv else [u for u in mie if u not in fatti])[: mx]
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
        for k in ("non_lette", "senza_testo", "instabili"):
            nov[k] = list(dict.fromkeys(nov.get(k, [])))
        viste = {}
        for c in nov["cambiate"]:
            viste[c["u"]] = c          # una pagina una volta sola: vale l'ultimo cambiamento
        nov["cambiate"] = list(viste.values())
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
    cambiate_ora = []   # solo le pagine cambiate in questo giro: sono quelle da confermare
    nov.setdefault("senza_testo", [])

    def registra(u, letto):
        voce, tipo = aggiorna(vecchie.get(u), letto, oggi)
        if voce:
            vecchie[u] = voce
        if tipo == "sospetta":
            nov["non_lette"].append(u); conta["lettura povera, non contata"] += 1
            return
        if letto is None or letto.get("t") is None:
            nov["non_lette"].append(u); conta["non lette"] += 1
            return
        if letto.get("n", 0) == 0 and not letto.get("p"):
            nov["senza_testo"].append(u); conta["senza testo"] += 1
        if tipo == "letta":
            conta["prima lettura"] += 1      # la prima volta non è una novità: si conta e basta
        elif tipo:
            nov["cambiate"].append({"u": u, "tipo": tipo, "giorno": oggi}); conta[tipo] += 1
            cambiate_ora.append({"u": u, "tipo": tipo})
        else:
            conta["uguali"] += 1

    rinviate = {}   # pagine quasi senza testo, o lette col browser la volta prima: seconda lettura col browser
    with ThreadPoolExecutor(12) as ex:
        for i, (u, letto) in enumerate(ex.map(leggi, lav)):
            if poco_testo(letto) or (vecchie.get(u, {}).get("b") and letto is not None and letto.get("t") is not None):
                rinviate[u] = letto
            else:
                registra(u, letto)
            if i % 200 == 0:
                print(i, dict(conta), "col browser dopo:", len(rinviate), flush=True)
            salva()
    if rinviate:
        print("seconda lettura col browser:", len(rinviate), flush=True)
        b = apri_browser()
        for i, (u, grezza) in enumerate(sorted(rinviate.items())):
            host = urlparse(u).hostname or ""
            attesa = PAUSA_SITO - (time.time() - ultimo.get(host, 0))
            if attesa > 0:
                time.sleep(attesa)
            letto_b = leggi_browser(b[2], u) if b else None
            ultimo[host] = time.time()
            registra(u, scegli(grezza, letto_b, vecchie.get(u)))
            if i % 100 == 0:
                print("browser", i, dict(conta), flush=True)
            salva()
        if b:
            try:
                b[1].close(); b[0].stop()
            except Exception:
                pass
    # 29/11/2026 (rilettura di prova): alcune pagine cambiano da sole a ogni lettura (contatori, PDF rifatti, liste del
    # giorno). Ogni pagina che risulta cambiata si rilegge una seconda volta, alla fine: se è di nuovo diversa è
    # «instabile» (lista a parte, non è una novità); se è uguale alla prima lettura il cambiamento è vero.
    da_confermare = list({c["u"]: c for c in cambiate_ora}.values())
    if da_confermare:
        print("conferma dei cambiamenti:", len(da_confermare), flush=True)
        nov.setdefault("instabili", [])
        b = None
        for c in da_confermare:
            u = c["u"]; voce = vecchie.get(u, {})
            host = urlparse(u).hostname or ""
            attesa = PAUSA_SITO - (time.time() - ultimo.get(host, 0))
            if attesa > 0:
                time.sleep(attesa)
            if voce.get("b"):
                b = b or apri_browser()
                seconda = leggi_browser(b[2], u) if b else None
            else:
                seconda = leggi(u)[1]
            ultimo[host] = time.time()
            if seconda and seconda.get("t") is not None and seconda["t"] != voce.get("t") and not povera(voce, seconda):
                nov["cambiate"] = [x for x in nov["cambiate"] if x["u"] != u]
                nov["instabili"].append(u); voce["i"] = 1
                conta["instabile, non contata"] += 1; conta[c["tipo"]] -= 1
        if b:
            try:
                b[1].close(); b[0].stop()
            except Exception:
                pass
    # le pagine che non sono più nelle schede si tolgono dalle impronte
    tutte = set(mie)
    for u in [u for u in vecchie if u not in tutte]:
        del vecchie[u]
    salva(forza=True)
    print("fine gruppo", g, dict(conta), flush=True)


if __name__ == "__main__":
    main()
