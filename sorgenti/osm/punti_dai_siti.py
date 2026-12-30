#!/usr/bin/env python3
"""27/12/2026 (Stefano 18:19: «vai su ogni sito utile ma risolvi tutti i punti senza coordinate»): per i luoghi che né
OpenStreetMap né la mappa conoscono, legge le pagine che ne parlano (fonti della scheda e motori gratuiti Keenable e You.com)
e ne prende SOLO fatti: coordinate scritte nella pagina (dati strutturati, link alle mappe, gradi) che cadono dentro il comune, e
indirizzi vicini al nome del luogo. Uscita: {id: {"p": [[lat, lon, pagina, vicino]], "i": [[indirizzo, pagina]]}}: niente testi.
Uso: python3 sorgenti/osm/punti_dai_siti.py ELENCO.json USCITA.json [--parte K/M]"""
import concurrent.futures as cf, html, json, re, sys, unicodedata, urllib.parse, urllib.request
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
SCARTA = re.compile(r"facebook|instagram|youtube|pinterest|booking\.com|airbnb|tiktok|linkedin|\.pdf$", re.I)
VUOTE = set("chiesa chiese san santa santo santi parrocchiale centro storico museo della delle degli dello del dei di da la le il lo gli e ed in a con piazza palazzo castello torre parco oratorio cappella borgo monte civico antica antico nuova sentiero sentieri".split())


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", t or "").encode("ascii", "ignore").decode().lower()).strip()


def http(u, corpo=None, h=None):
    d = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(u, data=d, headers={"User-Agent": UA, "Accept-Language": "it", **({"Content-Type": "application/json"} if d else {}), **(h or {})})
    with urllib.request.urlopen(r, timeout=20) as x:
        return x.read(3_000_000).decode("utf-8", "replace")


def cerca(q):
    out = []
    for f in (lambda: http("https://api.keenable.ai/v1/search/public", {"query": q}, {"X-Keenable-Title": "ach-guide"}),
              lambda: http("https://api.you.com/v1/agents/search?" + urllib.parse.urlencode({"query": q}))):
        try:
            out += re.findall(r'"(?:url|link)"\s*:\s*"(https?://[^"\\]+)"', f())[:8]
        except Exception as e:  # noqa: BLE001
            print("motore", q[:40], str(e)[:50], flush=True)
    return [u for u in dict.fromkeys(out) if not SCARTA.search(u)]


NUM = r"(-?\d{1,2}[.,]\d{3,})"
FORME = [r"[@=/]" + NUM + r"(?:,|%2C|\+|%20|&(?:lng|lon|longitude)=)\s*" + NUM, r"!3d" + NUM + r"!4d" + NUM,
         r'"?lat(?:itude)?"?\s*[:=]\s*"?' + NUM + r'"?\s*[,;&]?\s*"?(?:lng|lon|long|longitude)"?\s*[:=]\s*"?' + NUM,
         r'data-lat(?:itude)?="' + NUM + r'"[^>]{0,80}data-l(?:ng|on|ong|ongitude)="' + NUM, r"\b" + NUM + r"\s*°?\s*[N]?\s*[,;/ ]\s*" + NUM + r"\s*°?\s*[E]?"]
GMS = re.compile(r"(\d{2})\s*[°º]\s*(\d{1,2})\s*['’′]\s*(\d{1,2}(?:[.,]\d+)?)?\s*(?:\"|''|″|”)?\s*N?\s*[,;/\- ]*\s*(\d{1,2})\s*[°º]\s*(\d{1,2})\s*['’′]\s*(\d{1,2}(?:[.,]\d+)?)?")
IND = re.compile(r"\b((?:via|viale|piazza|piazzale|piazzetta|corso|largo|vicolo|vico|strada|contrada|c\.da|localit[àa]|loc\.|frazione|fraz\.|borgata|salita|lungomare|s\.?p\.?|s\.?s\.?)\s+[A-ZÀ-Ý0-9][^\n<>|;•]{2,60})", re.I)


def coordinate(t):
    out = []
    for f in FORME:
        for m in re.finditer(f, t, re.I):
            a, b = (float(x.replace(",", ".")) for x in m.groups())
            for la, lo in ((a, b), (b, a)):
                if 35 < la < 47.2 and 6.5 < lo < 18.6: out.append((la, lo, m.start()))
    for m in GMS.finditer(t):
        g = [float((x or "0").replace(",", ".")) for x in m.groups()]
        la, lo = g[0] + g[1] / 60 + g[2] / 3600, g[3] + g[4] / 60 + g[5] / 3600
        if 35 < la < 47.2 and 6.5 < lo < 18.6: out.append((la, lo, m.start()))
    return out


def luogo(x, dentro):
    forti = [w[:7] for w in norm(x["nome"]).split() if w not in VUOTE and len(w) > 2 and w not in norm(x["com"]).split()] or [w[:7] for w in norm(x["nome"]).split() if len(w) > 3]
    uu = list(dict.fromkeys([u for u in (x["src"] or [])[:4] if u.startswith("http")] + cerca(f"{x['nome']} {x['com']} {x['prov']} indirizzo dove si trova") + cerca(f"{x['nome']} {x['com']} coordinate mappa come arrivare")))
    P, I = [], []
    for u in uu[:22]:
        try: g = http(u)
        except Exception: continue  # noqa: BLE001,S112  (pagina non letta: se ne leggono altre)
        s = html.unescape(re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", g)); s = re.sub(r"<(?:br|/p|/div|/li|/h\d|/td)[^>]*>", "\n", s, flags=re.I); s = re.sub(r"<[^>]+>", " ", s); s = re.sub(r"[ \t\xa0]+", " ", s)
        n = norm(s)
        if norm(x["com"]) not in n or not all(w in n for w in forti): continue
        titolo = norm(" ".join(re.findall(r"(?is)<(?:title|h1)[^>]*>(.*?)</", g)[:3])); mia = all(w in titolo for w in forti)
        for la, lo, i in coordinate(html.unescape(g)):
            if dentro(la, lo):
                v = norm(re.sub(r"<[^>]+>", " ", g[max(0, i - 500):i + 300])); P.append([round(la, 6), round(lo, 6), u, 2 if mia else 1 if all(w in v for w in forti) else 0])
        righe = [r.strip() for r in s.split("\n") if r.strip()]
        for k, r in enumerate(righe):
            if all(w in norm(r) for w in forti) or (mia and k < 400 and re.search(r"indirizzo|dove|address|come arrivare", r, re.I)):
                for q in righe[k:k + 4]:
                    for m in IND.finditer(q): I.append([m[1].strip()[:80], u, 2 if mia else 1])
    P.sort(key=lambda z: -z[3]); vis, II = set(), []
    for z in I:
        if norm(z[0])[:30] not in vis: vis.add(norm(z[0])[:30]); II.append(z)
    return dict(p=[z for i, z in enumerate(P) if z[:2] not in [y[:2] for y in P[:i]]][:12], i=II[:10])


def main(a):
    from shapely.geometry import Point
    from shapely.prepared import prep
    import abbina_punti as A
    S = json.loads(Path(a[0]).read_text())
    if "--parte" in a: k, m = map(int, a[a.index("--parte") + 1].split("/")); S = [x for i, x in enumerate(S) if i % m == k]
    CON = A.confini(S); R = {}

    def uno(x):
        g = CON.get(x["id"].split("--")[0]); q = prep(g.buffer(.004)) if g is not None else None
        try: return x["id"], luogo(x, lambda la, lo: q is not None and q.contains(Point(lo, la)))
        except Exception as e: print("errore", x["id"], str(e)[:80], flush=True); return x["id"], dict(p=[], i=[])  # noqa: BLE001
    with cf.ThreadPoolExecutor(5) as ex:
        for i, r in ex.map(uno, S):
            R[i] = r; print(i, len(r["p"]), len(r["i"]), flush=True)
    Path(a[1]).write_text(json.dumps(R, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main(sys.argv[1:])
