#!/usr/bin/env python3
"""Ritratti disegnati a mano dei luoghi senza foto propria (Stefano 5/12/2026 09:17 «vai con i ritratti disegnati»).

Ogni ritratto è un disegno al tratto del luogo vero, fatto qui a mano (nessuna foto sotto, nessun ricalco: legge
633/1941), nello stesso spazio dei disegni per tipo di Scorri (larghezza 0-360, terreno intorno a y=470, parte
visibile x 40-320, y 185-500). Scorri lo ripassa tre volte col filtro a carboncino, come i disegni per tipo.

Uso: python3 sorgenti/scorri/ritratti_fonte.py   → scrive sorgenti/scorri/ritratti.json
Blocco 1 (5/12/2026): i luoghi senza foto propria delle città più grandi, esclusi murales e architetture moderne
ancora protette dal diritto d'autore.
"""
import json
import math
import pathlib

QUI = pathlib.Path(__file__).resolve().parent


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def P(*parti, op=None):
    d = " ".join(parti)
    return f'<path d="{d}"' + (f' opacity="{op}"' if op else "") + "/>"


def arco(x1, y, x2, h=None):
    """arco a tutto sesto (o ribassato, se h) da x1 a x2 alla quota y"""
    r = (x2 - x1) / 2
    if h is None:
        return f"M{f(x1)} {f(y)}a{f(r)} {f(r)} 0 0 1 {f(2*r)} 0"
    return f"M{f(x1)} {f(y)}a{f(r)} {f(h)} 0 0 1 {f(2*r)} 0"


def finestra(x, y, w, h):
    """finestra centinata: due stipiti e l'arco"""
    return f"M{f(x)} {f(y+h)}V{f(y+w/2)}a{f(w/2)} {f(w/2)} 0 0 1 {f(w)} 0V{f(y+h)}"


def terreno(y=470, op=".6"):
    return P(f"M0 {y}Q90 {y-8} 180 {y}T360 {y}", op=op)


# ---------------------------------------------------------------- 1. Gasometro di Ostiense (Roma)
def gasometro():
    s, cx, rx, ry, top, bot = [], 180, 92, 13, 215, 468
    xs = [cx + rx * math.cos(math.radians(a)) for a in range(180, -1, -30)]
    s.append(P(f"M{f(cx-rx)} {top}a{rx} {ry} 0 0 0 {2*rx} 0a{rx} {ry} 0 0 0 {-2*rx} 0"))
    for x in xs:
        dy = ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))
        s.append(P(f"M{f(x)} {f(top+dy)}V{f(bot+dy)}"))
    anelli = [top + 50 * i for i in range(1, 6)]
    for y in anelli:
        s.append(P(f"M{f(cx-rx)} {y}a{rx} {ry} 0 0 0 {2*rx} 0"))
    # croci di Sant'Andrea nelle campate
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        for j, y in enumerate([top] + anelli[:-1]):
            if (i + j) % 2:
                continue
            da = ry * math.sqrt(max(0, 1 - ((a - cx) / rx) ** 2))
            db = ry * math.sqrt(max(0, 1 - ((b - cx) / rx) ** 2))
            s.append(P(f"M{f(a)} {f(y+da)}L{f(b)} {f(y+50+db)}M{f(b)} {f(y+db)}L{f(a)} {f(y+50+da)}", op=".55"))
    # i gasometri piccoli accanto e il terreno
    s.append(P("M40 470V390h40v80M40 390a20 6 0 0 1 40 0M300 470V410h40v60M300 410a20 6 0 0 1 40 0", op=".55"))
    s.append(terreno(482))
    return "".join(s)


# ---------------------------------------------------------------- 2. Guglia dell'Immacolata (Napoli)
def guglia():
    c, s = 180, []
    s.append(P("M110 470h140M118 456h124M118 470v-14M242 470v-14"))                      # gradini
    s.append(P("M128 456V400h104v56M122 400h116M132 392h96"))                           # basamento
    s.append(P("M140 420h22v22h-22zM198 420h22v22h-22z", op=".6"))                      # lapidi
    s.append(P("M128 400q-14 -18 6 -30M232 400q14 -18 -6 -30"))                         # volute
    s.append(P("M138 392L146 330h68l8 62M140 330h80"))                                  # primo ordine
    s.append(P("M154 380q8 -22 0 -40M206 380q-8 -22 0 -40", op=".6"))                   # statue nelle nicchie
    s.append(P("M150 330L156 280h48l6 50M152 280h56M156 272h48"))                       # secondo ordine
    s.append(P("M146 330q-16 -10 -4 -26M214 330q16 -10 4 -26", op=".7"))                # festoni
    s.append(P("M160 272L165 230h30l5 42M162 230h36"))                                  # terzo ordine
    s.append(P("M170 312a10 8 0 1 0 20 0a10 8 0 1 0 -20 0M172 258h16M174 250h12", op=".6"))
    s.append(P("M167 230L172 205h16l5 25M170 205h20"))                                  # pinnacolo
    s.append(P("M180 205v-12M172 195q8 -18 16 0M176 185a4 4 0 1 0 8 0a4 4 0 1 0 -8 0"))  # la Madonna in cima
    s.append(P("M40 470V330l30-14v154M300 470V320h40v150", op=".45"))                   # piazza: chiesa del Gesù e palazzo
    s.append(P("M48 360h14M48 400h14M310 350h20M310 390h20", op=".4"))
    return "".join(s)


# ---------------------------------------------------------------- 3. Galleria Subalpina (Torino)
def subalpina():
    s, vx, vy = [], 180, 330
    # volta a botte in vetro: archi che si stringono verso il fondo
    for i, (x1, y1, r) in enumerate([(40, 270, 140), (72, 285, 108), (100, 298, 80), (124, 309, 56), (144, 318, 36)]):
        s.append(P(f"M{x1} {y1}a{r} {r*.85:.0f} 0 0 1 {2*r} 0", op=None if i < 3 else ".7"))
    for a in (-60, -30, 0, 30, 60):  # costoloni lungo la volta
        x = 180 + 140 * math.sin(math.radians(a)); y = 270 - 119 * math.cos(math.radians(a))
        s.append(P(f"M{f(x)} {f(y)}L{f(vx + (x-vx)*.26)} {f(vy + (y-vy)*.26)}", op=".6"))
    # le due facciate laterali in fuga
    for lato in (-1, 1):
        x0 = 180 + lato * 140
        s.append(P(f"M{x0} 270V470M{x0} 270L{vx+lato*36} 318V400M{x0} 470L{vx+lato*36} 400"))
        for k, t in enumerate((0.0, .3, .55, .75)):
            xa = x0 + (vx + lato * 36 - x0) * t; ya = 270 + 48 * t; yb = 470 - 70 * t
            xb = x0 + (vx + lato * 36 - x0) * (t + .18)
            h = (yb - ya)
            s.append(P(f"M{f(xa)} {f(ya + h*.42)}L{f(xb)} {f(ya + h*.42 + 8*(1 if lato<0 else 1))}", op=".55"))
            # archi del piano terra (botteghe)
            xm, w = (xa + xb) / 2, abs(xb - xa) * .7
            s.append(P(f"M{f(xm-w/2)} {f(yb)}V{f(yb - h*.32)}a{f(w/2)} {f(w/2)} 0 0 1 {f(w)} 0V{f(yb)}", op=".7"))
            s.append(P(f"M{f(xm-w/3)} {f(ya + h*.15)}v{f(h*.16)}M{f(xm+w/3)} {f(ya + h*.15)}v{f(h*.16)}", op=".5"))
    s.append(P("M40 470h280M100 470L170 400M260 470L190 400", op=".5"))   # pavimento
    s.append(P("M180 300v18M172 318h16M176 318v8a4 4 0 0 0 8 0v-8", op=".7"))  # lampadario
    return "".join(s)


# ---------------------------------------------------------------- 4. Mura e forti del Peralto (Genova)
def forti():
    s = []
    s.append(P("M0 470Q70 440 120 380T200 290T250 262T320 280T360 300"))            # il crinale
    # il forte in cima: cinta bastionata con le punte, la caserma e la torretta
    s.append(P("M176 270L190 232h120l14 38"))
    s.append(P("M190 232l-12 -10M310 232l12 -10M178 222h144", op=".7"))
    s.append(P("M204 232V196h92v36M200 196h100"))
    s.append(P("M214 226v-16M232 226v-16M250 226v-16M268 226v-16M286 226v-16", op=".6"))
    s.append(P("M236 196v-20h28v20M232 176h36M240 176v-8M250 176v-8M260 176v-8"))
    s.append(P("M196 262h120", op=".5"))
    # la cinta che scende lungo il crinale, doppia linea con la merlatura
    pts = [(184, 272), (162, 300), (142, 328), (120, 358), (96, 388), (68, 418), (36, 446)]
    s.append(P("M" + " L".join(f"{x} {y}" for x, y in pts)))
    s.append(P("M" + " L".join(f"{x} {y-12}" for x, y in pts)))
    s.append(P(" ".join(f"M{x} {y-12}v-6" for x, y in pts[1:]), op=".7"))
    s.append(P("M112 352v-36h22v28M108 316h30M114 316v-6M124 316v-6M134 316v-6"))     # torre di guardia
    s.append(P("M330 290v-22h20v26M326 268h28", op=".5"))                              # un altro forte lontano
    s.append(P("M10 500Q120 470 240 490T360 480", op=".4"))
    s.append(P("M60 466v-20M60 432l-10 16h20zM250 470v-24M250 432l-11 16h22z", op=".5"))  # alberi
    return '<g transform="translate(0 28)">' + "".join(s) + "</g>"


# ---------------------------------------------------------------- 5. Duomo di Verona
def duomo_verona():
    s = []
    s.append(P("M70 470V290L160 238l90 52v180"))                                   # facciata a capanna
    s.append(P("M70 300l90 -52 90 52", op=".6"))
    s.append(P("M80 290v-6M240 290v-6", op=".6"))
    for x in range(84, 240, 26):                                                  # archetti pensili
        if not 128 < x < 182:
            s.append(P(f"M{x} 320a6 6 0 0 1 12 0", op=".6"))
    # protiro a due piani su colonne
    s.append(P("M126 470V390M194 470V390M120 390h80M126 390a34 34 0 0 1 68 0"))
    s.append(P("M126 470l-8 -10h16zM194 470l-8 -10h16z", op=".7"))                # i grifi che reggono le colonne
    s.append(P("M130 356h60M130 356V330h60v26M130 330l30 -16 30 16"))
    s.append(P("M138 356v-20M182 356v-20M142 336a18 14 0 0 1 36 0", op=".7"))
    s.append(P("M142 470V420a18 18 0 0 1 36 0v50", op=".7"))                       # portale
    s.append(P(finestra(88, 380, 18, 40), op=".6"))
    s.append(P(finestra(214, 380, 18, 40), op=".6"))
    s.append(P(finestra(152, 270, 16, 26), op=".7"))
    # campanile del Sanmicheli, a destra
    s.append(P("M262 470V200h46v270M258 200h54M262 260h46M262 330h46M262 400h46"))
    s.append(P(finestra(274, 214, 10, 34) + " " + finestra(290, 214, 10, 34)))
    s.append(P(finestra(278, 280, 14, 36), op=".6"))
    s.append(P("M262 200l23 -18 23 18", op=".5"))
    s.append(terreno())
    return "".join(s)


# ---------------------------------------------------------------- 6. Mura veneziane di Padova: Porta Portello
def porta_portello():
    s = []
    s.append(P("M0 360h80M280 360h80M0 360v20M360 360v20", op=".6"))               # la cinta
    s.append(P("M80 440V330h200v110M74 330h212M80 316h200v14"))                   # corpo della porta
    s.append(P("M150 440V380a30 30 0 0 1 60 0v60"))                               # fornice centrale
    s.append(P("M94 440V350M116 440V350M244 440V350M266 440V350"))               # colonne binate
    s.append(P("M94 350h22M244 350h22M90 440h30M240 440h30", op=".7"))
    s.append(P("M126 410h16v-34h-16zM218 410h16v-34h-16z", op=".6"))              # nicchie
    s.append(P("M130 316v-14h100v14M150 302v-30h60v30"))                          # attico e torretta
    s.append(P("M180 287a10 10 0 1 0 .1 0M180 280v7l5 3", op=".8"))               # orologio
    s.append(P("M146 272h68M154 272l26 -24 26 24M180 248v-12"))                  # lanterna e cupolino
    s.append(P("M174 236h12", op=".7"))
    # il canale Piovego davanti, con gli scalini dell'antico porto
    s.append(P("M0 452h360"))
    s.append(P("M90 452v-6h180v6M100 446v-6h160v6", op=".6"))
    s.append(P("M20 478q30 -8 60 0t60 0 60 0 60 0 60 0M40 500q30 -8 60 0t60 0 60 0 60 0", op=".5"))
    return "".join(s)


# ---------------------------------------------------------------- 7. Basilica del Santo (Cittadella antoniana, Padova)
def santo():
    s = []
    s.append(P("M70 470V340l110 -46 110 46v130"))                                 # facciata a capanna
    s.append(P("M70 380h220", op=".6"))
    for x in range(88, 280, 34):                                                  # loggetta
        s.append(P(f"M{x} 380v-16a8 8 0 0 1 16 0v16", op=".7"))
    for x in (90, 150, 210):                                                      # portali
        s.append(P(f"M{x+6} 470v-44a24 24 0 0 1 48 0v44", op=".7" if x != 150 else None))
    s.append(P("M180 324a12 12 0 1 0 .1 0", op=".7"))                             # rosone
    # dietro la facciata: la cupola conica al centro e una cupola a calotta su tamburo per lato
    s.append(P("M160 286V262M200 286V262M156 262h48M160 262l20 -62 20 62M180 200v-14"))
    for x0 in (88, 238):
        g1 = 340 - 46 * (x0 - 70) / 110 if x0 < 180 else 340 - 46 * (290 - x0) / 110
        g2 = 340 - 46 * (x0 + 34 - 70) / 110 if x0 < 180 else 340 - 46 * (290 - x0 - 34) / 110
        s.append(P(f"M{x0} {g1:.0f}V300M{x0+34} {g2:.0f}V300M{x0-3} 300h40M{x0} 300a17 20 0 0 1 34 0M{x0+17} 280v-10"))
    # i due campanili a minareto
    s.append(P("M44 470V252h16v218M44 252l8 -40 8 40M52 212v-8"))
    s.append(P("M300 470V252h16v218M300 252l8 -40 8 40M308 212v-8"))
    s.append(P("M40 300h24M40 252h24M296 300h24M296 252h24", op=".6"))
    s.append(terreno())
    return "".join(s)


# ---------------------------------------------------------------- 8. Campanile pendente di San Michele degli Scalzi (Pisa)
def scalzi():
    s, a = [], -5  # pende di circa 5 gradi
    t = []
    t.append(P("M150 470V220h60v250M146 220h68M150 260h60M150 320h60M150 380h60"))
    t.append(P(finestra(162, 228, 14, 26) + " " + finestra(184, 228, 14, 26)))
    t.append(P(finestra(170, 280, 20, 30), op=".7"))
    t.append(P("M158 346h44M158 404h44", op=".5"))
    for x in range(154, 208, 12):
        t.append(P(f"M{x} 226a6 4 0 0 1 12 0", op=".5"))
    s.append(f'<g transform="rotate({a} 180 470)">' + "".join(t) + "</g>")
    # la chiesa accanto
    s.append(P("M220 470V360l50 -26 50 26v110M240 470v-40a10 10 0 0 1 20 0v40M270 350a8 8 0 1 0 .1 0", op=".7"))
    s.append(P("M40 470V390l40 -20 40 20v80", op=".45"))
    s.append(terreno())
    return "".join(s)


# ---------------------------------------------------------------- 9. Chiese zebrate di Pistoia (San Giovanni Fuorcivitas)
def zebrate():
    s = []
    s.append(P("M40 470V250h280v220M36 250h288"))
    for i, y in enumerate(range(262, 470, 12)):                                   # fasce bianche e verdi
        if i % 2 == 0:
            s.append(P(f"M40 {y}h280M40 {y+6}h280", op=".35"))
    for y, n, h in ((470, 9, 70), (370, 11, 46), (300, 13, 34)):                  # tre ordini di archetti ciechi
        w = 280 / n
        for k in range(n):
            x = 40 + k * w
            s.append(P(f"M{f(x+3)} {y}V{f(y-h+w/2)}a{f(w/2-3)} {f(w/2-3)} 0 0 1 {f(w-6)} 0V{y}", op=".8" if y == 470 else ".6"))
    s.append(P("M150 470v-58a30 30 0 0 1 60 0v58"))                               # portale
    s.append(P("M146 412h68", op=".6"))
    s.append(P("M0 470h360", op=".6"))
    return "".join(s)


# ---------------------------------------------------------------- 10. Tomba di Virgilio (Napoli, Posillipo)
def virgilio():
    s = []
    s.append(P("M0 300Q60 260 120 280T240 250T360 270"))                          # la collina di tufo
    s.append(P("M0 330q50 20 90 6M260 290q50 16 100 4", op=".5"))
    s.append(P("M120 470V350h120v120M114 350h132"))                               # il colombario
    s.append(P("M130 350a50 30 0 0 1 100 0", op=".8"))
    s.append(P("M160 470v-60a20 20 0 0 1 40 0v60"))                               # ingresso
    s.append(P("M136 380h16v14h-16zM208 380h16v14h-16z", op=".6"))                # nicchie
    s.append(P("M126 440h20M214 440h20", op=".5"))
    # i lecci e un pino sopra la tomba
    s.append(P("M90 300v-40M64 262q26 -40 52 0q-26 14 -52 0"))
    s.append(P("M262 270v-60M226 212q36 -30 72 0q-36 16 -72 0"))
    s.append(P("M150 330q20 -26 44 -8q14 -18 32 0", op=".6"))
    s.append(P("M60 470l40 -60M300 470l-30 -80", op=".5"))                        # il sentiero
    s.append(P("M0 470h360", op=".6"))
    return "".join(s)


# ---------------------------------------------------------------- 11. Colonne di Santa Maria del Buon Consiglio (Bari)
def colonne_bari():
    s = []
    s.append(P("M30 470h300M40 470v-16h280v16"))                                  # piano di scavo
    for x, h in ((80, 140), (130, 190), (180, 170), (230, 120), (280, 60)):
        top = 454 - h
        s.append(P(f"M{x-9} 454V{top}M{x+9} 454V{top}M{x-14} 454h28M{x-14} {top}h28"))
        if h > 100:
            s.append(P(f"M{x-12} {top}l-4 -10h32l-4 10", op=".7"))                # capitelli
    s.append(P("M60 440h40M200 446h50", op=".5"))                                 # resti dei muri
    s.append(P("M250 300l34 -22 34 22v154M266 300v-30h14v30M300 330h10v20h-10z", op=".45"))  # la città vecchia dietro
    s.append(P("M20 330v124M20 330h36v124", op=".4"))
    return "".join(s)


# ---------------------------------------------------------------- 12. Camminamento sulle mura di Pisa
def mura_pisa():
    s = []
    # la Torre pendente e la cupola del Duomo dietro le mura
    t = ["M226 330V214h32v116", "M222 214h40M226 238h32M226 262h32M226 286h32M226 310h32", "M234 214v-14h16v14"]
    s.append(f'<g transform="rotate(4 242 330)">' + P(*t) + P("M230 226v8M238 226v8M246 226v8M254 226v8", op=".6") + "</g>")
    s.append(P("M110 330V300h70v30M104 300h82M120 300a25 22 0 0 1 50 0M145 278v-10", op=".7"))
    # le mura in fuga, con i merli e il camminamento in quota
    s.append(P("M0 470L300 352M0 410L300 330"))
    for k in range(0, 300, 30):                                                   # merli verso l'esterno
        y = 410 - 80 * k / 300
        s.append(P(f"M{k} {y:.0f}v-{16 - 6*k/300:.0f}h{14 - 5*k/300:.0f}v{16 - 6*k/300:.0f}", op=".8"))
    s.append(P("M300 352V330M300 330h30v40h-30", op=".7"))                        # torre angolare
    s.append(P("M0 500L320 372", op=".7"))                                         # il parapetto interno
    s.append(P("M70 480v-26M66 454a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M150 448v-20M147 428a3 3 0 1 0 6 0a3 3 0 1 0 -6 0", op=".7"))  # chi passeggia
    s.append(P("M20 380q30 -40 60 -10M320 300q20 -26 40 -4", op=".5"))           # alberi oltre le mura
    return "".join(s)

RITRATTI = {
    "roma-rm--gasometro-e-street-art-di-ostiense": (gasometro, "il gasometro di ferro dell'Ostiense"),
    "napoli-na--le-tre-guglie-di-napoli": (guglia, "la Guglia dell'Immacolata in piazza del Gesù Nuovo"),
    "torino-to--gallerie-subalpina-san-federico-e-umbert": (subalpina, "la volta di vetro della Galleria Subalpina"),
    "genova-ge--mura-e-forti-parco-del-peralto-e-righi": (forti, "le mura e un forte sul crinale del Peralto"),
    "verona-vr--complesso-del-duomo": (duomo_verona, "la facciata del Duomo col protiro e il campanile"),
    "padova-pd--mura-veneziane": (porta_portello, "Porta Portello sul canale, nelle mura veneziane"),
    "padova-pd--cittadella-antoniana": (santo, "la Basilica del Santo con le cupole e i campanili"),
    "pisa-pi--le-altre-torri-pendenti-san-michele-degl": (scalzi, "il campanile pendente di San Michele degli Scalzi"),
    "pistoia-pt--le-chiese-zebrate-san-francesco-san-bart": (zebrate, "il fianco a fasce di San Giovanni Fuorcivitas"),
    "napoli-na--parco-delle-tombe-di-virgilio-e-leopardi": (virgilio, "il colombario detto tomba di Virgilio"),
    "bari-ba--colonne-di-santa-maria-del-buon-consigli": (colonne_bari, "le colonne superstiti della chiesa"),
    "pisa-pi--camminamento-sulle-mura": (mura_pisa, "il camminamento sulle mura, con la Torre e il Duomo"),
}


def main():
    out = {k: {"d": fn(), "cosa": cosa, "blocco": 1} for k, (fn, cosa) in RITRATTI.items()}
    (QUI / "ritratti.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"ritratti.json: {len(out)} ritratti")


if __name__ == "__main__":
    main()
