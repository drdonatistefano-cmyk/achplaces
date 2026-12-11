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
    # 11/12/2026 (prove_server_pronto del privato): si chiede al server se è pronto, invece di aspettare un tempo fisso
    import urllib.request as _ur
    for _ in range(60):
        try:
            _ur.urlopen("http://localhost:8894/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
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
            # 10/12/2026 (Stefano 15:34, foto di Modena): il raggio si misura col punto della mappa (coord.json), non dal
            # centro del comune. Dal Teatro delle Passioni la Collezione Maserati (9 km), Villanova (6 km) e Casa Pavarotti
            # (5 km) entravano «entro 3 km» perché sono nel comune di Modena. Ogni luogo dell'elenco va misurato col suo punto.
            pg2 = b.new_page(locale="it-IT")
            def svela(route):
                r = route.fetch(); t = r.text()
                t = t.replace("function lista(){", "window.__T={lista:function(){return lista()},ptM:function(p){return ptM(p)}};function lista(){", 1)
                route.fulfill(response=r, body=t, headers={**r.headers, "content-type": "text/html; charset=utf-8"})
            pg2.route("**/scorri/", svela)
            pg2.goto("http://localhost:8894/scorri/#vicino=44.63933,10.92382,3,Teatro delle Passioni", wait_until="networkidle")
            pg2.wait_for_timeout(5000)
            fuori = pg2.evaluate("""()=>{const o=S.near;return __T.lista().map(p=>{const q=__T.ptM(p);return [p.name,hav(o.lat,o.lng,q[0],q[1])]}).filter(x=>x[1]>3)}""")
            n = pg2.evaluate("()=>__T.lista().length")
            if not n: D.append("Modena, Teatro delle Passioni: nessun luogo entro 3 km")
            if fuori: D.append(f"Modena, Teatro delle Passioni: luoghi oltre 3 km sulla mappa: {fuori[:3]}")
            if err: D.append(f"errori JavaScript: {err[:2]}")
            b.close()
    finally:
        srv.terminate()
for x in D: print("FALLITA", x)
print("prova_scorri_vicino: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
