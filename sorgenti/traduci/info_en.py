#!/usr/bin/env python3
"""18/12/2026 (Stefano 11:42, «fai una verifica dell'inglese di Places come si deve»): le pagine «Chi siamo», «Privacy» e
«Sostenitori» in inglese, sotto en/chi-siamo/, en/privacy/, en/sostenitori/.

Le pagine italiane restano scritte a mano (Sostenitori la rifà strumenti/pagine_collaboratori.py dell'archivio): qui si
parte dalla pagina italiana e si sostituiscono i suoi testi con la traduzione scritta sotto (frase per frase). La griglia
dei sostenitori (nomi, indirizzi, siti) passa così com'è, quindi la pagina inglese segue da sola quella italiana.
Se nella pagina italiana compare un testo che qui non c'è, la pagina inglese non si scrive e il programma lo dice
(meglio nessuna pagina che una pagina mezza in italiano): si aggiunge la frase qui sotto.
La chiama pagine_en.py (flusso «Pagine per Google»). Uso a mano: python3 sorgenti/traduci/info_en.py [radice del sito]
"""
import os, re, sys, html

RAD = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".."))
SITO = "https://achplaces.com"

COMUNI = [  # testi di testata e piè comuni alle tre pagine
    ('aria-label="Chiudi e torna alla guida" title="Chiudi e torna alla guida"', 'aria-label="Close and go back to the guide" title="Close and go back to the guide"'),
    ('aria-label="Chiudi e torna alla guida" title="Chiudi"', 'aria-label="Close and go back to the guide" title="Close"'),
    ('aria-label="Le guide di Ach"', 'aria-label="The Ach guides"'),
    ('>Eventi</a>', '>Events</a>'), ('>Osterie</a>', '>Dinners</a>'), ('‹ Torna alla guida', '‹ Back to the guide'),
    ('<a href="/">Italia</a> ›', '<a href="/?lang=en">Italy</a> ›'), ('<a href="../">Italia</a> ›', '<a href="/?lang=en">Italy</a> ›'),
    ("Ach's Places Guide fa parte delle guide di Ach:", "Ach's Places Guide is one of the Ach guides:"),
    ('Aggiornato il', 'Updated on'), ('>Chi siamo e come lavoriamo</a>', '>About us and how we work</a>'),
    ('>Sostenitori</a>', '>Supporters</a>'), ('<b>Sostenitori</b>', '<b>Supporters</b>'), ('>Manda una foto</a>', '>Send a photo</a>'),
    ('>Guida completa, mappa e filtri</a>', '>Full guide, map and filters</a>'),
    ('<span class="seg-t">Seguici</span>', '<span class="seg-t">Follow us</span>'),
    ("L&#39;Italia che non ti aspetti: un posto, un piatto, un evento al giorno", "The Italy you don&#39;t expect: a place, a dish, an event a day"),
]

PAGINE = {
"chi-siamo": [
    ("<title>Chi siamo e come lavoriamo | Ach's Places Guide</title>", "<title>About us and how we work | Ach's Places Guide</title>"),
    ('content="Chi fa le guide di Ach, da dove vengono le informazioni e come si correggono."', 'content="Who makes the Ach guides, where the information comes from and how it is corrected."'),
    ('› Chi siamo e come lavoriamo</p>', '› About us and how we work</p>'),
    ('<h1>Chi siamo e come lavoriamo</h1>', '<h1>About us and how we work</h1>'),
    ("Le guide di Ach sono tre guide gratuite e senza pubblicità: Places per i luoghi da visitare, Dinners per i ristoranti, Events per gli spettacoli e gli eventi. Le cura una piccola redazione di Bologna.",
     "The Ach guides are three free, ad-free guides: Places for places to visit, Dinners for restaurants, Events for shows and events. They are run by a small editorial team in Bologna."),
    ('<h2>Da dove vengono le informazioni</h2>', '<h2>Where the information comes from</h2>'),
    (re.compile(r"<b>Places</b> raccoglie oltre ([\d.]+) luoghi da visitare in tutta Italia\. Le informazioni vengono da fonti ufficiali e pubbliche, e ogni scheda indica la fonte delle informazioni pratiche\."),
     lambda m: f"<b>Places</b> lists more than {m[1].replace('.', ',')} places to visit all over Italy. The information comes from official, public sources, and every entry shows the source of its practical information."),
    ("<b>Dinners</b> seleziona i ristoranti in base alla reputazione documentata da fonti autorevoli e indipendenti. Nessuno può pagare per entrare o per salire in classifica.",
     "<b>Dinners</b> selects restaurants by the reputation documented by authoritative, independent sources. Nobody can pay to be listed or to rank higher."),
    ("<b>Events</b> raccoglie spettacoli, mostre, cinema, concerti e partite dai programmi ufficiali.",
     "<b>Events</b> gathers shows, exhibitions, films, concerts and matches from the official programmes."),
    ('<h2>Cosa non facciamo</h2>', '<h2>What we do not do</h2>'),
    ("Non vendiamo posizioni: l'ordine e la presenza nelle guide dipendono solo dalle fonti.", "We do not sell positions: the order and the presence of a place in the guides depend only on the sources."),
    ("Non pubblichiamo recensioni anonime.", "We do not publish anonymous reviews."),
    ("Non mostriamo pubblicità. Alcuni link a biglietti e visite guidate sono affiliati: se acquistate, la guida riceve una piccola commissione senza costi in più per voi. Sono sempre segnalati.",
     "We do not show ads. Some links to tickets and guided tours are affiliate links: if you buy, the guide receives a small commission at no extra cost to you. They are always marked."),
    ('<h2>Errori e correzioni</h2>', '<h2>Mistakes and corrections</h2>'),
    ("Il progetto è partito da poco e con così tanti luoghi qualche informazione può essere imprecisa o non aggiornata. Le correggiamo ogni settimana. Se gestite un luogo, lavorate per un Comune o l'avete visitato da poco, potete segnalarci una correzione dal ",
     "The project is new and, with so many places, some information may be inaccurate or out of date. We correct it every week. If you run a place, work for a town council or have visited it recently, you can report a correction with the "),
    ("modulo «Segnala una correzione»</a> oppure scrivendo a ", "«Report a correction» form</a> (in Italian) or by writing to "),
    (". Leggiamo ogni messaggio personalmente e verifichiamo ogni correzione sulla fonte ufficiale prima di pubblicarla. Avete una foto vostra di un luogo che in guida non ce l'ha? ",
     ". We read every message personally and check every correction against the official source before publishing it. Do you have your own photo of a place that has none in the guide? "),
    (">Mandatecela</a>.", ">Send it to us</a>."),
    ('<h2>Perché vi abbiamo scritto</h2>', '<h2>Why we wrote to you</h2>'),
    ("Se avete ricevuto una nostra email di presentazione, è perché il vostro indirizzo è pubblicato su una fonte pubblica ed è legato a un luogo, un territorio o un'attività presente nelle guide. In fondo a ogni email indichiamo la fonte. Con un clic o rispondendo «CANCELLA» non riceverete più nulla da nessuna delle tre guide: i dettagli sono nella pagina ",
     "If you received one of our introductory emails, it is because your address is published on a public source and is linked to a place, an area or a business listed in the guides. At the bottom of every email we name the source. With one click, or by replying «CANCELLA», you will not receive anything more from any of the three guides: the details are on the "),
    ('>Privacy</a>.</p>', '>Privacy</a> page.</p>'),
    ('<h2>Contatti</h2>', '<h2>Contact</h2>'), ("Redazione delle guide di Ach ·", "Editorial team of the Ach guides ·"),
],
"privacy": [
    ("<title>Privacy | Ach's Places Guide</title>", "<title>Privacy | Ach's Places Guide</title>"),
    ('content="Come le guide di Ach trattano i dati personali: email di presentazione, modulo di correzione, statistiche delle visite."', 'content="How the Ach guides handle personal data: introductory emails, correction form, visit statistics."'),
    ('<h1>Informativa sulla privacy</h1>', '<h1>Privacy notice</h1>'),
    ("Questa pagina spiega quali dati personali trattano le guide di Ach (achplaces.com, achdinners.com, achevents.com), perché e per quanto tempo, e come potete esercitare i vostri diritti (Regolamento UE 2016/679, «GDPR»).",
     "This page explains which personal data the Ach guides (achplaces.com, achdinners.com, achevents.com) process, why and for how long, and how you can exercise your rights (EU Regulation 2016/679, «GDPR»). The Italian version is the reference text."),
    ('<h2>1. Visite ai siti</h2>', '<h2>1. Visits to the websites</h2>'),
    ("Le guide non usano cookie di profilazione né pubblicità. Per contare le visite usiamo uno strumento che non usa cookie e non conserva gli indirizzi IP: vediamo solo totali anonimi. Il fornitore che ospita i siti registra dati tecnici delle richieste per motivi di sicurezza.",
     "The guides use no profiling cookies and no advertising. To count visits we use a tool that uses no cookies and does not keep IP addresses: we only see anonymous totals. The provider hosting the websites logs technical request data for security reasons."),
    ("Le mappe delle guide usano la carta di OpenStreetMap: aprendole, il vostro browser si collega ai server di OpenStreetMap per scaricare le immagini della carta. La posizione, se la attivate, resta sul vostro dispositivo: non la riceviamo e non la conserviamo.",
     "The guides' maps use OpenStreetMap: when you open them, your browser connects to the OpenStreetMap servers to download the map images. Your location, if you turn it on, stays on your device: we do not receive it or keep it."),
    ('<h2>2. Email di presentazione</h2>', '<h2>2. Introductory emails</h2>'),
    ("<b>Quali dati:</b> indirizzo email di enti, uffici e attività (non caselle personali), nome dell'ente o dell'attività, località, fonte pubblicamente accessibile da cui l'indirizzo è stato preso (indicata in ogni email) e data.",
     "<b>Which data:</b> email address of organisations, offices and businesses (not personal mailboxes), name of the organisation or business, place, the publicly accessible source the address was taken from (named in every email) and date."),
    ("<b>Perché:</b> presentare le guide a chi gestisce un luogo, un territorio o un'attività presente nelle guide e chiedere eventuali correzioni. <b>Base giuridica:</b> legittimo interesse (art. 6, par. 1, lett. f GDPR) a far conoscere una guida gratuita e a tenerne aggiornate le informazioni.",
     "<b>Why:</b> to introduce the guides to those who run a place, an area or a business listed in the guides and to ask for any corrections. <b>Legal basis:</b> legitimate interest (Art. 6(1)(f) GDPR) in making a free guide known and keeping its information up to date."),
    ("<b>Non ricevere più email:</b> ogni email contiene un link di disiscrizione e la possibilità di rispondere «CANCELLA». Da quel momento non scriviamo più a quell'indirizzo da nessuna delle tre guide. Conserviamo solo l'indirizzo e il motivo, per poter rispettare la richiesta.",
     "<b>Stop receiving emails:</b> every email contains an unsubscribe link and the option to reply «CANCELLA». From then on we no longer write to that address from any of the three guides. We keep only the address and the reason, so that we can honour the request."),
    ("<b>Per quanto tempo:</b> i dati di contatto restano finché sono utili alla guida o fino alla richiesta di cancellazione; le risposte ricevute sono conservate per 24 mesi.",
     "<b>For how long:</b> contact data are kept while they are useful to the guide or until deletion is requested; replies received are kept for 24 months."),
    ('<h2>3. Modulo «Segnala una correzione»</h2>', '<h2>3. «Report a correction» form</h2>'),
    ("<b>Quali dati:</b> il luogo, la correzione, la fonte indicata, chi siete (gestore, ente, visitatore) e, se la lasciate, la vostra email. <b>Perché:</b> verificare e pubblicare la correzione e, se volete, avvisarvi quando è fatta. <b>Base giuridica:</b> il vostro consenso (art. 6, par. 1, lett. a GDPR), che potete revocare in qualsiasi momento scrivendoci. L'email viene cancellata dopo la risposta; il testo della correzione resta come traccia della modifica, senza dati personali.",
     "<b>Which data:</b> the place, the correction, the source you give, who you are (operator, organisation, visitor) and, if you leave it, your email. <b>Why:</b> to check and publish the correction and, if you wish, to let you know when it is done. <b>Legal basis:</b> your consent (Art. 6(1)(a) GDPR), which you can withdraw at any time by writing to us. The email is deleted after we reply; the text of the correction stays as a record of the change, with no personal data."),
    ('<h2>4. Chi tratta i dati per nostro conto</h2>', '<h2>4. Who processes data on our behalf</h2>'),
    ("Usiamo fornitori di posta elettronica e di servizi informatici che trattano i dati solo per nostro conto, con sede in Svizzera, nell'Unione europea o negli Stati Uniti; i trasferimenti fuori dall'Unione avvengono verso paesi con decisione di adeguatezza o nel quadro del Data Privacy Framework UE-USA. L'elenco aggiornato dei fornitori è disponibile su richiesta.",
     "We use email and IT service providers that process data only on our behalf, based in Switzerland, the European Union or the United States; transfers outside the Union go to countries with an adequacy decision or under the EU-US Data Privacy Framework. The up-to-date list of providers is available on request."),
    ("I dati non sono venduti né ceduti a nessuno.", "Data are never sold or passed on to anyone."),
    ('<h2>5. I vostri diritti</h2>', '<h2>5. Your rights</h2>'),
    ("Potete chiedere in qualsiasi momento di accedere ai vostri dati, correggerli, cancellarli, limitarne il trattamento o opporvi (artt. 15–22 GDPR), scrivendo a ",
     "You can ask at any time to access, correct or delete your data, to restrict their processing or to object to it (Arts. 15–22 GDPR), by writing to "),
    (". Rispondiamo entro 30 giorni.", ". We reply within 30 days."),
],
"sostenitori": [
    ("<title>I nostri sostenitori | Ach's Places Guide</title>", "<title>Our supporters | Ach's Places Guide</title>"),
    ('content="Strutture, Comuni e associazioni che consigliano Ach\'s Places Guide ai loro ospiti."', 'content="Hotels, town councils and associations that recommend Ach\'s Places Guide to their guests."'),
    ('<a href="/" onclick="if(document.referrer&&document.referrer.indexOf(location.host)>-1&&history.length>1){history.back();return false}">‹ Back to the guide</a>', None),
    ('› Sostenitori</p>', '› Supporters</p>'), ('<h1>I nostri sostenitori</h1>', '<h1>Our supporters</h1>'),
    ("Strutture, Comuni e associazioni che consigliano Ach's Places ai loro ospiti. La guida resta gratuita e senza pubblicità anche grazie a loro: questo è il nostro modo di dire grazie.",
     "Hotels, town councils and associations that recommend Ach's Places to their guests. The guide stays free and ad-free thanks to them too: this is our way of saying thank you."),
    (re.compile(r'<p class="som">(\d+) sostenitori</p>'), lambda m: f'<p class="som">{m[1]} supporters</p>'),
    ('<h2 class="ct">Istituzionali</h2>', '<h2 class="ct">Institutions</h2>'), ('<h2 class="ct">Amici</h2>', '<h2 class="ct">Friends</h2>'),
    ("L'ordine segue la data di adesione. Essere sostenitori non cambia l'ordine né la presenza dei luoghi nella guida, che dipendono solo dalle fonti.",
     "The order follows the date of joining. Being a supporter does not change the order or the presence of places in the guide, which depend only on the sources."),
    ('<h2>Diventare sostenitori</h2>', '<h2>Becoming a supporter</h2>'),
    ("Basta consigliare la guida ai vostri ospiti, per esempio con un link ad ", "Just recommend the guide to your guests, for example with a link to "),
    (" sul vostro sito o con il QR della pagina ", " on your website or with the QR code of the page "),
    (" alla reception. Scriveteci a ", " at the reception. Write to us at "),
    (" e vi aggiungiamo con il vostro nome e il link al vostro sito.", " and we will add you with your name and a link to your website."),
    ('>Sito ↗</a>', '>Website ↗</a>'),
],
}
# parole che in una pagina inglese non devono restare (controllo finale)
SPIE = re.compile(r"\b(Chi siamo|Torna alla guida|Aggiornato|Sostenitori|Istituzionali|Amici|Diventare|Basta consigliare|Seguici|Informativa|Errori e correzioni|Da dove vengono|Guida completa|Italia</a>|>Sito ↗)")


def traduci(nome, h):
    for a, b in PAGINE[nome] + COMUNI:
        if b is None: continue
        if isinstance(a, re.Pattern): h = a.sub(b, h)
        else: h = h.replace(a, b)
    h = h.replace('<html lang="it">', '<html lang="en">', 1)
    url_it, url_en = f"{SITO}/{nome}/", f"{SITO}/en/{nome}/"
    h = h.replace(f'<link rel="canonical" href="{url_it}">', f'<link rel="canonical" href="{url_en}">')
    alt = (f'<link rel="alternate" hreflang="it" href="{url_it}"><link rel="alternate" hreflang="en" href="{url_en}">'
           f'<link rel="alternate" hreflang="x-default" href="{url_it}">')
    h = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">', '', h)
    h = re.sub(r'<link rel="stylesheet" href="(\.\./)?pagine\.css">', alt + '<link rel="stylesheet" href="../../pagine.css">', h, count=1)
    for p in ("chi-siamo", "privacy", "sostenitori"):
        h = h.replace(f'href="/{p}/"', f'href="/en/{p}/"').replace(f'href="{SITO}/{p}/"', f'href="/en/{p}/"')
    h = h.replace('href="/"', 'href="/?lang=en"').replace('href="../"', 'href="/?lang=en"')
    # collegamenti dei sostenitori verso la guida: anche loro in inglese
    h = h.replace(f'href="{SITO}/', 'href="/')
    h = re.sub(r'href="/(luogo|comune|regione|comuni)/', r'href="/en/\1/', h)
    h = h.replace('href="/#', 'href="/?lang=en#').replace('href="/scorri/#', 'href="/scorri/?lang=en#')
    return h


def main():
    scritte, male = [], []
    for nome in PAGINE:
        f = os.path.join(RAD, nome, "index.html")
        if not os.path.exists(f): male.append(f"{nome}: manca la pagina italiana"); continue
        h = traduci(nome, open(f, encoding="utf-8").read())
        corpo = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
        resti = sorted(set(SPIE.findall(corpo)))
        if resti: male.append(f"{nome}: restano testi italiani {resti}: aggiungere la frase in info_en.py"); continue
        d = os.path.join(RAD, "en", nome); os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, "index.html")
        if not os.path.exists(dest) or open(dest, encoding="utf-8").read() != h: open(dest, "w", encoding="utf-8").write(h)
        scritte.append(nome)
    print("info_en: pagine inglesi", ", ".join(scritte) or "nessuna")
    for m in male: print("info_en:", m)
    return scritte, male


if __name__ == "__main__":
    s, m = main()
    sys.exit(1 if m else 0)
