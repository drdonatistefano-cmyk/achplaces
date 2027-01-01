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
NO = set("Q747074 Q954172 Q15303838 Q1134686 Q532 Q3957 Q515 Q15284 Q486972 Q123705 Q15089 Q16110 Q15104814 Q55488 Q55485 Q1248784 Q644371 Q94993988 Q3918 Q875538 Q4022 Q34442 Q46622 Q3947 Q928830 Q4830453 Q891723 Q253019 Q5084 Q3914 Q159334 Q55102916 Q1907114 Q11707 Q1549591 Q2983893 Q262166 Q1637706 Q200250 Q5119 Q1093829 Q7930989 Q56061 Q82794".split())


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
    if not visita:
        return None
    if piano(nm) == piano(s["n"]):
        return 10 - d
    t, k = chiavi(nm, s["c"])
    tipo = not t or not s["t"] or bool(t & s["t"])
    if k and s["k"] and tipo and k <= s["k"]:
        return 8 - d - .6 * len(s["k"] - k)
    if k and s["k"] and tipo and s["k"] <= k:
        return 7.5 - d - .6 * len(k - s["k"])
    if not k and not s["k"] and t and t <= s["t"] and d < .35:
        return 6.5 - d * 4      # «Duomo di X»
    return None


def main():
    W = json.load(open(sys.argv[1], encoding="utf-8")); S = schede(); G = collections.defaultdict(list)
    for s in S:
        s["t"], s["k"] = chiavi(re.split(r" \(", s["n"])[0], s["c"]); G[int(s["la"] * 20), int(s["lo"] * 15)].append(s)
    print("schede", len(S), "posti della raccolta", len(W)); best, liberi = {}, []
    for i, nome, la, lo, lin, it, en, tipi, vi, ve in W:
        visita = not (set(tipi) & NO); cand = []
        nomi = {x for x in (nome, re.sub(r" \(.*", "", it)) if x}
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for s in G.get((int(la * 20) + a, int(lo * 15) + b), ()):
                    d = km(la, lo, s["la"], s["lo"])
                    if d > (6 if s["cat"] == 3 or s["sub"] in ("Borghi abbandonati", "Archeologia") else 1.5 if s["vero"] else 4):
                        continue
                    v = [x for x in (somiglia(nm, s, d, visita) for nm in nomi) if x is not None]
                    if v: cand.append((max(v), s["id"]))
        if cand and max(cand)[0] > 4.5:
            sid = max(cand)[1]; f = 46 * math.log2(1 + lin) + 22 * math.log10(1 + vi) + 20 * math.log10(1 + ve)
            if sid not in best or f > best[sid][0]: best[sid] = (f, i, nome, lin, vi, ve)
        elif visita and lin >= 8:
            liberi.append((lin, vi, ve, i, nome, la, lo, tipi))
    for s in S:
        s["w"] = best.get(s["id"], (0,))
        s["f"] = s["w"][0] + max(0, 150 - 30 * math.log2(1 + s["rk"] / 60)) + (40 if s["un"] else 0)
    S.sort(key=lambda s: -s["f"]); fuori, primi, quanti = {}, collections.Counter(), collections.Counter()
    for s in S:
        if not s["w"][0] or not s["foto"]: continue
        lin = s["w"][3]
        liv = 1 if quanti[1] < 420 and lin >= 9 else 2 if quanti[2] < 2000 and lin >= 4 else 3 if not primi[s["c"]] else 0
        if liv: fuori[s["id"]] = [liv, round(999 * s["f"] / S[0]["f"])]; primi[s["c"]] += 1; quanti[liv] += 1
    json.dump({"fonte": "Wikidata e Wikipedia (lingue e letture), punteggio della guida; sorgenti/notorieta", "l": fuori},
              open(os.path.join(RAD, "sorgenti", "data", "da-non-perdere.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("abbinati", len(best), "livelli", dict(quanti))
    for s in S[:70]: print(round(s["f"]), s["c"], "|", s["n"], s["w"][1:])
    if os.environ.get("MANCANO"): json.dump(sorted(liberi, key=lambda x: -x[0]), open(os.environ["MANCANO"], "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
