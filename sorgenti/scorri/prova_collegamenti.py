#!/usr/bin/env python3
"""Prova dei collegamenti di Places verso Dinners e Dishes (13/12/2026; Stefano 18:47 «i collegamenti… devono essere perfetti»).
Nel modello e nella pagina costruita: «Ristoranti» apre il comune nella guida nuova di Dinners (#<comune>-<pv>@lat,lon,nome,
mai le vecchie pagine /citta/ e /provincia/), «Ricette» la provincia su Dishes (#provincia-<pv>), e Places apre anche
l'indirizzo col nome giusto dei 5 comuni storpiati (#chatillon-ao). Con node prova nomeDin e dinnersUrl su nomi difficili.
14/12/2026: i tondi in alto seguono il comune aperto, «Qui anche» ha gli eventi, #comune-pv@punto."""
import json, os, re, shutil, subprocess, sys
QUI = os.path.dirname(os.path.abspath(__file__)); RA = os.path.dirname(os.path.dirname(QUI))
errori = []
def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c: errori.append(cosa)
for nome, f in (("modello", os.path.join(QUI, "modello.html")), ("pagina", os.path.join(RA, "scorri", "index.html"))):
    t = open(f, encoding="utf-8").read()
    i = t.find("function dinnersUrl(c){"); corpo = t[i:t.find("\n", t.find("\n", i) + 1)]
    ok(i > 0 and "/citta/" not in corpo and "/provincia/" not in corpo, f"{nome}: «Ristoranti» non va alle vecchie pagine di Dinners")
    ok("'+dishesUrl(c)+'" in t and "#provincia-" in t, f"{nome}: «Ricette» apre la provincia su Dishes")
    ok("nomeDin(x)===h" in t, f"{nome}: Places apre anche il nome giusto dei comuni storpiati")
    # 14/12/2026 (Stefano: «è determinante l'interscambiabilità»): tondi che seguono il comune, «Eventi», #comune@punto
    ok(all(f'class="tondo" data-g="{g}"' in t for g in "eds") and "function tondiContesto()" in t and "try{tondiContesto()}" in t, f"{nome}: i tondi in alto seguono il comune aperto")
    ok("'+eventsUrl(c)+'" in t, f"{nome}: «Qui anche» ha anche gli eventi della provincia")
    ok("var ch=h.match(/^([a-z0-9-]+-[a-z]{2})@" in t, f"{nome}: Places apre #comune-pv@punto (comune o luoghi entro 10 km)")
node = shutil.which("node")
if node:
    t = open(os.path.join(QUI, "modello.html"), encoding="utf-8").read()
    a = t.find("function nomeDin(c)"); b = t.find("function tuttiLuoghi(", a)
    js = t[a:b] + "\nconsole.log(JSON.stringify([nomeDin({name:'Châtillon',prov:'AO'}),nomeDin({name:\"Reggio Emilia\",prov:'RE'}),nomeDin({name:\"Sant'Agata de' Goti\",prov:'BN'}),dinnersUrl({name:'Bologna',prov:'BO',lat:44.494365,lng:11.3417}),dishesUrl({prov:'BO'}),dinnersUrl(null)]))"
    r = json.loads(subprocess.run([node, "-e", js], capture_output=True, text=True).stdout)
    ok(r[0] == "chatillon-ao" and r[1] == "reggio-nell-emilia-re" and r[2] == "sant-agata-de-goti-bn", "nomeDin: accenti, apostrofi, Reggio Emilia")
    ok(r[3] == "https://achdinners.com/#bologna-bo@44.49437,11.34170,Bologna", "dinnersUrl: comune e punto")
    ok(r[4] == "https://achdishes.com/#provincia-bo" and r[5] == "https://achdinners.com/", "dishesUrl e casi senza comune")
    js2 = t[a:b] + "\nconsole.log(JSON.stringify([eventsUrl({prov:'PZ'}),eventsUrl(null)]))"
    r2 = json.loads(subprocess.run([node, "-e", js2], capture_output=True, text=True).stdout)
    ok(r2 == ["https://achevents.com/?pv=pz", "https://achevents.com/"], "eventsUrl: la provincia su Events (?pv=)")
print("prova_collegamenti:", "riuscita" if not errori else f"{len(errori)} errori"); sys.exit(1 if errori else 0)
