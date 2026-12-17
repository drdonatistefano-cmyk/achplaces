#!/usr/bin/env python3
"""Mappa «come Events» per Dinners e Places (Stefano 30/11/2026: prototipo chiesto alle 11:42, riordinato alle 11:57,
pubblicato alle 15:11 dopo il «Pubblica» delle 13:53).

La pagina della mappa resta quella di sempre (filtri, elenco, schede, aggregatore, «La mia guida»); cambia il disegno:
al posto dell'Italia disegnata a mano c'è la carta di OpenStreetMap con Leaflet e i numeri che si aprono ingrandendo
(lib/mappa/sopra.js), e sul telefono la videata di Events: tasti veloci in cima, barra in basso, filtri dal basso.

Uso:  python3 mappa_carta.py PAGINA.html dinners|places [CARTELLA_DEL_SITO]
  - PAGINA.html: mappa.html (Dinners) o filtri.html (Places), già costruita; si corregge sul posto
  - CARTELLA_DEL_SITO: dove copiare lib/mappa (Leaflet, markercluster, sopra.js); senza, la cartella della pagina
Si può rilanciare: una pagina già fatta resta uguale. Se la pagina è cambiata e un punto d'aggancio non c'è più, NON la
tocca e lo scrive (la mappa resta la vecchia, il sito non si rompe); la prova prove_mappa_carta.py lo fa vedere subito.
Copia gemella: achplaces/sorgenti/mappa_carta.py (stesso testo; prova prove_mappa_carta.py).
"""
import os
import shutil
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
CARTA = os.path.join(QUI, 'carta')          # nel privato; in achplaces la cartella lib/mappa del sito stesso
FILE_LIB = ('leaflet.css', 'leaflet.js', 'MarkerCluster.css', 'leaflet.markercluster.js', 'sopra.js',
            'LICENSE-leaflet.txt', 'LICENSE-markercluster.txt')
SEGNO = '<script src="lib/mappa/sopra.js"></script>'

GUIDE = {
    'dinners': dict(colore='#8a6d1f', cfg='''{titolo:"Ach's Dinners",altoTel:200,unita:["locale","locali"],colori:["#e0262e","#f08a24","#3f9a5a","#5b67d6"],
 seg:[{l:"Tutti",on:S=>!S.sch&&!S.mia,fai:(S,clic)=>{if(S.mia)clic('[data-mia]');if(S.sch)clic('[data-sch="'+S.sch+'"]');}},
      {l:"🍷 Ristoranti",on:S=>S.sch==='r'&&!S.mia,fai:(S,clic)=>{if(S.mia)clic('[data-mia]');if(S.sch!=='r')clic('[data-sch="r"]');}},
      {l:"🍕 Pizzerie",on:S=>S.sch==='p'&&!S.mia,fai:(S,clic)=>{if(S.mia)clic('[data-mia]');if(S.sch!=='p')clic('[data-sch="p"]');}},
      {l:"♥ La mia guida",on:S=>!!S.mia,fai:(S,clic)=>clic('[data-mia]')}]}'''),
    'places': dict(colore='#2f7a5c', cfg='''{titolo:"Ach's Places",altoTel:200,unita:["luogo","luoghi"],colori:["#e0743f","#c9a46a","#5b67d6","#a96fd6","#3f9a5a","#2fb3a6"],
 seg:[{l:"Tutto",on:S=>!S.cats.size,fai:(S,clic,cambia)=>{S.cats.clear();S.subs.clear();cambia();}}].concat(
  [["🏺 Archeologia",0],["🏛️ Monumenti",1],["⛪ Sacro",2],["🖼️ Musei",3],["🌳 Natura",4],["🧀 Tradizioni",5]].map(([l,g])=>({l,
   on:S=>S.cats.size===1&&S.cats.has(g),fai:(S,clic,cambia)=>{S.cats.clear();S.subs.clear();S.cats.add(g);cambia();}})))}'''),
}

CSS = r'''/* mappa come Events (30/11/2026): carta vera (Leaflet + OpenStreetMap) al posto dell'Italia disegnata */
#lmap{position:absolute;inset:0;z-index:0;background:#e8e2d6}
/* la vecchia mappa non si vede mai, nemmeno nell'attimo prima che arrivi la carta (Stefano 30/11 12:44) */
#layer,#tema,#temi,#hint{display:none!important}
#map{background:#e8e2d6}
html.sopra #map{cursor:auto}
#sopra{position:absolute;left:50%;transform:translateX(-50%);top:calc(90px + env(safe-area-inset-top));z-index:5;display:flex;flex-direction:column;align-items:center;gap:7px;padding:8px 10px;border-radius:18px;max-width:calc(100% - 28px)}
#sopra .st{font-size:13px;color:var(--mut)}#sopra .st b{color:var(--ink)}
#sopra .ss{display:flex;gap:6px;overflow-x:auto;max-width:100%;scrollbar-width:none}#sopra .ss::-webkit-scrollbar{display:none}
#sopra .ss button{flex:none;border:1px solid var(--ln);background:var(--chip);color:var(--ink);border-radius:999px;padding:7px 13px;font:600 13px/1 Inter,system-ui,sans-serif;cursor:pointer}
#sopra .ss button.on{background:var(--ac,COLORE);border-color:var(--ac,COLORE);color:#fff}
#sopra .sv{font-size:12.5px;line-height:1.35;color:var(--ink);background:var(--chip);border-radius:12px;padding:7px 10px;max-width:360px}#sopra .sv a{color:var(--ac,COLORE);font-weight:700}
.mpin{background:none;border:0}
.mpin span{display:grid;place-items:center;min-width:16px;height:16px;padding:0;border-radius:999px;background:var(--pc);color:#1d160f;font:700 12px/1 system-ui,sans-serif;border:2px solid #fff;box-shadow:0 2px 8px -2px rgba(0,0,0,.5);transform:translate(-50%,-50%);width:max-content}
.mpin span:not(:empty){min-width:26px;height:26px;padding:0 6px}
.mpin.comune span{border-style:dashed}
.mpin.borgo span{background:#e8b923;border:3px solid #7a4b00;min-width:22px;height:22px;box-shadow:0 0 0 3px rgba(232,185,35,.35),0 2px 8px -2px rgba(0,0,0,.5)}
.mpin.borgo span:empty::after{content:'\1F3D8';font-size:12px;line-height:1}
.mgru{background:none;border:0}
.mgru span{display:grid;place-items:center;min-width:34px;height:34px;padding:0 8px;border-radius:999px;background:var(--ac,COLORE);color:#fff;font:700 13px/1 system-ui,sans-serif;border:3px solid rgba(255,255,255,.85);box-shadow:0 3px 12px -3px rgba(0,0,0,.5);transform:translate(-50%,-50%);width:max-content}
.mpop{display:flex;flex-direction:column;gap:2px;min-width:200px}
.mpop .mpt{font:700 14px/1.3 Inter,system-ui,sans-serif;margin-bottom:4px}.mpop .mpt i{font-weight:400;color:#6f655a}
.mpop button{all:unset;cursor:pointer;padding:7px 2px;border-top:1px solid #eee5d6;font:500 14px/1.3 Inter,system-ui,sans-serif;color:#231d18}
.mpop button:hover{color:var(--ac,COLORE)}.mpop .mpa{font-weight:700;color:var(--ac,COLORE)}
@media (max-width:759px){#sopra{left:10px;right:10px;transform:none;max-width:none;align-items:stretch;padding:7px 8px}#sopra .st{padding-left:4px}}
@media (max-width:759px){
 html.sopra #sopra{top:calc(10px + env(safe-area-inset-top))!important}
 html.sopra #top{left:10px!important;right:10px!important;justify-content:center}
 html.sopra #crumb{flex:0 1 auto!important;max-width:100%!important}
 html.sopra #crumb .cap{display:none}
 html.sopra #zoom{bottom:auto!important}
 #sbar{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(16px + env(safe-area-inset-bottom));z-index:5;display:flex;gap:8px;align-items:center;pointer-events:auto;max-width:calc(100% - 20px)}
 #sbar>*{position:static!important;transform:none!important;margin:0!important;flex:none;white-space:nowrap}
 #sbar #lbtn .lg2,#sbar #ltxt{display:none}
 #sbar #lbtn{padding-left:13px;padding-right:13px}
}
'''

CAMBI = [   # (vecchio, nuovo): ognuno deve esserci una volta sola
    ("function vai(cx,cy,k,dur=560){", "function vai(cx,cy,k,dur=560){if(window.LVAI){LVAI(cx,cy,k);return;}"),
    ("function zoomAt(f,sx,sy){", "function zoomAt(f,sx,sy){if(window.LZOOM){LZOOM(f);return;}"),
    ("function completo(){clearTimeout(timer);", "function completo(){clearTimeout(timer);if(window.LSEGNA)setTimeout(LSEGNA,0);"),
    ("window.__mappa={gr:()=>GR,S,veloce,completo,tema,TEMI};",
     "window.__mappa={gr:()=>GR,S,veloce,completo,tema,TEMI,P,C,passa,conti,apri,cambia,dim:()=>({W,H,base}),pd:typeof pd!=='undefined'?pd:null};"),
    ("La mappa è disegnata qui, senza servizi di terzi.",
     "Carta: © OpenStreetMap (il telefono la scarica dai suoi server); la posizione resta sul telefono."),
]


def trasforma(t, guida):
    """la pagina nuova, oppure (None, motivo) se un punto d'aggancio manca"""
    if SEGNO in t:
        return t, 'già fatta'
    for vecchio, _ in CAMBI:
        if t.count(vecchio) != 1:
            return None, f'punto d\'aggancio trovato {t.count(vecchio)} volte: {vecchio[:60]}'
    if t.count('</body>') < 1:
        return None, 'manca </body>'
    for vecchio, nuovo in CAMBI:
        t = t.replace(vecchio, nuovo)
    g = GUIDE[guida]
    testa = ('<link rel="stylesheet" href="lib/mappa/leaflet.css"><link rel="stylesheet" href="lib/mappa/MarkerCluster.css">\n'
             '<style id="sopra-css">' + CSS.replace('COLORE', g['colore']) + '</style>\n'
             '<script>window.SOPRA=' + g['cfg'] + '</script>\n'
             '<script src="lib/mappa/leaflet.js"></script><script src="lib/mappa/leaflet.markercluster.js"></script>' + SEGNO + '\n')
    i = t.rindex('</body>')
    return t[:i] + testa + t[i:], 'fatta'


def copia_lib(sito, fonte=None):
    fonte = fonte or CARTA
    dest = os.path.join(sito, 'lib', 'mappa')
    if os.path.abspath(fonte) == os.path.abspath(dest):
        return
    os.makedirs(dest, exist_ok=True)
    for f in FILE_LIB:
        shutil.copyfile(os.path.join(fonte, f), os.path.join(dest, f))


def main(argv):
    if len(argv) < 2 or argv[1] not in GUIDE:
        print(__doc__)
        return 2
    pagina, guida = argv[0], argv[1]
    sito = argv[2] if len(argv) > 2 else os.path.dirname(os.path.abspath(pagina))
    t = open(pagina, encoding='utf-8').read()
    nuova, esito = trasforma(t, guida)
    if nuova is None:
        print(f'mappa_carta: ATTENZIONE, {pagina} lasciata com\'era ({esito}): resta la mappa disegnata')
        return 0
    if nuova != t:
        open(pagina, 'w', encoding='utf-8').write(nuova)
    if os.path.isdir(CARTA):
        copia_lib(sito)
    print(f'mappa_carta: {pagina} {esito}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
