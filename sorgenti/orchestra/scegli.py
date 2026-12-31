#!/usr/bin/env python3
"""Orchestra: sceglie i punti fra i candidati dei due motori (indice.py «punti», punti.py «cerca»), con regole severe.
Un punto entra se: 1) un numero civico della scheda sta in un posto solo del comune; oppure 2) un oggetto ha lo stesso nome (al
più una parola in più), è unico o molto più vicino degli altri, e non è una cosa col nome del luogo (ruscello, bar, cimitero);
oppure 3) la scheda di Commons del luogo ha le coordinate. Se due motori non sono d'accordo (oltre 400 m) il luogo resta da
guardare. Scrive sorgenti/data/coord-luoghi.json (lettera o = OpenStreetMap/Overture, i = numero civico, w = Commons).
Uso: python3 sorgenti/orchestra/scegli.py candidati.json punti-indice.json [--no ID,ID…] [--scrivi]"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import indice as O, punti as P
COORD = O.RAD / "sorgenti/data/coord-luoghi.json"
# parole che dicono «un'altra cosa» se il nome del luogo non le ha
ALTRO = set("cimitero parcheggio casa case cascina rio fosso torrente via piazza bar ristorante museo parco biblioteca giardino oratorio cappella chiesa "
            "monumento fontana monte colle croce antenna fiume canale mulino bosco villa scuola ingresso ingr centro statua sorgente "
            "spiaggia lago stazione rifugio azienda agriturismo hotel residence condominio sorie panchina".split())
TIPO_NO = ("waterway=stream", "waterway=ditch", "landuse=", "place=hamlet", "place=village", "place=suburb", "boundary=administrative", "natural=peak", "railway", "place=square")


# Overture mette negozi e uffici fra i luoghi: per la guida non sono il luogo
NEGOZIO = re.compile(r"restaurant|gym|beauty|service|store|shop|bar$|cafe|hotel|bed_and|accommodation|agency|real_estate|travel|company|contractor|office|pizz|salon|school|rental|dealer|clinic|farm|winery|bakery|trail|event")


def pulito(x, nome, tipo):
    """lo stesso nome del luogo: niente parole che indicano un'altra cosa, al più una parola in più, tutte le parole distintive"""
    w = O.parole(nome) - {""}; mie = set(O.norm(x["n"]).split()) | set(x["c"])
    if "=" not in tipo and NEGOZIO.search(tipo): return False
    if any(a in w for a in ALTRO - mie) or len(w - mie - O.STOP) > 1: return False
    if tipo.startswith(TIPO_NO) and not (tipo.startswith(("place=", "natural=peak")) and w - O.STOP <= mie and not x["t"]): return False
    if not x["d"]: return bool(x["t"]) and all(t in w for t in x["t"]) and not (w - mie - O.STOP)
    if x["t"] and x["t"][0] not in w and len(x["d"]) < 2: return False
    return all(a in w for a in x["d"][:2]) and sum(a in w for a in x["d"]) >= O.tutte(x["d"])


def gruppi(L, r=0.3):
    G = []
    for c in L:
        for g in G:
            if O.km(g[0][1], g[0][2], c[1], c[2]) < r: g.append(c); break
        else: G.append([c])
    return G


def scegli(x, L, q):
    """[lat, lon, lettera, perché] oppure None. L candidati di punti.py, q proposta di indice.py"""
    base = x["punto"][:2] if x["punto"] else x["centro"]; d = lambda c: O.km(c[1], c[2], *base); lim = 12 if x["l"] in "l-" else 4
    if not x["d"]: lim = 1.5      # «Chiesa Madre», «Museo civico»: solo se è proprio lì
    A = []
    G = gruppi(sorted((c for c in L if c[4] == "civico"), key=d))
    if len(G) == 1 and not re.search(r"provinciale|statale|^s[ps]\b", G[0][0][3], re.I) and d(G[0][0]) < (2 if x["punto"] else 6): c = G[0][0]; A.append([c[1], c[2], "i", "civico " + c[3]])
    N = gruppi(sorted((c for c in L if c[4] != "civico" and pulito(x, c[3], c[4]) and d(c) < lim), key=d), 0.4)
    if N and (len(N) == 1 or d(N[0][0]) < 0.3 or d(N[1][0]) > 3 * d(N[0][0]) + 1): c = N[0][0]; A.append([c[1], c[2], "o", c[3] + " <" + c[4] + ">"])
    if q and q[2] == "categoria" and pulito(x, q[5], "") and O.km(q[0], q[1], *base) < lim: A.append([q[0], q[1], "w", "Commons " + q[5]])
    if q and q[2] == "scatti" and q[3] >= 4 and q[3] >= 0.8 * q[4] and x["l"] in "l-" and not A: A.append([q[0], q[1], "w", "%d scatti di Commons" % q[3]])
    if not A: return None
    if any(O.km(A[0][0], A[0][1], b[0], b[1]) > 0.4 for b in A[1:]): return "discordi", A
    return next((a for l in "owi" for a in A if a[2] == l))


if __name__ == "__main__":
    C = json.load(open(sys.argv[1])); Q = json.load(open(sys.argv[2])); no = set(sys.argv[sys.argv.index("--no") + 1].split(",")) if "--no" in sys.argv else set()
    K = json.load(open(COORD)); cont = collections.Counter()
    for x in json.load(open(P.ELENCO)):
        s = scegli(x, C.get(x["p"], []), Q.get(x["p"]))
        if not s: cont["resta"] += 1; continue
        if s[0] == "discordi": cont["discordi"] += 1; print("DISCORDI", x["p"], x["n"], [(a[3][:50], a[2]) for a in s[1]]); continue
        if x["p"] in no: cont["tolti"] += 1; continue
        m = O.km(s[0], s[1], *x["punto"][:2]) if x["punto"] else -1; cont[s[2]] += 1; cont["spostati oltre 1 km"] += m > 1
        print(f"{m:6.2f} {s[2]} {x['p'][:60]} | {x['n'][:50]} | {s[3][:70]}")
        K[x["p"]] = [round(s[0], 5), round(s[1], 5), s[2]]
    print(dict(cont))
    if "--scrivi" in sys.argv: COORD.write_text(json.dumps(dict(sorted(K.items())), ensure_ascii=False, separators=(",", ":")))
