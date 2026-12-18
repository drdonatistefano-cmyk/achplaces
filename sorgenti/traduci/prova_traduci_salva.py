#!/usr/bin/env python3
"""Prova (18/12/2026): il passo «Salva» di traduci.yml aggiunge la memoria con «git add --sparse».
Il worktree del ramo traduzioni eredita la copia parziale (sparse-checkout) del checkout: senza --sparse «git add»
rifiuta memoria/N.jsonl e la parte tradotta non si salva (successo il 18/12 alle parti 2 e 4)."""
import pathlib, re, sys
Y = (pathlib.Path(__file__).resolve().parents[2] / ".github" / "workflows" / "traduci.yml").read_text()
ok = bool(re.search(r"git add --sparse memoria/", Y)) and not re.search(r"git add memoria/", Y)
print("prova_traduci_salva:", "riuscita" if ok else "FALLITA (manca git add --sparse nel passo Salva di traduci.yml)")
sys.exit(0 if ok else 1)
