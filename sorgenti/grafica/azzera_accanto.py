#!/usr/bin/env python3
"""«Azzera i filtri» accanto all'aggregatore, a sinistra, in evidenza (Stefano 29/11/2026 12:43, foto dell'iPad:
«Porta azzera filtri accanto all'aggregatore di luoghi e mettilo evidenziando, meglio sulla sinistra»).

Prima: nella riga fissa in alto «Azzera i filtri» (#su) stava a destra del numero dei luoghi e l'aggregatore (#aggpm,
«− Luoghi +») andava a capo da solo (iPad in verticale e telefono). Ora, quando c'è un filtro attivo:
  - telefono e iPad in verticale (fino a 959 px): seconda riga = [Azzera i filtri][− Luoghi +], Azzera a sinistra;
  - iPad orizzontale e PC (da 960 px): tutto su una riga, a destra: [Azzera i filtri][− Luoghi +].
Azzera è un pulsante verde pieno (#2f7a5c, testo bianco, numero dei filtri in un tondo bianco).
Solo CSS (blocco <!--AZZERA-AGG-->…<!--/AZZERA-AGG--> prima di </head> in sorgenti/template.html e index.html);
si può rilanciare quante volte si vuole:  python3 sorgenti/grafica/azzera_accanto.py [--prova]
"""
import os, re, sys

RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGINE = [os.path.join(RAD, "sorgenti", "template.html"), os.path.join(RAD, "index.html")]
C = "html body .status.conta"
H = f"{C}:has(#su:not([hidden]))"
CSS = (
    # ordine: numero e «Dati verificati», poi Azzera, poi l'aggregatore
    f"{C}>#count,{C}>#verified{{order:1}}{C}>#su{{order:3}}{C}>#aggpm{{order:4}}"
    # Azzera in evidenza
    f"{C}>#su:not([hidden]){{display:inline-flex!important;align-items:center;gap:7px;height:40px;margin:0!important;padding:0 14px!important;"
    "border-radius:13px!important;border:1px solid #2f7a5c!important;background:#2f7a5c!important;color:#fff!important;"
    "font:700 14.5px/1 var(--sans,system-ui)!important;box-shadow:0 2px 10px rgba(47,122,92,.35)!important;flex:none}"
    f"{C}>#su:not([hidden]):hover{{background:#256449!important;border-color:#256449!important}}"
    f"{C}>#su .n{{background:#fff!important;color:#2f7a5c!important;font-weight:800}}"
    # con un filtro attivo, Azzera e aggregatore stanno vicini (Azzera a sinistra)
    f"{H}>#aggpm{{margin:0 0 0 8px!important}}"
    "@media (max-width:959px){"
    f"{H}{{flex-wrap:wrap!important}}{H}::before{{content:\"\";order:2;flex:0 0 100%;height:8px}}"
    f"{H}>#aggpm{{flex:1 1 auto!important;width:auto!important;max-width:420px;min-width:0}}"
    f"{H}>#su:not([hidden]){{margin-left:auto!important}}}}"
    "@media (max-width:759px){"
    f"{H}>#su:not([hidden]){{margin-left:0!important;height:40px;padding:0 11px!important;font-size:13.5px!important}}"
    f"{H}>#aggpm{{max-width:none}}}}"
    "@media (min-width:960px){"
    f"{H}>#su:not([hidden]){{margin-left:auto!important}}}}"
)
BLOCCO = f'<!--AZZERA-AGG--><style id="azagg-css">{CSS}</style><!--/AZZERA-AGG-->'


def applica(p, prova):
    t = open(p, encoding="utf-8").read()
    if "<!--AZZERA-AGG-->" in t:
        nuovo = re.sub(r"<!--AZZERA-AGG-->.*?<!--/AZZERA-AGG-->", lambda m: BLOCCO, t, count=1, flags=re.S)
    else:
        if t.count("</head>") != 1:
            raise SystemExit(f"FERMO: {os.path.relpath(p, RAD)} ha {t.count('</head>')} </head>")
        nuovo = t.replace("</head>", BLOCCO + "</head>", 1)
    cambia = nuovo != t
    if cambia and not prova:
        open(p, "w", encoding="utf-8").write(nuovo)
    print(f"{os.path.relpath(p, RAD)}: {'cambiato' if cambia else 'già a posto'}{' (prova)' if prova else ''}")


if __name__ == "__main__":
    for p in PAGINE:
        applica(p, "--prova" in sys.argv)
