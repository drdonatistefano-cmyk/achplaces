"""Prova di xweb_esito.py: le pagine lette si dividono bene in viva / sparita / non letta."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xweb_esito as X  # noqa: E402

MD = """# Xweb — 2026-11-29 — places-link-01

# pagina | https://a.it/museo
# pagina | https://b.it/vecchia
- non letta: https://b.it/vecchia (HTTP 404)
# pagina | https://c.it/x
- non letta: https://c.it/x (timed out)

# Pagine lette in questo giro

## Museo civico di Prova
- indirizzo: https://a.it/museo
- letto il 2026-11-29 (browser, html)
Il museo è aperto dal martedì alla domenica.

## Pagina non trovata
- indirizzo: https://d.it/sparita
- letto il 2026-11-29 (diretto, html)
La pagina che cerchi non esiste.

## Benvenuti
- indirizzo: https://e.it/
- letto il 2026-11-29 (diretto, html)
Questo dominio è in vendita: buy this domain.
"""

pagine, errori = X.blocchi(MD), X.note_non_lette(MD)
casi = {"https://a.it/museo": "viva", "https://b.it/vecchia": "sparita", "https://c.it/x": "non letta",
        "https://d.it/sparita": "sparita", "https://e.it/": "sparita", "https://f.it/": "senza risposta"}
sbagli = [(u, X.classifica(u, pagine, errori)[0], atteso) for u, atteso in casi.items()
          if X.classifica(u, pagine, errori)[0] != atteso]
assert not sbagli, sbagli

with tempfile.TemporaryDirectory() as d:
    el = os.path.join(d, "elenco.json")
    md = os.path.join(d, "2026-11-29-xweb-places-link-01.md")
    json.dump(list(casi), open(el, "w"))
    open(md, "w", encoding="utf-8").write(MD)
    assert X.main([el, md, "--uscita", d]) == 0
    e = json.load(open(os.path.join(d, "xweb-esito.json")))
    assert e["conti"] == {"viva": 1, "sparita": 3, "non letta": 1, "senza risposta": 1}, e["conti"]
    assert set(e["proposte"]["sparite"]) == {"https://b.it/vecchia", "https://d.it/sparita", "https://e.it/"}
    assert not e["proposte"]["sicure"] and not e["proposte"]["spostate"]
print("prova_xweb_esito: tutto bene")
