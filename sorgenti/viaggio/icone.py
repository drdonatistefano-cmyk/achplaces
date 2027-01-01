#!/usr/bin/env python3
"""Le iconcine dei temi di «Mescola» (Stefano 29/12/2026 15:01): una per voce, tutte della stessa famiglia (riquadro 24, solo linea, stesso tratto).
L: = Lucide (licenza ISC, libera), le altre disegnate da noi. Scrive viaggio/imposta/icone.js.
uso: python3 sorgenti/viaggio/icone.py /percorso/lucide-static/icons"""
import json, os, re, sys
LU = sys.argv[1]; IMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "viaggio", "imposta")
T = "M3 20.5h18"
I = {
 # storia
 "etruschi": "M2.500 20.500h19M4.500 20.500a7.500 8 0 0 1 15 0M9.800 20.500V16h4.400v4.500M9 16h6M12 12.500v-3M12 9.500c-1.600 0-2.200-1-2.200-2.300C9.800 5.500 12 3 12 3s2.200 2.500 2.200 4.200c0 1.300-.6 2.300-2.200 2.300z",
 "romani": "M3 20.500V8.500C3 6 7 4.500 12 4.500c2.500 0 4.500.4 6 1V9h3v11.500zM3 12.500h18M6.500 20.500v-3a1.600 1.600 0 0 1 3.200 0v3M14.300 20.500v-3a1.600 1.600 0 0 1 3.200 0v3M7 9.800V8.500M11 9.500V8M15 9.500V8.200",
 "greci": "L:landmark",
 "nuraghi": "M2.500 20.500h19M5.500 20.500 7.800 6h8.400l2.300 14.500M10 20.500V17a2 2 0 0 1 4 0v3.500M7.100 10.300h9.800M6.400 14.800h11.200M10.500 6v4.300M14 10.300v4.500M9.500 10.300v4.500",
 "bizantini": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v10M7 12h10M10.500 7h3M10.500 17h3M7 10.500v3M17 10.500v3",
 "longobardi": "L:crown",
 "normanni": "M5.500 19V11C5.500 7 8.500 4 12 3c3.500 1 6.500 4 6.500 8v8l-3.500 2v-6.500l2-1.500v-2h-4V16h-2v-5H7v2l2 1.500V21z",
 "templari": "M12 21.500c-5-2-8-5-8-10V5c3 0 5.700-1 8-2.500C14.300 4 17 5 20 5v6.500c0 5-3 8-8 10zM12 6.500v11M7.500 11h9",
 "medici": "M12 21.500c-5-2-8-5-8-10V5c3 0 5.700-1 8-2.500C14.300 4 17 5 20 5v6.500c0 5-3 8-8 10zM12 6.600a1.100 1.100 0 1 0 .01 0zM8.200 8.800a1.100 1.100 0 1 0 .01 0zM15.800 8.800a1.100 1.100 0 1 0 .01 0zM8.800 12.800a1.100 1.100 0 1 0 .01 0zM15.200 12.800a1.100 1.100 0 1 0 .01 0zM12 15.500a1.100 1.100 0 1 0 .01 0z",
 "guerra": "M4.500 15v-1.500a7.500 7.500 0 0 1 15 0V15M2.500 15h19c-.4 1.800-1.700 2.800-3.500 2.800H6c-1.800 0-3.100-1-3.500-2.800zM8 6.900C9.500 5.500 10.500 4 12 4s2.500 1.500 4 2.900M8.500 17.800c.5 2 1.800 3 3.500 3s3-1 3.500-3",
 "ebrei": "M12 5v15.500M8 20.500h8M4 6v2.500a8 8 0 0 0 16 0V6M8 6v2.500a4 4 0 0 0 8 0V6M4 3v.01M8 3v.01M12 2.500v.01M16 3v.01M20 3v.01",
 "industria": "L:pickaxe",
 "scavi": "L:shovel",
 "preistoria": "M2 20.500h20M3.500 9.500 5.500 6h12.800l2.200 2.200-1.500 2.300H5zM6.200 10.500 5.500 20.500h4l.5-10M14.500 10.500l.5 10h3.800l-1-10",
 "medioevo": "L:swords",
 "risorgimento": "M5 21.500V3M5 4h15.500v10H5M10.200 4v10M15.300 4v10",
 "resistenza": "L:flame",
 # arte
 "affreschi": "L:paintbrush",
 "romanico": "M3 20.500h18M4.500 20.500V11a7.500 7.500 0 0 1 15 0v9.500M8.500 20.500V11a3.500 3.500 0 0 1 7 0v9.500M4.500 12h4M15.500 12h4M12 3.500v4",
 "gotico": "M3 21h18M4.500 21V12.500C4.500 8 8 5 12 2.500c4 2.500 7.500 5.500 7.500 10V21M8 21v-8c0-2.800 1.900-4.800 4-6.300 2.100 1.500 4 3.500 4 6.300v8M12 12v9M8 15.500c0-1.800 1-2.800 2-3.500 1 .7 2 1.700 2 3.500 0-1.800 1-2.800 2-3.500 1 .7 2 1.700 2 3.500",
 "liberty": "M12 21.500V11M12 11c-3 0-5-1.800-5-4.500V3.500L9.500 5.500 12 2.500l2.500 3L17 3.500v3c0 2.700-2 4.500-5 4.500zM12 20c-5 0-7.500-2.500-7.500-7 4.500 0 7.500 2.500 7.500 7zM12 20c5 0 7.500-2.500 7.500-7-4.500 0-7.500 2.500-7.500 7z",
 "musica": "S:<g transform='translate(-2.700 0)'><path d='M12 2v13.500M10.200 3.300h3.600M10.200 5.500h3.600M9.800 9c-1.900 0-3 1.200-2.700 2.700.2 1 .9 1.300.9 2.200S6 15.600 6 17.800C6 20.200 8.600 21.800 12 21.800s6-1.600 6-4c0-2.200-2-3-2-3.900s.7-1.200.9-2.200c.3-1.500-.8-2.700-2.700-2.700-.9 0-1.400.5-2.200.5S10.700 9 9.800 9zM10 18.500h4M9.200 14.500v1.700M14.800 14.500v1.700'/></g><path d='M20.300 2v20M20.300 4.500l1.700 1.500v11.500l-1.700 1.500'/>",
 "scrittori": "L:feather",
 "rinascimento": "M4 21h16M5.500 21v-4.500h13V21M6 16.500c0-5 2.500-8 6-9.500 3.500 1.500 6 4.500 6 9.500M12 7v9.500M9 16.500c0-4 1.200-7 3-9.500 1.800 2.500 3 5.500 3 9.500M10.700 7V4.800h2.600V7M12 4.800V2.500",
 "barocco": "M20.500 3.500H12C7 3.500 3.500 7 3.500 11.700c0 4 3 7 6.900 7 3.500 0 6-2.500 6-5.700 0-2.800-2-4.900-4.700-4.900-2.300 0-4 1.700-4 3.800 0 1.800 1.300 3.100 3 3.100 1.300 0 2.200-.9 2.200-2.100M16.400 13c0 4 1.600 6.500 4.100 7.500H12",
 "antica": "L:amphora", "moderna": "L:shapes",
 "case": "M3 11 12 3.500 21 11M5 9.500v11h14v-11M8.500 12h7v5.500h-7zM8.500 16l2.200-2 1.800 1.500 1.200-1 1.800 1.500",
 "teatri": "L:drama", "scienza": "L:microscope",
 # sacro
 "abbazie": "M2.500 20.500h19M3.500 20.500V11h17v9.500M2.500 11 12 6l9.500 5M12 6V2.500M10.700 3.700h2.600M5.800 20.500v-4a1.500 1.500 0 0 1 3 0v4M10.500 20.500v-4a1.500 1.500 0 0 1 3 0v4M15.200 20.500v-4a1.500 1.500 0 0 1 3 0v4",
 "pievi": "L:church",
 "cappelle": "M4 20.500h16M6 20.500V12l6-5 6 5v8.500M12 7V2.500M10.300 4.200h3.400M10 20.500v-4a2 2 0 0 1 4 0v4M12 11.500v.01",
 "eremi": "M2 20.500h20M3 20.500 8 9l3.500 4M10.500 20.500v-6.500l4.500-3.500 4.500 3.500v6.500M15 10.500v-4M13.600 8h2.800M13.700 20.500V17.500h2.600v3",
 "santuari": "M12 21c-4.800-3-8-6-8-9.300A3.900 3.900 0 0 1 7.900 7.700c1.700 0 3.200.9 4.100 2.400.9-1.500 2.400-2.400 4.100-2.400a3.900 3.900 0 0 1 3.900 4c0 3.300-3.200 6.300-8 9.300zM12 10V2.500M10.300 4.500h3.400",
 "cattedrali": "M2.500 20.500h19M4 20.500V8l2.500-4L9 8v12.500M15 20.500V8l2.500-4L20 8v12.500M9 11l3-2.500 3 2.500M10.300 20.500v-3a1.700 1.700 0 0 1 3.400 0v3M12 12.200a1 1 0 1 0 .01 0zM6.500 11v2M17.500 11v2",
 "rupestre": "M2.500 20.500c.5-3 1-6 2.500-9C6.500 8 9 4.500 12.500 4.500c4 0 5.500 4 6.500 7.500.8 3 2 5.500 2.500 8.500zM8.500 20.500V15a3.500 3.500 0 0 1 7 0v5.500M12 14v4M10.500 15.500h3",
 "francigena": "L:footprints",
 # borghi
 "borghi": "M2 20.500h20M3.500 20.500v-8L7 9l3.500 3.500v8M10.500 20.500V7.500L13.500 4l3 3.500v13M16.500 12h4v8.500M7 14.500v2M13.500 10v2M13.500 15v2",
 "castelli": "L:castle",
 "torri": "M5.500 20.500h13M7.500 20.500 8.200 9.500h7.600l.7 11M6.500 9.500V4h2.700v2.200h1.500V4h2.600v2.200h1.500V4h2.700v5.500zM12 12.500V15",
 "palazzi": "M3 20.500h18M4.500 20.500V7.500h15v13M3 7.500 4.500 4.500h15L21 7.500zM8 10.500v2M12 10.500v2M16 10.500v2M10.300 20.500v-3a1.700 1.700 0 0 1 3.400 0v3M7.500 16v1.500M16.500 16v1.500",
 "abbandonati": "M2 20.500h20M4 20.500V11.500L8.500 7.500l2 1.700-1 2.800 2.500 1.500 1.500 2.500 2-1 1.500-3 3 1.500v7M7.500 13.500V16M11 20.500c0-2-1.200-3-2.500-3.200M16.500 5.500l1-1.200 1 1.200 1.200-1.200",
 "angoli": "L:key-round",
 "mulini": "M2 9.500h20M3.500 9.500V17M20.500 9.500V17M3.500 17H6a6 6 0 0 1 12 0h2.500M8 9.500V7M12 9.500V7M16 9.500V7M6.500 7h11M3 20.500c1.500 0 1.500-.8 3-.8s1.500.8 3 .8 1.500-.8 3-.8 1.500.8 3 .8 1.500-.8 3-.8 1.500.8 3 .8",
 "leggende": "L:ghost", "unesco": "L:globe",
 # natura
 "mare": "L:waves", "laghi": "L:sailboat",
 "cascate": "M3 4h18M7 4v10.500M10.300 4v8M13.700 4v11M17 4v9M3 19c1.500 0 1.500 1 3 1s1.500-1 3-1 1.500 1 3 1 1.500-1 3-1 1.500 1 3 1 1.500-1 3-1M8.500 17v.01M12 16v.01M15.500 17v.01",
 "isole": "L:tree-palm",
 "fari": "M6 20.500h12M8.800 20.500l1.200-11h4l1.200 11M9 9.500h6M10.200 9.500v-3h3.600v3M9.700 6.500 12 4l2.300 2.500zM9.400 15h5.200M3.500 5.500l3 .8M3.500 10l3-.8M20.500 5.500l-3 .8M20.500 10l-3-.8",
 "panorami": "L:binoculars", "montagna": "L:mountain-snow", "parchi": "L:trees",
 "grotte": "M2.500 20.500h19M3.500 20.500V13C3.500 7.500 7 3.500 12 3.500s8.500 4 8.500 9.500v7.500M7 7l1.300 5L9.800 5M11 3.600l1.300 7 1.500-6.800M15.300 5l1.200 5.500L18 7.500M9.500 20.500l1.700-4.500 1.700 4.500",
 "terme": "M3 13.500h18c0 4-3.500 7-9 7s-9-3-9-7zM8 10.500c-1.500-1.500 1.500-3 0-5M12 10.500c-1.500-2 1.500-4.500 0-7M16 10.500c-1.500-1.500 1.500-3 0-5M7 17c1.300.6 1.300-.4 2.600-.4s1.300 1 2.400 1 1.200-1 2.400-1 1.300 1 2.600.4",
 "giardini": "L:flower-2",
 # a tavola
 "sapori": "L:grape", "mercati": "L:shopping-basket", "stelle": "L:chef-hat", "trattorie": "L:utensils", "pizzerie": "L:pizza",
 # eventi
 "mostre": "M4 9.500h16v11H4zM7.500 9.500 12 4l4.500 5.500M12 3.500v.01M6.500 17.500l3.500-3.500 2.800 2.500 1.700-1.500 3 2.500",
 "spettacoli": "L:theater",
 "visite": "L:map-pinned",
}
# le scelte (Stefano 30/12/2026 11:10: «voglio le iconcine stilose, eleganti dappertutto»): ampiezza del viaggio, ritmo, come ci si muove, guide dei ristoranti.
# Le guide hanno un'icona generica (stella, calice, posate…), mai il loro marchio. Le stesse vanno nel modulo della schermata del viaggio (V.ICO in base.js)
C = {
 "lcomune": "L:church", "lcitta": "S:<circle cx='12' cy='12' r='2.600'/><circle cx='12' cy='12' r='9.200' stroke-dasharray='3.600 3.625'/>",
 "lzona": "M2.500 20h19M2.500 16.500C5 9.500 10 9.500 13.500 16.500M10.800 12.300C13.500 6 19 6.500 21.500 14.500M6.300 3.300a2.300 2.300 0 1 0 .01 0z", "lregione": "L:map",
 "rcalmo": "L:coffee", "rgiusto": "L:scale", "rpieno": "L:zap", "mp": "L:footprints", "ma": "L:car",
 "gdmichelin": "L:star", "gdslowfood": "L:wine", "gdgambero": "L:utensils-crossed", "gdespresso": "L:chef-hat", "gdtop50": "L:pizza", "gdgolosario": "L:shopping-basket", "gdaltre": "L:ellipsis",
 "fgra": "L:tag", "ftem": "L:sparkle", "fs": I["spettacoli"], "fm": I["mostre"], "fv": I["visite"],
 "zproposta": "L:undo-2", "zanello": "L:repeat", "zriepilogo": "L:clipboard-list", "zguida": "L:book-open-text", "zavanti": "L:chevron-right", "zpiatti": "L:soup", "zmenogiorno": "L:trash-2",
 "luoghi": "L:map-pin-plus-inside", "cuore": "L:heart", "fatto": "L:check", "vupranzo": "L:sandwich", "vucena": "L:concierge-bell", "vuvisite": "L:users-round", "vusera": "L:moon-star", "nave": "L:ship",
 "lungbreve": "L:file-text", "lungcompleta": "L:book-open",
 "pref": "L:sliders-horizontal", "elenco": "L:layout-list", "scorri": "L:gallery-vertical-end", "meglio": "L:sparkles", "strada": "L:route", "italia": "S:<path fill='currentColor' stroke-width='.5' d='M3.1 5.5L3.7 6.2L3.5 6.7L3.7 7.2L4.6 7.6L4.5 8.2L5.3 7.9L6.3 6.9L8.3 7.7L8.9 9.2L8.9 9.9L9.6 10.3L9.8 10.9L10.6 11.1L12.7 13.3L13.8 13.3L14.2 14.2L14.7 14.2L14.6 14.6L15.3 14.5L15.5 15.3L16.0 15.7L16.6 15.7L17.4 18.0L16.9 18.5L17.0 18.8L16.6 19.3L16.7 19.9L17.2 19.9L18.0 18.9L18.0 18.2L18.7 18.0L18.9 17.7L18.8 17.0L17.9 16.2L18.5 14.8L18.8 14.7L19.4 15.2L19.9 15.2L20.2 15.9L20.7 16.1L20.9 15.5L20.1 14.5L17.1 12.8L17.0 12.6L17.4 12.1L17.2 11.9L15.9 11.9L15.3 11.6L14.2 10.5L13.6 8.6L11.7 7.3L11.5 6.3L12.0 5.8L11.6 5.5L11.7 4.9L12.9 4.3L14.0 4.4L13.6 4.0L13.6 3.3L13.3 3.1L13.7 2.7L11.8 2.3L11.4 1.5L9.9 1.8L9.6 2.2L8.9 2.0L8.2 2.9L7.6 3.1L7.4 2.7L7.1 2.7L7.1 3.1L6.6 3.6L6.1 3.4L5.7 2.8L4.9 3.8L3.4 4.0L3.9 5.0zM11.8 20.2L12.1 20.7L12.9 20.8L13.8 21.5L14.6 21.7L14.9 22.2L15.7 22.5L16.1 21.8L15.8 20.8L16.6 19.2L13.8 19.8L13.1 19.3L12.5 19.7L12.2 19.4zM5.4 14.3L5.9 15.2L5.8 17.8L6.4 18.0L7.0 17.3L7.4 17.6L7.8 15.6L7.6 15.2L7.9 14.7L7.5 13.5L6.9 13.3L6.0 14.1L5.5 13.8z'/>",
}
def dentro(v):
    if v.startswith("S:"): return v[2:].replace("'", '"')
    if not v.startswith("L:"): return f'<path d="{v}"/>'
    s = open(os.path.join(LU, v[2:] + ".svg")).read(); s = re.sub(r"<!--.*?-->", "", s, flags=re.S); s = re.search(r"<svg.*?>(.*)</svg>", s, re.S)[1]
    return re.sub(r"\s*/>", "/>", re.sub(r">\s+<", "><", re.sub(r"\s+", " ", s))).strip()
voci = [v[1] for v in json.load(open(os.path.join(IMP, "indice.json")))["voci"]]
manca = [v for v in voci if v not in I]; assert not manca, manca
O = {v: dentro(I[v]) for v in voci}; assert len(set(O.values())) == len(O), "due temi con la stessa icona"
S = {k: dentro(v) for k, v in C.items()}; assert len(set(S.values())) == len(S), "due scelte con la stessa icona"
B = os.path.join(IMP, "..", "base.js"); s = open(B, encoding="utf-8").read(); m = re.search(r"V\.ICO=(\{.*?\});\n", s, re.S); d = json.loads(m[1])
d.update({k: v for k, v in S.items() if re.match(r"r[cgp]|m[pa]$|nave$|gd|lung|f|z", k)}); open(B, "w", encoding="utf-8").write(s[:m.start(1)] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[m.end(1):])
open(os.path.join(IMP, "icone.js"), "w").write("/* Le iconcine dei temi: generate da sorgenti/viaggio/icone.py. In parte Lucide (lucide.dev, licenza ISC, (c) Lucide Icons and Contributors; alcune da Feather, licenza MIT, (c) Cole Bemis), le altre disegnate per Ach's Guides */\nvar ICOVOCI=" + json.dumps(O, ensure_ascii=False, separators=(",", ":")) + ";\nvar ICOSCELTE=" + json.dumps(S, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(len(O), "icone,", os.path.getsize(os.path.join(IMP, "icone.js")) // 1024, "KB")
