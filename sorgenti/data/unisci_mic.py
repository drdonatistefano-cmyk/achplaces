#!/usr/bin/env python3
"""Porta nei file spec-*.txt le bozze degli assistenti sui luoghi MiC mancanti (Stefano 3/12/2026 21:31: «fai un controllo in
tutte le città italiane, dobbiamo avere tutto»; 22:07: «parti con 2», cioè assistenti in parallelo).

Bozza: un file per comune, `@ Comune | PROV` e poi righe
  - <riga luogo a 9 campi, come in ISTRUZIONI.md, con mic=CODICE nel campo 9>
  gia: CODICE | nome esatto del luogo già nella guida
  scarto: CODICE | motivo
Per ogni comune: le righe luogo nuove vanno in fondo al blocco del comune nel suo spec-*.txt, gli scarti pure; per «gia» il
codice si aggiunge alla riga del luogo esistente (mic=...). Una riga che non passa i controlli (campi, categoria, link https,
codice di un altro comune) non entra e finisce nel rapporto. Niente si cancella.

Uso: python3 sorgenti/data/unisci_mic.py CARTELLA_BOZZE [--prova]   (--prova: controlla e conta, non scrive)
Prova: python3 sorgenti/data/prova_unisci_mic.py
"""
import glob
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
SOTTO = {
    "storia": ["Piazze e centro storico", "Borghi", "Torri", "Castelli e fortezze", "Palazzi e ville", "Portici UNESCO", "Archeologia",
               "Monumenti e memoriali", "Teatri storici", "Borghi abbandonati"],
    "sacro": ["Basiliche", "Cattedrali e duomi", "Complessi monumentali", "Abbazie e monasteri", "Santuari", "Cimiteri monumentali", "Chiese e pievi"],
    "musei": ["Arte antica", "Arte moderna", "Storia della città", "Scienza e università", "Archeologici", "Tematici", "Case museo"],
    "natura": ["Parchi urbani", "Colline e sentieri", "Montagna", "Mare e spiagge", "Laghi e fiumi", "Parchi e riserve naturali",
               "Grotte e geositi", "Giardini botanici", "Paesaggi e zone d'interesse"],
    "locale": ["Mercati storici", "Enogastronomia", "Terme", "Artigianato", "Angoli nascosti", "Motori"],
}
ALIAS = {("Reggio nell'Emilia", "RE"): ("Reggio Emilia", "RE"), ("Montecatini-Terme", "PT"): ("Montecatini Terme", "PT")}
# Voci che il MiC mette nel comune sbagliato (4/12/2026, dai rapporti degli assistenti): il codice vale nel comune giusto
RIASSEGNA = {
    "DBUnico.103223": ("San Marcello Piteglio", "PT"),
    "DBUnico.103196": ("Abetone Cutigliano", "PT"),
    "DBUnico.104292": ("Novafeltria", "RN"),
    "DBUnico.122062": ("Ton", "TN"),
    "DBUnico.100618": ("Ledro", "TN"),
    "DBUnico.111187": ("Morfasso", "PC"),
    "DBUnico.112036": ("Donnas", "AO"),
    "DBUnico.112008": ("Antey-Saint-André", "AO"),
    "DBUnico.106639": ("Buttigliera Alta", "TO"),
    "DBUnico.103306": ("Masullas", "OR"),
}
CODICE = re.compile(r"(?:DBUnico|MiBAC)\.\d+")


def leggi_bozza(testo):
    """(comune, prov, luoghi, gia, scarti) da una bozza."""
    comune = prov = None
    luoghi, gia, scarti = [], [], []
    testata, extra = None, []
    for r in testo.splitlines():
        r = r.rstrip()
        if r.startswith("@ "):
            p = [x.strip() for x in r[2:].split("|")]
            comune = p[0]
            if len(p) >= 4 and re.fullmatch(r"\d{6}", p[1] or "") and p[3].startswith("https://"):
                prov, testata = p[2], r           # comune nuovo: @ Nome | ISTAT | SIGLA | url | premi
            else:
                prov = p[1] if len(p) > 1 else ""
        elif r.startswith(("lede:", "src:")):
            extra.append(r)
        elif r.startswith("- "):
            luoghi.append(r)
        elif r.startswith("gia:"):
            c, _, n = r[4:].partition("|")
            gia.append((c.strip(), n.strip()))
        elif r.startswith("scarto:"):
            c, _, m = r[7:].partition("|")
            scarti.append((c.strip(), m.strip()))
    leggi_bozza.testata, leggi_bozza.extra = testata, extra
    return comune, prov, luoghi, gia, scarti


def controlla_riga(r, codici):
    """Motivo per cui la riga luogo non va bene, o «» se va bene."""
    f = r[2:].split(" | ")
    if len(f) != 9:
        return f"{len(f)} campi invece di 9"
    cat, _, sub = f[1].partition("/")
    if sub not in SOTTO.get(cat, []):
        return f"categoria non ammessa: {f[1]}"
    if f[2] not in ("short", "mid", "long"):
        return f"durata non ammessa: {f[2]}"
    if set(f[3]) - set("ivukwc"):
        return f"flag non ammessi: {f[3]}"
    if ("w" in f[3] or "c" in f[3]) and "note=" not in f[8]:
        return "flag w/c senza note="
    if "src=" not in f[8] or re.search(r"\^http://", f[8]):
        return "fonte mancante o non https"
    mic = CODICE.findall(f[8].split("mic=", 1)[1]) if "mic=" in f[8] else []
    if not mic:
        return "senza mic="
    if set(mic) - codici:
        return f"codici di un altro comune: {sorted(set(mic) - codici)}"
    if len(f[5]) < 40:
        return "descrizione troppo corta"
    return ""


def aggiungi_mic(riga, c):
    """Aggiunge il codice c al campo mic= della riga (dentro il campo, anche se dopo ci sono off= o altro)."""
    f = riga.split(" | ")
    t = f[-1].split(" ; ")
    for i, x in enumerate(t):
        if x.strip().startswith("mic="):
            t[i] = x.rstrip() + " " + c
            break
    else:
        t.append("mic=" + c)
    f[-1] = " ; ".join(t)
    return " | ".join(f)


def blocchi(righe):
    """[(nome, prov, inizio, fine)] dei blocchi «@ » di un file spec."""
    out, cur = [], None
    for i, r in enumerate(righe):
        if r.startswith("@ "):
            if cur:
                out.append((*cur, i))
            p = [x.strip() for x in r[2:].split("|")]
            cur = (p[0], p[2] if len(p) > 2 else "", i)
    if cur:
        out.append((*cur, len(righe)))
    return out


def unisci(cartella, mic_per_comune, spec_glob=None, scrivi=True):
    """mic_per_comune: {(comune, PROV): set(codici)}. Restituisce il rapporto (dict)."""
    spec = sorted(glob.glob(spec_glob or os.path.join(QUI, "spec-*.txt")))
    testi = {f: open(f, encoding="utf-8").read().split("\n") for f in spec}
    dove = {}
    for f, righe in testi.items():
        for n, p, a, b in blocchi(righe):
            dove[(n, p.upper())] = f
    rap = dict(nuovi=0, gia=0, scarti=0, da_rivalutare=0, comuni_nuovi=[], rifiutate=[], comuni=0, senza_blocco=[], codici_scoperti=[])
    for b in sorted(glob.glob(os.path.join(cartella, "**", "*.txt"), recursive=True)):
        comune, prov, luoghi, gia, scarti = leggi_bozza(open(b, encoding="utf-8").read())
        if not comune:
            continue
        k = (comune, (prov or "").upper())
        codici = mic_per_comune.get(k, set())
        k = ALIAS.get(k, k)                       # nome del comune nella guida diverso da quello del MiC
        f = dove.get(k)
        if not f and leggi_bozza.testata and any(x.startswith("lede:") for x in leggi_bozza.extra) \
                and any(x.startswith("src:") and "^https://" in x for x in leggi_bozza.extra) \
                and any(not controlla_riga(r, codici) for r in luoghi):   # almeno un luogo valido
            f = next((ff for kk, ff in dove.items() if kk[1] == k[1]), None) or os.path.join(os.path.dirname(spec[0]) if spec else QUI, f"spec-{k[1]}.txt")
            testi.setdefault(f, [])
            testi[f] = (testi[f] + ([""] if testi[f] and testi[f][-1].strip() else []) + [leggi_bozza.testata] + leggi_bozza.extra)
            dove[k] = f
            rap["comuni_nuovi"].append(f"{comune} ({prov})")
        if not f:
            rap["senza_blocco"].append(f"{comune} ({prov})")
            continue
        righe = testi[f]
        _, _, a, z = next(x for x in blocchi(righe) if (x[0], x[1].upper()) == k)
        blocco = righe[a:z]
        fatti = set(CODICE.findall("\n".join(blocco))) & codici      # già sistemati (anche da un giro precedente)
        nuove = []
        for r in luoghi:
            ff = r[2:].split(" | ")
            if len(ff) == 9 and " " in ff[3].strip():          # «i w» → «iw»
                ff[3] = ff[3].replace(" ", "")
                r = "- " + " | ".join(ff)
            if set(CODICE.findall(r.split("mic=", 1)[-1])) <= fatti and "mic=" in r:
                continue
            m = controlla_riga(r, codici)
            if m:
                rap["rifiutate"].append(f"{comune}: {m}: {r[:90]}")
                continue
            nome = r[2:].split(" | ")[0].strip().lower()
            if any(x.startswith("- ") and x[2:].split(" | ")[0].strip().lower() == nome for x in blocco):
                rap["rifiutate"].append(f"{comune}: nome già presente: {nome}")
                continue
            nuove.append(r)
            fatti.update(CODICE.findall(r.split("mic=", 1)[1]))
        for c, n in gia:
            if c not in codici or c in fatti:
                continue
            for i, x in enumerate(blocco):
                if x.startswith("- ") and x[2:].split(" | ")[0].strip().lower() == n.lower():
                    if c not in x:
                        blocco[i] = aggiungi_mic(x, c)
                    fatti.add(c)
                    rap["gia"] += 1
                    break
            else:
                rap["rifiutate"].append(f"{comune}: «gia» senza luogo con quel nome: {n}")
        for c, m in scarti:
            if m.lower().startswith("da rivalutare"):   # non cercato davvero: resta aperto per il giro dopo
                rap["da_rivalutare"] += 1
                continue
            if c in codici and c not in fatti:
                nuove.append(f"scarto: {c} | {m}")
                fatti.add(c)
                rap["scarti"] += 1
        rap["nuovi"] += sum(1 for r in nuove if r.startswith("- "))
        rap["codici_scoperti"] += [f"{comune}: {c}" for c in sorted(codici - fatti)]
        fine = len(blocco)
        while fine > 1 and not blocco[fine - 1].strip():
            fine -= 1
        blocco = blocco[:fine] + nuove + blocco[fine:]
        testi[f] = righe[:a] + blocco + righe[z:]
        rap["comuni"] += 1
    if scrivi:
        for f, righe in testi.items():
            nuovo = "\n".join(righe)
            if nuovo != open(f, encoding="utf-8").read():
                open(f, "w", encoding="utf-8").write(nuovo)
    return rap


def mic_da_archivio():
    out = {}
    for f in glob.glob(os.path.join(QUI, "archivio", "comuni-*.json")):
        for c in json.load(open(f, encoding="utf-8")).get("comuni", []):
            out[(c["nome"], c["prov"].upper())] = {m[1] for m in c.get("mic", [])}
    for codice, k in RIASSEGNA.items():
        out.setdefault(k, set()).add(codice)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    r = unisci(sys.argv[1], mic_da_archivio(), scrivi="--prova" not in sys.argv)
    print(json.dumps({k: (v if isinstance(v, int) else len(v)) for k, v in r.items()}, ensure_ascii=False))
    for k in ("rifiutate", "senza_blocco"):
        for x in r[k][:40]:
            print(f"  {k}: {x}")
