#!/usr/bin/env python3
"""Un luogo, una scheda (1/1/2027, Stefano: «datti qualche regola, fai qualcosa, ma elimina i doppioni»).

Regole:
1. lo stesso luogo ha UNA scheda sola in tutta la guida, anche se sta in più comuni (un lago, un parco, un sentiero): resta
   nel comune principale, con il testo più ricco;
2. il museo dentro un castello, la piazza e il suo palazzo, il borgo e la sua chiesa sono luoghi diversi: restano tutti;
3. un tratto o un versante con contenuti suoi può restare, ma il nome deve dire quale tratto è;
4. un comune ha una sola scheda «borgo / centro storico» che racconta l'insieme.
Chi toglie una scheda porta su quella che resta prezzo, sito, avvisi e codice del Ministero, e scrive la riga in
data/indirizzi-tolti.txt.

Il programma confronta tutte le schede (nome, testo, punto) e si ferma se trova due schede troppo simili che nessuno ha
ancora guardato. Se dopo averle LETTE sono davvero luoghi diversi si aggiunge la coppia a data/luoghi-distinti.txt.

uso: python3 sorgenti/doppioni.py                 esce con 1 se ci sono coppie da guardare
     python3 sorgenti/doppioni.py --distinti      segna come «luoghi diversi» tutte le coppie rimaste (solo dopo averle lette)
"""
import collections
import glob
import json
import math
import os
import re
import sys
import unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
DATI = os.path.join(QUI, "data")
LISTA = os.path.join(DATI, "luoghi-distinti.txt")
STOP = set("il lo la i gli le un uno una di a da in con su per tra fra e o ed del dello della dei degli delle al allo alla ai agli alle dal dallo dalla dai dagli dalle nel nello nella nei nelle sul sullo sulla sui sulle che chi cui non piu si ne ci come anche dove quando fu era sono ha hanno ad ma poi nell dell all dall sull l d s san santa santo sant oggi qui suo sua suoi sue questo questa secolo anni anno dopo prima due tre".split())
GENERICHE = set("chiesa chiese parrocchiale collegiata basilica duomo cattedrale concattedrale santuario abbazia monastero convento eremo pieve cappella oratorio museo musei civico civica comunale nazionale regionale statale archeologico archeologica castello rocca torre torri palazzo villa ville casa piazza parco giardino giardini area zona sito centro storico borgo antico antica teatro ponte fontana porta mura lago monte spiaggia grotta riserva naturale necropoli villaggio raccolta collezione storica vecchio nuovo nuova grande monumentale complesso ex sacra arte sacro storia natura antichi resti scavi lungomare lungolago municipio viale via corso".split())


def piano(s):
    s = unicodedata.normalize("NFD", s.lower().replace("’", "'"))
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")


def slug(s):
    s = s.lower()
    for a, b in zip("àèéìòù", "aeeiou"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def parole(s):
    return [w for w in piano(s).split("-") if w not in STOP and len(w) > 1]


def leggi(testi, punti):
    """testi: elenco di contenuti delle schede spec; punti: id -> [lat, lon, origine]"""
    R = []
    for t in testi:
        com = pv = None
        for l in t.split("\n"):
            if l.startswith("@ "):
                v = [x.strip() for x in l[2:].split("|")]
                com, pv = v[0], v[2]
            elif l.startswith("- ") and com:
                v = [x.strip() for x in l[2:].split("|")]
                if len(v) < 8:
                    continue
                m = re.search(r"(?:^| ; )nome=([^;]+)", v[8] if len(v) > 8 else "")
                i = f"{slug(com)}-{pv.lower()}--{slug(v[0])[:40]}"
                R.append(dict(id=i, nome=m.group(1).strip() if m else v[0], com=(com, pv), cat=v[1], testo=v[5] + " " + v[6], q=punti.get(i)))
    return R


def coppie(R):
    """Le coppie di schede che potrebbero essere lo stesso luogo: [(somiglianza, id, id)]"""
    for r in R:
        r["chiave"] = set(parole(r["nome"])) - GENERICHE - set(parole(r["com"][0]))
        r["t"] = collections.Counter(parole(r["nome"] + " " + r["testo"]))
    DF = collections.Counter(w for r in R for w in r["t"])
    N = len(R)
    for r in R:
        r["v"] = {w: (1 + math.log(c)) * math.log((N + 1) / DF[w]) for w, c in r["t"].items()}
        r["n"] = math.sqrt(sum(x * x for x in r["v"].values())) or 1
    per_com, celle = collections.defaultdict(list), collections.defaultdict(list)
    for i, r in enumerate(R):
        per_com[r["com"]].append(i)
        if r["q"]:
            celle[int(r["q"][0] * 7), int(r["q"][1] * 5)].append(i)   # celle di circa 16 km
    da = {(a, b) for v in per_com.values() for x, a in enumerate(v) for b in v[x + 1:]}
    for (x, y), v in celle.items():
        for dx, dy in ((0, 0), (0, 1), (1, -1), (1, 0), (1, 1)):
            for a in v:
                for b in celle.get((x + dx, y + dy), ()):
                    if a != b and R[a]["com"] != R[b]["com"] and ((dx, dy) != (0, 0) or a < b):
                        km = 111 * math.hypot(R[a]["q"][0] - R[b]["q"][0], (R[a]["q"][1] - R[b]["q"][1]) * .74)
                        if km < 4 or (km < 15 and R[a]["chiave"] and R[a]["chiave"] == R[b]["chiave"]):
                            da.add((min(a, b), max(a, b)))
    O = []
    for a, b in da:
        A, B = R[a], R[b]
        if len(A["v"]) > len(B["v"]):
            A, B = B, A
        c = sum(x * B["v"].get(w, 0) for w, x in A["v"].items()) / A["n"] / B["n"]
        km = 111 * math.hypot(A["q"][0] - B["q"][0], (A["q"][1] - B["q"][1]) * .74) if A["q"] and B["q"] else 99
        ka, kb = A["chiave"], B["chiave"]
        dentro = bool(ka and kb and (ka <= kb or kb <= ka))
        stesso, macro = A["com"] == B["com"], A["cat"].split("/")[0] == B["cat"].split("/")[0]
        borghi = stesso and A["cat"] == B["cat"] == "storia/Borghi" and not ka and not kb
        if (c >= .36 or borghi or (stesso and piano(A["nome"]) == piano(B["nome"])) or (dentro and km < .15 and c > .12)
                or (dentro and stesso and A["cat"] == B["cat"] and c > .15) or (not stesso and ka == kb and ka and macro and A["cat"].startswith("natura"))
                or (not stesso and dentro and macro and km < 1.5 and c > .12)):
            O.append((round(c, 2), *sorted((A["id"], B["id"]))))
    return sorted(O, reverse=True)


def distinti():
    if not os.path.exists(LISTA):
        return set()
    return {tuple(sorted(x.strip() for x in r.split("|")[:2])) for r in open(LISTA, encoding="utf-8") if "|" in r and not r.startswith("#")}


def main():
    punti = json.load(open(os.path.join(DATI, "coord-luoghi.json"), encoding="utf-8"))
    R = leggi([open(f, encoding="utf-8").read() for f in sorted(glob.glob(os.path.join(DATI, "spec-*.txt")))], punti)
    gia = distinti()
    D = [x for x in coppie(R) if x[1:] not in gia]
    if "--distinti" in sys.argv:
        nuovo = not os.path.exists(LISTA)
        with open(LISTA, "a", encoding="utf-8") as f:
            if nuovo:
                f.write("# Coppie di schede simili ma lette: sono luoghi diversi (sorgenti/doppioni.py). Una riga: id | id\n")
            f.writelines(f"{a} | {b}\n" for _, a, b in sorted(D, key=lambda x: x[1:]))
        print(f"segnate come luoghi diversi: {len(D)} coppie")
        return 0
    for c, a, b in D[:40]:
        print(f"MALE  forse lo stesso luogo ({c}): {a}  e  {b}")
    print(f"doppioni: {len(R)} schede, {len(gia)} coppie già lette, {len(D)} da guardare")
    return 1 if D else 0


if __name__ == "__main__":
    sys.exit(main())
