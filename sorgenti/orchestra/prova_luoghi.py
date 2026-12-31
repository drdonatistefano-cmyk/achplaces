"""Prova di luoghi.py, senza rete: testo delle pagine, siti ammessi e vietati, classi per sottocategoria."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import luoghi as L
t, x = L.testo(("<html><head><title>Pieve &amp; borgo</title></head><nav>" + "menu " * 30 + "</nav><p>" + "La pieve è del secolo XII, con affreschi. " * 4 + "</p></html>").encode(), "text/html; charset=utf-8")
assert t == "Pieve & borgo" and "secolo XII" in x and "menu" not in x, (t, x)
for u in ("https://www.comune.imola.bo.it/pieve", "https://www.parcodelpo.it/oasi", "https://www.visittrentino.info/it/x"): assert L.UFF.search(u) and not L.NO.search(u), u
for u in ("https://it.wikipedia.org/wiki/X", "https://www.tripadvisor.it/x", "https://web.archive.org/web/http://www.comune.x.it", "https://www.comune.x.it/a.pdf"): assert L.NO.search(u), u
assert len(L.CL) > 60 and all(L.CL.values()); print("prova_luoghi: TUTTO OK,", len(L.CL), "sottocategorie")
