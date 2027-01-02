"""Pagine statiche indicizzabili da Google per Ach's Places Guide.

La guida interattiva (index.html) è una sola pagina: Google non può indicizzare i singoli luoghi.
Questo programma genera, dai file di dati già pubblicati, una pagina per ogni comune e per ogni
luogo con contenuto sufficiente, più gli indici per regione, la mappa del sito e robots.txt.

Uso: python3 sorgenti/pagine.py [--luoghi 0|1] [--out .]
Scrive: comune/<slug>/index.html, luogo/<id>/index.html, regione/<slug>/index.html,
        comuni/index.html, sitemap.xml, sitemap-N.xml, robots.txt, pagine.css
"""
import glob, html, json, os, re, sys, unicodedata, datetime

ROBOTS_AI = """# Chiuso alle intelligenze artificiali e ai raccoglitori di dati (Stefano 30/11/2026 «chiudi tutte le AI»; 13/12/2026 «voglio bloccare tutti i bot»).
# Restano liberi Google, Bing, Apple e le anteprime dei link sui social (gruppo «*» in fondo): senza, le guide sparirebbero dalle ricerche.
User-agent: GPTBot
User-agent: ChatGPT-User
User-agent: OAI-SearchBot
User-agent: ClaudeBot
User-agent: Claude-User
User-agent: Claude-SearchBot
User-agent: Claude-Web
User-agent: anthropic-ai
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Google-Extended
User-agent: Google-CloudVertexBot
User-agent: GoogleOther
User-agent: Applebot-Extended
User-agent: CCBot
User-agent: Bytespider
User-agent: TikTokSpider
User-agent: meta-externalagent
User-agent: meta-externalfetcher
User-agent: Meta-WebIndexer
User-agent: FacebookBot
User-agent: Amazonbot
User-agent: MistralAI-User
User-agent: MistralAI-Index
User-agent: MistralAI-Training
User-agent: cohere-ai
User-agent: cohere-training-data-crawler
User-agent: AI2Bot
User-agent: Ai2Bot-Dolma
User-agent: Diffbot
User-agent: DuckAssistBot
User-agent: YouBot
User-agent: ExaBot
User-agent: FirecrawlAgent
User-agent: ImagesiftBot
User-agent: Omgilibot
User-agent: Timpibot
User-agent: PanguBot
User-agent: ShapBot
User-agent: Shap-User
User-agent: iaskspider
User-agent: img2dataset
User-agent: Scrapy
Disallow: /

"""   # copia di ristoranti-archivio/strumenti/robots_ai.txt (prova: prove_robots_ai.py)


SITO = "https://achplaces.com"
OGGI = datetime.date.today().isoformat()
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = ["storia", "musei", "sacro", "natura", "locale"]
CATN = {"storia": "Storia e architettura", "musei": "Musei", "sacro": "Luoghi di culto",
        "natura": "Natura e paesaggio", "locale": "Vita e tradizioni locali"}
AWIN, GYG = "3146807", "Y9VWGXI"
MID_TIQETS = 12427

ap = {"luoghi": 1, "out": RADICE}
for i, a in enumerate(sys.argv[1:]):
    if a == "--luoghi": ap["luoghi"] = int(sys.argv[i + 2])
    if a == "--out": ap["out"] = sys.argv[i + 2]
OUT = ap["out"]


def e(s):
    return html.escape(str(s or ""), quote=True)


def slug(s, n=60):
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].strip("-")


def taglia(s, n=155):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------- lettura dei dati pubblicati
M = json.load(open(os.path.join(RADICE, "manifest.json"), encoding="utf-8"))
leggi = lambda n: json.load(open(os.path.join(RADICE, n), encoding="utf-8"))
D = leggi(M["dati"])
TESTI = []
with open(os.path.join(RADICE, M["testi"]), encoding="utf-8") as f:
    for riga in f:
        riga = riga.strip()
        if riga: TESTI += json.loads(riga)
FOTO = leggi(M["foto"])
Z = D["dz"]
K = D["k"]
COL = list(K["ck"].keys())

comuni, g = [], 0
for i in range(len(K["n"])):
    c = {}
    for k in COL:
        m = K["cm"].get(k)
        if m and i in m: continue
        c[k] = K["ck"][k][i]
    for k in ("regione", "provName", "provKind", "verified"):
        if isinstance(c.get(k), int): c[k] = Z[k][c[k]]
    pl = []
    for _ in range(K["n"][i]):
        a = [K["p"][j][g] for j in range(9)]
        x = K["x"].get(str(g)) or {}
        nome = a[1]
        pid = (c["slug"] + "--" + (a[0] if a[0] else slug(nome, 40))) if c["slug"] else a[0]
        f = a[5] or ""
        pl.append({"id": pid, "name": nome, "cat": CAT[a[2]], "sub": Z["sub"][a[3]],
                   "desc": a[4] or "", "gratis": "F" in f, "pagamento": "P" in f,
                   "unesco": "u" in f, "vista": "v" in f, "coperto": "i" in f,
                   "stato": a[6] or "ok", "tempo": Z["t"][a[7]] if a[7] is not None else "",
                   "ps": x.get("ps", ""),  # 13/11: stima del prezzo (numero), non un indice dei testi
                   "tq": x.get("tq", ""), "gy": x.get("gy", ""), "ticketUrl": x.get("ticketUrl", "")})
        g += 1
    c["places"] = pl
    if c.get("slug"): comuni.append(c)

def bologna_dal_modello():
    """17/11/2026: Bologna non sta nei file dati (i suoi 27 luoghi sono in data/places-bologna.js e la scheda del
    comune in template.html): senza questo passo la pagina di Bologna non esisteva. Li legge con node, come build.py."""
    import subprocess
    tpl = open(os.path.join(RADICE, "sorgenti", "template.html"), encoding="utf-8").read()
    i = tpl.find('{slug:"bologna-bo"')
    j = tpl.find("places:PLACES}", i)
    if i < 0 or j < 0:
        return None
    js = (open(os.path.join(RADICE, "sorgenti", "data", "places-bologna.js"), encoding="utf-8").read()
          + "\nconst B=" + tpl[i:j + len("places:PLACES}")] + ";\nprocess.stdout.write(JSON.stringify(B));")
    c = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    pl = []
    for x in c.pop("places"):
        y = dict(x)
        y.update({"id": "bologna-bo--" + x["id"], "gratis": bool(x.get("free")), "pagamento": x.get("free") is False and not str(x.get("price") or "").lower().startswith("da verificare"),
                  "unesco": bool(x.get("unesco")), "vista": bool(x.get("view")), "coperto": bool(x.get("indoor")),
                  "stato": x.get("status") or "ok", "tempo": x.get("duration", ""),
                  "ps": "", "tq": "", "gy": "", "ticketUrl": x.get("ticketUrl", "")})
        pl.append(y)
    c["places"] = pl
    c["lat"], c["lng"] = D.get("g", [None, None])[:2]
    return c


if not any(c["slug"] == "bologna-bo" for c in comuni):
    try:
        _bo = bologna_dal_modello()
        if _bo:
            comuni.append(_bo)
    except Exception as ex:
        print("  Bologna non letta:", ex)

DET = {}
for pr, nome in M["det"].items():
    try:
        for cs, v in leggi(nome).items(): DET[cs] = v
    except Exception as ex:
        print("  dettagli non letti", pr, ex)

for c in comuni:
    d = DET.get(c["slug"]) or {}
    c.update(d.get("_c") or {})
    for p in c["places"]:
        dd = d.get(p["id"])
        if dd: p.update({k: v for k, v in dd.items() if v not in (None, "")})

print(f"Letti {len(comuni)} comuni e {sum(len(c['places']) for c in comuni)} luoghi; {len(FOTO)} foto")

REGIONI = {}
for c in comuni: REGIONI.setdefault(c["regione"], []).append(c)
nomereg = lambda r: " ".join(w if w in ("d'", "e") else w.capitalize() for w in r.replace("-", " ").split())
NOMEREG = {r: {"emilia-romagna": "Emilia-Romagna", "friuli-venezia-giulia": "Friuli-Venezia Giulia",
               "trentino-alto-adige": "Trentino-Alto Adige", "valle-d-aosta": "Valle d'Aosta"}.get(r, nomereg(r))
           for r in REGIONI}

# ---------------------------------------------------------------- pezzi comuni di ogni pagina
CSS = """/* 29/12/2026 (Stefano 19:03 «rifare tutto in modo elegante»): le pagine fisse nello stile della guida nuova. Solo questo file: le pagine non cambiano. */
@font-face{font-family:Titoli;font-weight:700;font-display:swap;src:url(/font/space-grotesk-700.woff2) format("woff2")}
@font-face{font-family:Testo;font-weight:400;font-display:swap;src:url(/font/inter-400.woff2) format("woff2")}
@font-face{font-family:Testo;font-weight:600;font-display:swap;src:url(/font/inter-600.woff2) format("woff2")}
:root{color-scheme:light;--ink:#16211b;--soft:#58635c;--line:#e1e6e2;--paper:#fff;--bg:#fff;--acc:#1f6b4f;--acc-ink:#164f3a;--acc-soft:#eaf2ed;
--head:Titoli,"Avenir Next",sans-serif;--sans:Testo,system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;background:#fff;color:var(--ink);font:17px/1.6 var(--sans);-webkit-text-size-adjust:100%;-webkit-font-smoothing:antialiased}
.w{max-width:820px;margin:0 auto;padding:0 24px}main.w{padding-top:36px;padding-bottom:20px}
header.top{background:#fff;border-bottom:1px solid var(--line)}header.top .w{display:flex;align-items:center;gap:16px;max-width:1420px;min-height:64px}
@media(min-width:561px){header.top{position:sticky;top:0;z-index:5}html{scroll-padding-top:80px}a,button,input{scroll-margin-top:80px}}
.marchio{display:inline-flex;align-items:center;gap:11px;min-height:44px;font:700 18px/1.1 var(--head);letter-spacing:-.015em;text-decoration:none;color:var(--ink)}
.marchio::before{content:"";width:40px;height:40px;flex:none;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='48' fill='%232f7a5c'/%3E%3Ccircle cx='50' cy='50' r='42' fill='none' stroke='%23f6efe4' stroke-width='2.4'/%3E%3Cg transform='translate(17 15) scale(.66)' stroke='%23f6efe4' stroke-width='7' stroke-linecap='round' stroke-linejoin='round' fill='none'%3E%3Cpath d='M50 86C50 86 24 58 24 40a26 26 0 0 1 52 0C76 58 50 86 50 86Z'/%3E%3Ccircle cx='50' cy='40' r='5' fill='%23f6efe4'/%3E%3C/g%3E%3C/svg%3E") center/contain no-repeat}
nav.guide{margin-left:auto;display:flex;gap:4px;font-size:15px}
nav.guide a{display:inline-flex;align-items:center;min-height:44px;padding:0 13px;border-radius:22px;color:var(--ink);font-weight:600;text-decoration:none}
nav.guide a:hover{background:var(--acc-soft);color:var(--acc-ink)}
.briciole{font-size:14.5px;color:var(--soft);margin:0 0 10px}.briciole a{display:inline-block;color:var(--soft);text-decoration:none}.briciole a:hover{color:var(--ink);text-decoration:underline;text-underline-offset:3px}
h1,h2,h3{font-family:var(--head);font-weight:700;color:var(--ink);overflow-wrap:break-word}
h1{font-size:clamp(32px,5.4vw,48px);line-height:1.07;letter-spacing:-.025em;margin:0 0 14px}
h2{font-size:27px;line-height:1.2;letter-spacing:-.02em;margin:44px 0 10px;scroll-margin-top:84px}
h3{font-size:21px;line-height:1.25;letter-spacing:-.015em;margin:30px 0 4px;scroll-margin-top:84px}
h3 a,h2 a{color:var(--ink);text-decoration:none}h3 a:hover,h2 a:hover{text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:4px}
:target{scroll-margin-top:84px}@media(max-width:560px){:target,h2,h3{scroll-margin-top:14px}}h3:target{color:var(--acc-ink)}
.lede{font-size:19px;line-height:1.55;margin:0 0 18px}
.avviso{margin:18px 0;padding:2px 0 2px 16px;border-left:3px solid #d9a441;font-size:16px}
.apri{display:inline-flex;align-items:center;gap:9px;min-height:48px;margin:8px 0 22px;padding:9px 20px;border-radius:14px;background:var(--acc);color:#fff;font-weight:600;font-size:16px;line-height:1.3;text-decoration:none}
.apri::after{content:"\\2192"}.apri:hover{background:var(--acc-ink)}
article.luogo{border-top:1px solid var(--line);padding-top:4px;margin-top:30px}article.luogo h3{font-size:23px}
.meta{font-size:14.5px;color:var(--acc);font-weight:600;margin:2px 0 10px}.tag{display:inline-block;margin-right:8px}
ul.fatti{list-style:none;margin:18px 0;padding:0;border-top:1px solid var(--line);font-size:16px}
ul.fatti li{display:grid;grid-template-columns:170px minmax(0,1fr);gap:4px 16px;padding:10px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
ul.fatti b{font-weight:400;color:var(--soft);overflow-wrap:normal}
.fonti{font-size:14.5px;color:var(--soft);overflow-wrap:anywhere}.fonti a{color:var(--soft)}
ul.elenco{columns:2;column-gap:36px;list-style:none;margin:8px 0;padding:0}ul.elenco li{break-inside:avoid;border-bottom:1px solid var(--line)}
ul.elenco a{display:inline-block;padding:9px 0;color:var(--ink);font-weight:600;text-decoration:none}ul.elenco a:hover{color:var(--acc);text-decoration:underline;text-underline-offset:3px}ul.elenco .meta{color:var(--soft);font-weight:400}
a{color:var(--acc);text-underline-offset:3px;text-decoration-thickness:1px}a:hover{color:var(--acc-ink)}
:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
footer{margin-top:48px;padding:22px 0 40px;border-top:1px solid var(--line);font-size:14.5px;color:var(--soft)}footer .w{max-width:1420px}footer p{max-width:86ch}footer a{color:var(--ink);font-weight:600}
/* sul telefono «Mappa e filtri» è un pulsante che galleggia in fondo */
@media(max-width:560px){.w{padding:0 20px}main.w{padding-top:22px}header.top .w{min-height:58px;gap:8px}.marchio{font-size:16.5px;gap:9px}nav.guide{font-size:14.5px;gap:0}nav.guide a{padding:0 9px}
ul.elenco{columns:1}ul.fatti li{grid-template-columns:118px minmax(0,1fr);font-size:15.5px}h2{font-size:24px}
nav.guide a[href="/"]{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(16px + env(safe-area-inset-bottom));z-index:20;height:50px;padding:0 26px;border-radius:25px;background:var(--acc);color:#fff;font-size:16px;white-space:nowrap;box-shadow:0 4px 20px rgba(16,30,22,.28)}
nav.guide a[href="/"]:hover{background:var(--acc-ink);color:#fff}body{padding-bottom:84px}
/* le pagine con la ✕: le guide sorelle vanno sotto il nome, per non finirle addosso */
body:has(.chiudi) header.top .w{padding-right:66px}body:has(.chiudi) header.top nav.guide a:not([href="/"]){display:none}}
/* 9/12/2026 ✕ per uscire, in alto a destra; 26/12: scritta qui (prima era solo in pagine.css e la ricostruzione l'aveva tolta) */
.chiudi{position:fixed;top:calc(8px + env(safe-area-inset-top));right:14px;z-index:21;width:46px;height:46px;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;background:#fff;color:var(--ink);font:600 18px/1 var(--sans);text-decoration:none}
.chiudi:hover{border-color:var(--ink);color:var(--ink)}@media(min-width:561px){body:has(.chiudi) header.top .w{padding-right:76px}}
"""

NAV = ('<header class="top"><div class="w"><a class="marchio" href="/">Ach\'s Places Guide</a>'
       '<nav class="guide" aria-label="Le guide di Ach">'
       '<a href="https://achevents.com">Eventi</a>'
       '<a href="https://achdinners.com">Osterie</a>'
       '<a href="/">Mappa e filtri</a></nav></div></header>')

PIE = ('<footer><div class="w"><p>Testi originali di Ach\'s Places Guide; le informazioni pratiche sono '
       'riassunte dalle fonti ufficiali citate in ogni scheda. Alcuni link a biglietti e visite guidate sono '
       'affiliati: se acquisti, la guida riceve una commissione senza costi in più per te.</p>'
       f'<p>Aggiornato il {OGGI} · <a href="/">Guida completa, mappa e filtri</a> · '
       '<a href="/comuni/">Tutti i comuni</a> · <a href="/metodo/" aria-label="Metodo e fonti della guida">Metodo e fonti</a></p></div></footer>')

GC = '<script data-goatcounter="https://achplaces.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'


def pagina(titolo, descr, url, corpo, jsonld=None, prof=0, testa="", cl="w"):
    su = "../" * prof
    # 17/11/2026: Google taglia i titoli oltre ~65 caratteri; se il titolo è lungo si toglie il marchio in coda
    # (resta in og:site_name). Le pagine inglesi accettano il titolo con o senza marchio.
    if titolo.endswith(" | Ach's Places Guide") and len(titolo) > 65:
        titolo = titolo[: -len(" | Ach's Places Guide")]
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))}</script>' if jsonld else ""
    return ("<!doctype html><html lang=\"it\" style=\"scroll-padding-top:80px\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{e(titolo)}</title><meta name=\"description\" content=\"{e(descr)}\">"
            f"<link rel=\"canonical\" href=\"{e(url)}\">"
            f"<meta property=\"og:title\" content=\"{e(titolo)}\"><meta property=\"og:description\" content=\"{e(descr)}\">"
            f"<meta property=\"og:type\" content=\"article\"><meta property=\"og:url\" content=\"{e(url)}\">"
            "<meta property=\"og:site_name\" content=\"Ach's Places Guide\"><meta property=\"og:locale\" content=\"it_IT\">"
            f"<meta property=\"og:image\" content=\"{SITO}/anteprima.png\"><meta property=\"og:image:width\" content=\"1200\">"
            "<meta property=\"og:image:height\" content=\"630\"><meta name=\"twitter:card\" content=\"summary_large_image\">"
            f"<link rel=\"stylesheet\" href=\"{su}pagine.css\">{testa}{ld}{GC}</head><body>"
            + NAV + f"<main class=\"{cl}\">" + corpo + "</main>" + PIE + "</body></html>")


def link_biglietti(p):
    """Tiqets passa dalla rete Awin; GetYourGuide ha il codice partner nell'indirizzo."""
    # 20/11/2026: terzo valore = attributi GoatCounter dei partner (partner/<dominio di arrivo>/<luogo>), come nella guida
    out = []
    if p.get("tq"):
        import urllib.parse
        out.append((f"https://www.awin1.com/cread.php?awinmid={MID_TIQETS}&awinaffid={AWIN}&ued="
                    + urllib.parse.quote(p["tq"], safe=""), "Biglietti su Tiqets", gc_partner(p["tq"], p, "Tiqets")))
    if p.get("gy"):
        u = p["gy"] + ("&" if "?" in p["gy"] else "?") + f"partner_id={GYG}&utm_medium=online_publisher"
        out.append((u, "Visite guidate su GetYourGuide", gc_partner(p["gy"], p, "GetYourGuide")))
    if p.get("ticketUrl"):
        out.append((p["ticketUrl"], "Biglietti sul sito ufficiale", ""))
    return out


def gc_partner(u, p, nome):
    """Clic sul partner per la pagina delle visite: data-goatcounter-click="partner/<dominio>/<id del luogo>"."""
    import urllib.parse
    h = urllib.parse.urlsplit(u).hostname or ""
    if h.endswith("awin1.com"):
        h = urllib.parse.urlsplit((urllib.parse.parse_qs(urllib.parse.urlsplit(u).query).get("ued") or [""])[0]).hostname or h
    h = h[4:] if h.startswith("www.") else h
    return f' data-goatcounter-click="partner/{e(h)}/{e(p["id"])}" data-goatcounter-title="Partner: {e(nome)}"'


def ricco(p):
    """Ha una pagina propria solo il luogo con abbastanza contenuto da reggerla da solo. Una pagina già online resta viva finché il luogo c'è (30/12/2026:
    2.050 pagine, dal Castello di Itri in giù, avevano perso il punteggio: restavano online ferme e fuori dalla mappa del sito, in inglese no)."""
    return p.get("ps") not in ("", None) or p.get("pagamento") or p.get("unesco") or os.path.exists(os.path.join(OUT, "luogo", p["id"], "index.html"))


def etichette(p):
    t = [CATN[p["cat"]], p.get("sub")]
    if p.get("unesco"): t.append("Patrimonio UNESCO")
    if p.get("gratis"): t.append("Ingresso gratuito")
    elif p.get("pagamento"): t.append("Ingresso a pagamento")
    if p.get("vista"): t.append("Punto panoramico")
    return '<p class="meta">' + " · ".join(e(x) for x in t if x) + "</p>"


def fatti(p, breve):
    f = []
    if p.get("address"): f.append(f"<li><b>Dove</b> {e(p['address'])}</li>")
    if p.get("price"): f.append(f"<li><b>Ingresso</b> {e(p['price'])}</li>")
    if p.get("duration") or p.get("tempo"): f.append(f"<li><b>Tempo consigliato</b> {e(p.get('duration') or p['tempo'])}</li>")
    if not breve and p.get("access"): f.append(f"<li><b>Accessibilità</b> {e(p['access'])}</li>")
    if p.get("official"):
        q = "Scheda sul portale turistico" if p.get("ownSite") is False else "Sito ufficiale"
        f.append(f'<li><b>{q}</b> <a href="{e(p["official"])}" rel="nofollow noopener">{e(p["official"].split("/")[2])}</a></li>')
    if not breve and p.get("hoursUrl"): f.append(f'<li><b>Orari</b> <a href="{e(p["hoursUrl"])}" rel="nofollow noopener">pagina ufficiale</a></li>')
    for u, q, gc in link_biglietti(p):
        f.append(f'<li><b>Biglietti</b> <a href="{e(u)}" rel="sponsored nofollow noopener"{gc}>{e(q)}</a></li>')
    return ('<ul class="fatti">' + "".join(f) + "</ul>") if f else ""


def blocco_breve(p, c):
    """Scheda corta nella pagina del comune: il testo lungo sta solo nella pagina del luogo."""
    nome = (f'<a href="/luogo/{e(p["id"])}/">{e(p["name"])}</a>') if (ap["luoghi"] and ricco(p)) else e(p["name"])
    t = [f'<h3 id="{e(slug(p["id"], 80))}" aria-level="2">{nome}</h3>', etichette(p)]
    if p.get("desc"): t.append(f"<p>{e(p['desc'])}</p>")
    if p.get("statusNote"): t.append(f'<p class="avviso">{e(p["statusNote"])}</p>')
    elif p.get("stato") == "closed": t.append('<p class="avviso">Luogo attualmente chiuso: verifica prima di partire.</p>')
    t.append(fatti(p, True))
    src = [s for s in (p.get("sources") or []) if len(s) > 1]
    if src:
        viste, dom = set(), []
        for s in src:
            d = s[1].split("/")[2].replace("www.", "")
            if d not in viste: viste.add(d); dom.append(f'<a href="{e(s[1])}" rel="nofollow noopener">{e(d)}</a>')
        t.append('<p class="fonti">Fonti: ' + " · ".join(dom) + "</p>")
    return "".join(t)


def blocco_pieno(p, c):
    """Scheda completa nella pagina del luogo."""
    t = [etichette(p)]
    if p.get("desc"): t.append(f"<p>{e(p['desc'])}</p>")
    if p.get("why"): t.append(f"<p><b>Perché andarci.</b> {e(p['why'])}</p>")
    if p.get("statusNote"): t.append(f'<p class="avviso">{e(p["statusNote"])}</p>')
    elif p.get("stato") == "closed": t.append('<p class="avviso">Luogo attualmente chiuso: verifica prima di partire.</p>')
    t.append(fatti(p, False))
    src = [s for s in (p.get("sources") or []) if len(s) > 1]
    if src:
        t.append('<h2>Fonti</h2><p class="fonti">' + " · ".join(
            f'<a href="{e(s[1])}" rel="nofollow noopener">{e(s[0])}</a>' for s in src) + "</p>")
    return "".join(t)


def ld_luogo(p, c):
    d = {"@context": "https://schema.org", "@type": "TouristAttraction", "name": p["name"],
         "description": taglia(p.get("desc") or p["name"], 300),
         "address": {"@type": "PostalAddress", "addressLocality": c["name"],
                     "addressRegion": c.get("prov", ""), "addressCountry": "IT"}}
    if p.get("address"): d["address"]["streetAddress"] = p["address"]
    if c.get("lat") and c.get("lng"):
        d["geo"] = {"@type": "GeoCoordinates", "latitude": c["lat"], "longitude": c["lng"]}
    if p.get("official"): d["sameAs"] = p["official"]
    if p.get("gratis"): d["isAccessibleForFree"] = True
    return d


# 20/11/2026 (peso del repository): ogni giro riscriveva tutte le ~35.000 pagine (italiano e inglese) solo perche'
# cambiava la data «Aggiornato il …» e la data delle mappe del sito: circa 40 MB in piu' nella storia a ogni giro.
# Ora una pagina che non cambia nel contenuto resta com'e', con la sua data; la mappa del sito usa la data della pagina.
_DATA = re.compile(r"Aggiornato il (\d{4}-\d{2}-\d{2})")
_ALT = re.compile(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">')  # li aggiunge pagine_en.py
DATE = {}  # url -> data dell'ultimo cambiamento vero della pagina


def scrivi(percorso, testo, url=None):
    f = os.path.join(OUT, percorso)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    vecchio = open(f, encoding="utf-8").read() if os.path.exists(f) else None
    data = OGGI
    if vecchio is not None:
        m = _DATA.search(vecchio)
        if m and _DATA.sub("Aggiornato il " + OGGI, _ALT.sub("", vecchio)) == testo:
            data, testo = m[1], vecchio  # stesso contenuto: il file resta com'e'
    if vecchio != testo: open(f, "w", encoding="utf-8").write(testo)
    if url: DATE[url] = data


# ---------------------------------------------------------------- generazione
url_comune = lambda c: f"{SITO}/comune/{c['slug']}/"
url_luogo = lambda p: f"{SITO}/luogo/{p['id']}/"

# 29/11/2026 (Stefano: «nella scheda di Palazzo Reale a Milano non sono segnalati eventi»): il pulsante «Eventi qui» c'era
# solo nella scheda della Guida. Anche le pagine dei luoghi (quelle di Google e dei link condivisi, italiane e inglesi) leggono
# /eventi-qui.json (sorgenti/eventi_qui.py, aggiornato ogni notte) e mostrano il pulsante se il luogo ha eventi su Ach's Events.
# Si legge all'apertura e non si scrive nella pagina: così è sempre aggiornato anche se le pagine non si rigenerano.
# Il file si cerca a partire dall'indirizzo della pagina (prima di /luogo/), così funziona anche nell'anteprima dei rami.
EVQ_PAGINA = ('<div id="evq" data-id="__ID__"></div><style>#evq a{display:inline-flex;align-items:center;gap:10px;margin:4px 0 14px;'
              'padding:8px 16px 8px 8px;border-radius:999px;background:#3d5f7d;color:#fff;font-weight:700;text-decoration:none}'
              '#evq a:hover{background:#2c4860}#evq svg{display:block;flex:none}#evq small{display:block;font-weight:400;opacity:.85}</style>'
              '<script>(function(){var b=document.getElementById("evq");if(!b||!window.fetch)return;var id=b.getAttribute("data-id"),'
              'pa=location.pathname.split("/luogo/")[0],en=/\\/en$/.test(pa);fetch(pa.replace(/\\/en$/,"")+"/eventi-qui.json",{cache:"no-cache"}).then(function(r){return r.ok?r.json():{}})'
              '.then(function(j){var L=j[id]||j[id.replace(/^bologna-bo--/,"")];if(!L||!L.length)return;'
              'var x=L.slice().sort(function(a,c){return(c[2]+c[3])-(a[2]+a[3])})[0],m=x[2]>=x[3]?"m":(x[4]||"s"),'
              'u="https://achevents.com/"+(x[0]?x[0]+"/":"")+"?luogo="+encodeURIComponent(x[1])+"&modo="+m,a=document.createElement("a");'
              'a.href=u;a.target="_blank";a.rel="noopener";a.setAttribute("data-goatcounter-click","eventi-qui-pagina");'
              'a.innerHTML=\'<svg viewBox="0 0 100 100" width="40" height="40" aria-hidden="true"><circle cx="50" cy="50" r="48" fill="#f6efe4"/>'
              '<g transform="translate(29 29) scale(.42)" stroke="#3d5f7d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none">'
              '<path d="M18 30h64v12a8 8 0 0 0 0 16v12H18V58a8 8 0 0 0 0-16Z"/><path d="M60 32v6M60 47v6M60 62v6"/></g></svg>\''
              '+"<span>"+(en?"Events here":"Eventi qui")+"<small>"+(en?"exhibitions and shows on Ach\\u2019s Events":'
              '"mostre e spettacoli su Ach\\u2019s Events")+"</small></span>";b.appendChild(a)}).catch(function(){})})()</script>')
url_reg = lambda r: f"{SITO}/regione/{r}/"
# le schede dei posti (1/1/2027): una forma sola per comuni, province, regioni e zone, in sorgenti/posti/
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "posti")); import scheda, hashlib
POSTI = scheda.Dati(comuni, NOMEREG, lambda p: bool(ap["luoghi"] and ricco(p)), slug)
_imp = lambda n: hashlib.md5(open(os.path.join(scheda.QUI, n), "rb").read()).hexdigest()[:8]
POSTI_TESTA = f'<link rel="stylesheet" href="/posti.css?v={_imp("posti.css")}"><script defer src="/posti.js?v={_imp("posti.js")}"></script>'
for _n in ("posti.css", "posti.js"): open(os.path.join(OUT, _n), "w", encoding="utf-8").write(open(os.path.join(scheda.QUI, _n), encoding="utf-8").read())


def dettagli(p, c):
    """Nella scheda del comune ogni luogo si apre e dice tutto: testo, avvisi, indirizzo, prezzo, tempo, sito, biglietti, fonti."""
    t = []
    if p.get("desc"): t.append(f"<p>{e(p['desc'])}</p>")
    if p.get("statusNote"): t.append(f'<p class="avviso">{e(p["statusNote"])}</p>')
    elif p.get("stato") == "closed": t.append('<p class="avviso">Luogo attualmente chiuso: verifica prima di partire.</p>')
    d = ([f'<p><b>Perché andarci.</b> {e(p["why"])}</p>'] if p.get("why") else []) + [fatti(p, False)]; viste = []
    for s_ in [x for x in (p.get("sources") or []) if len(x) > 1]:
        h = s_[1].split("/")[2].replace("www.", "")
        if h not in [v[0] for v in viste]: viste.append((h, s_[1]))
    if viste: d.append('<p class="fonti">Fonti: ' + " · ".join(f'<a href="{e(u)}" rel="nofollow noopener">{e(h)}</a>' for h, u in viste) + "</p>")
    d = "".join(x for x in d if x)
    return "".join(t) + (f"<details><summary>Informazioni</summary>{d}</details>" if d else "")


urls = []
nluo = 0

for c in sorted(comuni, key=lambda c: (c["regione"], c["prov"], c["name"])):
    pl = c["places"]
    if not pl: continue
    reg, prov = NOMEREG[c["regione"]], c.get("provName") or c["prov"]
    titolo = f"Cosa vedere a {c['name']} ({c['prov']}): {len(pl)} luoghi da visitare"
    descr = taglia(c.get("lede") or f"I luoghi da visitare a {c['name']}, in provincia di {prov}: "
                   + ", ".join(p["name"] for p in pl[:4]) + ".")
    corpo = [scheda.di_comune(POSTI, c, lambda p: dettagli(p, c))]
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": titolo,
          "numberOfItems": len(pl),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"],
                               "url": url_luogo(p) if (ap["luoghi"] and ricco(p)) else url_comune(c) + "#" + slug(p["id"], 80)}
                              for i, p in enumerate(pl[:60])]}
    scrivi(f"comune/{c['slug']}/index.html", pagina(titolo + " | Ach's Places Guide", descr, url_comune(c), "".join(corpo), ld, 2, POSTI_TESTA, "largo"), url_comune(c))
    urls.append((url_comune(c), "0.8"))

    if ap["luoghi"]:
        for p in pl:
            if not ricco(p): continue
            t2 = f"{p['name']}, {c['name']} ({c['prov']})"  # 17/11: titolo corto per Google
            t2 += ": cosa sapere prima di andarci" if len(t2) <= 35 else ": cosa sapere" if len(t2) <= 52 else ""
            d2 = taglia(p.get("desc"))
            b = [f'<p class="briciole"><a href="/">Italia</a> › <a href="/regione/{e(c["regione"])}/">{e(reg)}</a> › '
                 f'<a href="/comune/{e(c["slug"])}/">{e(c["name"])}</a></p>',
                 "<h1>" + e(p["name"]) + "</h1>",
                 EVQ_PAGINA.replace("__ID__", e(p["id"])),
                 blocco_pieno(p, c),
                 f'<a class="apri" href="/#{e(c["slug"])}">Vedi {e(c["name"])} sulla mappa della guida</a>']
            altri = [x for x in pl if x["id"] != p["id"]][:10]
            if altri:
                b.append(f'<h2>Altri luoghi a {e(c["name"])}</h2><ul class="elenco">' + "".join(
                    (f'<li><a href="/luogo/{e(x["id"])}/">{e(x["name"])}</a></li>' if ricco(x)
                     else f'<li><a href="/comune/{e(c["slug"])}/#{e(slug(x["id"], 80))}">{e(x["name"])}</a></li>')
                    for x in altri)
                    + f'</ul><p><a href="/comune/{e(c["slug"])}/">Tutti i {len(pl)} luoghi di {e(c["name"])}</a></p>')
            scrivi(f"luogo/{p['id']}/index.html", pagina(t2 + " | Ach's Places Guide", d2, url_luogo(p), "".join(b), ld_luogo(p, c), 2), url_luogo(p))
            urls.append((url_luogo(p), "0.6"))
            nluo += 1

for r, cs in REGIONI.items():
    cs = sorted([x for x in cs if x["places"]], key=lambda x: (x["prov"], x["name"]))
    if not cs: continue
    nl = sum(len(x["places"]) for x in cs)
    titolo = f"Cosa vedere in {NOMEREG[r]}: {nl} luoghi in {len(cs)} comuni"
    corpo = [scheda.di_regione(POSTI, r)]
    scrivi(f"regione/{r}/index.html", pagina(titolo + " | Ach's Places Guide",
           taglia(f"I luoghi da visitare in {NOMEREG[r]}, comune per comune, con fonti ufficiali, orari e ingressi."),
           url_reg(r), "".join(corpo), None, 2, POSTI_TESTA, "largo"), url_reg(r))
    urls.append((url_reg(r), "0.9"))
# 1/1/2027 (Stefano 18:37: «deve valere in realtà per i comuni, le province, le regioni, le zone»): province e zone hanno la loro scheda
for pv in sorted(POSTI.PV):
    cs, n, u = POSTI.PV[pv], POSTI.NPV[pv], f"{SITO}/provincia/{pv.lower()}/"
    scrivi(f"provincia/{pv.lower()}/index.html", pagina(f"Cosa vedere in provincia di {n}: {scheda.quanto(cs)} luoghi in {len(cs)} comuni | Ach's Places Guide",
           taglia(f"I luoghi da visitare in provincia di {n}, comune per comune, con fonti ufficiali, orari e ingressi."), u, scheda.di_provincia(POSTI, pv), None, 2, POSTI_TESTA, "largo"), u)
    urls.append((u, "0.8"))
for z in sorted(POSTI.ZONE):
    cs, u = POSTI.ZONE[z], f"{SITO}/zona/{scheda.sl(z)}/"
    scrivi(f"zona/{scheda.sl(z)}/index.html", pagina(f"{z}, cosa vedere: {scheda.quanto(cs)} luoghi in {len(cs)} comuni | Ach's Places Guide",
           taglia(f"{z}: i luoghi da visitare, comune per comune, con fonti ufficiali, orari e ingressi."), u, scheda.di_zona(POSTI, z), None, 2, POSTI_TESTA, "largo"), u)
    urls.append((u, "0.8"))

for c in comuni:
    for p in c["places"]: p.pop("_c", None)   # il rimando al comune serviva solo alle schede dei posti
tot = sum(len(c["places"]) for c in comuni)
corpo = ['<h1>Tutti i comuni della guida</h1>',
         f'<p class="lede">{tot} luoghi da visitare in {len([c for c in comuni if c["places"]])} comuni italiani, '
         "regione per regione.</p>"]
for r in sorted(REGIONI, key=lambda r: NOMEREG[r]):
    cs = [x for x in REGIONI[r] if x["places"]]
    if cs:
        corpo.append(f'<h2><a href="/regione/{e(r)}/">{e(NOMEREG[r])}</a></h2>'
                     f'<p class="meta">{len(cs)} comuni · {sum(len(x["places"]) for x in cs)} luoghi</p>')
scrivi("comuni/index.html", pagina("Tutti i comuni | Ach's Places Guide",
       f"I {tot} luoghi della guida, comune per comune e regione per regione.",
       f"{SITO}/comuni/", "".join(corpo), None, 1), f"{SITO}/comuni/")
urls.append((f"{SITO}/comuni/", "0.9"))
urls.append((f"{SITO}/", "1.0"))
# 9/12/2026: Metodo e Archivio delle fonti, pagine del sito dal giorno in cui la guida classica non si pubblica più
# (le scrive sorgenti/pagine_metodo.py a ogni pubblicazione)
urls += [(f"{SITO}/metodo/", "0.5"), (f"{SITO}/fonti/", "0.4"), (f"{SITO}/manda-una-foto/", "0.3")]   # 10/12/2026: anche Manda una foto
# 10/12/2026: queste tre pagine le scrive pagine_metodo.py, non questo giro: senza una data loro prendevano «oggi» a ogni giro e
# la mappa del sito cambiava sempre (prova_pagine: «giro senza cambiamenti: sitemap riscritte»). Tengono la data già scritta.
_PRIMA = {}
for _f in glob.glob(os.path.join(OUT, "sitemap-*.xml")):
    if os.path.basename(_f).startswith("sitemap-en"): continue
    _PRIMA.update(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", open(_f, encoding="utf-8").read()))
for _u in ("metodo/", "fonti/", "manda-una-foto/"):
    DATE.setdefault(f"{SITO}/{_u}", _PRIMA.get(f"{SITO}/{_u}", OGGI))
DATE[f"{SITO}/"] = max(DATE.values(), default=OGGI)

scrivi("pagine.css", CSS)

PER = 20000
parti = [urls[i:i + PER] for i in range(0, len(urls), PER)]
for i, parte in enumerate(parti, 1):
    scrivi(f"sitemap-{i}.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
               f"<url><loc>{e(u)}</loc><lastmod>{DATE.get(u, OGGI)}</lastmod><priority>{p}</priority></url>\n" for u, p in parte)
           + "</urlset>\n")
scrivi("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
       '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
           f"<sitemap><loc>{SITO}/sitemap-{i}.xml</loc><lastmod>{max(DATE.get(u, OGGI) for u, _ in parte)}</lastmod></sitemap>\n"
           for i, parte in enumerate(parti, 1)) + "</sitemapindex>\n")
scrivi("robots.txt", ROBOTS_AI + f"User-agent: *\nAllow: /\n\nSitemap: {SITO}/sitemap.xml\n")

# 18/11/2026: le pagine di luoghi e comuni che questa costruzione non scrive piu' (luogo tolto o senza contenuto
# per una pagina propria) si tolgono, come gia' fa pagine_en.py per l'inglese: restavano online con il testo vecchio
# e fuori dalla mappa del sito. Paracadute: se sparirebbero piu' di 100 pagine, non si toglie nulla e si avvisa.
import shutil
_vive = {u[len(SITO) + 1:].rstrip("/") for u, _ in urls}
_vecchie = [d for k in ("luogo", "comune", "provincia", "zona") for d in glob.glob(os.path.join(OUT, k, "*"))
            if os.path.isdir(d) and os.path.relpath(d, OUT).replace(os.sep, "/") not in _vive]
if len(_vecchie) > 100:
    print(f"ATTENZIONE: {len(_vecchie)} pagine non piu' generate, non tolte (troppe: controllare i dati)")
else:
    for d in _vecchie: shutil.rmtree(d)
    if _vecchie: print("pagine tolte:", ", ".join(os.path.relpath(d, OUT) for d in _vecchie))

print(f"Scritte {len(urls)} pagine: {len([u for u, _ in urls if '/comune/' in u])} comuni, "
      f"{nluo} luoghi, {len(REGIONI)} regioni; {len(parti)} file di mappa del sito")

# 27/12/2026: l'elenco dei link che il controllo del lunedì guarda (link.yml) era fermo: 3.391 link nuovi mai controllati e 2.100
# spariti ancora in lista. Si rifà qui, dalle stesse schede; le pagine di Wikipedia restano quelle dell'elenco (hanno il loro flusso).
_TUTTI = os.path.join(RADICE, "sorgenti", "link", "tutti.json")
if os.path.exists(_TUTTI) and OUT == RADICE:
    def _link(o, S):
        if isinstance(o, str): (S.add(o) if o.startswith("http") and " " not in o else None)
        elif isinstance(o, dict): [_link(v, S) for v in o.values()]
        elif isinstance(o, (list, tuple)): [_link(v, S) for v in o]
        return S
    _prima = json.load(open(_TUTTI, encoding="utf-8")); _ora = _link(comuni, set()) | {u for u in _prima if "wikipedia.org" in u}
    _ora |= {f["sito"] for f in json.load(open(os.path.join(RADICE, "sorgenti", "data", "comuni-fatti.json"), encoding="utf-8")).values() if str(f.get("sito") or "").startswith("http")}   # 2/1/2027: 8.000 siti dei Comuni mai controllati
    if len(_ora) > .7 * len(_prima):
        json.dump(sorted(_ora), open(_TUTTI, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"link da controllare: {len(_ora)} (prima {len(_prima)})")
    else: print(f"ATTENZIONE: solo {len(_ora)} link trovati, elenco del controllo non toccato")
