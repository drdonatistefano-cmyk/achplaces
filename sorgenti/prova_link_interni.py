#!/usr/bin/env python3
"""2/1/2027 (Stefano 21:34: «controlla tutti i link e fai assessment»): ogni href e src interno di ogni pagina di Places, italiana e inglese, porta a un
file che esiste, e ogni ancora #… delle pagine dei comuni esiste nella pagina d'arrivo. Nessun campione: tutte le pagine (circa 20 secondi).
Nata da 248 luoghi con un'immagine inesistente nelle schede di comuni, province, regioni e zone.  Uso: python3 sorgenti/prova_link_interni.py"""
import collections, html, multiprocessing, os, re, sys, urllib.parse as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = "https://achplaces.com"
A = re.compile(r'(?<![\w-])(?:href|src|data-mini|data-foto)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')'); ID = re.compile(r'(?<![\w-])id\s*=\s*"([^"]+)"')


def pagine():
    for d, s, f in os.walk(R):
        s[:] = [x for x in s if x not in (".git", ".github", "sorgenti", "node_modules")]
        for x in f:
            if x.endswith(".html"): yield os.path.join(d, x)


def meta(p):
    p = R + U.unquote(p)
    for x in (p, os.path.join(p, "index.html"), p + ".html"):
        if os.path.isfile(x): return x


def una(f):
    t = open(f, encoding="utf-8", errors="replace").read(); ids = ID.findall(t) if "/comune/" in f else []
    t = re.sub(r"<script\b(?![^>]*\bsrc).*?</script>", "", t, flags=re.S); b = BASE + "/" + os.path.relpath(f, R).replace("index.html", ""); n = 0; no = []; anc = set()
    for a in A.findall(t):
        u = html.unescape(a[0] or a[1]).strip()
        if not u or re.match(r"(data|javascript|mailto|tel|sms|whatsapp|blob):", u): continue
        q = U.urlsplit(U.urljoin(b, u))
        if q.netloc not in ("achplaces.com", "www.achplaces.com"): continue
        n += 1; m = meta(q.path)
        if not m: no.append((b, u))
        elif q.fragment and "/comune/" in m: anc.add((m, U.unquote(q.fragment), b))
    return f, n, no, anc, ids


if __name__ == "__main__":
    n = k = 0; no = []; anc = set(); ids = {}
    with multiprocessing.Pool() as p:
        for f, a, b, c, d in p.imap_unordered(una, list(pagine()), 64): k += 1; n += a; no += b; anc |= c; ids[f] = set(d)
    ma = [x for x in anc if x[1] not in ids.get(x[0], ())]
    print(f"pagine {k}, link interni {n}, rotti {len(no)}; ancore dei comuni {len(anc)}, mancanti {len(ma)}")
    for x in no[:10] + ma[:10]: print("  ", *x)
    ok = k > 30000 and not no and not ma if "--tutte" in sys.argv else not no and not ma
    print("TUTTO OK" if ok else "MALE"); sys.exit(not ok)
