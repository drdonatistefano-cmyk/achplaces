#!/usr/bin/env python3
"""Prova del riquadro «Seguici» (sorgenti/seguici.py, 15/12/2026).

Controlla che: le quattro pagine abbiano un solo riquadro, con i cinque canali e la frase; nessun canale sospeso
(TikTok, Pinterest, WhatsApp: Stefano 15/12 09:14); solo link https; il nome di Stefano non compaia; rilanciare
seguici.py non cambi niente; l'inglese abbia «Follow us»; la guida scorri/ costruita abbia il riquadro.
"""
import json, pathlib, re, shutil, subprocess, sys, tempfile

QUI = pathlib.Path(__file__).resolve().parent
SITO = QUI.parent
sys.path.insert(0, str(QUI))
import seguici  # noqa: E402

male = []
PAGINE = [f for f, _, _ in seguici.FILE] + ["scorri/index.html"]
for nome in PAGINE:
    p = SITO / nome
    if not p.exists():
        male.append(f"{nome}: manca (copia leggera? serve la cartella)")
        continue
    t = p.read_text(encoding="utf-8")
    blocchi = re.findall(r"<!--SEGUICI-->(.*?)<!--/SEGUICI-->", t, re.S)
    if len(blocchi) != 1:
        male.append(f"{nome}: {len(blocchi)} riquadri Seguici (ne serve 1)")
        continue
    b = blocchi[0]
    for u, _, _ in seguici.CANALI:
        if f'href="{u}"' not in b:
            male.append(f"{nome}: manca il canale {u}")
    for s in seguici.SOSPESI:
        if s in b:
            male.append(f"{nome}: c'è un canale sospeso ({s})")
    for u in re.findall(r'href="([^"]+)"', b):
        if not u.startswith("https://"):
            male.append(f"{nome}: link non https {u}")
    if "un evento al giorno" not in b or "Seguici" not in b:
        male.append(f"{nome}: manca la frase o il titolo")
    if "Stefano" in b or "Donati" in b:
        male.append(f"{nome}: nome personale nel riquadro")
    if t.count("/*SEGUICI*/") != 1 and nome != "scorri/index.html":
        male.append(f"{nome}: stile del riquadro {t.count('/*SEGUICI*/')} volte (ne serve 1)")
    if nome.endswith("modello.html") or nome == "scorri/index.html":
        if "'" in b:
            male.append(f"{nome}: apostrofo vero nel riquadro (romperebbe la stringa PIEDE)")

# rilanciare il programma su una copia non cambia niente
with tempfile.TemporaryDirectory() as d:
    for nome, _, _ in seguici.FILE:
        (pathlib.Path(d) / nome).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(SITO / nome, pathlib.Path(d) / nome)
    r = subprocess.run([sys.executable, str(QUI / "seguici.py"), d], capture_output=True, text=True)
    if r.returncode or "aggiornato" in r.stdout:
        male.append(f"seguici.py rilanciato cambia ancora le pagine: {r.stdout.strip()} {r.stderr.strip()}")

# inglese
diz = json.loads((QUI / "traduci" / "en_diz.json").read_text(encoding="utf-8"))
piu = json.loads((QUI / "scorri" / "scorri_en.json").read_text(encoding="utf-8"))["D"]
for D, n in ((diz, "en_diz.json"), (piu, "scorri_en.json")):
    if D.get("Seguici") != "Follow us":
        male.append(f"{n}: manca «Seguici» → «Follow us»")
    if not D.get("L'Italia che non ti aspetti: un posto, un piatto, un evento al giorno"):
        male.append(f"{n}: manca la traduzione della frase")

if male:
    print("prova_seguici: NON PASSA\n- " + "\n- ".join(male))
    sys.exit(1)
print(f"prova_seguici: ok ({len(PAGINE)} pagine, {len(seguici.CANALI)} canali, nessun canale sospeso)")
