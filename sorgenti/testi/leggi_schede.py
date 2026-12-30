#!/usr/bin/env python3
"""27/12/2026 (Stefano 16:54: «Descrizioni: circa 150 … risolvi»): per le schede con la descrizione troppo corta cerca il luogo
con i motori gratuiti (Keenable e You.com, senza chiave), legge le pagine trovate e quelle ufficiali già note, e ne tiene
solo i brani che nominano il luogo, con l'indirizzo della pagina. Serve a scrivere i testi con fatti veri: i brani restano
in un allegato del lavoro (3 giorni), mai nel repository né sulla guida.
Uso: python3 sorgenti/testi/leggi_schede.py ELENCO.json USCITA.json   (ELENCO: [[id, nome, comune, provincia, [pagine]], …])"""
import concurrent.futures as cf, json, re, sys, unicodedata, urllib.parse, urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
VUOTE = set("chiesa chiese san santa santo santi parrocchiale parrocchia centro storico museo della delle degli dello del dei di da la le il lo gli e ed in a con piazza palazzo castello torre parco oratorio cappella borgo monte civico antica antico nuova".split())
SCARTA = re.compile(r"google\.|facebook|instagram|tripadvisor|booking\.com|youtube|pinterest|catholicconnect|orarimesse|wanderlog|keenable|trip\.com", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()).strip()


def http(url, corpo=None, h=None):
    d = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(url, data=d, headers={"User-Agent": UA, "Accept-Language": "it", **({"Content-Type": "application/json"} if d else {}), **(h or {})})
    with urllib.request.urlopen(r, timeout=25) as x:
        return x.read(4_000_000).decode("utf-8", "replace")


def cerca(q):
    out = []
    for f in (lambda: http("https://api.keenable.ai/v1/search/public", {"query": q}, {"X-Keenable-Title": "ach-guide"}),
              lambda: http("https://api.you.com/v1/agents/search?" + urllib.parse.urlencode({"query": q}))):
        try:
            out += re.findall(r'"(?:url|link)"\s*:\s*"(https?://[^"\\]+)"', f())[:7]
        except Exception as e:  # noqa: BLE001
            print("motore", q[:40], str(e)[:60], flush=True)
    return [u for u in dict.fromkeys(out) if not SCARTA.search(u)]


def brani(testo, nome, comune):
    """I capoversi che nominano il luogo (tutte le sue parole forti), con quello dopo; al massimo 2.500 caratteri."""
    forti = [w for w in norm(nome).split() if w not in VUOTE and len(w) > 2] or [w for w in norm(nome).split() if len(w) > 3]
    P = [p.strip() for p in testo.split("\n") if len(p.strip()) > 40]
    out = []
    for i, p in enumerate(P):
        n = norm(p)
        if all(w[:6] in n for w in forti):
            for q in P[i:i + 2]:
                if q not in out:
                    out.append(q)
    return "\n".join(x[:900] for x in out)[:2500]


def pagina(u):
    import trafilatura
    try:
        return trafilatura.extract(http(u), include_comments=False, favor_recall=True) or ""
    except Exception:  # noqa: BLE001
        return ""


def scheda(x):
    pid, nome, com, prov, note = x
    uu = list(dict.fromkeys(note + cerca(f"{nome} {com} {prov} storia descrizione") + ["https://it.wikipedia.org/wiki/" + urllib.parse.quote(com.replace(" ", "_"))]))
    out = []
    for u in uu[:18]:
        t = pagina(u)
        b = brani(t, nome, com)
        if b and (norm(com) in norm(t) or "wikipedia" in u):
            out.append([u, b])
    return pid, out


if __name__ == "__main__":
    L = json.load(open(sys.argv[1])); R = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for pid, o in ex.map(scheda, L):
            R[pid] = o
            print(pid, len(o), sum(len(b) for _, b in o), flush=True)
    json.dump(R, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
