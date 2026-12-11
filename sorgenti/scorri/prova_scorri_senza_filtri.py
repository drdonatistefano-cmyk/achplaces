#!/usr/bin/env python3
"""La guida si apre sempre senza filtri (Stefano 11/12/2026): non deve rileggere la zona dell'ultima visita."""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
ok = True
for f in [R/'sorgenti/scorri/modello.html', R/'scorri/index.html']:
    t = f.read_text(encoding='utf-8')
    if re.search(r'getItem\("ach-places-scorri', t): print('FALLITA', f.name, 'rilegge la zona salvata'); ok = False
    if 'var stato={zona:"tutti"' not in t: print('FALLITA', f.name, 'la zona iniziale non è «tutti»'); ok = False
print('prova_scorri_senza_filtri:', 'riuscita' if ok else 'FALLITA'); sys.exit(0 if ok else 1)
