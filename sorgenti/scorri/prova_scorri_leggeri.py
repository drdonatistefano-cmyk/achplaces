#!/usr/bin/env python3
"""Prova dei file leggeri di Scorri (7/12/2026, Stefano «Velocizza il sito»; costruisci.py, fotoDaA in modello.html).

Controlla che:
1. scorri/index.html dica i file leggeri dei dati del manifest e che esistano, chiesti dopo le prime foto (niente preload);
2. i dati leggeri siano i dati della guida, uguali salvo i link agli uffici turistici (tf), che Scorri non usa;
3. le foto compatte, lette con le funzioni della pagina (COLONNE, DECODIFICA, fotoDaA), ridiano fotom esattamente;
4. con un'impronta sbagliata fotoDaA dia null (la pagina torna allora a fotom);
5. Scorri non usi mai tf (se un giorno lo usasse, i dati leggeri non andrebbero più bene).
Uso: python3 sorgenti/scorri/prova_scorri_leggeri.py   (dalla cartella di achplaces; serve node)
"""
import json
import pathlib
import re
import subprocess
import sys

RADICE = pathlib.Path(__file__).resolve().parent.parent.parent
ok = tot = 0


def prova(nome, vero, nota=""):
    global ok, tot
    tot += 1
    ok += bool(vero)
    if not vero:
        print("FALLITA:", nome, nota)


pagina = (RADICE / "scorri" / "index.html").read_text(encoding="utf-8")
man = json.loads((RADICE / "manifest.json").read_text(encoding="utf-8"))
m = re.search(r"var LEGGERI=(\{[^;]*\});", pagina)
prova("la pagina dice i file leggeri", m)
if not m:
    print(f"prova file leggeri Scorri: {ok} su {tot} riuscite")
    sys.exit(1)
L = json.loads(m.group(1))
prova("i file leggeri sono per i dati del manifest", L["d"] == man["dati"], "(rilanciare sorgenti/scorri/costruisci.py)")
for k in ("s", "f"):
    prova(f"{L[k]} esiste", (RADICE / "scorri" / L[k]).exists())
    prova(f"{L[k]} non toglie banda alle prime foto (niente preload, si chiede dopo: 29/12/2026)", f'crossorigin href="{L[k]}"' not in pagina and "then(primeFoto).then(carica)" in pagina)
prova("non si anticipano più dati e fotom interi", f'href="../{man["dati"]}"' not in pagina and f'href="../{man["fotom"]}"' not in pagina)

a = json.loads((RADICE / man["dati"]).read_text(encoding="utf-8"))
b = json.loads((RADICE / "scorri" / L["s"]).read_text(encoding="utf-8"))
xa, xb = a["k"].pop("x"), b["k"].pop("x")
prova("dati leggeri: tutto uguale fuori dagli extra", a == b)
prova("dati leggeri: extra uguali senza tf (e senza «borgo: no»)", set(xb) <= set(xa) and all({k: v for k, v in xa[i].items() if k != "tf" and not (k == "borgo" and not v)} == xb.get(i, {}) for i in xa))
prova("Scorri non usa tf", not re.search(r"(\.|\[\s*[\"']|[\"'])tf\b", pagina))

JS = r"""
const fs=require('fs');const [pag,dati,foto,fotom]=process.argv.slice(1);const t=fs.readFileSync(pag,'utf8');
function prendi(inizio){const a=t.indexOf(inizio);if(a<0)throw new Error(inizio);let i=t.indexOf('{',a),d=0;
  for(;i<t.length;i++){if(t[i]=='{')d++;else if(t[i]=='}'){d--;if(!d)break}}return t.slice(a,i+1)}
const f=new Function([prendi('function DECODIFICA(D)'),prendi('function COLONNE(D)'),prendi('function*fotoPassi(D,A)'),prendi('function fotoDaA(D,A)')].join('\n')+';return {DECODIFICA,COLONNE,fotoDaA}')();
const D=JSON.parse(fs.readFileSync(dati));const A=JSON.parse(fs.readFileSync(foto));const M=JSON.parse(fs.readFileSync(fotom));
f.COLONNE(D);f.DECODIFICA(D);const F=f.fotoDaA(D,A);let diff=-1;
if(F){diff=Object.keys(F).length===Object.keys(M).length?0:1;for(const k in M)if(F[k]!==M[k])diff++}
A.h=(A.h^1)>>>0;console.log(JSON.stringify({diff,voci:F?Object.keys(F).length:0,sbagliata:f.fotoDaA(D,A)}));
"""
r = subprocess.run(["node", "-e", JS, str(RADICE / "scorri" / "index.html"), str(RADICE / "scorri" / L["s"]),
                    str(RADICE / "scorri" / L["f"]), str(RADICE / man["fotom"])], capture_output=True, text=True)
try:
    res = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    res = {}
    print(r.stderr[-800:])
prova("foto compatte: ridanno fotom esattamente", res.get("diff") == 0, f"({res})")
prova("foto compatte: impronta sbagliata → si torna a fotom", "sbagliata" in res and res["sbagliata"] is None)
print(f"prova file leggeri Scorri: {ok} su {tot} riuscite")
sys.exit(0 if ok == tot else 1)
