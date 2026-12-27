#!/usr/bin/env python3
"""Punti dei luoghi che cadono fuori dal loro comune (10/12/2026, Stefano 15:34-15:46: «quei puntini» a Marzaglia e
Villanova «entro 3 km»; «correggi tutto quello che c'è da correggere in tutti i siti»).

Ogni punto di sorgenti/data/coord-luoghi.json si confronta col confine ISTAT del suo comune (openpolis/geojson-italy,
CC BY 4.0, gratis). Se sta fuori di oltre 1 km, il punto è sbagliato (di solito un luogo omonimo trovato altrove: il Parco
Reale di Caserta a Napoli, la spiaggia di Noli a Cogoleto): va in sorgenti/data/coord-fuori-comune.json e costruisci.py
non lo mette nella mappa. Il luogo torna sul centro del suo comune finché un giro di ricerca non trova il punto giusto.
Il file dei punti non si tocca: l'elenco degli scartati si rifà ogni volta che cambiano i punti (porta la firma del file dei
punti: sorgenti/prova_punti_fuori_comune.py avvisa se è vecchio).

uso: python3 sorgenti/punti_fuori_comune.py [CARTELLA_geojson] [--se-serve]
  (serve shapely; la cartella è geojson-italy/geojson. Se manca, i confini si scaricano da soli in ~/.cache/confini.)
  --se-serve: se l'elenco ha già la firma del file dei punti di adesso non fa niente (un secondo, senza shapely).
21/12/2026 (Stefano «va risolto alla radice e fatto in modo che non accada più»): il 20/12 il file dei punti era cambiato
senza rifare l'elenco e la prova notturna è caduta. Ora lo rifà da solo il flusso .github/workflows/punti-fuori-comune.yml
a ogni push che tocca coord-luoghi.json, e i due flussi che scrivono i punti (cerca-mappa, overture-luoghi) lo chiamano
prima di salvare.
"""
import hashlib, json, pathlib, re, sys, unicodedata, urllib.request

R = pathlib.Path(__file__).resolve().parents[1]
ARG = [a for a in sys.argv[1:] if not a.startswith("--")]
SE_SERVE = "--se-serve" in sys.argv
URL_CONFINI = "https://raw.githubusercontent.com/openpolis/geojson-italy/master/geojson/limits_IT_municipalities.geojson"
SOGLIA_KM = 1.0
PUNTI = R / "sorgenti" / "data" / "coord-luoghi.json"
OUT = R / "sorgenti" / "data" / "coord-fuori-comune.json"
VERIFICATI = R / "sorgenti" / "data" / "coord-fuori-verificati.json"


def firma_punti():
    return hashlib.sha1(PUNTI.read_bytes() + (VERIFICATI.read_bytes() if VERIFICATI.exists() else b"")).hexdigest()[:12]


def aggiornato():
    """True se l'elenco degli scartati è già fatto sul file dei punti di adesso."""
    try:
        return json.loads(OUT.read_text()).get("firma_coord_luoghi") == firma_punti()
    except (OSError, ValueError):   # elenco assente o rotto: va rifatto
        return False


def cartella_confini():
    if ARG:
        return pathlib.Path(ARG[0])
    for c in (pathlib.Path("/home/claude/confini/src/geojson"), pathlib.Path.home() / ".cache" / "confini"):
        if (c / "limits_IT_municipalities.geojson").exists():
            return c
    c = pathlib.Path.home() / ".cache" / "confini"
    c.mkdir(parents=True, exist_ok=True)
    print("scarico i confini dei comuni (openpolis, CC BY 4.0)…")
    try:
        urllib.request.urlretrieve(URL_CONFINI, c / "limits_IT_municipalities.geojson")
    except OSError:   # nelle chat la rete apre solo GitHub: copia leggera con git
        import shutil, subprocess
        g = c / "git"
        shutil.rmtree(g, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse",
                        "https://github.com/openpolis/geojson-italy", str(g)], check=True)
        subprocess.run(["git", "-C", str(g), "sparse-checkout", "set", "--no-cone",
                        "geojson/limits_IT_municipalities.geojson"], check=True)
        shutil.copy(g / "geojson" / "limits_IT_municipalities.geojson", c / "limits_IT_municipalities.geojson")
    return c


def aggiorna_se_serve():
    """22/12/2026 (Stefano «fatto in modo che non si verifichi più»): chi costruisce la mappa (sorgenti/scorri/costruisci.py)
    chiama questo prima di leggere l'elenco. Il 21/12 il lavoro delle foto aveva aggiunto 31 punti e la mappa era stata rifatta
    con l'elenco vecchio: 2 punti scartati sono finiti in mappa. -> True se l'elenco è aggiornato (anche dopo averlo rifatto)."""
    if aggiornato():
        return True
    try:
        import shapely  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shapely"], capture_output=True)
    try:
        main()
    except Exception as e:   # muto no: lo dice chi chiama (costruisci.py) con un avviso a tutto schermo
        print(f"elenco dei punti fuori comune NON rifatto: {e}")
    return aggiornato()
ALIAS = {"reggio-emilia": "reggionellemilia", "ch-tillon": "chatillon"}   # slug della guida -> nome ISTAT


def norm(s):
    s = s.split("/")[0]
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def main():
    from importlib import invalidate_caches
    invalidate_caches()
    if SE_SERVE and aggiornato():
        print("elenco dei punti fuori comune già aggiornato (firma " + firma_punti() + ")")
        return
    from shapely.geometry import shape, Point
    from shapely.strtree import STRtree
    SRC = cartella_confini()
    F = json.loads((SRC / "limits_IT_municipalities.geojson").read_text())["features"]
    per_slug, tutti, nomi = {}, [], []
    for f in F:
        p = f["properties"]; g = shape(f["geometry"])
        per_slug.setdefault((norm(p["name"]), p["prov_acr"].lower()), []).append(g)
        per_slug.setdefault((norm(p["name"]), None), []).append(g)   # province cambiate (Sardegna): basta il nome
        tutti.append(g); nomi.append(f'{p["name"]} ({p["prov_acr"]})')
    albero = STRtree(tutti)
    punti = json.loads(PUNTI.read_text())
    # 27/12/2026: laghi, parchi, monti e siti che stanno davvero oltre il confine (il lago di Bolsena, Tuscolo): riconosciuti uno
    # a uno per nome; vale solo finché il punto resta quello controllato
    verificati = json.loads(VERIFICATI.read_text()) if VERIFICATI.exists() else {}
    fuori, ignoti = {}, 0
    for k, v in punti.items():
        slug = k.split("--", 1)[0]; pv = slug[-2:]
        n = ALIAS.get(slug[:-3], norm(slug[:-3]))   # lo slug del comune è «nome-pv»: «sant-agata-bolognese-bo»
        gs = per_slug.get((n, pv)) or per_slug.get((n, None))
        if not gs:
            ignoti += 1; continue
        pt = Point(v[1], v[0])
        d = min(g.distance(pt) for g in gs) * 111
        if d <= SOGLIA_KM or verificati.get(k, [None])[:2] == v[:2]:
            continue
        dove = next((nomi[i] for i in albero.query(pt) if tutti[i].contains(pt)), "mare o fuori Italia")
        fuori[k] = [round(d, 1), dove]
    firma = firma_punti()
    OUT.write_text(json.dumps({"firma_coord_luoghi": firma, "soglia_km": SOGLIA_KM, "punti": dict(sorted(fuori.items()))},
                              ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"punti {len(punti)}: fuori dal comune di oltre {SOGLIA_KM:g} km {len(fuori)}; comune non riconosciuto {ignoti}")


if __name__ == "__main__":
    main()
