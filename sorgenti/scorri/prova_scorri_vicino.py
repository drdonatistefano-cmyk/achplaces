"""Prova (10/12/2026, Stefano 13:11): «#vicino=lat,lon,km,nome» apre la guida col filtro «Vicino a» su quel punto, entro il
raggio chiesto (lo usa Events dai suoi luoghi, 3 km). Senza Playwright controlla solo il modello e la guida generata."""
import pathlib, re, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[2]
D = []
for f in (R / "sorgenti/scorri/modello.html", R / "scorri/index.html"):
    if "^vicino=" not in f.read_text(encoding="utf-8"):
        D.append(f"{f.name}: manca «#vicino=»")
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
if sync_playwright and not D:
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8894", "-d", str(R)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(locale="it-IT"); err = []
            pg.on("pageerror", lambda e: err.append(str(e)))
            pg.goto("http://localhost:8894/scorri/#vicino=44.49654,11.34230,3,Oratorio di San Filippo Neri", wait_until="networkidle")
            pg.wait_for_timeout(4000)
            t = pg.evaluate("()=>document.body.innerText")
            km = [float(x.replace(",", ".")) for x in re.findall(r"· (\d+(?:,\d+)?) km", t)]
            if "entro 3 km" not in t: D.append("il filtro «entro 3 km» non è attivo")
            if not km: D.append("nessun luogo con la distanza")
            elif max(km) > 3: D.append(f"un luogo oltre 3 km: {max(km)}")
            if err: D.append(f"errori JavaScript: {err[:2]}")
            b.close()
    finally:
        srv.terminate()
for x in D: print("FALLITA", x)
print("prova_scorri_vicino: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
