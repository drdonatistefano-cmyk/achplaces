"""Link della scheda di un luogo (17/12/2026, Stefano 10:14: «ogni scheda pubblicata deve superare un puntuale ed attento
controllo di qualità su … funzionamento link, corretto indirizzo dei link …»).

Prima, senza un sito ufficiale proprio (off=), i tasti «Orari», «Tariffe» e «Portale turistico» di ogni luogo portavano alla
pagina del COMUNE sul portale turistico (es. Nuraghe Mannu → sardegnaturismo.it/esplora/dorgali), anche quando le fonti
della scheda hanno la pagina del luogo stesso. Ora si usa la prima fonte ufficiale propria del luogo; la pagina del comune
resta solo se il luogo non ne ha una. Le pagine PDF e le ricerche non valgono come pagina del luogo.

Data di verifica delle fonti: «ver=AAAA-MM-GG» negli extra della riga; senza, la data generale della costruzione.
"""
import datetime
import re
import unicodedata

# parole che non distinguono un luogo da un altro (tipi di luogo, articoli, preposizioni)
COMUNI_PAROLE = set("""chiesa chiese museo musei palazzo palazzi piazza piazze villa ville castello castelli torre torri parco
parchi giardino giardini santuario basilica duomo cattedrale abbazia convento monastero pieve oratorio cappella teatro
area archeologica archeologico archeologici necropoli centro storico borgo porta mura ponte fontana lago fiume monte
grotta grotte spiaggia riserva naturale sentiero civico civica comunale comunali nazionale regionale storia arte arti
della delle dello degli dei del di da in con per sul sulla nel nella san santa santo sant santi madonna nostra signora
raccolta collezione galleria pinacoteca casa case parrocchiale complesso monumentale antico antica antichi""".split())


def _parole(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return {w for w in re.split(r"[^a-z0-9]+", t) if len(w) >= 4 and w not in COMUNI_PAROLE}

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]


def pagina_del_luogo(fonti, pagina_comune, nome=""):
    """fonti: [[titolo, url, tipo], ...] della riga (in ordine). Prima fonte ufficiale che parla proprio di quel luogo (una
    parola distintiva del nome nel titolo della fonte o nell'indirizzo della pagina), altrimenti la pagina del comune: una
    pagina generica è meglio di una pagina di un altro luogo."""
    chiave = _parole(nome)
    if not chiave:
        return pagina_comune
    for f in fonti:
        if len(f) < 2:
            continue
        u = (f[1] or "").strip()
        if not u.startswith("https://") or u.rstrip("/") == (pagina_comune or "").rstrip("/"):
            continue
        if (f[2] if len(f) > 2 else "uff") != "uff":
            continue
        basso = u.lower().split("?")[0]
        if basso.endswith(".pdf") or "/search" in basso or "/ricerca" in basso or "/cerca" in basso:
            continue
        if chiave & (_parole(f[0]) | _parole(u.split("/", 3)[-1] if u.count("/") >= 3 else "")):
            return u
    return pagina_comune


def data_verifica(ver, generale):
    """«2026-12-17» → «17 dicembre 2026»; vuota o sbagliata → la data generale."""
    try:
        d = datetime.date.fromisoformat((ver or "").strip())
    except ValueError:
        return generale
    return f"{d.day} {MESI[d.month - 1]} {d.year}"
