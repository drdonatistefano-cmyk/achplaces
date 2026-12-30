#!/usr/bin/env python3
"""27/12/2026 (Stefano 18:19: «gestisci tutte le foto in modo da averle tutte»): foto dall'alto del luogo, ritagliata dalle
ortofoto nazionali AGEA (voli 2022-2024). Licenza CC BY 4.0 scritta nelle schede ufficiali del repertorio nazionale
(geodati.gov.it, agea:OI:ORTOIMMAGINI:m004-m006, 25/9/2026): uso libero citando AGEA e dicendo che è un ritaglio.
Dove il punto è solo della via, della località o del paese la coda dice «zona» e la scheda lo scrive.
Uso: python3 sorgenti/foto/actions_aeree.py CODA.json CARTELLA [--parte K/M]   CODA: [{p, n, xy, m}] (m = metri di larghezza)
Uscita: CARTELLA/<p>.webp e CARTELLA/info-K.json {p: {anno, m, z, zona}}. Già fatte: saltate."""
import io, json, math, re, sys, time, urllib.request
from pathlib import Path
from PIL import Image
BASE = "https://geoportale.agea.gov.it/image/rest/services/AgEA/Ortofoto_AgEA_%d/ImageServer/WMTS/tile/1.0.0/AgEA_Ortofoto_AgEA_%d/default/default028mm/%d/%d/%d"
ANNI, L, A, PAUSA = (2024, 2023, 2022), 500, 334, .1


EDIFICIO = r"^(ex |antic[ao] |piccol[ao] )?(chies|muse|palazz|teatr|casa|villa|pieve|oratorio|cappella|basilica|cattedrale|duomo|convento|monastero|torre|mulino|ponte|fontan|raccolta|collezione|pinacoteca|galleria|biblioteca|loggia|masseria|piazza|monumento|sinagoga|battistero|centro (di|studi|visit)|ecomuseo|antiquarium)"
AMPIO = r"sentier|cammin|\b(lago|laghi|monte|parco (naz|reg|nat)|riserva|valle|vallone|bosco|boschi|foresta|isola|oasi|gol[ae]|altopiano|ciclabile|ciclovia|via verde|anello|colli|fiume|cima|alpegg)"
MEDIO = r"\b(borgo|centro storico|frazione|villaggio|spiagg|parco|castell|area archeologica|necropoli|mura|terme|porto|diga|cascat|abbazia|santuario|cala|quartiere|rocca|fortezza)"


def metri(n):
    """Quanto terreno si vede: 230 m per un edificio, 420 per un borgo o un castello, 1.200 per monti, laghi e sentieri."""
    n = n.lower()
    return 230 if re.search(EDIFICIO, n) else 1200 if re.search(AMPIO, n) else 420 if re.search(MEDIO, n) else 230


def pixel(la, lo, z):
    n = 256 * 2 ** z; s = math.sin(math.radians(la))
    return (lo + 180) / 360 * n, (.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def zoom(la, m):
    """Il livello più vicino che dà almeno 500 punti veri sulla larghezza m, mai oltre il 18 (massimo del servizio)."""
    return max(10, min(18, math.ceil(math.log2(500 / m * 156543.034 * math.cos(math.radians(la))))))


def tessera(anno, z, x, y):
    for k in range(3):
        try:
            r = urllib.request.Request(BASE % (anno, anno, z, y, x), headers={"User-Agent": "achplaces.com (foto dall'alto, CC BY 4.0 AGEA)"})
            with urllib.request.urlopen(r, timeout=40) as f: b = f.read()
            time.sleep(PAUSA); return Image.open(io.BytesIO(b)).convert("RGBA")
        except urllib.error.HTTPError as e:
            if e.code in (404, 400): return None
            time.sleep(4 * (k + 1))
        except Exception:  # noqa: BLE001
            time.sleep(4 * (k + 1))  # muto: si riprova, dopo tre volte la tessera manca e il luogo si conta fra i mancati
    return None


def ritaglio(la, lo, m):
    z = zoom(la, m); mpp = 156543.034 * math.cos(math.radians(la)) / 2 ** z; w, h = m / mpp, m / mpp * A / L
    cx, cy = pixel(la, lo, z); x0, y0 = cx - w / 2, cy - h / 2
    tt = [(i, j) for i in range(int(x0 // 256), int((x0 + w) // 256) + 1) for j in range(int(y0 // 256), int((y0 + h) // 256) + 1)]
    for anno in ANNI:
        q = Image.new("RGBA", (round(w), round(h)), (0, 0, 0, 0)); ok = True
        for i, j in sorted(tt, key=lambda t: abs(t[0] * 256 + 128 - cx) + abs(t[1] * 256 + 128 - cy)):
            t = tessera(anno, z, i, j)
            if t is None: ok = False; break
            q.paste(t, (round(i * 256 - x0), round(j * 256 - y0)))
        if ok and q.getchannel("A").getextrema()[0] == 255:
            return q.convert("RGB").resize((L, A), Image.LANCZOS), anno, z
    return None, 0, z


def main(a):
    S = json.loads(Path(a[0]).read_text()); D = Path(a[1]); D.mkdir(parents=True, exist_ok=True); k, n = 0, 1
    if "--parte" in a: k, n = map(int, a[a.index("--parte") + 1].split("/")); S = S[k::n]
    F = D / f"info-{k}.json"; R = json.loads(F.read_text()) if F.exists() else {}; no = 0; t0 = time.time()
    for x in S:
        if x["p"] in R: continue
        im, anno, z = ritaglio(*x["xy"], x["m"])
        if im is None: no += 1; print("manca", x["p"], flush=True); continue
        im.save(D / (x["p"] + ".webp"), quality=76, method=6); R[x["p"]] = dict(anno=anno, m=x["m"], z=z, **({"zona": 1} if x.get("zona") else {})); F.write_text(json.dumps(R))
    F.write_text(json.dumps(R)); print(f"fatte {len(R)} mancate {no} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
