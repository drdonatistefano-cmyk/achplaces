#!/usr/bin/env python3
"""2/1/2027 (Stefano 14:05 e 14:11: «le mie foto per i luoghi che necessitano»): porta nella guida le foto fatte da Stefano, tenute in sorgenti/foto/mie/<luogo>.webp.
Prendono il posto di qualunque altra foto del luogo. Il credito è la guida, mai il suo nome. Solo luoghi, nessuna persona riconoscibile; il punto della foto si controlla prima.
Scrive f/<luogo>.webp (168), g/<luogo>.webp (500), foto.<impronta>.json e il manifest; poi va lanciato sorgenti/foto_split.py. Si può rilanciare.  Uso: python3 sorgenti/foto/mie.py"""
import glob, hashlib, json, os, sys
from PIL import Image
CRED = ("Ach's Places", "foto della guida", "https://achplaces.com/")


def voce(p, im):
    return [p.split("--")[0].rsplit("-", 1)[-1] if "--" in p else "bo", *CRED, "#%02x%02x%02x" % im.resize((1, 1), Image.BOX).getpixel((0, 0))]


def main():
    m = json.load(open("manifest.json")); F = json.load(open(m["foto"])); n = 0; os.makedirs("g", exist_ok=True)
    for f in sorted(glob.glob("sorgenti/foto/mie/*.webp")):
        p = os.path.basename(f)[:-5]; im = Image.open(f).convert("RGB"); v = voce(p, im)
        if F.get(p) == v and os.path.exists(f"g/{p}.webp") and os.path.exists(f"f/{p}.webp"): continue
        l = min(im.size); x, y = (im.width - l) // 2, (im.height - l) // 2
        im.crop((x, y, x + l, y + l)).resize((168, 168), Image.LANCZOS).save(f"f/{p}.webp", "WEBP", quality=76, method=6)
        g = im.copy(); g.thumbnail((500, 1200), Image.LANCZOS); g.save(f"g/{p}.webp", "WEBP", quality=82, method=6); F[p] = v; n += 1
    b = json.dumps(dict(sorted(F.items())), ensure_ascii=False, separators=(",", ":")).encode(); nome = f"foto.{hashlib.sha256(b).hexdigest()[:10]}.json"
    if nome != m["foto"]:
        open(nome, "wb").write(b); os.remove(m["foto"]); m["foto"] = nome; json.dump(m, open("manifest.json", "w"), ensure_ascii=False)
    print("foto di Stefano messe:", n)


if __name__ == "__main__": main()
