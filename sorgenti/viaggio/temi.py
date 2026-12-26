#!/usr/bin/env python3
"""I dati della pagina «imposta il viaggio» (viaggio/imposta/; Stefano 26/12/2026: ampiezza, temi per categoria e sottocategoria, giri misti).

Legge solo ciò che la guida ha già (viaggio/d, viaggio/comuni.json, le schede det.*, le zone, i contorni) e scrive in viaggio/imposta/:
  indice.json   regioni con contorno, zone, comuni, voci dei temi, luoghi (con le voci), giri pronti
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
 ("sacro","francigena","Via Francigena",[],r"francigena"),
 ("borghi","borghi","Borghi",["Borghi"],None),
 ("borghi","castelli","Castelli e fortezze",["Castelli e fortezze"],None),
 ("borghi","torri","Torri",["Torri"],None),
 ("borghi","palazzi","Palazzi e ville",["Palazzi e ville"],None),
 ("borghi","abbandonati","Borghi abbandonati",["Borghi abbandonati"],None),
 ("borghi","angoli","Angoli nascosti",["Angoli nascosti"],None),
 ("borghi","unesco","UNESCO",[],None),
 ("natura","mare","Mare",["Mare e spiagge"],None),
 ("natura","laghi","Laghi e fiumi",["Laghi e fiumi"],None),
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
  angoli="Hidden corners", unesco="UNESCO", mare="Seaside", laghi="Lakes and rivers", montagna="Mountains", parchi="Parks and trails", grotte="Caves", terme="Hot springs", giardini="Gardens",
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
INTERE = {"romagna": ["FC", "RA", "RN"], "salento": ["LE"], "tuscia": ["VT"]}
zc = collections.defaultdict(list)
for i, z in enumerate(zone):
    s = {slug(n) + "-" + p.lower() for n, p in z.get("comuni", [])}
    for c in com["comuni"]:
        if c[1] in INTERE.get(z["id"], []) or c[2] in s: zc[c[2]].append(i)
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
# giri pronti: per ogni voce le aree dove le schede ne parlano di più
G = []
for i, (m, k, n, sub, r) in enumerate(V):
    if m in ("gusto", "eventi") and k != "sapori": continue
    a = collections.defaultdict(list); top = collections.defaultdict(list)
    for li, x in enumerate(L):
        s = 1 if i in x[6] else .35 if -i - 1 in x[6] else 0
        if not s: continue
        c = C[x[1]]
        for ar in [("regione", c[4]), ("comune", x[1])] + [("zona", z) for z in c[5]]:
            a[ar].append(s * max(10, x[5])); top[ar].append((s * max(10, x[5]) + (8 if i in FA[li][1] else 0), li))
    for liv, minimo, quanti in (("zona", 6, 2), ("regione", 10, 1), ("comune", 7, 1)):
        l = sorted(((sum(sorted(p, reverse=True)[:12]), len(p), ar) for (lv, ar), p in a.items() if lv == liv and len(p) >= minimo), reverse=True)[:quanti]
        G += [[i, liv, ar, q, round(s), [[L[li][0], FA[li][1].get(i) or FA[li][0]] for _, li in sorted(top[(liv, ar)], reverse=True)[:3]]] for s, q, ar in l]
IMPRONTA = hashlib.md5(json.dumps([[f[0] for f in FF[p]] for p in sorted(FF)]).encode()).hexdigest()[:10]
out = {"v": IMPRONTA, "agg": com["agg"], "px": [rx, pr[1], pr[0] == "mercatore"], "macro": MACRO, "voci": [[v[0], v[1], v[2], conta[v[1]], INGLESE[v[1]]] for v in V],
       "regioni": [[n, r["d"]] for n, r in zip(regs, geo["reg"])], "zone": [z["nome"] for z in zone], "comuni": C, "luoghi": L, "giri": sorted(G, key=lambda g: -g[4])}
for p, l in FF.items(): json.dump({"v": IMPRONTA, "l": l}, open(os.path.join(FUORI, "fatti", p + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for n, o in (("voci", [[v[1], v[2], INGLESE[v[1]]] for v in V]), ("indice", out), ("tavola", T), ("eventi", E)):
    f = os.path.join(FUORI, n + ".json"); json.dump(o, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(n, os.path.getsize(f) // 1000, "KB")
print(len(L), "luoghi,", len(T), "locali,", len(E), "eventi,", len(G), "giri"); print(dict(conta))
# mai una pagina mezza vuota: se i dati non tornano si ferma e restano quelli di prima
assert len(L) > 15000 and len(T) > 2000 and len(G) > 80 and all(conta[v[1]] for v in V if v[0] != "eventi"), "dati troppo pochi"
