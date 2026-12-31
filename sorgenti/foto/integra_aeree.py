#!/usr/bin/env python3
"""27/12/2026 (Stefano 18:19: «gestisci tutte le foto in modo da averle tutte»): porta nella guida le foto dall'alto fatte da
actions_aeree.py (ortofoto AGEA, CC BY 4.0), SOLO per i luoghi che non hanno una foto propria. Una foto vera trovata più tardi
prende il suo posto: gli altri programmi trattano questa come «da sostituire» (colore corto, vedi aerea()).
Al centro il sigillo di Ach's Places: il luogo è lì; senza sigillo se il punto è solo della via, della località o del paese («la zona»). Scrive f/<luogo>.webp (168), g/<luogo>.webp (500), foto.<impronta>.json e il manifest;
poi va lanciato sorgenti/foto_split.py. Si può rilanciare: le già messe non cambiano.
Uso: python3 sorgenti/foto/integra_aeree.py CARTELLA [--scarta ELENCO.json] [--rifai ELENCO.json]   CARTELLA: info.json e f/<luogo>.webp"""
import hashlib, json, os, sys
from PIL import Image
PAGINA = "https://geoportale.agea.gov.it/legal-notes"


def aerea(v):
    """una voce di foto.json che è una vista dall'alto"""
    return bool(v) and len(v) == 5 and len(v[4] or "") == 4


def colore(im):
    r, g, b = im.resize((1, 1), Image.BOX).getpixel((0, 0)); return "#%x%x%x" % (r // 17, g // 17, b // 17)


def sigillo(im):
    """il luogo è qui: il sigillo di Ach's Places al centro (Stefano 31/12/2026 17:09, al posto del cerchietto bianco). sigillo.png: 420 punti, il disco ne occupa 300"""
    q = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sigillo.png")).convert("RGBA").resize((LATO, LATO), Image.LANCZOS)
    r = im.convert("RGBA"); r.alpha_composite(q, ((im.width - LATO) // 2, (im.height - LATO) // 2)); return r.convert("RGB")


LATO = 62       # il disco è 44 punti: copre per intero il vecchio cerchietto (30)


def main(a):
    D = a[0]; info = json.load(open(D + "/info.json")); via = set(json.load(open(a[a.index("--scarta") + 1]))) if "--scarta" in a else set()
    rifai = set(json.load(open(a[a.index("--rifai") + 1]))) if "--rifai" in a else set()     # 31/12/2026: il punto si è spostato, la vista di prima mostra un altro posto
    m = json.load(open("manifest.json")); F = json.load(open(m["foto"])); n = 0
    for p, x in sorted(info.items()):
        v = F.get(p); src = f"{D}/f/{p}.webp"
        if p in via or (v and len(v) < 7 and not (p in rifai and aerea(v))) or not os.path.exists(src): continue
        im = Image.open(src).convert("RGB"); os.makedirs("g", exist_ok=True)
        q = im.crop(((im.width - im.height) // 2, 0, (im.width + im.height) // 2, im.height)).resize((168, 168), Image.LANCZOS)
        q.save(f"f/{p}.webp", "WEBP", quality=72, method=6); (im if x.get("zona") else sigillo(im)).save(f"g/{p}.webp", "WEBP", quality=70, method=6)
        F[p] = [p.split("--")[0].rsplit("-", 1)[-1], f"AGEA, volo {x['anno']} (ritaglio{', la zona' if x.get('zona') else ''})", "CC BY 4.0", PAGINA, colore(im)]; n += 1
    b = json.dumps(dict(sorted(F.items())), ensure_ascii=False, separators=(",", ":")).encode(); nome = f"foto.{hashlib.sha256(b).hexdigest()[:10]}.json"
    if nome != m["foto"]:
        open(nome, "wb").write(b); os.remove(m["foto"]); m["foto"] = nome; json.dump(m, open("manifest.json", "w"), ensure_ascii=False)
    print("foto dall'alto messe:", n)


if __name__ == "__main__":
    main(sys.argv[1:])
