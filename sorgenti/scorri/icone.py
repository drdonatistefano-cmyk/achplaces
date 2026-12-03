#!/usr/bin/env python3
"""Icone moderne a linee per il prototipo Scorri (Stefano 3/12/2026 16:12: «vorrei tutto in chiave moderna»).

Ogni emoji dell'interfaccia (categorie, tipi, livelli, filtri, bollini) diventa un'icona Lucide (https://lucide.dev, licenza ISC,
gratuita): stesso tratto, stesso stile. Scrive sorgenti/scorri/icone.json {emoji: contenuto dell'svg}; costruisci.py lo mette
nella pagina al posto di /*@@ICONE@@*/. Le icone si prendono dal pacchetto npm lucide-static (cartella data con --lucide).
Uso: npm i lucide-static (in una cartella qualsiasi); python3 sorgenti/scorri/icone.py --lucide CARTELLA/node_modules/lucide-static
"""
import argparse, json, re
from pathlib import Path

QUI = Path(__file__).resolve().parent
# emoji → nomi Lucide in ordine di preferenza (il primo che esiste)
MAPPA = {
    '🏘️': 'house', '🏠': 'house', '🏡': 'house', '🌍': 'globe', '📍': 'map-pin', '🛡️': 'shield', '⛪': 'church', '🎟️': 'ticket',
    '🟠': 'flag', '⚠️': 'triangle-alert', '🏛️': 'landmark', '🏺': 'amphora', '⚱️': 'amphora', '🖼️': 'image', '☔': 'umbrella',
    '🏰': 'castle', '🏯': 'castle', '🥾': 'footprints', '💳': 'credit-card', '🌅': 'sunrise', '🌄': 'sunset', '⏱': 'timer',
    '⏱️': 'timer', '🏙️': 'building-2', '🗿': 'person-standing', '🗽': 'person-standing', '📿': 'circle-dot', '🕯️': 'flame',
    '🕎': 'flame', '🎨': 'palette', '🏞️': 'trees', '✝️': 'cross', '🧺': 'shopping-basket', '✨': 'sparkles', '🗂': 'sliders-horizontal',
    '🗂️': 'sliders-horizontal', '🗼': 'tower-control', '🎭': 'drama', '🏚️': 'brick-wall', '🧱': 'brick-wall', '🔔': 'bell',
    '🙏': 'hand-heart', '📜': 'scroll', '🌳': 'tree-deciduous', '🏖️': 'tree-palm', '🪨': 'mountain', '🌿': 'leaf', '🗺️': 'map',
    '🧀': 'utensils', '🍷': 'wine', '♨️': 'droplets', '🧵': 'shirt', '🏟️': 'landmark', '❔': 'circle-help', '⛲': 'droplet',
    '🌉': 'bridge|waypoints', '⛰️': 'mountain', '🏔️': 'mountain-snow', '⚡': 'zap', '🧭': 'compass', '🍇': 'grape', '☰': 'menu',
    '🔎': 'search', '🔍': 'search', '🔬': 'microscope', '🎻': 'music', '🦌': 'paw-print', '🏍️': 'bike', '🦴': 'bone',
    '⛵': 'sailboat', '🕍': 'landmark', '💧': 'droplet', '🔭': 'telescope', '⚙️': 'cog', '🎖️': 'medal', '🌲': 'tree-pine',
    '🦅': 'bird', '🌷': 'flower', '🌱': 'sprout', '🌊': 'waves', '💦': 'droplets', '🌋': 'mountain', '🕳️': 'circle-dashed',
    '🏎️': 'car', '⛔': 'ban', '🧩': 'puzzle', '🕘': 'clock', '🎉': 'party-popper', '📷': 'camera', '💡': 'lightbulb',
    '🆓': 'tag', '♿': 'accessibility', '🏷️': 'tag', '☔️': 'umbrella', '🏛': 'landmark', '🗺': 'map-pin', '🍽️': 'utensils', '📅': 'calendar', '🎵': 'music',
    '🚶': 'footprints', '🚗': 'car', '🚆': 'train-front', '🚌': 'bus', '🔗': 'link', '📞': 'phone', '✉️': 'mail',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lucide', required=True)
    a = ap.parse_args()
    d = Path(a.lucide) / 'icons'
    out, manca = {}, []
    for e, nomi in MAPPA.items():
        for n in nomi.split('|'):
            f = d / f'{n}.svg'
            if f.exists():
                corpo = re.search(r'<svg[^>]*>(.*)</svg>', f.read_text(), re.S).group(1)
                out[e] = re.sub(r'\s+', ' ', re.sub(r'\s*/>', '/>', corpo)).strip()
                break
        else:
            manca.append((e, nomi))
    (QUI / 'icone.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print(f'icone: {len(out)} scritte, mancanti {manca}')


if __name__ == '__main__':
    main()
