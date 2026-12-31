#!/usr/bin/env python3
"""Prova del disegno (v27: alone di colore della foto + gesso bianco) al posto della foto sfocata in Scorri (v24; Stefano 4/12/2026 08:07 «un disegno stilizzato anziché
una foto sfocata», 08:18 «Pubblica»).

Le foto della guida sono 168×168: a tutto schermo erano sfocate. Controlla, in un browser vero (telefono e PC):
- l'elenco: ogni scheda ha il disegno (.dis) e nessuna foto allargata come sfondo; dove c'è la foto, sta nel tondo;
- la slide (.carta, 29/12/2026): foto vera in alto, foglio bianco sotto; il disegno solo dove manca la foto del luogo;
- la scheda completa (.shero): disegno, nessuna foto come sfondo;
- ogni tipo di disegno usato esiste (nessun DIS[...] vuoto) e i tipi di luogo principali hanno il disegno giusto.
Uso: python3 sorgenti/scorri/prova_scorri_disegno.py   (legge i file dalla cartella di achplaces, nessun server)
"""
import asyncio
import pathlib
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prova_scorri_giro import dal_disco  # noqa: E402

URL = "http://prova.locale/scorri/index.html"
ATTESI = {"Castelli": "castello", "Torri": "torre", "Chiese": "chiesa", "Duomi": "chiesa", "Teatri": "teatro",
          "Ponti": "ponte", "Laghi": "acqua", "Spiagge": "mare", "Montagna": "monte", "Pittura": "museo",
          "Palazzi": "palazzo", "Borghi": "borgo", "Romani": "rovine", "Parchi": "verde"}
CAT = {"Castelli": "mon", "Torri": "mon", "Chiese": "sacro", "Duomi": "sacro", "Teatri": "mon", "Ponti": "mon",
       "Laghi": "nat", "Spiagge": "nat", "Montagna": "nat", "Pittura": "musei", "Palazzi": "mon", "Borghi": "mon",
       "Romani": "arch", "Parchi": "nat"}


async def carica_di_nuovo(pg):
    await pg.goto(URL)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(1500)


async def misura(b, nome, w, h, esiti):
    pg = await b.new_page(viewport={"width": w, "height": h})
    await pg.route("**/*", dal_disco)
    errori = []
    pg.on("pageerror", lambda e: errori.append(str(e)))
    await pg.goto(URL)
    await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
    await pg.wait_for_timeout(2000)

    def ok(cond, testo):
        esiti.append((bool(cond), f"{nome}: {testo}"))

    # tipi di disegno
    for sub, atteso in ATTESI.items():
        t = await pg.evaluate(f"SCORRI.tipoDis({{tipo:{sub!r},k:{CAT[sub]!r}}})")
        ok(t == atteso, f"«{sub}» → disegno {t} (atteso {atteso})")
    vuoti = await pg.evaluate("Object.keys(SCORRI.DIS).filter(k=>!SCORRI.DIS[k]||SCORRI.DIS[k].length<40)")
    ok(not vuoti, f"tutti i disegni hanno un contenuto {vuoti or ''}")

    # il tondo della foto non deve toccare i tondi delle altre guide in testa (classe «tondo», 4/12: sovrapposti)
    pos = await pg.evaluate("[...document.querySelectorAll('.guide a.tondo')].map(a=>getComputedStyle(a).position)")
    ok(pos and "absolute" not in pos, f"i tondi delle altre guide restano al loro posto {pos[:3]}")

    # v28 (Stefano 4/12 09:27): l'elenco resta con le foto, niente disegno
    r = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('.voce .cop')].slice(0,30);
      return {n:c.length, dis:c.filter(x=>x.querySelector('svg.dis')).length, foto:c.filter(x=>x.querySelector(':scope>img')).length}}""")
    ok(r["n"] > 0 and r["dis"] == 0, f"elenco: nessun disegno ({r['dis']} su {r['n']})")
    ok(r["foto"] > 0, f"elenco: le foto ci sono ({r['foto']} su {r['n']})")

    # v29b (Stefano 4/12 10:15): senza foto, nell'elenco e nella scheda completa il disegno a carboncino
    sid = await pg.evaluate("SCORRI.senzaFoto()")
    ok(sid, f"c'è un luogo senza foto per la prova ({sid})")
    if sid:
        h = await pg.evaluate(f"SCORRI.voce({sid!r})")
        ok("svg class=\"dis\"" in h and "<img" not in h, "elenco: senza foto c'è il disegno")
        await pg.evaluate(f"SCORRI.apriScheda({sid!r})")
        await pg.wait_for_timeout(800)
        r = await pg.evaluate("(()=>{const h=document.querySelector('#scheda .shero');return h?{dis:!!h.querySelector('svg.dis'),senza:h.classList.contains('senzafoto')}:null})()")
        ok(r and r["dis"] and r["senza"], f"scheda completa: senza foto c'è il disegno ({r})")
        await pg.evaluate("document.getElementById('scheda').hidden=true")

    # v31 (Stefano 4/12 10:34 «non più foto identiche di rito, un ritratto del luogo in carboncino»)
    ic, ip = await pg.evaluate("[SCORRI.fotoComune1(),SCORRI.fotoPropria1()]")
    hc = await pg.evaluate(f"SCORRI.voce({ic!r})")
    hp = await pg.evaluate(f"SCORRI.voce({ip!r})")
    ok(ic and "<img" not in hc and 'class="dis"' in hc and "/f/@" not in hc, f"elenco: con la sola foto del comune c'è il ritratto a carboncino ({ic})")
    ok(ip and "<img" in hp, f"elenco: con la foto sua il luogo la tiene ({ip})")

    # 29/12/2026 (prototipo «Elenco»): nell'elenco solo foto, tasto «Foto», nome, comune e una riga
    r = await pg.evaluate("""()=>{const v=[...document.querySelectorAll('.voce')].slice(0,30);
      return {n:v.length,giuste:v.filter(x=>x.querySelectorAll('button').length===3&&/tbm=isch/.test((x.querySelector('.cop a.vfoto')||{}).href)&&x.querySelector('h4 .apri').textContent&&x.querySelector('.vcom').textContent&&x.querySelector('.vd').textContent).length}}""")
    ok(r["n"] > 0 and r["giuste"] == r["n"], f"elenco: schede con foto, tasto «Foto», nome, comune e una riga ({r['giuste']} su {r['n']})")

    # v33 (Stefano 4/12 15:24 «il bottoncino delle foto dappertutto… e non c'è nemmeno dentro»)
    await pg.evaluate("SCORRI.apriComune('napoli-na')")
    await pg.wait_for_timeout(1500)
    # 29/12/2026 (Stefano 18:46 «molto più elegante, in stile del sito»): il comune usa le stesse schede della guida
    r = await pg.evaluate("(()=>{const t=[...document.querySelectorAll('#pgrid .voce')];return {n:t.length,f:t.filter(x=>/tbm=isch/.test((x.querySelector('a.vfoto')||{}).href)).length,tasti:document.querySelectorAll('.ptesto .tasto').length,su:document.getElementById('pzona').textContent,q:+document.getElementById('pconta').textContent.replace(/\\D/g,'')}})()")
    ok(r["n"] > 0 and r["f"] == r["n"] and r["tasti"] == 5, f"pagina del comune: schede della guida col tasto Foto, e i suoi tasti ({r})")
    ok(r["su"] == "Napoli" and r["q"] == r["n"], f"pagina del comune: in alto il suo nome e i suoi luoghi ({r})")
    await pg.click("#pgrid .voce .apri >> nth=0")
    await pg.wait_for_timeout(900)
    r = await pg.evaluate("!!document.querySelector('#scheda a.sgb.sfoto[href*=\"tbm=isch\"]')")
    ok(r, "scheda completa: tasto Foto")
    await carica_di_nuovo(pg)

    # v35 (Stefano 4/12 18:08 «foto più a fuoco»): indirizzo della foto grande su Commons, senza rete
    u = await pg.evaluate("SCORRI.caricaCred('rm').then(()=>SCORRI.fotoGrande('roma-rm--colosseo-anfiteatro-flavio'))")
    ok(u == "https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/Colosseo_2020.jpg/500px-Colosseo_2020.jpg", f"foto grande da Commons: indirizzo giusto ({u})")

    # scorrimento
    if w < 700:
        await pg.click(".voce .cop >> nth=0")
        await pg.wait_for_timeout(1500)
        # 29/12/2026 (Stefano 18:04 «più eleganza, più leggibilità, più sobrietà»): foto vera in alto, foglio bianco sotto, tutti i tasti
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate("""()=>[...document.querySelectorAll('.carta')].slice(0,5).map(c=>{const g=s=>c.querySelector(s),q=s=>g(s)&&g(s).getBoundingClientRect(),C=c.getBoundingClientRect(),i=g('.sfondo img'),t=[...c.querySelectorAll('.tasto,.fondoS>*')].map(x=>x.getBoundingClientRect());
          return {foto:!!i&&!/url\\(/.test(g('.sfondo').getAttribute('style')),sotto:q('.testo').top>=q('.sfondo').top+C.height*.25&&Math.abs(q('.testo').bottom-C.bottom)<2,bianco:getComputedStyle(g('.testo')).backgroundColor,nome:g('h2').textContent,tasti:c.querySelectorAll('.tasto').length,scheda:!!g('.info'),comune:!!g('.vaiComune'),gfoto:/tbm=isch/.test((g('a.tasto')||{}).href),dentro:t.every(x=>x.height>=44&&x.left>=C.left&&x.right<=C.right+1&&x.bottom<=C.bottom+1),nera:getComputedStyle(g('.descrS')).color}})""")
        ok(len(r) == 5 and all(x["foto"] and x["sotto"] and x["bianco"] == "rgb(255, 255, 255)" and x["nera"] == "rgb(22, 33, 27)" for x in r), f"slide: foto vera in alto e testo scuro su bianco sotto ({r[:1]})")
        ok(all(x["tasti"] == 5 and x["scheda"] and x["comune"] and x["gfoto"] and x["dentro"] for x in r), f"slide: tutti i tasti, comodi e dentro lo schermo ({r[:1]})")
        d = await pg.evaluate("(()=>{const d=document.createElement('div');d.innerHTML=SCORRI.cartaDi(SCORRI.senzaFoto());return [!!d.querySelector('.sfondo svg.dis'),!!d.querySelector('.sfondo img')]})()")
        ok(d == [True, False], f"slide: senza foto del luogo c'è il disegno ({d})")
        await pg.screenshot(path=f"/tmp/scorri-disegno-{nome}-carta.png")
        await pg.keyboard.press("Escape")
        await pg.goto(URL)
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(1500)

    # 31/12/2026, disegno «Vetro» scelto da Stefano: nelle foto grandi il nome sta dentro la foto, sotto i tasti
    r = await pg.evaluate("""()=>[...document.querySelectorAll('#vista>.elenco-pag .voce')].filter(v=>v.getBoundingClientRect().top<innerHeight).map(v=>{const q=s=>v.querySelector(s).getBoundingClientRect(),c=q('.cop'),o=q('.corpo'),h=q('.vcuore');
      return o.left>=c.left&&o.right<=c.right&&o.bottom<=c.bottom&&o.top>=h.bottom})""")
    ok(len(r) >= 4 and all(r), f"vetro: la targhetta sta dentro la foto e non copre i tasti ({r})")
    r = await pg.evaluate("""()=>{const b=document.querySelector('#chiediAch'),g=b.querySelector('.sig'),x=b.getBoundingClientRect(),y=g.getBoundingClientRect();return [getComputedStyle(b).backgroundColor,x.width-x.height,y.width-x.width]}""")
    ok(r[0] == "rgba(0, 0, 0, 0)" and abs(r[1]) < 1 and 0 <= r[2] < 4, f"sigillo: riempie il tasto, niente disco bianco ({r})")

    # scheda completa
    # 27/12/2026: nelle card strette (due per riga sul telefono) il tasto «Apri» è nascosto apposta: lì la scheda si apre per nome
    if await pg.locator(".voce .apri").first.is_visible():
        await pg.locator(".voce .apri").first.click()
    else:
        await pg.evaluate("SCORRI.apriScheda(document.querySelector('.voce').dataset.pid)")
    await pg.wait_for_timeout(1200)
    r = await pg.evaluate("""()=>{const h=document.querySelector('#scheda .shero');if(!h)return null;
      return {dis:!!h.querySelector('svg.dis'),foto:/url\\(/.test(h.getAttribute('style')||''),
              chiudi:getComputedStyle(h.querySelector('.sx')).position}}""")
    ok(r and not r["dis"], f"scheda completa: niente disegno, la foto come prima ({r})")
    ok(r and r["chiudi"] == "absolute", "scheda completa: il tasto Chiudi resta al suo posto")
    await pg.screenshot(path=f"/tmp/scorri-disegno-{nome}-scheda.png")
    ok(not errori, f"nessun errore JavaScript {errori[:2] if errori else ''}")
    await pg.close()


async def main():
    esiti = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await misura(b, "telefono", 390, 844, esiti)
        await misura(b, "pc", 1440, 900, esiti)
        await b.close()
    for buono, t in esiti:
        if not buono:
            print("NO ", t)
    n = sum(1 for e in esiti if e[0])
    print(f"prova disegno Scorri: {n} su {len(esiti)} riuscite")
    sys.exit(0 if n == len(esiti) else 1)


if __name__ == "__main__":
    asyncio.run(main())
