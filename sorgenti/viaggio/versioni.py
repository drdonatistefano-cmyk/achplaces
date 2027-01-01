#!/usr/bin/env python3
"""Mette in viaggio/index.html l'impronta di ogni file (vista.js?v=1a2b3c4d): quando un file cambia, il telefono di chi legge scarica
quello nuovo e non mescola mai pezzi vecchi e nuovi (25/12/2026). Da lanciare dopo ogni modifica; prova_viaggio.js controlla.
Vale anche per viaggio/imposta/ (26/12/2026). uso: python3 sorgenti/viaggio/versioni.py"""
import hashlib, os, re
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "viaggio")
# il libretto (29/12/2026) si carica solo al tocco: la sua impronta sta dentro ia.js, e va messa prima di quella di ia.js
q = os.path.join(V, "ia.js"); s = open(q, encoding="utf-8").read(); imp = hashlib.md5(b"".join(open(os.path.join(V, "libretto", f), "rb").read() for f in ("guida.js", "lettore.js", "lettore.css", "jspdf.js", "g.ttf", "o.ttf", "b.ttf"))).hexdigest()[:8]
s, n = re.subn(r'var IMP="\w*"', f'var IMP="{imp}"', s); assert n == 1; open(q, "w", encoding="utf-8").write(s)
for cartella, file in (("", ("stile.css", "inglese.js", "motore.js", "base.js", "foto.js", "elenco.js", "intero.js", "vista.js", "indietro.js", "ia.js", "frecce.js")), ("imposta", ("stile.css", "frasi.js", "icone.js", "cuore.js", "imposta.js", "../frecce.js"))):
    p = os.path.join(V, cartella, "index.html"); s = open(p, encoding="utf-8").read()
    for f in file:
        v = hashlib.md5(open(os.path.join(V, cartella, f), "rb").read()).hexdigest()[:8]
        s, n = re.subn(r'((?:src|href)=")' + re.escape(f) + r'(?:\?v=\w+)?"', r'\g<1>' + f + "?v=" + v + '"', s); assert n == 1, f
    # il custode contro gli schermi fermi sta dentro la pagina, prima di ogni file esterno (31/12/2026)
    c = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "custode.js"), encoding="utf-8").read().strip()
    c = c.replace("/*@@RETE@@*/", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rete.js"), encoding="utf-8").read().strip())
    s, n = re.subn(r"<script id=\"custode-js\">.*?</script>", lambda m: '<script id="custode-js">' + c + "</script>", s, flags=re.S); assert n == 1, "custode"
    open(p, "w", encoding="utf-8").write(s)
