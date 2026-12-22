#!/usr/bin/env python3
"""Prova del flusso unico delle foto (12/12/2026): .github/workflows/foto-ricerca.yml + sorgenti/foto/foto_ricerca.sh
devono rifare le otto ricerche archiviate con le STESSE impostazioni (programma, coda, cartella, LARGO, GRANDE…), e
rifiutare impostazioni non ammesse. Si lancia: python3 sorgenti/prova_foto_ricerca.py"""
import os, subprocess, sys
import yaml

QUI = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(QUI, "foto", "foto_ricerca.sh")
WF = os.path.join(QUI, "..", ".github", "workflows", "foto-ricerca.yml")
errori = []


def secco(**k):
    env = {"PATH": os.environ["PATH"], "SECCO": "1", "GRUPPO": "0", **{a: str(b) for a, b in k.items()}}
    p = subprocess.run(["bash", SH], env=env, capture_output=True, text=True)
    righe = dict(r.split("=", 1) for r in p.stdout.splitlines() if "=" in r and not r.startswith("COMANDO"))
    cmd = next((r[9:] for r in p.stdout.splitlines() if r.startswith("COMANDO: ")), "")
    return p.returncode, righe, cmd, p.stderr


# le otto ricerche di prima: (impostazioni del flusso unico) -> (programma, variabili che il vecchio flusso dava)
CASI = {
    "foto9": (dict(IN_FONTE="vicine-osm", IN_GRUPPI=5, IN_RAMO="claude/foto-cerca9", IN_USCITA="sorgenti/foto/r9/", IN_PARAMETRI="MINUTI=300"),
              "actions_foto9.py", {"MINUTI": "300", "RAMO": "claude/foto-cerca9", "OSM_FILE": "luoghi.geojsonseq"}),
    "foto10": (dict(IN_FONTE="vicine", IN_GRUPPI=5, IN_RAMO="claude/foto-cerca10", IN_CODA="sorgenti/foto/coda10.json", IN_USCITA="sorgenti/foto/r10/", IN_PARAMETRI="LARGO=1"),
               "actions_foto9.py", {"MINUTI": "100", "LARGO": "1", "CODA": "sorgenti/foto/coda10.json", "OUT_FOTO": "sorgenti/foto/r10/", "RAMO": "claude/foto-cerca10"}),
    "foto13": (dict(IN_FONTE="vicine", IN_GRUPPI=5, IN_RAMO="claude/foto-cerca13", IN_CODA="sorgenti/foto/coda13.json", IN_USCITA="sorgenti/foto/r13/", IN_PARAMETRI="LARGO=1 LARGO_M=50 GRANDE=800"),
               "actions_foto9.py", {"LARGO": "1", "LARGO_M": "50", "GRANDE": "800", "CODA": "sorgenti/foto/coda13.json", "OUT_FOTO": "sorgenti/foto/r13/"}),
    "foto14": (dict(IN_FONTE="vicine", IN_GRUPPI=5, IN_RAMO="claude/foto-cerca14", IN_CODA="sorgenti/foto/coda14.json", IN_USCITA="sorgenti/foto/r14/", IN_PARAMETRI="LARGO=1 LARGO_M=100 GRANDE=800"),
               "actions_foto9.py", {"LARGO_M": "100", "GRANDE": "800", "CODA": "sorgenti/foto/coda14.json", "OUT_FOTO": "sorgenti/foto/r14/"}),
    "fotoov": (dict(IN_FONTE="openverse", IN_GRUPPI=1, IN_RAMO="claude/foto-openverse", IN_CODA="sorgenti/foto/coda-ov.json", IN_USCITA="sorgenti/foto/r15/", IN_PARAMETRI="PAUSA=3"),
               "actions_openverse.py", {"MINUTI": "100", "PAUSA": "3", "CODA": "sorgenti/foto/coda-ov.json", "OUT_FOTO": "sorgenti/foto/r15/"}),
    "fotomap": (dict(IN_FONTE="mapillary", IN_GRUPPI=3, IN_RAMO="claude/foto-mapillary", IN_CODA="sorgenti/foto/coda-map.json", IN_USCITA="sorgenti/foto/r16/"),
                "actions_mapillary.py", {"GRUPPI": "3", "CODA": "sorgenti/foto/coda-map.json", "CODA_EU": "sorgenti/foto/coda-map.json", "OUT_FOTO": "sorgenti/foto/r16/"}),
    "fotoeu": (dict(IN_FONTE="europeana", IN_GRUPPI=2, IN_RAMO="claude/foto-europeana", IN_CODA="sorgenti/foto/coda-eu.json", IN_USCITA="sorgenti/foto/r18/", IN_PARAMETRI="MODO=comune"),
               "actions_europeana.py", {"GRUPPI": "2", "MODO": "comune", "CODA_EU": "sorgenti/foto/coda-eu.json", "OUT_FOTO": "sorgenti/foto/r18/"}),
    "fotocat": (dict(IN_FONTE="commons-cat", IN_GRUPPI=3, IN_RAMO="claude/foto-r19", IN_CODA="sorgenti/foto/coda-cat.json", IN_USCITA="sorgenti/foto/r19/"),
                "actions_commonscat.py", {"GRUPPI": "3", "CODA_CAT": "sorgenti/foto/coda-cat.json", "OUT_FOTO": "sorgenti/foto/r19/"}),
    # 22/12/2026: le tre ricerche nuove (piste di Orchestra, didascalie, licenze dei siti ufficiali)
    "piste": (dict(IN_FONTE="commons-testo", IN_GRUPPI=5, IN_RAMO="claude/places-foto-piste", IN_CODA="sorgenti/foto/coda-piste.json", IN_USCITA="sorgenti/foto/r58/", IN_PARAMETRI="MINUTI=300 MODO=piste"),
              "actions_commonstesto.py", {"MINUTI": "300", "MODO": "piste", "CODA": "sorgenti/foto/coda-piste.json", "OUT_FOTO": "sorgenti/foto/r58/"}),
    "licenze": (dict(IN_FONTE="fonti-ufficiali", IN_GRUPPI=5, IN_RAMO="claude/places-foto-fonti", IN_CODA="sorgenti/foto/coda-licenze.json", IN_USCITA="sorgenti/foto/r60/", IN_PARAMETRI="MODO=licenze PAUSA=0.5"),
                "actions_fonti.py", {"MODO": "licenze", "PAUSA": "0.5", "CODA": "sorgenti/foto/coda-licenze.json", "OUT_FOTO": "sorgenti/foto/r60/"}),
}
for nome, (imp, prog, attese) in CASI.items():
    cod, env, cmd, err = secco(**imp)
    if cod != 0 or prog not in cmd:
        errori.append(f"{nome}: comando sbagliato ({cod}) {cmd} {err}")
        continue
    for k, v in attese.items():
        if env.get(k) != v:
            errori.append(f"{nome}: {k}={env.get(k)!r}, atteso {v!r}")
    if not os.path.exists(os.path.join(QUI, "foto", prog)):
        errori.append(f"{nome}: manca sorgenti/foto/{prog}")

# impostazioni non ammesse: rifiutate
for male in ("RM=1", "MINUTI=$(rm -rf /)", "minuti=3", "LARGO=1;ls"):
    if secco(IN_FONTE="vicine", IN_PARAMETRI=male)[0] == 0:
        errori.append(f"impostazione accettata per sbaglio: {male}")
if secco(IN_FONTE="boh")[0] == 0:
    errori.append("fonte sconosciuta accettata")

# il flusso: si lancia solo a mano, le fonti del menù sono quelle che il passo conosce, la matrice copre ogni scelta
wf = yaml.safe_load(open(WF, encoding="utf-8"))
on = wf.get(True) or wf.get("on")
if set(on) != {"workflow_dispatch"}:
    errori.append(f"il flusso deve partire solo a mano: {list(on)}")
fonti = on["workflow_dispatch"]["inputs"]["fonte"]["options"]
testo = open(SH, encoding="utf-8").read()
for f in fonti:
    if f"  {f})" not in testo:
        errori.append(f"fonte {f} nel menù ma non nel passo")
gruppi = on["workflow_dispatch"]["inputs"]["gruppi"]["options"]
mat = wf["jobs"]["cerca"]["strategy"]["matrix"]["gruppo"]
for g in gruppi:
    if f'"{g}":' not in mat:
        errori.append(f"gruppi={g} senza matrice")

# 22/12/2026: il salvataggio non può più fallire in silenzio (un gruppo perso il 22/12): niente «pull --rebase» del
# lavoro, e se dopo i tentativi non ha salvato il lavoro deve finire in errore
salva = next(p["run"] for p in wf["jobs"]["cerca"]["steps"] if p.get("name") == "Salva")
if "pull -q --rebase" in salva or "::error::" not in salva or not salva.rstrip().endswith("exit 1"):
    errori.append("il passo «Salva» deve salvare sul ramo dei risultati senza rebase e finire in errore se non ci riesce")

print("prova_foto_ricerca: " + ("tutto ok (8 ricerche di prima rifatte uguali, 2 nuove)" if not errori else "ERRORI:\n  " + "\n  ".join(errori)))
sys.exit(1 if errori else 0)
