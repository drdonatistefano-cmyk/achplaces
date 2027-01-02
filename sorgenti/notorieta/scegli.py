#!/usr/bin/env python3
"""I luoghi da non perdere della guida (1/1/2027, Stefano: «i luoghi assolutamente da vedere li devi andare a intercettare in base a valutazioni online o ai
luoghi comunque più famosi in base alle fonti che hai trovato»). Unisce la raccolta (raccogli.py: in quante lingue ne parla Wikipedia, quante volte si legge) alle
schede della guida e al loro punteggio (UNESCO, stelle del Touring, visitatori, Italia.it). Scrive sorgenti/data/da-non-perdere.json: id -> [livello, notorietà 0-999]
 1 = i più famosi d'Italia; 2 = famosi, meritano il viaggio; 3 = il più noto del suo comune, se qualcuno fuori di lì lo conosce.
uso: python3 sorgenti/notorieta/scegli.py RACCOLTA.json   (MANCANO=file: dove scrivere i posti famosi che la guida non ha)"""
import collections, glob, json, math, os, re, sys, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.join(QUI, "..", "..")
def piano(s): return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("’", "'")) if not unicodedata.combining(c))).strip()
VUOTE = set("il lo la i gli le un una di a da in con su per tra e o ed del dello della dei degli delle al allo alla ai agli alle dal dalla dai nel nella nei nelle sul sulla sui l d s san santa santo sant ss the of".split())
GEN = {"chiesa": "ch", "basilica": "ch", "duomo": "ch", "cattedrale": "ch", "concattedrale": "ch", "santuario": "ch", "abbazia": "ab", "monastero": "ab", "convento": "ab", "certosa": "ab", "eremo": "ab", "pieve": "ch", "cappella": "ch", "oratorio": "ch", "collegiata": "ch", "museo": "mu", "musei": "mu", "pinacoteca": "mu", "galleria": "mu", "gallerie": "mu", "castello": "ca", "rocca": "ca", "fortezza": "ca", "forte": "ca", "castel": "ca", "torre": "to", "torri": "to", "palazzo": "pa", "villa": "vi", "piazza": "pz", "parco": "pr", "riserva": "pr", "lago": "la", "monte": "mo", "teatro": "te", "anfiteatro": "an", "arena": "an", "ponte": "po", "fontana": "fo", "tempio": "tm", "grotta": "gr", "grotte": "gr", "spiaggia": "sp", "isola": "is", "necropoli": "ne", "nuraghe": "nu", "giardino": "gi", "giardini": "gi", "mura": "mr", "porta": "pt", "arco": "ar", "terme": "tr", "fiume": "fi", "battistero": "ba", "campanile": "cp", "stadio": "st", "stazione": "sz"}
DEB = set("nazionale regionale naturale comunale civico civica archeologico archeologica archeologici statale monumentale antica antico vecchio vecchia nuovo nuova grande storico centro borgo area sito parrocchiale maggiore resti scavi complesso ex".split())
# ciò che non è una visita: comuni, frazioni, fiumi interi, stazioni, aeroporti, scuole, diocesi, squadre, regioni, stati antichi…
NO = set("Q747074 Q954172 Q15303838 Q1134686 Q532 Q3957 Q515 Q15284 Q486972 Q123705 Q15089 Q16110 Q15104814 Q55488 Q55485 Q1248784 Q644371 Q94993988 Q3918 Q875538 Q4022 Q34442 Q46622 Q3947 Q928830 Q4830453 Q891723 Q253019 Q5084 Q3914 Q159334 Q55102916 Q1907114 Q11707 Q1549591 Q2983893 Q262166 Q1637706 Q200250 Q5119 Q1093829 Q7930989 Q56061 Q82794 Q178561 Q188055 Q1656682 Q18669875 Q744913 Q3199915 Q1190554 Q167037 Q43229 Q6881511 Q783794 Q484652".split())
SPORT = set("Q1154710 Q1049757 Q2338524 Q1777138".split())
# lette dalla chat (1/1/2027): abbinate a una voce famosa per altro, o note ma non da vedere
NON_TOP = set("genova-ge--oratorio-dei-neri-di-voltri pontedera-pi--museo-piaggio erto-e-casso-pn--palestra-di-roccia-della-diga-del-vajont roma-rm--palazzo-del-viminale roma-rm--lido-di-ostia-e-borghetto-dei-pescatori alto-reno-terme-bo--terme-di-porretta roma-rm--mitreo-barberini cassano-all-ionio-cs--laghi-di-sibari abetone-cutigliano-pt--palazzo-dei-capitani-della-montagna piano-di-sorrento-na--museo-archeologico-della-penisola-sorrenti milano-mi--stadio-san-siro-e-museo alberobello-ba--trullo-sovrano roma-rm--villa-lante-al-gianicolo roma-rm--quartiere-eur-e-palazzo-della-civilta-it".split())
LARGHI = set("Q23397 Q23442 Q8502 Q8072 Q46831 Q33837 Q1402592 Q3253281 Q211302 Q14811181".split())      # laghi, isole, monti: il punto della voce è in mezzo

# i celeberrimi che nome e tipo non bastano ad abbinare: voce di Wikidata -> scheda della guida
CERTI = {"Q43332": "pompei-na--area-archeologica-di-pompei", "Q39054": "pisa-pi--torre-pendente", "Q750245": "pisa-pi--cattedrale-di-santa-maria-assunta", "Q16990": "nicolosi-ct--parco-dell-etna", "Q128910": "milano-mi--cenacolo-vinciano", "Q329967": "capaccio-paestum-sa--area-archeologica-e-templi-di-paestum", "Q2350404": "matera-mt--sasso-caveoso",
 "Q431470": "bagnoregio-vt--civita-di-bagnoregio", "Q1257207": "sesto-bz--tre-cime-dal-rifugio-locatelli", "Q103901155": "capri-na--belvedere-di-via-tragara-e-faraglioni", "Q605185": "anacapri-na--grotta-azzurra", "Q18068": "milano-mi--duomo-di-milano-e-terrazze", "Q282554": "siena-si--duomo-di-siena-e-pavimento", "Q10924": "orvieto-tr--duomo-di-orvieto-e-cappella-di-san-brizi"}
PER_NOME = {"peggy guggenheim collection": "venezia-ve--collezione-peggy-guggenheim", "chiesa di santa maria delle grazie": "milano-mi--basilica-di-santa-maria-delle-grazie", "duomo di como": "como-co--cattedrale-di-santa-maria-assunta", "duomo di cremona": "cremona-cr--cattedrale-di-santa-maria-assunta", "santuario della madonna di san luca": "bologna-bo--san-luca", "mozia": "marsala-tp--isola-di-mozia-e-museo-whitaker", "tavolara": "olbia-ss--isola-di-tavolara", "lago di garda": "sirmione-bs--castello-scaligero-rocca-scaligera", "lago maggiore": "stresa-vb--isola-bella-e-palazzo-borromeo", "cervino": "valtournenche-ao--funivia-e-ghiacciaio-del-plateau-rosa", "isola di ponza": "ponza-lt--chiaia-di-luna", "isola di lipari": "lipari-me--castello-e-acropoli-di-lipari",
 "chiesa della martorana": "palermo-pa--santa-maria-dell-ammiraglio-martorana", "maschio angioino": "napoli-na--castel-nuovo-maschio-angioino", "isola di salina": "malfa-me--pollara-e-la-caldera", "isola d elba": "marciana-li--monte-capanne-e-funivia", "corno grande": "l-aquila-aq--parco-nazionale-del-gran-sasso-e-monti-d", "isola di capri": "capri-na--la-piazzetta-e-il-centro-di-capri", "trullo": "alberobello-ba--rione-monti", "castel del monte": "andria-bt--castel-del-monte", "ultima cena": "milano-mi--cenacolo-vinciano", "scavi archeologici di ercolano": "ercolano-na--scavi-di-ercolano", "isola di stromboli": "lipari-me--stromboli-e-la-sciara-del-fuoco", "etna": "nicolosi-ct--parco-dell-etna", "cappella sistina": "roma-rm--musei-vaticani-e-cappella-sistina", "via appia": "roma-rm--via-appia-antica-e-catacombe-di-san-seba", "cinque terre": "riomaggiore-sp--manarola", "monte bianco": "courmayeur-ao--skyway-monte-bianco", "lago trasimeno": "passignano-sul-trasimeno-pg--lungolago-e-porto", "david": "firenze-fi--galleria-dell-accademia", "scavi archeologici di pompei": "pompei-na--area-archeologica-di-pompei", "stadio giuseppe meazza": "milano-mi--stadio-san-siro-e-museo"}


def chiavi(n, com):
    p = [w for w in piano(n).split() if w not in VUOTE]
    c = set(piano(com).split())
    k = {w for w in p if w not in GEN and w not in DEB and len(w) > 2}
    return {GEN[w] for w in p if w in GEN}, k - c


def km(a, b, c, d):
    return 111.2 * math.hypot(a - c, (b - d) * math.cos(math.radians((a + c) / 2)))


def schede():
    R = []
    for f in sorted(glob.glob(os.path.join(RAD, "viaggio", "d", "*.json"))):
        for x in json.load(open(f, encoding="utf-8"))["l"]:
            R.append(dict(id=x[0], n=x[1], c=x[2], la=x[3], lo=x[4], vero=x[5], cat=x[6], sub=x[7], rk=x[9], un=x[10] & 1, foto=x[11]))
    return R


def somiglia(nm, s, d, visita):
    """quanto la voce e la scheda sono lo stesso posto (None = no)"""
    if s["sub"] == "Borghi" and piano(nm) == piano(s["c"]) and piano(s["n"]).endswith(piano(s["c"])):
        return 6      # il borgo è il comune stesso
    if piano(nm) == piano(s["n"]) and (visita or s["cat"] == 3 or s["sub"] in ("Borghi", "Borghi abbandonati", "Angoli nascosti")):
        return 10 - d / 3
    if not visita:
        return None
    t, k = chiavi(nm, s["c"])
    tipo = not t or not s["t"] or bool(t & s["t"])
    if k and s["k"] and tipo and k <= s["k"]:
        return 8 - d - .6 * len(s["k"] - k)
    if k and s["k"] and tipo and s["k"] <= k:
        return 7.5 - d - .6 * len(k - s["k"])
    if not k and not s["k"] and t and t <= s["t"] and d < .35:
        return 6.5 - d * 4      # «Duomo di X»
    if not k and t and t <= s["t"] and d < .25 and piano(s["n"]).startswith(piano(nm)):
        return 6.4 - d * 4      # «Duomo di X e terrazze»
    w = {x for x in piano(nm).split() if x not in VUOTE}; c = set(piano(s["c"]).split()); q = set(piano(s["n"]).split())
    if w and w <= q and (w - set(GEN) - DEB):
        return 6.3 - d / 3 - .35 * len({x for x in q - w if x not in VUOTE and x not in DEB})      # «Segesta» e «Parco archeologico di Segesta»
    u = w - c
    if len(u) == 1 and list(u)[0] in GEN and piano(s["n"]).split()[0] in u and d < .2:
        return 5.6 - d * 4      # «Duomo di Amalfi» e «Duomo di Sant'Andrea»
    return None


def main():
    W = json.load(open(sys.argv[1], encoding="utf-8")); S = schede(); G = collections.defaultdict(list)
    for s in S:
        s["t"], s["k"] = chiavi(re.split(r" \(", s["n"])[0], s["c"]); G[int(s["la"] * 20), int(s["lo"] * 15)].append(s)
    print("schede", len(S), "posti della raccolta", len(W)); best, liberi = {}, []; ID = {s["id"]: s for s in S}
    for i, nome, la, lo, lin, it, en, tipi, vi, ve in W:
        visita = not (set(tipi) & NO); cand = []
        certo = CERTI.get(i) or (PER_NOME.get(piano(nome)) if lin >= 17 else None)
        nomi = {x for x in (nome, re.sub(r" \(.*", "", it)) if x}
        for a in ((-3, -2, -1, 0, 1, 2, 3) if set(tipi) & LARGHI else (-1, 0, 1)):
            for b in ((-3, -2, -1, 0, 1, 2, 3) if set(tipi) & LARGHI else (-1, 0, 1)):
                for s in G.get((int(la * 20) + a, int(lo * 15) + b), ()):
                    d = km(la, lo, s["la"], s["lo"])
                    if d > (14 if set(tipi) & LARGHI and s["cat"] == 3 else 6 if s["cat"] == 3 or s["sub"] in ("Borghi abbandonati", "Archeologia") else 1.5 if s["vero"] else 4):
                        continue
                    v = [x for x in (somiglia(nm, s, d, visita) for nm in nomi) if x is not None]
                    if v: cand.append((max(v), s["id"]))
        if certo: cand = [(99, certo)]
        if cand and max(cand)[0] > 4.5:
            sid = max(cand)[1]; X = ID[sid]
            # un comune ha la voce in quaranta lingue per merito dei programmi, non della fama: per un borgo contano le letture; gli stadi non sono un «da non perdere»
            if X["sub"] == "Borghi" and not visita and i not in CERTI: lin = min(lin, 3 + round((vi + ve) / 900))
            if set(tipi) & SPORT: lin = min(lin, 6)
            f = 46 * math.log2(1 + lin) + 22 * math.log10(1 + vi) + 20 * math.log10(1 + ve)
            if sid not in best or f > best[sid][0]: best[sid] = (f, i, nome, lin, vi, ve)
        elif visita and lin >= 8:
            liberi.append((lin, vi, ve, i, nome, la, lo, tipi))
    for s in S:
        s["w"] = best.get(s["id"], (0,))
        s["f"] = s["w"][0] + max(0, 80 - 16 * math.log2(1 + s["rk"] / 60)) + (25 if s["un"] else 0)
    S.sort(key=lambda s: -s["f"]); fuori, primi, quanti = {}, collections.Counter(), collections.Counter()
    for s in S:
        if not s["w"][0] or not s["foto"]: continue
        lin = s["w"][3]
        if s["id"] in NON_TOP: lin = min(lin, 6)
        liv = 1 if quanti[1] < 380 and lin >= 9 and s["w"][4] + s["w"][5] >= 1500 else 2 if quanti[2] < 1300 and lin >= 5 else 3 if not primi[s["c"]] else 0
        if liv: fuori[s["id"]] = [liv, round(999 * s["f"] / S[0]["f"])]; primi[s["c"]] += 1; quanti[liv] += 1
    json.dump({"fonte": "Wikidata e Wikipedia (lingue e letture), punteggio della guida; sorgenti/notorieta", "l": fuori},
              open(os.path.join(RAD, "sorgenti", "data", "da-non-perdere.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    nomi_s = {s['id'] for s in S}; print('certi senza scheda', [x for x in list(CERTI.values()) + list(PER_NOME.values()) if x not in nomi_s])
    print("abbinati", len(best), "livelli", dict(quanti))
    for s in S[:70]: print(round(s["f"]), s["c"], "|", s["n"], s["w"][1:])
    if os.environ.get("MANCANO"): json.dump(sorted(liberi, key=lambda x: -x[0]), open(os.environ["MANCANO"], "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
