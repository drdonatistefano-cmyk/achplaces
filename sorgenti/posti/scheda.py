"""La scheda di un posto: comune, provincia, regione, zona (Stefano 1/1/2027 18:37: «ripensata nello stile elegante e moderno che abbiamo per tutto il resto del sito, molto più utile, con tutte
le informazioni possibili e unitarie»). Una sola forma per tutti: foto e nome, i numeri, i luoghi da non perdere, tutti i luoghi coi filtri, la mappa, dove mangiare, i piatti, gli eventi, il viaggio,
i dintorni, le fonti. Ciò che cambia ogni giorno (locali, eventi, piatti) lo legge la pagina da viaggio/d (posti.js). Usata da sorgenti/pagine.py; i fatti dei comuni da sorgenti/posti/raccogli.py."""
import collections, glob, html, json, math, os, re, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.dirname(os.path.dirname(QUI))
e = lambda s: html.escape(str(s if s is not None else ""), quote=True)
J = lambda *p: json.load(open(os.path.join(RAD, *p), encoding="utf-8"))
def sl(s): return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")).strip("-")
def km(a, b): return 6371 * math.hypot(math.radians(b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2)), math.radians(b[0] - a[0]))
def mila(n): return f"{int(round(n)):,}".replace(",", ".")
IC = {"viaggio": "M8.5 18.5H16a3.3 3.3 0 0 0 0-6.6H8a3.3 3.3 0 0 1 0-6.4h7.5M6 16a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM18 3a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z", "mappa": "M9 4.5 3.500 7v12.500L9 17l6 2.500 5.500-2.500V4.500L15 7 9 4.500zM9 4.500V17M15 7v12.500", "guida": "M4 4h6.500v6.500H4zM13.500 4H20v6.500h-6.500zM4 13.500h6.500V20H4zM13.500 13.500H20V20h-6.500z",
 "gente": "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM22 21v-2a4 4 0 0 0-3-3.870M16 3.130a4 4 0 0 1 0 7.750", "alt": "m8 3 4 8 5-5 5 15H2zM4.140 15.080c2.620-1.570 5.240-1.430 7.860.420 2.740 1.940 5.490 2 8.230.190", "area": "M4 9V4h5M20 15v5h-5M15 4h5v5M9 20H4v-5", "patrono": "M12 3v18M6.500 8.500h11", "posta": "M3 6h18v12H3zM3 7l9 6.500L21 7", "tel": "M6.5 3.5h3l1.500 4-2 1.600a12 12 0 0 0 5.900 5.900l1.600-2 4 1.500v3a2 2 0 0 1-2.200 2A16.500 16.500 0 0 1 4.500 5.700a2 2 0 0 1 2-2.200z", "web": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c5 5.500 5 12.500 0 18M12 3c-5 5.500-5 12.500 0 18",
 "luogo": "M12 21s-7-6.200-7-11.500a7 7 0 0 1 14 0C19 14.800 12 21 12 21zM12 7a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z", "unesco": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7.500 16.500 12 12 16.500 7.500 12z", "gratis": "M4 8.500h16v3a1.500 1.500 0 0 0 0 3v3H4v-3a1.500 1.500 0 0 0 0-3zM9 13h6", "case": "M3 21h18M5 21V8l7-5 7 5v13M10 21v-6h4v6", "freccia": "m9 18 6-6-6-6", "tempo": "M12 3.500a8.500 8.500 0 1 0 0 17 8.500 8.500 0 0 0 0-17M12 7.500V12l3 2", "coperto": "M3 12a9 9 0 0 1 18 0zM12 12v6.500a2 2 0 0 1-4 0"}
def ic(k): return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="{IC[k]}"/></svg>'
NOMEC = {"storia": "Monumenti", "musei": "Musei", "sacro": "Chiese", "natura": "Natura", "locale": "Tradizioni"}; COLC = {"storia": "#8a5a2b", "musei": "#7a4a8f", "sacro": "#3f5a9c", "natura": "#2f7a5c", "locale": "#a3602f"}
PIU_ABITANTI_NO = {"SS", "NU", "OR", "CA", "SU", "GA", "OG", "MS_"}      # Sardegna: le province sono cambiate, i codici vecchi e nuovi si mescolano

class Dati:
    def __init__(s, comuni, nomereg, luoghi_ricchi, slug):
        s.C = [c for c in comuni if c["places"]]; s.NR = nomereg; s.ricco = luoghi_ricchi; s.slug = slug; s.per = {c["slug"]: c for c in s.C}
        s.F = J("sorgenti", "data", "comuni-fatti.json"); s.V = J("vicini.json"); s.LIV = J("sorgenti", "data", "da-non-perdere.json")["l"]; s.AR = J("sorgenti", "scorri", "aree.json"); s.SAG = J("sorgenti", "scorri", "sagome.json"); s.X, s.FO = {}, {}
        for f in sorted(glob.glob(os.path.join(RAD, "viaggio", "d", "*.json"))):
            for x in json.load(open(f, encoding="utf-8"))["l"]: s.X[x[0]] = x
        for f in sorted(glob.glob(os.path.join(RAD, "viaggio", "foto", "*.json"))): s.FO.update(json.load(open(f, encoding="utf-8")))
        I = J("viaggio", "imposta", "indice.json"); s.ZONE = collections.defaultdict(list); s.ZDI = collections.defaultdict(list); noti = {(c["name"], c["prov"]): c for c in s.C}
        for c in I["comuni"]:
            k = noti.get((c[0], c[1]))
            if k:
                for z in c[5]: s.ZONE[I["zone"][z]].append(k); s.ZDI[k["slug"]].append(I["zone"][z])
        s.ZONE = {z: l for z, l in s.ZONE.items() if sum(len(c["places"]) for c in l) >= 8}
        for k in s.ZDI: s.ZDI[k] = [z for z in s.ZDI[k] if z in s.ZONE]
        s.PV, s.RG = collections.defaultdict(list), collections.defaultdict(list)
        for c in s.C: s.PV[c["prov"]].append(c); s.RG[c["regione"]].append(c)
        s.NPV = {p: (l[0].get("provName") or p) for p, l in s.PV.items()}
        for c in s.C:
            for p in c["places"]: p["_c"] = c
    def vivo(s, u):
        """2/1/2027: anche il sito del Comune segue le correzioni dei link; se è sparito non si mostra"""
        if not hasattr(s, "LC"): s.LC = json.load(open(os.path.join(RAD, "sorgenti", "data", "link_correzioni.json"), encoding="utf-8"))
        for _ in range(20):
            if u not in s.LC["rid"] or s.LC["rid"][u] == u: break
            u = s.LC["rid"][u]
        return None if u in s.LC["rotti"] else u
    def xid(s, p): return s.X.get(p["id"]) or s.X.get("bologna-bo--" + p["id"])
    def liv(s, p): return (s.LIV.get(p["id"]) or s.LIV.get("bologna-bo--" + p["id"]) or [9, 0])
    def ordina(s, l): return sorted(l, key=lambda p: (s.liv(p)[0], -s.liv(p)[1], (s.xid(p) or [0] * 10)[9] or 1e9, p["name"]))
    def foto(s, p):
        """(grande, piccola, credito, pagina) oppure niente"""
        x = s.xid(p)
        if not x or not x[11]: return None   # 2/1/2027: la foto è la colonna 11 (0 niente, 1 f/, 2 g/, 3 Bologna); la 5 è «punto preciso»: 248 luoghi davano un riquadro vuoto
        i = x[0]; m = "/f/" + (i.split("--")[1] if not os.path.exists(os.path.join(RAD, "f", i + ".webp")) else i) + ".webp"; f = s.FO.get(i)
        if not f: return (m, m, "", "")
        return (("https://upload.wikimedia.org/wikipedia/commons/thumb/" + f[0]) if f[0] else "/g/" + i + ".webp", m, f[1], f[2])
    def vera(s, p):
        """una foto vera: le vedute dall'alto (AGEA) vanno bene nell'elenco, non in testa"""
        f = s.foto(p); return bool(f) and not str(f[2]).startswith("AGEA")
    def url(s, p): return f'/luogo/{p["id"]}/' if s.ricco(p) else f'/comune/{p["_c"]["slug"]}/#{s.slug(p["id"], 80)}'
    def gruppo(s, pref):
        l = [v for k, v in s.F.items() if k[:3] in pref and k[:3] != "000"]
        return {"n": len(l), "ab": sum(v["ab"][0] for v in l if "ab" in v), "kmq": sum(v.get("kmq", 0) for v in l), "alt": max([v.get("alt", 0) for v in l] or [0])}

def img(D, p, grande=True, subito=False, cl=""):
    f = D.foto(p)
    if not f: return f'<span class="ph {cl}" style="--c:{COLC.get(p["cat"], "#2f7a5c")}">{ic("luogo")}</span>'
    a = f[0] if grande else f[1]
    return f'<img class="{cl}" src="{e(a)}" alt=""' + (f' data-mini="{e(f[1])}"' if a != f[1] else "") + (' fetchpriority="high"' if subito else ' loading="lazy"') + ' decoding="async">'
def segni(p):
    t = []
    if p.get("unesco"): t.append("UNESCO")
    if p.get("gratis"): t.append("Gratis")
    if p.get("coperto"): t.append("Al coperto")
    if p.get("vista"): t.append("Panorama")
    return "".join(f"<em>{x}</em>" for x in t[:3])
def carta(D, p, dove, i=0):
    return f'<a class="carta" href="{e(D.url(p))}">{img(D, p)}<span class="et"><b>{e(p["name"])}</b><small>{e(p["_c"]["name"]) if dove else e(p.get("sub") or NOMEC.get(p["cat"], ""))}</small></span></a>'
def riga(D, p, dove, pieno, i, corpo=""):
    """una riga dell'elenco; nel comune si apre e dà tutto: testo, indirizzo, prezzo, tempo, sito, biglietti, fonti"""
    u = D.url(p); att = f'data-c="{e(p["cat"])}" data-g="{int(bool(p.get("gratis")))}" data-i="{int(bool(p.get("coperto")))}" data-u="{int(bool(p.get("unesco")))}"'
    nome = f'<a href="{e(u)}">{e(p["name"])}</a>' if D.ricco(p) or dove else f'<a href="#{e(D.slug(p["id"], 80))}">{e(p["name"])}</a>'
    f = D.foto(p) if pieno else None
    if f and f[0] != f[1]: att += f' data-foto="{e(f[0])}"'
    if f and f[2]: att += f' data-cr="{e(f[2])}"' + (f' data-cu="{e(f[3])}"' if str(f[3]).startswith("http") else "")
    return (f'<li class="lu" id="{e(D.slug(p["id"], 80))}" {att}>' if pieno else f'<li class="lu" {att}>') + f'<div class="l1">{img(D, p, False)}<div class="l2"><h3>{nome}</h3><p class="sub"><span>{e(p.get("sub") or "")}</span>' + (f'<span>{e(p["_c"]["name"])}</span>' if dove else "") + f'</p><p class="seg">{segni(p)}</p></div></div>' + corpo + "</li>"
def cifra(k, v, n): return f'<div>{ic(k)}<dt>{e(n)}</dt><dd>{v}</dd></div>'

def corpo(D, t, chi, nome, art, l_comuni, briciole, lede, breve, vicine, extra="", avviso="", fonti=(), azioni=None, righe=None):
    """t = comune | provincia | regione | zona; art = «a Grosseto», «in provincia di Grosseto», «in Toscana», «in Maremma»"""
    dove = t != "comune"; nc = len(l_comuni)
    # nel comune: prima i famosissimi, poi l'ordine scelto da chi ha scritto la guida; altrove conta la notorietà
    P = D.ordina([p for c in l_comuni for p in c["places"]]) if dove else sorted(l_comuni[0]["places"], key=lambda p: D.liv(p)[0] if D.liv(p)[0] < 3 else 3); nP = len(P)
    confoto = [p for p in P if D.vera(p) and D.foto(p)[0] != D.foto(p)[1]] or [p for p in P if D.vera(p)]
    if dove:      # mai due foto dello stesso comune in testa
        v, a = set(), []
        for p in confoto:
            if p["_c"]["slug"] not in v: v.add(p["_c"]["slug"]); a.append(p)
        confoto = a if len(a) >= 3 else confoto
    eroi = confoto[:5]; eroi = eroi if len(eroi) >= 5 else eroi[:3] if len(eroi) >= 3 else eroi[:1]
    conta = collections.Counter(p["cat"] for p in P); uq = sum(bool(p.get("unesco")) for p in P); gq = sum(bool(p.get("gratis")) for p in P)
    pv = sorted({c["prov"] for c in l_comuni}); la = sum(c["lat"] for c in l_comuni if c.get("lat")) / max(1, sum(1 for c in l_comuni if c.get("lat"))); lo = sum(c["lng"] for c in l_comuni if c.get("lng")) / max(1, sum(1 for c in l_comuni if c.get("lng")))
    famosi = [p for p in P if D.liv(p)[0] < 3 and (D.vera(p) or D.liv(p)[0] == 1)] if dove else [p for p in P if D.vera(p)] if nP > 3 else []
    if dove and len(famosi) < 6: famosi += [p for p in P if D.vera(p) and p not in famosi][:6 - len(famosi)]
    famosi = famosi[:12 if dove else 6]; famosi = famosi[:len(famosi) // 3 * 3]
    az = azioni
    h = [f'<div class="posto" data-t="{t}" data-nome="{e(nome)}" data-pv="{" ".join(pv)}" data-la="{la:.4f}" data-lo="{lo:.4f}"' + (f' data-com="{e("|".join(c["name"] for c in l_comuni))}"' if t in ("zona", "comune") else "") + '>',
         f'<section class="testata{"" if eroi else " sola"}"><div class="tt"><p class="briciole">{briciole}</p><h1><small>Cosa vedere {e(art[0])}</small>{e(art[1])}</h1>' + (f'<p class="lede">{e(lede)}</p>' if lede else ""),
         f'<p class="quanti"><span>{ic("luogo")}<b>{mila(nP)}</b> {"luoghi" if nP != 1 else "luogo"}</span>' + (f'<span>{ic("case")}<b>{nc}</b> comuni</span>' if dove else "") + (f'<span>{ic("gratis")}<b>{mila(gq)}</b> gratis</span>' if gq else "") + (f'<span>{ic("unesco")}<b>{uq}</b> UNESCO</span>' if uq else "") + "</p>",
         f'<div class="azioni"><a class="pr" href="{e(az["viaggio"])}">{ic("viaggio")}<span>Crea il viaggio</span></a><a href="#mappa">{ic("mappa")}<span>Mappa</span></a><a href="{e(az["guida"])}">{ic("guida")}<span>Nella guida</span></a></div></div>']
    if eroi: h.append(f'<div class="mos n{len(eroi)}">' + "".join(f'<a href="{e(D.url(p))}">{img(D, p, True, i == 0)}<span>{e(p["name"])}</span></a>' for i, p in enumerate(eroi)) + "</div>")
    h.append("</section>")
    salti = ([("top", "Da non perdere")] if famosi else []) + ([("comuni", "Comuni")] if dove else []) + [("luoghi", "Luoghi"), ("mappa", "Mappa"), ("tavola", "A tavola"), ("eventi", "Eventi"), ("viaggio", "Viaggio")] + ([("dintorni", "Dintorni")] if vicine else [])
    h.append('<nav class="salti" aria-label="In questa pagina">' + "".join(f'<a href="#{a}"' + (" hidden" if a in ("tavola", "eventi") else "") + f'>{b}</a>' for a, b in salti) + "</nav>")
    if avviso: h.append(f'<p class="avviso"><b>Avviso:</b> {e(avviso)}</p>')
    if breve: h.append(f'<section id="breve" aria-label="In breve"><dl class="cifre">' + "".join(breve) + "</dl></section>")
    if famosi: h.append('<section id="top"><h2>Da non perdere</h2><div class="carte">' + "".join(carta(D, p, dove) for p in famosi) + "</div></section>")
    h.append(extra)
    mostra = P if t == "comune" else P[:36]
    filtri = [(f'c:{k}', NOMEC[k], conta[k]) for k in NOMEC if conta[k]] if len(conta) > 1 else []
    if t == "comune": filtri += [("g:1", "Gratis", gq)] * (0 < gq < nP) + [("i:1", "Al coperto", sum(bool(p.get("coperto")) for p in P))] * (0 < sum(bool(p.get("coperto")) for p in P) < nP)
    if t != "comune":
        cm = collections.Counter(p["cat"] for p in mostra); filtri = [(f'c:{k}', NOMEC[k], cm[k]) for k in NOMEC if cm[k]] if len(cm) > 1 else []
    tit = ("Il luogo" if nP == 1 else f"Tutti i {nP} luoghi") if t == "comune" else (f"Tutti i {nP} luoghi" if nP <= 36 else "I luoghi più importanti")
    h.append(f'<section id="luoghi"><h2>{tit}</h2>' + (f'<div class="filtri" role="group" aria-label="Filtra i luoghi"><button aria-pressed="true" data-f="">Tutti</button>' + "".join(f'<button aria-pressed="false" data-f="{a}" style="--c:{COLC.get(a[2:], "#1f6b4f")}">{b} <small>{n}</small></button>' for a, b, n in filtri) + "</div>" if nP > 5 and filtri else "")
             + '<ul class="luoghi">' + "".join(riga(D, p, dove, t == "comune", i, righe(p) if righe else "") for i, p in enumerate(mostra)) + "</ul>" + (f'<a class="largo" href="{e(az["guida"])}">Tutti i {mila(nP)} luoghi nella guida</a>' if len(mostra) < nP else "") + "</section>")
    pt = [[round(x[3], 4), round(x[4], 4), p["name"], D.url(p), COLC.get(p["cat"], "#2f7a5c")] for p in (P if t == "comune" else P[:150]) for x in [D.xid(p)] if x and x[3]]
    h.append('<section id="mappa"><h2>Sulla mappa</h2><div class="telaio"><div id="tela" aria-label="Mappa dei luoghi"></div></div><script type="application/json" id="punti">' + json.dumps(pt, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script></section>")
    h.append('<section id="tavola" hidden><h2>A tavola</h2><div id="v-locali"></div><div id="v-piatti"></div></section><section id="eventi" hidden><h2>Eventi nei prossimi giorni</h2><div id="v-eventi"></div></section>')
    g = az["giorni"]; h.append(f'<section id="viaggio" class="fascia"><div><h2>Il tuo viaggio {e(" ".join(art))}</h2><p>Tappe, pranzo, cena, tempi di strada e una guida da sfogliare: scegli quanti giorni hai.</p></div><div class="gg">' + "".join(f'<a href="{e(u)}"><b>{n}</b> {"giorno" if n == 1 else "giorni"}</a>' for n, u in g) + "</div></section>")
    if vicine: h.append(f'<section id="dintorni"><h2>{e(vicine[0])}</h2><div class="posti">' + "".join(vicine[1]) + "</div></section>")
    cr = []
    for p in {p["id"]: p for p in eroi + famosi}.values():
        f = D.foto(p)
        if f and f[2]: cr.append(f'<li>{e(p["name"])}: <a href="{e(f[3])}" rel="nofollow noopener">{e(f[2])}</a></li>' if str(f[3]).startswith("http") else f'<li>{e(p["name"])}: {e(f[2])}</li>')
    h.append('<section class="fondo">' + ('<details><summary>Fonti</summary><ul>' + "".join(f'<li><a href="{e(s[1])}" rel="nofollow noopener">{e(s[0])}</a></li>' for s in fonti if len(s) > 1) + (f'<li><a href="https://www.wikidata.org/" rel="nofollow noopener">Wikidata</a></li>' if breve else "") + "</ul></details>" if fonti or breve else "") + ("<details><summary>Foto</summary><ul>" + "".join(cr) + "</ul></details>" if cr else "") + "</section></div>")
    return "".join(x for x in h if x)

ZONA = "M2.500 18.500c2.800-5.800 6.700-5.800 9.500 0M9.500 14.500c3-6.300 9-6 12 4M2.500 18.500h19M7.500 6.300a1.900 1.900 0 1 0 0-.1"
def segno(D, u):
    """province e regioni con la loro sagoma, le zone con le colline (Stefano 1/1/2027 21:22: «più elegante, con delle iconcine stilizzate»)"""
    t, k = u.strip("/").split("/")[:2]; d = D.SAG["p"].get(k.upper()) if t == "provincia" else D.SAG["r"].get(D.NR.get(k, "")) if t == "regione" else None
    return f'<i class="sg"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="{d}"/></svg></i>' if d else f'<i class="sg z"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ZONA}"/></svg></i>' if t == "zona" else ""
def storia(D, cod):
    """i cenni storici di aree.json con le loro fonti"""
    x = D.AR.get("st:" + cod); f = D.AR.get("fn:" + cod) or []
    return f'<section id="storia"><h2>Cenni storici</h2><p class="st">{e(x)}</p>' + ('<p class="fonti">Fonti: ' + " · ".join(f'<a href="{e(u)}" rel="nofollow noopener">{e(n)}</a>' for n, u in f) + "</p>" if f else "") + "</section>" if x else ""
def posto(D, c_o_url, nome, sotto, p=None):
    return f'<a class="po" href="{e(c_o_url)}">' + (segno(D, c_o_url) or img(D, p, False) if p else f'<span class="ph" style="--c:#2f7a5c">{ic("luogo")}</span>') + f'<span><b>{e(nome)}</b>{sotto}</span></a>'
def bella(D, comuni):
    """la foto migliore di un gruppo di comuni; ricordata, perché la stessa regione la chiedono centinaia di pagine (Cobra 2/1: pagine.py da 210 a meno della metà)"""
    k = tuple(c["slug"] for c in comuni); m = D.__dict__.setdefault("_belle", {})
    if k not in m: m[k] = _bella(D, comuni)
    return m[k]
def _bella(D, comuni):
    l = [p for c in comuni for p in c["places"] if D.foto(p)]; l = [p for p in l if D.vera(p)] or l; l = D.ordina(l) if len(comuni) > 1 else sorted(l, key=lambda p: min(D.liv(p)[0], 3)); return l[0] if l else None
def nluo(n): return f'<small>{mila(n)} {"luoghi" if n != 1 else "luogo"}</small>'
def quanto(comuni): return sum(len(c["places"]) for c in comuni)

def intorno(D, c, gia, n):
    """gli n comuni più vicini; prima si guarda entro mezzo grado, tutti solo se non bastano (stesso risultato, Cobra 2/1)"""
    qui = (c["lat"], c["lng"]); dist = lambda l: sorted([(x, km(qui, (x["lat"], x["lng"]))) for x in l if x["slug"] not in gia and x.get("lat")], key=lambda z: z[1])[:n]
    v = dist([x for x in D.C if x.get("lat") and abs(x["lat"] - qui[0]) < .5 and abs(x["lng"] - qui[1]) < .7])
    return v if len(v) == n and v[-1][1] < 45 else dist(D.C)      # mezzo grado è almeno 50 km in ogni direzione
def di_comune(D, c, righe):
    f = D.F.get(c.get("istat") or "", {}); pv, r = c["prov"], c["regione"]; b = []
    if f.get("ab"): b.append(cifra("gente", mila(f["ab"][0]), "Abitanti"))
    if f.get("alt") is not None and "alt" in f: b.append(cifra("alt", f'{mila(f["alt"])} m', "Altitudine"))
    if f.get("kmq"): b.append(cifra("area", f'{str(f["kmq"]).replace(".", ",") if f["kmq"] < 100 else mila(f["kmq"])} km²', "Superficie"))
    if f.get("patrono"): b.append(cifra("patrono", e(" e ".join(f["patrono"])), "Patrono"))
    if f.get("cap"): b.append(cifra("posta", e(f["cap"][0] if len(f["cap"]) == 1 else f["cap"][0].split("–")[0] + "–" + re.split("[–-]", f["cap"][-1])[-1] if len(f["cap"]) > 1 and "–" not in f["cap"][0] else f["cap"][0]), "CAP"))
    if f.get("pref"): b.append(cifra("tel", e(f["pref"]), "Prefisso"))
    f = {**f, "sito": D.vivo(f.get("sito"))}
    osp = (f.get("sito") or "").split("/")[2] if (f.get("sito") or "").count("/") > 1 else ""      # solo un indirizzo che è davvero del Comune
    if re.search(r"comun|citta|gemeinde|gov[.]it", osp) or len(sl(c["name"])) > 3 and sl(c["name"]).replace("-", "") in osp.replace("-", ""): b.append(cifra("web", f'<a href="{e(f["sito"])}" rel="nofollow noopener">Apri</a>', "Sito del Comune"))
    vic = [(D.per[x[0]], x[1]) for x in D.V.get(c["slug"], []) if x[0] in D.per]
    if len(vic) < 8 and c.get("lat"):
        gia = {x[0]["slug"] for x in vic} | {c["slug"]}; vic += intorno(D, c, gia, 8 - len(vic))
    vic.sort(key=lambda z: z[1])
    dint = [posto(D, f'/comune/{x["slug"]}/', x["name"], f'<small>{str(round(k, 1)).replace(".", ",") if k < 10 else round(k)} km</small>{nluo(len(x["places"]))}', bella(D, [x])) for x, k in vic[:8]]
    dint += [posto(D, f'/provincia/{pv.lower()}/', f"Provincia di {D.NPV[pv]}", nluo(quanto(D.PV[pv])), bella(D, D.PV[pv]))] + [posto(D, f"/zona/{sl(z)}/", z, nluo(quanto(D.ZONE[z])), bella(D, D.ZONE[z])) for z in D.ZDI.get(c["slug"], [])] + [posto(D, f"/regione/{r}/", D.NR[r], nluo(quanto(D.RG[r])), bella(D, D.RG[r]))]
    br = f'<a href="/">Italia</a> › <a href="/regione/{e(r)}/">{e(D.NR[r])}</a> › <a href="/provincia/{pv.lower()}/">{e(D.NPV[pv])}</a>'
    az = {"viaggio": f'/viaggio/#dove={c["slug"]}', "guida": f'/#{c["slug"]}', "giorni": [(n, f'/viaggio/#c={c["slug"]}&g={n}&m={"p" if len(c["places"]) >= 8 else "a"}') for n in (1, 2, 3)]}
    return corpo(D, "comune", c["slug"], c["name"], ("a", c["name"]), [c], br, c.get("lede"), b, ("Nei dintorni", dint), avviso=c.get("notice") or "", fonti=c.get("sources") or [], azioni=az, righe=righe)

def blocco_comuni(D, comuni, tit="I comuni"):
    l = sorted(comuni, key=lambda c: -len(c["places"])); dove = len({c["prov"] for c in comuni}) > 1
    return f'<section id="comuni"><h2>{tit}</h2>' + ('<label class="cerca"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M10.5 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13M20 20l-4.700-4.700"/></svg><input type="search" placeholder="Cerca un comune" aria-label="Cerca un comune" autocomplete="off"></label>' if len(l) > 12 else "") + '<div class="posti" data-taglia="12">' + "".join(posto(D, f'/comune/{c["slug"]}/', c["name"], nluo(len(c["places"])) + (f'<small>{c["prov"]}</small>' if dove else ""), bella(D, [c])) for c in l) + "</div>" + (f'<button class="largo" data-tutti>Tutti i {len(l)} comuni</button>' if len(l) > 12 else "") + "</section>"
def numeri(D, comuni, pref, gruppo=True):
    b = []
    if gruppo:
        g = D.gruppo(pref)
        if g["n"]: b += [cifra("gente", mila(g["ab"]), "Abitanti"), cifra("area", f'{mila(g["kmq"])} km²', "Superficie"), cifra("case", mila(g["n"]), "Comuni in tutto")]
    return b
def di_provincia(D, pv):
    l = D.PV[pv]; r = l[0]["regione"]; n = D.NPV[pv]; cap = next((c for c in l if c["name"] == n), max(l, key=lambda c: len(c["places"]))); pref = {c["istat"][:3] for c in l if c.get("istat")}
    b = numeri(D, l, pref, pv not in PIU_ABITANTI_NO) + [cifra("luogo", f'<a href="/comune/{cap["slug"]}/">{e(cap["name"])}</a>', "Capoluogo" if cap["name"] == n else "Da dove partire")]
    zone = [z for z, _ in collections.Counter(z for c in l for z in D.ZDI.get(c["slug"], [])).most_common(6)]; altre = sorted([q for q in D.PV if q != pv and D.PV[q][0]["regione"] == r], key=lambda q: D.NPV[q])
    vic = [posto(D, f"/zona/{sl(z)}/", z, nluo(quanto(D.ZONE[z])), bella(D, D.ZONE[z])) for z in zone] + [posto(D, f"/provincia/{q.lower()}/", f"Provincia di {D.NPV[q]}", nluo(quanto(D.PV[q])), bella(D, D.PV[q])) for q in altre] + [posto(D, f"/regione/{r}/", D.NR[r], nluo(quanto(D.RG[r])), bella(D, D.RG[r]))]
    br = f'<a href="/">Italia</a> › <a href="/regione/{e(r)}/">{e(D.NR[r])}</a>'
    az = {"viaggio": f'/viaggio/imposta/#citta.{cap["slug"]}.2', "guida": f"/#provincia-{pv.lower()}", "giorni": [(k, f'/viaggio/imposta/#citta.{cap["slug"]}.{k}') for k in (2, 3, 4)]}
    return corpo(D, "provincia", pv, n, ("in provincia di", n), l, br, D.AR.get("v:" + pv) or (f'{mila(quanto(l))} luoghi da visitare in {len(l)} comuni, da {cap["name"]} ai paesi più piccoli.' if len(l) > 1 else ""), b, ("Zone e province vicine", vic), storia(D, "v:" + pv) + blocco_comuni(D, l), azioni=az)
def di_regione(D, r):
    l = D.RG[r]; n = D.NR[r]; pvs = sorted({c["prov"] for c in l}, key=lambda q: (-quanto(D.PV[q]), q)); pref = {c["istat"][:3] for c in l if c.get("istat")}; zone = sorted({z for c in l for z in D.ZDI.get(c["slug"], [])}, key=lambda z: (-quanto(D.ZONE[z]), z))
    ex = '<section id="province"><h2>Le province</h2><div class="posti">' + "".join(posto(D, f"/provincia/{q.lower()}/", D.NPV[q], nluo(quanto(D.PV[q])), bella(D, D.PV[q])) for q in pvs) + "</div></section>" + ('<section id="zone"><h2>Le zone</h2><div class="posti" data-taglia="12">' + "".join(posto(D, f"/zona/{sl(z)}/", z, nluo(quanto(D.ZONE[z])), bella(D, D.ZONE[z])) for z in zone) + "</div>" + (f'<button class="largo" data-tutti>Tutte le {len(zone)} zone</button>' if len(zone) > 12 else "") + "</section>" if zone else "") + blocco_comuni(D, l)
    b = numeri(D, l, pref, r != "sardegna"); az = {"viaggio": f"/viaggio/imposta/#regione.{sl(n)}.3", "guida": f"/#regione-{r}", "giorni": [(k, f"/viaggio/imposta/#regione.{sl(n)}.{k}") for k in (3, 5, 7)]}
    return corpo(D, "regione", r, n, ("in", n), l, '<a href="/">Italia</a>', D.AR.get("r:" + r) or f'{mila(quanto(l))} luoghi da visitare in {len(l)} comuni, scelti e verificati su fonti ufficiali.', b, None, storia(D, "r:" + r) + ex, azioni=az)
def di_zona(D, z):
    l = D.ZONE[z]; rg = [x for x, _ in collections.Counter(c["regione"] for c in l).most_common()]; pvs = sorted({c["prov"] for c in l}, key=lambda q: (D.NPV[q], q)); s = sl(z)
    ce = (sum(c["lat"] for c in l if c.get("lat")) / len(l), sum(c["lng"] for c in l if c.get("lng")) / len(l)); centro = lambda y: (sum(c["lat"] or 0 for c in y) / len(y), sum(c["lng"] or 0 for c in y) / len(y))
    altre = sorted([y for y in D.ZONE if y != z], key=lambda y: km(ce, centro(D.ZONE[y])))[:6]
    vic = [posto(D, f"/zona/{sl(y)}/", y, nluo(quanto(D.ZONE[y])), bella(D, D.ZONE[y])) for y in altre] + [posto(D, f"/provincia/{q.lower()}/", f"Provincia di {D.NPV[q]}", nluo(quanto(D.PV[q])), bella(D, D.PV[q])) for q in pvs[:4]] + [posto(D, f"/regione/{r}/", D.NR[r], nluo(quanto(D.RG[r])), bella(D, D.RG[r])) for r in rg[:2]]
    br = '<a href="/">Italia</a> › ' + " · ".join(f'<a href="/regione/{e(r)}/">{e(D.NR[r])}</a>' for r in rg[:2])
    az = {"viaggio": f"/viaggio/imposta/#zona.{s}.3", "guida": f"/viaggio/imposta/#zona.{s}.3", "giorni": [(k, f"/viaggio/imposta/#zona.{s}.{k}") for k in (2, 3, 5)]}
    mas = max(l, key=lambda c: len(c["places"])); b = [cifra("luogo", f'<a href="/comune/{mas["slug"]}/">{e(mas["name"])}</a>', "Da dove partire"), cifra("area", " · ".join(f'<a href="/provincia/{q.lower()}/">{e(D.NPV[q])}</a>' for q in pvs[:4]), "Province")]
    return corpo(D, "zona", s, z, ("", z), l, br, D.AR.get("z:" + s) or f'{mila(quanto(l))} luoghi da visitare in {len(l)} comuni, da {mas["name"]} ai paesi più piccoli.', b, ("Zone e province vicine", vic), storia(D, "z:" + s) + blocco_comuni(D, l), azioni=az)
