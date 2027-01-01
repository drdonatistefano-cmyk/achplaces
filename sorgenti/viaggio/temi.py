#!/usr/bin/env python3
"""I dati della pagina «imposta il viaggio» (viaggio/imposta/; Stefano 26/12/2026: ampiezza, temi per categoria e sottocategoria, giri misti).

Legge solo ciò che la guida ha già (viaggio/d, viaggio/comuni.json, le schede det.*, le zone, i contorni) e scrive in viaggio/imposta/:
  luoghi.json   {v, l}: i luoghi (con le voci), nello stesso ordine dei fatti; stavano nell'indice fino al 29/12/2026
  indice.json   regioni con contorno, zone (quelle della guida e le zone di viaggio di zone-viaggio.json), comuni, voci dei temi, luoghi (con le voci), i primi giri pronti
  giri.json     tutti gli altri giri pronti (28/12/2026: molte più zone, argomenti e durate), che la pagina scarica dopo
  tavola.json   ristoranti segnalati dalle guide    eventi.json   mostre, spettacoli e visite con il punto
  voci.json     [id, nome, nome inglese] dei temi, per la schermata del viaggio
  fatti/PV.json {v: impronta, l: per ogni luogo della provincia, nell'ordine dell'indice, [id, foto, perché andarci, {voce: la frase che ne parla}, voci]}
Un luogo ha un tema solo se la sua scheda lo dice (sottocategoria o parola nel testo). L'impronta v è la stessa in indice.json e nei fatti: la pagina
la confronta, così un file vecchio rimasto nella memoria del telefono non scambia mai un luogo con un altro.
Lo lancia rifai.sh a ogni pubblicazione, dopo dati.py. uso: python3 sorgenti/viaggio/temi.py"""
import collections, hashlib, json, math, os, re, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.dirname(os.path.dirname(QUI)); FUORI = os.path.join(RAD, "viaggio", "imposta"); os.makedirs(os.path.join(FUORI, "fatti"), exist_ok=True)
J = lambda *p: json.load(open(os.path.join(RAD, *p), encoding="utf-8"))
def slug(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")

# macro, id, nome, sottocategorie della guida, parole nel testo
V = [
 ("storia","etruschi","Etruschi",[],r"etrusc"),
 ("storia","romani","Antica Roma",[],r"(villa|teatro|domus|terme|ponte|anfiteatro|citt[àa]|strada|mura|tempio|necropoli|et[àa]|epoca|mosaic\w+|acquedotto|mausoleo|foro|resti|municipio|colonia) roman[aoie]\b|\banfiteatro\b"),
 ("storia","greci","Magna Grecia",[],r"magna grecia|coloni[ae] grec|tempi[ao]? (greco|greci|doric)|teatro greco"),
 ("storia","nuraghi","Nuraghi",[],r"nurag"),
 ("storia","bizantini","Bizantini",[],r"bizantin"),
 ("storia","longobardi","Longobardi",[],r"longobard"),
 ("storia","normanni","Normanni e Svevi",[],r"normann|\bsvev[aoie]\b|federico ii di svevia"),
 ("storia","templari","Templari",[],r"templar[ei]\b"),
 ("storia","medici","Medici",[],r"\bmedice[aeoi]\b|\bdei medici\b"),
 ("storia","guerra","Grande Guerra",[],r"trince[ae]|sacrario|linea gotica|fort[ei] (austr|della grande|della prima)"),
 ("storia","ebrei","Storia ebraica",[],r"sinagog|\bghetto\b|ebraic"),
 ("storia","industria","Miniere e fabbriche",[],r"archeologia industriale|\bminier[ae]|\bfiland|villaggio operaio|ex fabbrica"),
 ("storia","scavi","Scavi e musei archeologici",["Archeologia","Archeologici"],None),
 ("storia","preistoria","Preistoria",[],r"neolitic|paleolitic|preistor|protostor|\bdolmen|\bmenhir|domus de janas|incisioni rupestri|palafitt|terramar"),
 ("storia","medioevo","Medioevo",[],r"\bmedieval|\bmedioev"),
 ("storia","risorgimento","Risorgimento",[],r"garibald|risorgiment|mazzini\b|\bcavour\b"),
 ("storia","resistenza","Resistenza e memoria",[],r"\bpartigian|\bresistenza\b|\beccidio|\bdeporta[tz]|liberazione del 194|campo di (concentramento|internamento)"),
 ("arte","affreschi","Affreschi",[],r"\baffresc"),
 ("arte","romanico","Romanico",[],r"\bromanic"),
 ("arte","gotico","Gotico",[],r"\bgotic[aoh]"),
 ("arte","liberty","Liberty",[],r"\b(stile|villa|ville|palazzin\w+|in|decorazioni) liberty\b|\bliberty\b(?! city)|art nouveau"),
 ("arte","musica","Musica e liuteria",[],r"giuseppe verdi|\brossini\b|\bpuccini\b|donizetti|\bliuta|\bliutai|compositor[ei]|strumenti musicali|stradivari|opera lirica"),
 ("arte","scrittori","Scrittori e poeti",[],r"\bscrittor[ei]|\bscrittrice|\bpoet[aei]\b|\bleopardi\b|d'annunzio|\bpascoli\b|pirandello|petrarca|boccaccio|carducci|\bmanzoni\b|\bpavese\b|deledda|\bletterari[oa]"),
 ("arte","rinascimento","Rinascimento",[],r"rinasciment"),
 ("arte","barocco","Barocco",[],r"\bbarocc"),
 ("arte","antica","Arte antica",["Arte antica"],None),
 ("arte","moderna","Arte moderna",["Arte moderna"],None),
 ("arte","case","Case museo",["Case museo"],None),
 ("arte","teatri","Teatri storici",["Teatri storici"],None),
 ("arte","scienza","Scienza",["Scienza e università"],None),
 ("sacro","abbazie","Abbazie e monasteri",["Abbazie e monasteri"],r"\bmonaster[oi]\b|\babbazi[ae]\b|\bcertosa\b"),
 ("sacro","pievi","Pievi",[],r"\bpiev[ei]\b"),
 ("sacro","cappelle","Cappelle",[],r"^(la )?cappella\b|\bcappella (degli|dei|di san|palatina|affrescata)"),
 ("sacro","eremi","Eremi",[],r"\beremo\b|\berem[io]t"),
 ("sacro","santuari","Santuari",["Santuari"],None),
 ("sacro","cattedrali","Cattedrali e basiliche",["Cattedrali e duomi","Basiliche"],None),
 ("sacro","rupestre","Chiese e villaggi rupestri",[],r"\brupestr[ei]|scavat[aeio] (nella|nel) (roccia|tufo)"),
 ("sacro","francigena","Via Francigena",[],r"francigena"),
 ("borghi","borghi","Borghi",["Borghi"],None),
 ("borghi","castelli","Castelli e fortezze",["Castelli e fortezze"],None),
 ("borghi","torri","Torri",["Torri"],None),
 ("borghi","palazzi","Palazzi e ville",["Palazzi e ville"],None),
 ("borghi","abbandonati","Borghi abbandonati",["Borghi abbandonati"],None),
 ("borghi","angoli","Angoli nascosti",["Angoli nascosti"],None),
 ("borghi","mulini","Mulini e ponti antichi",[],r"\bmulin[oi]\b|\bponte (medievale|romano|antico|vecchio|del diavolo|a schiena)"),
 ("borghi","leggende","Leggende e misteri",[],r"\bleggend|\bmister[oi]\b"),
 ("borghi","unesco","UNESCO",[],None),
 ("natura","mare","Mare",["Mare e spiagge"],None),
 ("natura","laghi","Laghi e fiumi",["Laghi e fiumi"],None),
 ("natura","cascate","Cascate",[],r"\bcascat[ae]\b"),
 ("natura","isole","Isole",[],r"\bisol[ae]\b(?! pedonal)|\bisolott"),
 ("natura","fari","Fari",[],r"\bfaro\b(?! (di luce|all'))"),
 ("natura","panorami","Panorami",[],r"\bpanoram|\bbelvedere\b"),
 ("natura","montagna","Montagna",["Montagna"],None),
 ("natura","parchi","Parchi e sentieri",["Parchi e riserve naturali","Colline e sentieri"],None),
 ("natura","grotte","Grotte",["Grotte e geositi"],None),
 ("natura","terme","Terme",["Terme"],None),
 ("natura","giardini","Giardini",["Giardini botanici","Parchi urbani"],None),
 ("gusto","sapori","Vino, olio e sapori",["Enogastronomia"],r"\benotec|\bcantin[ae] (storic|sociale|vinicol|scavat)|\bvigneti\b|\bfrantoi|\bdel vino\b"),
 ("gusto","mercati","Mercati e botteghe",["Mercati storici","Artigianato"],None),
 ("gusto","stelle","Alta cucina",[],None), ("gusto","trattorie","Trattorie e osterie",[],None), ("gusto","pizzerie","Pizzerie",[],None),
 ("eventi","mostre","Mostre",[],None), ("eventi","spettacoli","Spettacoli",[],None), ("eventi","visite","Visite guidate",[],None),
]
INGLESE = dict(etruschi="Etruscans", romani="Ancient Rome", greci="Magna Graecia", nuraghi="Nuraghi", bizantini="Byzantines", longobardi="Lombards", normanni="Normans and Swabians", templari="Templars",
  medici="Medici", guerra="First World War", ebrei="Jewish heritage", industria="Mines and factories", scavi="Digs and archaeology museums", rinascimento="Renaissance", barocco="Baroque", antica="Old masters",
  moderna="Modern art", case="House museums", teatri="Historic theatres", scienza="Science", abbazie="Abbeys and monasteries", pievi="Country parish churches", cappelle="Chapels", eremi="Hermitages", santuari="Shrines",
  cattedrali="Cathedrals and basilicas", francigena="Via Francigena", borghi="Villages", castelli="Castles and fortresses", torri="Towers", palazzi="Palaces and villas", abbandonati="Abandoned villages",
  angoli="Hidden corners", preistoria="Prehistory", medioevo="Middle Ages", risorgimento="Risorgimento", resistenza="Resistance and memory", affreschi="Frescoes", romanico="Romanesque", gotico="Gothic", liberty="Art Nouveau",
  musica="Music and violin making", scrittori="Writers and poets", rupestre="Rock churches and villages", mulini="Mills and old bridges", leggende="Legends and mysteries", cascate="Waterfalls", isole="Islands", fari="Lighthouses", panorami="Views",
  unesco="UNESCO", mare="Seaside", laghi="Lakes and rivers", montagna="Mountains", parchi="Parks and trails", grotte="Caves", terme="Hot springs", giardini="Gardens",
  sapori="Wine, oil and flavours", mercati="Markets and workshops", stelle="Fine dining", trattorie="Trattorias", pizzerie="Pizzerias", mostre="Exhibitions", spettacoli="Shows", visite="Guided tours")
assert set(INGLESE) == {v[1] for v in V}
MACRO = [["storia","Storia"],["arte","Arte"],["sacro","Sacro"],["borghi","Borghi"],["natura","Natura"],["gusto","A tavola"],["eventi","Eventi"]]
NV = {v[1]: i for i, v in enumerate(V)}; RX = [re.compile(v[4]) if v[4] else None for v in V]

com = J("viaggio", "comuni.json"); man = J("manifest.json"); mp = J(man["mappa"] if "mappa" in man else next(f for f in os.listdir(RAD) if f.startswith("mappa.")))
geo = J("sorgenti", "data", "italia_geo.json"); zone = J("sorgenti", "zone", "zone-recipes.json")
det = {k: v for f in man["det"].values() for c in J(f).values() for k, v in c.items() if k != "_c"}
px = {c[6]: (c[4], c[5], c[2]) for c in mp["C"]}
# la proiezione dei contorni, ricavata dai comuni che hanno sia il punto sulla cartina sia le coordinate
def retta(a):
    n = len(a); sx = sum(x for x, _ in a) / n; sy = sum(y for _, y in a) / n
    m = sum((x - sx) * (y - sy) for x, y in a) / sum((x - sx) ** 2 for x, _ in a); return m, sy - m * sx
merc = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
co = [c for c in com["comuni"] if c[2] in px]
prove = [(k, retta([(f(c[3]), px[c[2]][1]) for c in co])) for k, f in (("lineare", lambda x: x), ("mercatore", merc))]
def scarto(k, r): f = merc if k == "mercatore" else (lambda x: x); return sorted(abs(r[0] * f(c[3]) + r[1] - px[c[2]][1]) for c in co)[int(len(co) * .9)]
pr = min(prove, key=lambda x: scarto(*x)); rx = retta([(c[4], px[c[2]][0]) for c in co]); print("proiezione", pr[0], "scarto 90%:", round(scarto(*pr), 2), "px")
regs = [re.split("/", r["n"])[0] for r in geo["reg"]]; rs = [slug(x) for x in regs]
regpv = {}
for c in mp["C"]: regpv.setdefault(c[7], collections.Counter())[next((i for i, s in enumerate(rs) if s[:6] == c[2][:6]), -1)] += 1
regpv = {k: v.most_common(1)[0][0] for k, v in regpv.items()}
assert -1 not in regpv.values(), regpv
# le zone di viaggio (28/12/2026): cerchi intorno a uno o due centri, dentro le loro province; stanno solo qui, la guida tiene le sue zone tradizionali
def km(a, b, c, d): return 6371 * math.hypot(math.radians(d - b) * math.cos(math.radians((a + c) / 2)), math.radians(c - a))
VZ = json.load(open(os.path.join(QUI, "zone-viaggio.json"), encoding="utf-8")); noti = {slug(z["nome"]) for z in zone}; VZ = [z for z in VZ if slug(z["nome"]) not in noti]
INTERE = {"romagna": ["FC", "RA", "RN"], "salento": ["LE"], "tuscia": ["VT"]}
zc = collections.defaultdict(list)
for i, z in enumerate(zone):
    s = {slug(n) + "-" + p.lower() for n, p in z.get("comuni", [])}
    for c in com["comuni"]:
        if c[1] in INTERE.get(z["id"], []) or c[2] in s: zc[c[2]].append(i)
for i, z in enumerate(VZ, len(zone)):
    for c in com["comuni"]:
        if c[1] in z["prov"] and any(km(a, b, c[3], c[4]) <= z["km"] for a, b in z["centri"]): zc[c[2]].append(i)
zone = zone + VZ
CI = {(c[0], c[1]): i for i, c in enumerate(com["comuni"])}
L, T, E, FA, FF, conta = [], [], [], [], {}, collections.Counter(); perarea = collections.defaultdict(list)
for pv in sorted(os.listdir(os.path.join(RAD, "viaggio", "d"))):
    pv = pv[:-5]; d = J("viaggio", "d", pv + ".json"); F = []
    for x in d["l"]:
        ci = CI.get((x[2], pv))
        if ci is None: F.append(0); continue
        v = det.get(x[0], {}); testo = ((v.get("desc") or "") + " " + (v.get("why") or x[12] or "")).strip(); frasi = re.split(r"(?<=[.;!?]) ", testo)
        voci, fatti = [], {}
        for i, (m, k, n, sub, r) in enumerate(V):
            forte = x[7] in sub or (k == "unesco" and x[10] & 1); f = ""
            if RX[i]:
                f = next((s for s in frasi if RX[i].search(s.lower())), "")
                forte = forte or bool(RX[i].search((x[1] + " " + (v.get("why") or "")).lower()))
            if forte or f:
                voci.append(i if forte else -i - 1)
                if f: fatti[i] = f if len(f) < 230 else f[:226].rsplit(" ", 1)[0] + "…"
        val = round(100 - 13 * math.log2(1 + (x[9] or 18000) / 150) + (10 if x[10] & 1 else 0) + (3 if x[11] else 0) - (8 if x[10] & 4 else 0) - (0 if x[5] else 12))
        L.append([x[1], ci, round(x[3], 4), round(x[4], 4), x[8], val, voci]); FA.append((x[12], fatti)); F.append([x[0], x[11], x[12], fatti, voci])
        for i in voci:
            if i >= 0: conta[V[i][1]] += 1
    FF[pv] = [f for f in F if f]
    for x in d["r"]:
        ci = CI.get((x[1], pv)); k = "stelle" if x[9] == "Alta cucina" or any(g in ("MICH_1", "MICH_2", "MICH_3") for g in x[7]) else "pizzerie" if "izzer" in (x[9] or "") + (x[5] or "") else "trattorie"
        T.append([x[0], x[1] if ci is None else ci, round(x[2], 4), round(x[3], 4), x[4], NV[k]]); conta[k] += 1
    for x in d["e"]:
        q = (x[8], x[9]) if x[8] else (x[11], x[12]) if len(x) > 12 and x[11] else None
        if not q: continue
        k = {"s": "spettacoli", "m": "mostre", "v": "visite"}[x[0]]; E.append([x[1], CI.get((x[3], pv), x[3]), round(q[0], 4), round(q[1], 4), x[4], x[5], NV[k], (x[2] or "")[:70], 1 if x[8] else 0, pv] + ([x[10]] if x[10] else [])); conta[k] += 1
nl = collections.Counter(x[1] for x in L)
C = [[c[0], c[1], round(c[3], 4), round(c[4], 4), regpv[c[1]], zc.get(c[2], []), nl[i]] + ([] if c[2] == slug(c[0]) + "-" + c[1].lower() else [c[2]]) for i, c in enumerate(com["comuni"])]
# giri pronti (28/12/2026, Stefano: «molti più viaggi, in molte più zone, per molti più argomenti»). Per ogni voce tutte le aree dove i posti bastano: regioni,
# zone, città con i dintorni (20 km, centri a 16 km l'uno dall'altro), comuni; e i giri misti di due temi dove ci sono tutti e due. I giorni sono quelli che i posti
# riempiono davvero: quattro posti forti per giorno, con un tetto per ampiezza.
MISTI = [("etruschi","sapori"),("romani","mare"),("greci","mare"),("nuraghi","mare"),("preistoria","parchi"),("scavi","mare"),("scavi","borghi"),("castelli","sapori"),("castelli","laghi"),("castelli","borghi"),("abbazie","parchi"),("abbazie","sapori"),
  ("borghi","sapori"),("borghi","laghi"),("borghi","mare"),("borghi","terme"),("borghi","grotte"),("grotte","parchi"),("barocco","mare"),("medioevo","sapori"),("eremi","parchi"),("santuari","montagna"),("affreschi","borghi"),("romanico","borghi"),
  ("palazzi","giardini"),("torri","mare"),("unesco","sapori"),("guerra","montagna"),("industria","parchi"),("rinascimento","palazzi"),("antica","moderna"),("rupestre","borghi"),("cascate","parchi"),("mare","parchi"),("terme","parchi"),("teatri","palazzi"),("scrittori","borghi"),("angoli","parchi")]
TETTO = {"comune": 3, "citta": 4, "zona": 5, "regione": 7}; MINIMO = {"comune": 7, "citta": 8, "zona": 4, "regione": 10}
FAM = {i: v[0] for i, v in enumerate(V)}; BUONE = [i for i, v in enumerate(V) if v[0] not in ("gusto", "eventi") or v[1] == "sapori"]
nel = collections.defaultdict(list)
for li, x in enumerate(L): nel[x[1]].append(li)
centri = []
for ci in sorted((c for c in nel if len(nel[c]) >= 5), key=lambda c: -len(nel[c])):
    if all(km(C[ci][2], C[ci][3], C[o][2], C[o][3]) >= 16 for o in centri): centri.append(ci)
gr = collections.defaultdict(list)
for c in nel: gr[int(C[c][2] * 4), int(C[c][3] * 4)].append(c)
AREE = {("citta", c): [li for a in range(-1, 2) for b in range(-2, 3) for o in gr[int(C[c][2] * 4) + a, int(C[c][3] * 4) + b] if km(C[c][2], C[c][3], C[o][2], C[o][3]) <= 20 for li in nel[o]] for c in centri}
for c, ll in nel.items():
    AREE.setdefault(("regione", C[c][4]), []).extend(ll)
    if len(ll) >= 7: AREE["comune", c] = ll
    for z in C[c][5]: AREE.setdefault(("zona", z), []).extend(ll)
G = []
for (liv, ar), ll in AREE.items():
    per = {i: ([], []) for i in BUONE}
    for li in ll:
        for v in L[li][6]:
            i = v if v >= 0 else -v - 1
            if i in per: per[i][v < 0].append(li)
    pu = lambda li, i: max(10, L[li][5]) + (8 if i in FA[li][1] else 0)
    la, lo = sum(L[li][2] for li in ll) / len(ll), sum(L[li][3] for li in ll) / len(ll)
    def metti(voci, forti, deboli, minimo):
        n = len(forti) + len(deboli)
        if n < minimo or len(forti) < max(3, minimo // 2): return
        s = sum(sorted([max(10, L[li][5]) for li in forti] + [.35 * max(10, L[li][5]) for li in deboli], reverse=True)[:12])
        t = list({L[li][0]: li for li in sorted(forti, key=lambda li: max(pu(li, i) for i in voci))}.values())[:-4:-1]
        G.append([voci[0], liv, ar, n, round(s), t, max(1, min(TETTO[liv], round((len(forti) + .35 * len(deboli)) / 4))), voci[1] if len(voci) > 1 else -1, round(la, 2), round(lo, 2)])
    for i, (f, d) in per.items(): metti((i,), f, d, MINIMO[liv])
    if liv != "comune":
        for a, b in MISTI:
            a, b = NV[a], NV[b]; fa, fb = per[a][0], per[b][0]
            if len(fa) >= 4 and len(fb) >= 4: metti((a, b), sorted(set(fa) | set(fb)), [], 8)
G.sort(key=lambda g: (-g[4], g[1], g[2], g[0], g[7]))
def tot0(L, T, n):
    q = [0] * n
    for l in L:
        for v in l[6]: q[v if v >= 0 else -v - 1] += 1
    for r in T: q[r[5]] += 1
    return q
# i primi (due zone, una regione e un comune per voce) stanno nell'indice con la frase che li racconta; gli altri in giri.json
PRIMI, u = [], collections.Counter(); resto = []
for g in G:
    k = (g[0], g[1]); q = {"zona": 2, "regione": 1, "comune": 1}.get(g[1], 0)
    if g[7] < 0 and u[k] < q: u[k] += 1; PRIMI.append(g[:5] + [[[L[li][0], FA[li][1].get(g[0]) or FA[li][0]] for li in g[5]]] + g[6:])
    else: resto.append(g)
# l'impronta comprende anche voci e zone (28/12/2026): giri e fatti le citano per numero, e con un indice vecchio in memoria indicavano un tema sbagliato
IMPRONTA = hashlib.md5(json.dumps([[[f[0] for f in FF[p]] for p in sorted(FF)], [v[1] for v in V], [z["nome"] for z in zone], [c[2] for c in com["comuni"]]]).encode()).hexdigest()[:10]
out = {"v": IMPRONTA, "agg": com["agg"], "px": [rx, pr[1], pr[0] == "mercatore"], "macro": MACRO, "voci": [[v[0], v[1], v[2], conta[v[1]], INGLESE[v[1]]] for v in V],
       "regioni": [[n, r["d"]] for n, r in zip(regs, geo["reg"])], "zone": [z["nome"] for z in zone], "comuni": C, "giri": PRIMI, "nl": len(L), "conta0": tot0(L, T, len(V))}
# 29/12/2026: i luoghi in un file a parte, così la schermata si apre con l'indice (110 KB); conta0 = quanti posti ha ogni voce in tutta Italia (eventi esclusi)
# i luoghi da non perdere (1/1/2027): ottavo campo = livello*1000 + notorietà (sorgenti/data/da-non-perdere.json); così l'indirizzo e l'ordine dei luoghi non cambiano
fd = os.path.join(QUI, "..", "data", "da-non-perdere.json"); DNP = json.load(open(fd, encoding="utf-8"))["l"] if os.path.exists(fd) else {}; li = 0
for p in FF:
    for f in FF[p]:
        d = DNP.get(f[0])
        if d: L[li] = L[li][:7] + [d[0] * 1000 + min(999, round(d[1]))]; L[li][5] = max(L[li][5], {1: 98, 2: 84, 3: 0}[d[0]])
        li += 1
assert li == len(L), "luoghi e fatti non combaciano"
luoghi = {"v": IMPRONTA, "l": L}
for p, l in FF.items(): json.dump({"v": IMPRONTA, "l": l}, open(os.path.join(FUORI, "fatti", p + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for n, o in (("giri", {"v": IMPRONTA, "g": resto}), ("voci", [[v[1], v[2], INGLESE[v[1]]] for v in V]), ("indice", out), ("luoghi", luoghi), ("tavola", T), ("eventi", E)):
    f = os.path.join(FUORI, n + ".json"); json.dump(o, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(n, os.path.getsize(f) // 1000, "KB")
print(len(L), "luoghi,", len(T), "locali,", len(E), "eventi,", len(G), "giri"); print(dict(conta))
# mai una pagina mezza vuota: se i dati non tornano si ferma e restano quelli di prima
assert len(L) > 15000 and len(T) > 2000 and len(G) > 1500 and len(PRIMI) > 80 and all(conta[v[1]] for v in V if v[0] != "eventi"), "dati troppo pochi"
