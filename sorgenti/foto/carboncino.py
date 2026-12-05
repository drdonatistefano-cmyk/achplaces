#!/usr/bin/env python3
"""Carboncino artistico da una foto libera del luogo (Stefano 5/12/2026 10:00 «una roba esteticamente gradevole…
affini al luogo che rappresentano», 10:27 «Sì»).

Calcolato una volta sola, con cura (non nel telefono): il disegno viene dalla foto vera del luogo, quindi gli somiglia.
Passi: grigio con contrasto locale (CLAHE) → sfumato a matita (scherma col negativo sfocato) → contorni morbidi
(differenza di gaussiane, XDoG) → ombre a tratteggio diagonale solo dove la foto è scura → grana del carboncino →
carta calda, bordi che sfumano nel bianco. La licenza della foto resta quella del file di Commons (si cita l'autore).

Uso: python3 sorgenti/foto/carboncino.py FOTO [FOTO…] --out CARTELLA [--largo 720]
"""
import argparse
import os
import sys

import cv2
import numpy as np

CARTA = np.array([234, 239, 243], np.float32) / 255     # BGR: carta calda, un poco avorio
NERO = np.array([24, 27, 30], np.float32) / 255


def carboncino(img, largo=720, seme=7):
    h, w = img.shape[:2]
    s = largo / max(w, h)
    img = cv2.resize(img, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]
    # 0. si spianano le superfici (pietra, foglie, intonaco) tenendo i contorni: il disegno sceglie, non copia ogni sasso
    piano = cv2.edgePreservingFilter(img, flags=1, sigma_s=50, sigma_r=0.45)
    piano = cv2.edgePreservingFilter(piano, flags=1, sigma_s=30, sigma_r=0.3)
    g = cv2.cvtColor(piano, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(6, 6)).apply(g).astype(np.float32) / 255

    # 1. sfumato a matita, leggero: molta carta bianca, le ombre come velature
    inv = cv2.GaussianBlur(1 - g, (0, 0), largo / 28)
    matita = np.clip(g / np.maximum(1 - inv, 1e-3), 0, 1) ** 1.35
    tono = 0.62 + 0.38 * np.clip(cv2.GaussianBlur(g, (0, 0), largo / 90) * 1.25, 0, 1)   # velatura delle masse
    base = np.minimum(matita, tono)

    # 2. contorni principali (XDoG su un grigio più sfocato): linee nette ma poche
    a = cv2.GaussianBlur(g, (0, 0), 1.3)
    b = cv2.GaussianBlur(g, (0, 0), 1.3 * 1.6)
    d = a - 0.99 * b
    cont = np.where(d >= 0.004, 1.0, 1 + np.tanh(70 * (d - 0.004)))
    cont = 0.25 + 0.75 * cv2.GaussianBlur(cont.astype(np.float32), (0, 0), 0.7)

    # 3. tratteggio diagonale solo nelle ombre vere, a tratti lunghi
    rng = np.random.default_rng(seme)
    k = np.zeros((25, 25), np.float32)
    np.fill_diagonal(np.fliplr(k), 1)
    tratti = cv2.filter2D(rng.random((h, w)).astype(np.float32), -1, k / k.sum())
    tratti = np.clip((tratti - tratti.mean()) / (tratti.std() + 1e-6), -2, 2)
    scuro = np.clip((0.42 - cv2.GaussianBlur(g, (0, 0), 4)) / 0.42, 0, 1) ** 1.2
    tratteggio = 1 - np.clip(scuro * (0.30 + 0.16 * tratti), 0, 0.6)

    # 4. grana leggera della carta
    grana = 1 - 0.05 * (cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 1.0) - 0.5) * 2

    v = np.clip(base * cont * tratteggio * grana, 0, 1)
    v = 1 - (1 - v) * 0.92                                   # il nero più profondo resta carboncino, non inchiostro

    # 5. bordi che svaniscono nella carta, irregolari come un foglio disegnato
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    r = r + 0.08 * (cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), largo / 30) - 0.5) * 8
    bordo = np.clip((r - 0.72) / 0.32, 0, 1)
    v = v + (1 - v) * bordo ** 1.3

    out = NERO[None, None, :] + (CARTA - NERO)[None, None, :] * v[..., None]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--largo", type=int, default=720)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in a.foto:
        img = cv2.imread(f, cv2.IMREAD_COLOR)
        if img is None:
            print("illeggibile:", f, file=sys.stderr)
            continue
        o = os.path.join(a.out, os.path.splitext(os.path.basename(f))[0] + ".webp")
        cv2.imwrite(o, carboncino(img, a.largo), [cv2.IMWRITE_WEBP_QUALITY, 82])
        print(o)


if __name__ == "__main__":
    main()
