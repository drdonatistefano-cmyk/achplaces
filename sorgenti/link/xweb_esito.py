"""Esito della verifica dei link fatta con Xweb (29/11/2026, Stefano: «Usa xweb per verificare link ... sistemare i link in
modo che puntino dove devono puntare»).

Il controllo settimanale gira su GitHub e circa 820 link non li riesce ad aprire (siti che chiudono la porta ai server di
GitHub, anti-robot, rimandi in giro tondo): restano «da guardare» per sempre. Xweb li legge dall'officina con il lettore e,
se serve, con il browser vero. Questo programma legge le risposte di Xweb e divide ogni link in:

  viva        la pagina si legge e non dice «pagina non trovata»: il link va bene, non si tocca
  sparita     la pagina risponde 404/410, oppure si legge ma dice «pagina non trovata» / dominio in vendita
  non letta   nemmeno dall'officina si apre (sito spento, certificato rotto, tempo scaduto): da guardare a mano

Non cambia nessun dato: scrive un file di proposte nello stesso formato di proposte.py (gruppo «sparite»), che si applica
con applica.py solo se Stefano dice sì (regola del 18/11: «proposta, poi il mio sì»).

Uso: python3 sorgenti/link/xweb_esito.py ELENCO.json FILE_XWEB.md [FILE_XWEB.md ...] --uscita CARTELLA
     ELENCO.json = lista degli indirizzi chiesti; i file .md sono contatti/letture/AAAA-MM-GG-xweb-places-link-NN.md
Scrive CARTELLA/xweb-esito.json e CARTELLA/xweb-esito.md (elenco leggibile, con i luoghi che usano ogni link).
"""
import glob
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DATI = os.path.join(QUI, "..", "data")

# parole che dicono che la pagina non c'è più (titolo o inizio del testo)
SPARITA = re.compile(r"pagina non trovata|pagina inesistente|non (?:è stata|e' stata) trovata|page not found|not found|"
                     r"\b404\b|\b410\b|contenuto non (?:disponibile|trovato)|risorsa non trovata|la pagina richiesta non|"
                     r"seite nicht gefunden|page introuvable|dominio in vendita|domain (?:is )?for sale|"
                     r"this domain|parked (?:domain|free)|buy this domain", re.I)
ERRORE_SPARITA = re.compile(r"HTTP 40[4]|HTTP 410|\b404\b|\b410\b")


def blocchi(md):
    """{indirizzo: (titolo, inizio del testo, errore)} dalle pagine scritte in un file di Xweb («## titolo», «- indirizzo:»)."""
    righe = md.split("\n")
    out = {}
    inizi = [i for i in range(len(righe) - 1) if righe[i].startswith("## ") and righe[i + 1].startswith("- indirizzo: ")]
    for n, a in enumerate(inizi):
        b = righe[a:(inizi[n + 1] if n + 1 < len(inizi) else len(righe))]
        url = b[1][len("- indirizzo: "):].strip()
        err = next((r[len("- non letto: "):] for r in b if r.startswith("- non letto: ")), "")
        corpo = " ".join(r for r in b[3:] if r.strip() and not r.startswith("- "))[:400]
        out[url] = (b[0][3:].strip(), corpo, err)
    return out


def note_non_lette(md):
    """{indirizzo: errore} dalle righe «- non letta: URL (errore)» delle risposte."""
    return {m.group(1): m.group(2) for m in re.finditer(r"non letta: (\S+) \((.*)\)\s*$", md, re.M)}


def classifica(url, pagine, errori):
    """→ (classe, motivo)"""
    if url in pagine:
        tit, corpo, err = pagine[url]
        if err:
            return ("sparita", err) if ERRORE_SPARITA.search(err) else ("non letta", err)
        if SPARITA.search(tit) or SPARITA.search(corpo[:200]):
            return "sparita", "la pagina dice: " + (tit or corpo[:80])
        return "viva", tit
    if url in errori:
        e = errori[url]
        return ("sparita", e) if ERRORE_SPARITA.search(e) else ("non letta", e)
    return "senza risposta", ""


def luoghi_per_link():
    """{indirizzo: [«Comune: Luogo», ...]} dalle schede (campo 9)."""
    m = {}
    for f in sorted(glob.glob(os.path.join(DATI, "spec-*.txt"))):
        com = ""
        for l in open(f, encoding="utf-8"):
            if l.startswith("@ "):
                com = l[2:].split("|")[0].strip()
            elif l.startswith("- "):
                p = [x.strip() for x in l[2:].split(" | ")]
                for u in re.findall(r"https?://[^\s^;|]+", p[-1] if len(p) >= 9 else ""):
                    m.setdefault(u, []).append(f"{com}: {p[0]}")
    return m


def main(argv):
    if len(argv) < 2 or "--uscita" not in argv:
        print(__doc__)
        return 1
    usc = argv[argv.index("--uscita") + 1]
    file_md = [a for a in argv[1:argv.index("--uscita")] if a.endswith(".md")]
    elenco = json.load(open(argv[0]))
    pagine, errori = {}, {}
    for f in file_md:
        t = open(f, encoding="utf-8").read()
        pagine.update(blocchi(t))
        errori.update(note_non_lette(t))
    dove = luoghi_per_link()
    esito = {u: classifica(u, pagine, errori) for u in elenco}
    conti = {}
    for c, _ in esito.values():
        conti[c] = conti.get(c, 0) + 1
    os.makedirs(usc, exist_ok=True)
    proposte = {"settimana": "xweb", "sicure": {}, "spostate": {}, "altro_sito": {},
                "sparite": {u: "404" for u, (c, _) in esito.items() if c == "sparita"}, "da_guardare": {}}
    json.dump({"conti": conti, "esito": esito, "proposte": proposte}, open(os.path.join(usc, "xweb-esito.json"), "w"),
              ensure_ascii=False, indent=1)
    r = ["# Verifica dei link con Xweb", "", "Conti: " + ", ".join(f"{k} {v}" for k, v in sorted(conti.items())), ""]
    for c in ("sparita", "non letta", "senza risposta"):
        el = [(u, m) for u, (k, m) in esito.items() if k == c]
        if el:
            r += [f"## {c} ({len(el)})", ""]
            r += [f"- {u} — {m[:120]} — {'; '.join(dove.get(u, ['(non più nelle schede)'])[:3])}" for u, m in el]
            r.append("")
    open(os.path.join(usc, "xweb-esito.md"), "w", encoding="utf-8").write("\n".join(r) + "\n")
    print("Xweb esito:", ", ".join(f"{k} {v}" for k, v in sorted(conti.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
