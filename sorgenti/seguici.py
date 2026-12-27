#!/usr/bin/env python3
"""15/12/2026 – riquadro «Seguici» di Ach's Places Guide (Stefano 11/12 10:30 e 15/12 16:45).

Un solo posto per i canali: l'elenco CANALI qui sotto. Il programma scrive (o riscrive) il riquadro fra i segni
<!--SEGUICI--> e <!--/SEGUICI--> e il suo stile fra /*SEGUICI*/ e /*/SEGUICI*/ in:
  - sorgenti/template.html e index.html (piè di pagina della guida con i filtri; index.html non si ricostruisce
    da template.html, per questo si scrivono entrambi);
  - sorgenti/scorri/modello.html (piè di pagina della guida, la stringa PIEDE; poi si rilancia scorri/costruisci.py);
  - chi-siamo/index.html (pagina scritta a mano, in fondo).
TikTok, Pinterest e canale WhatsApp sono sospesi dal 15/12/2026 09:14 (Stefano): non vanno nel riquadro finché non
li riattiva. Mai nome, foto o numero di Stefano.
Uso: python3 sorgenti/seguici.py [cartella del sito]   — rilanciarlo due volte non cambia niente.
"""
import pathlib, re, sys

SITO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)

FRASE = "L&#39;Italia che non ti aspetti: un posto, un piatto, un evento al giorno"
_FB = '<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M15 8h-1.5a2 2 0 0 0-2 2v11M9 13h5"/>'
CANALI = [  # (indirizzo, nome, disegno dell'icona)
    ("https://www.facebook.com/leguidediach", "Facebook", _FB),
    ("https://www.facebook.com/achsguide", "Facebook · Ach&#39;s Guide (English)", _FB),
    ("https://www.instagram.com/achguides/", "Instagram",
     '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".6"/>'),
    ("https://www.youtube.com/@leguidediach", "YouTube",
     '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10.5 9.5l4 2.5-4 2.5z"/>'),
    ("https://leguidediach.substack.com", "Newsletter",
     '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6l8.5 7 8.5-7"/>'),
]
SOSPESI = ("tiktok.com", "pinterest.", "whatsapp.com")

STILE = ("/*SEGUICI*/.seguici{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 10px;"
         "margin:0 0 12px}.seguici .seg-t{font-weight:700;color:var(--ink)}.seguici .seg-i{display:flex;flex-wrap:wrap;"
         "gap:6px}.seguici .seg-i a{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;"
         "border:1px solid var(--line);border-radius:50%;color:var(--ink);text-decoration:none}"
         ".seguici .seg-i a:hover{border-color:var(--ink)}.seguici svg{width:17px;height:17px;fill:none;"
         "stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}"
         ".seguici .seg-f{flex-basis:100%;font-style:italic;text-align:center}/*/SEGUICI*/")


def blocco():
    icone = "".join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}">'
                    f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg></a>' for u, n, d in CANALI)
    return (f'<!--SEGUICI--><div class="seguici"><span class="seg-t">Seguici</span><span class="seg-i">{icone}</span>'
            f'<span class="seg-f">{FRASE}</span></div><!--/SEGUICI-->')


def metti(testo, nome, ancora_html, ancora_stile, avvolgi=False):
    """Sostituisce il riquadro e lo stile se ci sono già, altrimenti li mette davanti alle ancore."""
    b = blocco()
    if "<!--SEGUICI-->" in testo:
        testo = re.sub(r"<!--SEGUICI-->.*?<!--/SEGUICI-->", lambda m: b, testo, count=1, flags=re.S)
    else:
        if testo.count(ancora_html) != 1:
            raise SystemExit(f"seguici: in {nome} l'ancora {ancora_html!r} c'è {testo.count(ancora_html)} volte (serve 1)")
        testo = testo.replace(ancora_html, b + ancora_html, 1)
    if "/*SEGUICI*/" in testo:
        testo = re.sub(r"/\*SEGUICI\*/.*?/\*/SEGUICI\*/", lambda m: STILE, testo, count=1, flags=re.S)
    else:
        if testo.count(ancora_stile) < 1:
            raise SystemExit(f"seguici: in {nome} non trovo l'ancora dello stile {ancora_stile!r}")
        testo = testo.replace(ancora_stile, (f"<style>{STILE}</style>" if avvolgi else STILE) + ancora_stile, 1)
    return testo


FILE = [  # (file, ancora del riquadro, ancora dello stile)
    ("sorgenti/template.html", '<p>Testi originali · "Come arrivare"', "footer.mini{"),
    ("index.html", '<p>Testi originali · "Come arrivare"', "footer.mini{"),
    ("sorgenti/scorri/modello.html", "Testi originali. Orari e prezzi vengono dalle fonti", ".piede{"),
    ("chi-siamo/index.html", "<p>Ach's Places Guide fa parte delle guide di Ach:", "</head>"),
]


def main():
    for u, _, _ in CANALI:
        if not u.startswith("https://") or any(s in u for s in SOSPESI):
            raise SystemExit(f"seguici: canale non ammesso {u}")
    for nome, a_html, a_stile in FILE:
        p = SITO / nome
        t = p.read_text(encoding="utf-8")
        n = metti(t, nome, a_html, a_stile, avvolgi=(a_stile == "</head>"))
        if n != t:
            p.write_text(n, encoding="utf-8")
            print(f"seguici: aggiornato {nome}")
        else:
            print(f"seguici: {nome} già a posto")


if __name__ == "__main__":
    main()
