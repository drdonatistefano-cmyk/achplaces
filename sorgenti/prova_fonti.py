#!/usr/bin/env python3
"""Prova della mappa delle fonti e della sentinella (29/11/2026). Senza rete esterna: le pagine «fonte» le serve un piccolo
server locale. Controlla:
  1. la mappa è in ordine (fonti.py --controlla) e ogni pagina sta in una famiglia;
  2. l'impronta non cambia per script, cookie, menu, spazi; cambia «importante» sugli orari, «testo» sul resto;
  3. una pagina non letta tiene l'impronta vecchia; la prima lettura non è una novità;
  4. ogni sito sta in un solo gruppo e ogni pagina in un gruppo;
  5. un giro vero della sentinella su un server locale (anche una pagina costruita dal browser, riletta con Playwright):
     primo giro nessuna novità, poi orari cambiati → «importante»,
     altro testo → «testo», pagina sparita (404) → «non_lette», nessuna scrittura nelle schede."""
import functools, http.server, json, os, subprocess, sys, tempfile, threading
QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)
sys.path.insert(0, os.path.join(QUI, "fonti"))
import fonti as FO  # noqa: E402
import sentinella as S  # noqa: E402

male = []
# 1. mappa
r = subprocess.run([sys.executable, os.path.join(QUI, "fonti", "fonti.py"), "--controlla"], capture_output=True, text=True)
if r.returncode != 0:
    male.append("fonti.py --controlla: " + r.stdout.strip())
F = FO.famiglie()
for host, att in (("www.italia.it", "italia-it"), ("cultura.gov.it", "mic"), ("museitoscana.cultura.gov.it", "mic"),
                  ("www.comune.jesi.an.it", "comuni"), ("www.visittuscany.com", "portali-regionali"),
                  ("www.visitcuneese.it", "portali-locali"), ("sistemairpinia.provincia.avellino.it", "portali-locali"),
                  ("www.parchilazio.it", "parchi"), ("fondoambiente.it", "fai"), ("www.museostibbert.it", "siti-ufficiali"),
                  ("it.wikipedia.org", "wikipedia"), ("www.tiqets.com", "partner")):
    if FO.famiglia_di(host, F) != att:
        male.append(f"{host}: famiglia {FO.famiglia_di(host, F)} invece di {att}")
voci, rev = FO.inventario()
if not any(v["scheda"] == "milano-mi--palazzo-reale" and "cultura.gov.it" in v["url"] for v in voci):
    male.append("inventario: manca la fonte MiC di Palazzo Reale (Milano)")
if not any(v["scheda"] == "pepoli" for v in voci):
    male.append("inventario: mancano le fonti di Bologna (places-bologna.js)")

# 2. impronta
BASE = """<html><head><script>var x=%d</script><style>p{}</style></head><body><nav>Menu Home Visita Contatti del museo</nav>
<header>Testata del sito con il logo grande</header><main><h1>Museo Civico della Città</h1>
<p>Il museo conserva la collezione di dipinti del Quattrocento donata dal Comune nel 1890 e restaurata.</p>
<p>%s</p><p>%s</p><div>Questo sito usa i cookie per migliorare la tua esperienza di navigazione %d</div></main>
<footer>© 2026 Comune - tutti i diritti riservati - piè di pagina</footer></body></html>"""
ORARI1 = "Orari: dal martedì alla domenica 9-18, chiuso il lunedì. Biglietto intero 8 euro."
ORARI2 = "Orari: dal martedì alla domenica 10-19, chiuso il lunedì. Biglietto intero 10 euro."
ALTRO1 = "La sala grande ospita le tele di grande formato provenienti dalle chiese soppresse della città."
ALTRO2 = "La sala grande ospita le tele di grande formato e la nuova sezione dedicata alla scultura lignea."
a = FO.impronta(BASE % (1, ORARI1, ALTRO1, 1))
b = FO.impronta(BASE % (2, ORARI1, ALTRO1, 99))            # cambiano solo script e banner dei cookie
c = FO.impronta(BASE % (1, ORARI2, ALTRO1, 1))
d = FO.impronta(BASE % (1, ORARI1, ALTRO2, 1))
if FO.confronta(a, b) is not None: male.append("impronta: cambia con script o banner dei cookie")
if FO.confronta(a, c) != "importante": male.append(f"impronta: orari cambiati dà {FO.confronta(a, c)}")
if FO.confronta(a, d) != "testo": male.append(f"impronta: altro testo cambiato dà {FO.confronta(a, d)}")
for s, att in (("martedì-domenica 9-18 ultimo accesso mezz'ora prima", True), ("sabato 6 dicembre il concerto di natale", False),
               ("ingresso gratuito la prima domenica del mese", True)):
    if bool(FO.CHIAVE.search(s)) != att: male.append(f"paragrafo su orari/prezzi riconosciuto male: «{s}»")
if FO.confronta(None, a) != "letta": male.append("impronta: la prima lettura non risulta «letta»")
def pdf(righe):
    import io
    from reportlab.pdfgen import canvas
    b = io.BytesIO(); c = canvas.Canvas(b)
    for i, r in enumerate(righe):
        c.drawString(50, 800 - 20 * i, r)
    c.save(); return b.getvalue()
st1 = pdf(["Scheda del bene: Rocca di Vignola", "Orari: sabato e domenica 10-18", "Stampato il 29/11/2026 15:12"])
st2 = pdf(["Scheda del bene: Rocca di Vignola", "Orari: sabato e domenica 10-18", "Stampato il 29/11/2026 15:19"])
st3 = pdf(["Scheda del bene: Rocca di Vignola", "Orari: sabato e domenica 9-19", "Stampato il 30/11/2026 08:00"])
p1, p2, p3 = (S.impronta_risposta(x, "application/pdf") for x in (st1, st2, st3))
if FO.confronta(p1, p2) is not None: male.append("PDF rifatto con un'altra ora di stampa risulta cambiato")
if FO.confronta(p1, p3) != "importante": male.append("PDF con orari cambiati non risulta «importante»")
if not (p1.get("p") and p1.get("n", 0) >= 2): male.append(f"testo del PDF non estratto: {p1}")
g1 = S.impronta_risposta(b"%PDF-1.4 rotto /CreationDate (D:20261129) orari 9-18", "application/pdf")
g2 = S.impronta_risposta(b"%PDF-1.4 rotto /CreationDate (D:20261130) orari 9-18", "application/pdf")
if FO.confronta(g1, g2) is not None: male.append("PDF illeggibile: cambia solo la data di creazione ma risulta cambiato")

# 3. aggiorna
v, t = S.aggiorna({"t": "x", "k": [], "n": 1, "v": "2026-11-01", "d": "2026-10-01"}, None, "2026-11-29")
if v.get("t") != "x" or t is not None: male.append("pagina non letta: impronta vecchia persa")
v, t = S.aggiorna(None, dict(a, c=200), "2026-11-29")
if t != "letta" or v.get("d") != "2026-11-29": male.append("prima lettura sbagliata")
v2, t2 = S.aggiorna(v, dict(a, c=200), "2026-12-06")
if t2 is not None or v2["d"] != "2026-11-29" or v2["v"] != "2026-12-06": male.append("pagina uguale: date sbagliate")

ricca = {"t": "r", "k": ["aa"], "n": 50, "v": "2026-11-01", "d": "2026-10-01"}
v, t = S.aggiorna(ricca, {"t": "z", "k": [], "n": 1, "c": 200}, "2026-12-09")
if t != "sospetta" or v.get("t") != "r": male.append(f"lettura povera dopo una ricca: {t} {v}")
v, t = S.aggiorna({"t": "z", "k": [], "n": 1, "v": "2026-11-01"}, {"t": "r", "k": ["aa"], "n": 50, "c": 200}, "2026-12-09")
if t != "letta": male.append(f"prima lettura povera e poi quella vera: {t} invece di «letta»")
v, t = S.aggiorna(ricca, {"t": "r2", "k": ["bb"], "n": 45, "c": 200}, "2026-12-09")
if t != "importante": male.append(f"pagina ricca cambiata sugli orari: {t}")
# 3 bis. scelta fra lettura del programma e del browser
gz, bz = {"t": "g", "k": [], "n": 1}, {"t": "b", "k": [], "n": 5}
if S.scegli(gz, bz, None).get("t") != "b": male.append("scegli: il browser con più testo non vince")
if S.scegli(dict(gz, n=9), bz, None).get("t") != "g": male.append("scegli: il browser con meno testo vince")
if S.scegli(gz, None, {"b": 1}) is not None: male.append("scegli: pagina del browser riletta senza browser")
if not S.poco_testo({"t": "x", "n": 1}) or S.poco_testo({"t": "x", "n": 1, "p": 1}): male.append("poco_testo sbagliato")
# 4. gruppi
urls = sorted({x["url"] for x in voci})[:3000]
gr = [S.dividi(urls, g) for g in range(S.GRUPPI)]
if sorted(sum(gr, [])) != urls: male.append("gruppi: pagine perse o doppie")
from urllib.parse import urlparse
siti = [{urlparse(u).hostname for u in x} for x in gr]
for i in range(S.GRUPPI):
    for j in range(i + 1, S.GRUPPI):
        if siti[i] & siti[j]: male.append(f"gruppi {i} e {j} hanno siti in comune"); break

# 5. giro vero su un server locale
cart = tempfile.mkdtemp()
JS = """<html><body><div id="app">Caricamento in corso della pagina, attendere</div><script>
document.getElementById("app").innerHTML="<h1>Villa Reale</h1><p>%s</p><p>La villa ospita la quadreria e il parco storico all'inglese con il laghetto.</p>"
</script></body></html>"""
pag = {"a.html": BASE % (1, ORARI1, ALTRO1, 1), "b.html": BASE % (1, ORARI1, ALTRO1, 1), "c.html": BASE % (1, ORARI1, ALTRO1, 1),
       "d.html": JS % ORARI1, "f.html": "", "e.html": BASE % (1, ORARI1, ALTRO1, 1) + "".join(f"<p>Paragrafo numero {i} della pagina lunga del museo civico.</p>" for i in range(12))}
def scrivi():
    for n, t in pag.items():
        open(os.path.join(cart, n), "w", encoding="utf-8").write(t)
import random
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass
    def do_GET(self):
        if self.path.endswith("/f.html"):   # pagina che cambia da sola a ogni lettura (contatore nel paragrafo degli orari)
            corpo = (BASE % (1, ORARI1 + f" Visitatori oggi: {random.randint(1, 10**9)}", ALTRO1, 1)).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo))); self.end_headers(); self.wfile.write(corpo); return
        return super().do_GET()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=cart))
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = [f"http://127.0.0.1:{srv.server_port}/{n}" for n in sorted(pag)]
S.pagine_da_leggere = lambda: U
S.PAUSA_SITO = 0
g = [i for i in range(S.GRUPPI) if S.dividi(U, i)][0]
lavoro = tempfile.mkdtemp()
prima = {f: os.path.getmtime(f) for f in __import__("glob").glob(os.path.join(QUI, "data", "spec-*.txt"))}
def giro(giorno):
    import datetime as DT
    class FD(DT.date):
        @classmethod
        def today(cls): return DT.date.fromisoformat(giorno)
    S.datetime.date = FD
    sys.argv = ["sentinella.py", str(g)]
    cwd = os.getcwd(); os.chdir(lavoro)
    try:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            S.main()
    finally:
        os.chdir(cwd)
    return json.load(open(os.path.join(lavoro, "out", f"novita-{g}.json")))
scrivi()
n1 = giro("2026-12-02")
if n1["cambiate"] or n1["non_lette"]: male.append(f"primo giro: novità inattese {n1}")
imp1 = json.load(open(os.path.join(lavoro, "out", f"impronte-{g}.json")))
dd = imp1.get(U[3], {})
if not (dd.get("b") == 1 and dd.get("n", 0) >= 2): male.append(f"pagina costruita dal browser non letta col browser: {dd}")
pag["d.html"] = JS % ORARI2
pag["e.html"] = "<html><body><p>Verifica in corso: attendere qualche secondo prego.</p></body></html>"  # controllo anti-robot
pag["a.html"] = BASE % (1, ORARI2, ALTRO1, 1)
pag["b.html"] = BASE % (1, ORARI1, ALTRO2, 1)
scrivi(); os.remove(os.path.join(cart, "c.html"))
n2 = giro("2026-12-09")
tipi = {x["u"].rsplit("/", 1)[1]: x["tipo"] for x in n2["cambiate"]}
if tipi != {"a.html": "importante", "b.html": "testo", "d.html": "importante"}: male.append(f"secondo giro: cambiate {tipi}")
if [u.rsplit("/", 1)[1] for u in n2.get("instabili", [])] != ["f.html"]: male.append(f"pagina che cambia da sola: instabili {n2.get('instabili')}")
if sorted(u.rsplit("/", 1)[1] for u in n2["non_lette"]) != ["c.html", "e.html"]: male.append(f"secondo giro: non lette {n2['non_lette']}")
# terzo giro lo stesso giorno, con --rileggi e niente di cambiato: nessuna conferma, contatori mai sotto zero
import contextlib, io as _io
sys.argv = ["sentinella.py", str(g), "--rileggi"]
cwd = os.getcwd(); os.chdir(lavoro); buf = _io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        S.main()
finally:
    os.chdir(cwd)
if "conferma dei cambiamenti" in buf.getvalue() or ": -" in buf.getvalue().split("fine gruppo")[-1]:
    if "conferma dei cambiamenti: 1" not in buf.getvalue():   # solo la pagina instabile può risultare di nuovo cambiata
        male.append("terzo giro: conferma di pagine già controllate o contatori negativi: " + buf.getvalue().strip().splitlines()[-1])
imp = json.load(open(os.path.join(lavoro, "out", f"impronte-{g}.json")))
if imp.get(U[2], {}).get("t") is None: male.append("pagina sparita: impronta vecchia persa")
if imp.get(U[4], {}).get("n", 0) < 10 or not imp.get(U[5], {}).get("i"): male.append("pagina anti-robot sostituita o pagina instabile non segnata")
dopo = {f: os.path.getmtime(f) for f in prima}
if dopo != prima: male.append("la sentinella ha toccato le schede")
srv.shutdown()

# 27/12/2026: «o» = giorno dell'ultimo cambiamento sugli orari (lo legge viaggio/orari_abbina.fidato), e le pagine degli orari sono in elenco
_b = {"t": "x", "k": ["1"], "n": 9, "v": "2026-12-23", "d": "2026-12-23"}
_o, _ = S.aggiorna(_b, {"t": "y", "k": ["2"], "n": 9}, "2026-12-30"); _p, _ = S.aggiorna(_o, {"t": "z", "k": ["2"], "n": 9}, "2027-01-06"); _q, _ = S.aggiorna(_b, {"t": "y", "k": ["1"], "n": 9}, "2026-12-30")
if _o.get("o") != "2026-12-30" or _p.get("o") != "2026-12-30" or "o" in _q: male.append("giorno del cambiamento sugli orari sbagliato")
if sum(v["campo"] == "orari" and v["scheda"].startswith("cremona-cr--") for v in FO.inventario()[0]) < 5: male.append("le pagine degli orari non sono fra le fonti da controllare")

print(f"prova fonti: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
