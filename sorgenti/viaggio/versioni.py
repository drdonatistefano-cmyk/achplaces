#!/usr/bin/env python3
"""Mette in viaggio/index.html l'impronta di ogni file (vista.js?v=1a2b3c4d): quando un file cambia, il telefono di chi legge scarica
quello nuovo e non mescola mai pezzi vecchi e nuovi (25/12/2026). Da lanciare dopo ogni modifica; prova_viaggio.js controlla.
Vale anche per viaggio/imposta/ (26/12/2026). uso: python3 sorgenti/viaggio/versioni.py"""
import hashlib, os, re
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "viaggio")
for cartella, file in (("", ("stile.css", "inglese.js", "motore.js", "base.js", "foto.js", "elenco.js", "vista.js", "ia.js")), ("imposta", ("stile.css", "frasi.js", "cuore.js", "imposta.js"))):
    p = os.path.join(V, cartella, "index.html"); s = open(p, encoding="utf-8").read()
    for f in file:
        v = hashlib.md5(open(os.path.join(V, cartella, f), "rb").read()).hexdigest()[:8]
        s, n = re.subn(r'((?:src|href)=")' + re.escape(f) + r'(?:\?v=\w+)?"', r'\g<1>' + f + "?v=" + v + '"', s); assert n == 1, f
    open(p, "w", encoding="utf-8").write(s)
