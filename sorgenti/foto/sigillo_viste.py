"""31/12/2026 (Stefano 17:09): sostituisce il vecchio cerchietto bianco col sigillo nelle viste dall'alto già pubblicate (g/). Rilanciabile: tocca solo chi ha
ancora il cerchietto. uso: python3 sorgenti/foto/sigillo_viste.py [--conta]"""
import json, math, os, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import integra_aeree as I


def anello(im):
    x, y = im.width // 2, im.height // 2
    return sum(min(im.getpixel((round(x + 10.7 * math.cos(t * .5236)), round(y + 10.7 * math.sin(t * .5236))))) > 200 for t in range(12)) >= 9


def una(p):
    im = Image.open(p).convert("RGB")
    if not anello(im): return 0
    if "--conta" not in sys.argv: I.sigillo(im).save(p, "WEBP", quality=78, method=6)
    return 1


if __name__ == "__main__":
    F = json.load(open(json.load(open("manifest.json"))["foto"])); L = [f"g/{k}.webp" for k, v in F.items() if I.aerea(v) and "la zona" not in v[1] and os.path.exists(f"g/{k}.webp")]
    with Pool() as P: print("viste", len(L), "col vecchio cerchietto:", sum(P.imap_unordered(una, L, 40)))
