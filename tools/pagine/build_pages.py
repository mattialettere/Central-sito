#!/usr/bin/env python3
"""Genera le pagine di approfondimento di getcentral.net (IT + EN).

Il testo di ogni pagina sta in tools/pagine/contenuti/<lingua>/<chiave>.html
(solo il corpo, in HTML semplice). Qui stanno l'intestazione comune, i
metadati, i dati strutturati e il piè di pagina, cosi' che tutte le pagine
abbiano la stessa identita' (titolo, canonical, hreflang, Open Graph, JSON-LD)
senza copiarla a mano.

Uso, dalla radice del repository:
    python3 tools/pagine/build_pages.py

Riscrive i file .html nella radice e in en/. Non tocca le altre pagine.
Nessuna dipendenza esterna.
"""
from __future__ import annotations

import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONTENUTI = pathlib.Path(__file__).resolve().parent / "contenuti"
SITE = "https://getcentral.net"
APP_STORE = "https://apps.apple.com/app/id6826663138"
PLAY = "https://play.google.com/store/apps/details?id=net.getcentral.central"
DASHBOARD = "https://online.getcentral.net/guardian-dashboard/panel"
CRYPTO_REPO = "https://github.com/mattialettere/central-crypto"
# Fatti sull'app ripetuti nel JSON-LD di ogni pagina: chi legge una sola
# pagina (motori di ricerca, assistenti AI) deve trovarli senza dedurli.
APP_DESC = {
    "it": "App gratuita per iPhone e Android: chat cifrata end-to-end, chiamate vocali, SOS, check-in, Viaggia sicuro e zone sicure. Registrazione con email, senza numero di telefono. Codice crittografico open source. Niente pubblicità.",
    "en": "Free app for iPhone and Android: end-to-end encrypted chat, voice calls, SOS, check-in, Safe Trip and safe zones. Sign up with email, no phone number needed. Open source encryption code. No ads.",
}
APP_FEATURES = {
    "it": ["Chat e gruppi cifrati end-to-end (X25519, AES-256-GCM), con forward secrecy (X3DH e Double Ratchet) tra app aggiornate", "Chiamate vocali cifrate (nessuna videochiamata)",
           "Registrazione con email e password, senza numero di telefono", "Nessun accesso alla rubrica",
           "SOS con posizione, batteria e video ai contatti di emergenza", "Check-in, Viaggia sicuro e zone sicure",
           "Allerte Protezione Civile e terremoti INGV (Italia)", "Codice crittografico open source (Apache-2.0)",
           "Nessuna pubblicità", "Disponibile su iPhone (App Store) e Android (Google Play)"],
    "en": ["End-to-end encrypted chats and groups (X25519, AES-256-GCM), with forward secrecy (X3DH and Double Ratchet) between up-to-date apps", "Encrypted voice calls (no video calls)",
           "Sign-up with email and password, no phone number", "No address book access",
           "SOS with location, battery and video to emergency contacts", "Check-in, Safe Trip and safe zones",
           "Civil Protection and INGV earthquake alerts (Italy)", "Open source encryption code (Apache-2.0)",
           "No ads", "Available on iPhone (App Store) and Android (Google Play)"],
}
# Data dell'ultima revisione dei testi: compare nella pagina, nel JSON-LD e
# nella sitemap. Aggiornala quando cambi un contenuto.
AGGIORNATO = "2026-11-24"

# Ordine = ordine nel menu "Guide" a fondo pagina.
PAGES = [
    {
        "key": "funzionalita",
        "aggiornato": "2026-12-20", "faq": True,
        "it": {
            "path": "/funzionalita.html",
            "nav": "Tutte le funzioni",
            "title": "Funzioni dell'app Central: chat cifrata, SOS e Viaggia sicuro gratis",
            "desc": "Le funzioni dell'app Central per iPhone e Android: chat cifrata, chiamate vocali, SOS, check-in, Viaggia sicuro e zone sicure. Cosa è gratis e cosa aggiunge Plus.",
            "eyebrow": "Funzionalità",
            "h1": "Tutto quello che fa Central, <em>funzione per funzione</em>",
            "lead": "Central unisce tre cose che di solito stanno in app diverse: una chat privata cifrata end-to-end, strumenti di sicurezza personale e uno spazio social solo con i tuoi contatti. Qui trovi l'elenco completo, con quello che è gratis e quello che richiede un piano.",
            "img": "/assets/funzioni/gruppi.webp",
            "img_alt": "Chat di gruppo di Central con la lavagna condivisa",
        },
        "en": {
            "path": "/en/features.html",
            "nav": "All features",
            "title": "Central app features: encrypted chat, SOS and Safe Trip for free",
            "desc": "Every Central app feature on iPhone and Android: encrypted chat, voice calls, SOS, check-in, Safe Trip and safe zones. What is free and what Plus and Premium add.",
            "eyebrow": "Features",
            "h1": "Everything Central does, <em>feature by feature</em>",
            "lead": "Central brings together three things that usually live in separate apps: a private, end-to-end encrypted chat, personal safety tools and a social space shared only with your contacts. Here is the full list, with what is free and what needs a plan.",
            "img": "/assets/funzioni/gruppi.webp",
            "img_alt": "Central group chat with the shared whiteboard",
        },
    },
    {
        "key": "sos",
        "aggiornato": "2026-12-18", "faq": True,
        "it": {
            "path": "/app-sos-emergenza.html",
            "nav": "App SOS per le emergenze",
            "title": "App SOS gratuita per iPhone e Android: il pulsante SOS di Central",
            "desc": "L'SOS di Central invia posizione, batteria e un video di 30 secondi ai contatti di emergenza. Come attivarlo su iPhone e Android e quanti contatti puoi avere.",
            "eyebrow": "SOS ed emergenze",
            "h1": "L'SOS di Central: <em>come funziona</em> e quando usarlo",
            "lead": "Un SOS su smartphone serve a una cosa sola: far sapere subito a persone di fiducia che hai bisogno di aiuto e dove sei. Questa pagina spiega come lo fa Central, passo per passo, e cosa resta compito dei numeri di emergenza.",
            "img": "/assets/funzioni/sos.webp",
            "img_alt": "Schermata SOS di Central con il pulsante di emergenza e i contatti",
        },
        "en": {
            "path": "/en/sos-emergency-app.html",
            "nav": "SOS emergency app",
            "title": "Free SOS app for Android and iPhone: Central's panic button",
            "desc": "Central's SOS sends location, battery and a 30-second video to your emergency contacts. How to trigger it on iPhone and Android and how many contacts you can add.",
            "eyebrow": "SOS and emergencies",
            "h1": "Central's SOS: <em>how it works</em> and when to use it",
            "lead": "A phone SOS has one job: letting people you trust know right away that you need help and where you are. This page explains, step by step, how Central does it and what remains the job of emergency services.",
            "img": "/assets/funzioni/sos.webp",
            "img_alt": "Central SOS screen with the emergency button and contacts",
        },
    },
    {
        "key": "chat",
        "aggiornato": "2026-11-29",
        "it": {
            "path": "/chat-crittografata.html",
            "nav": "Chat crittografata",
            "title": "Chat crittografata end-to-end: come Central protegge i messaggi",
            "desc": "Cos'è la crittografia end-to-end e come la usa Central: X25519, AES-256-GCM, chiavi sul telefono e codice open source. Con i limiti detti apertamente.",
            "eyebrow": "Chat privata",
            "h1": "Chat crittografata end-to-end: <em>cosa protegge davvero</em>",
            "lead": "Una chat è privata quando solo chi scrive e chi legge possono aprire i messaggi. Qui spieghiamo cosa vuol dire crittografia end-to-end, come è fatta in Central e, con la stessa chiarezza, cosa non copre.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Chat cifrata end-to-end di Central con messaggi, foto e vocali",
        },
        "en": {
            "path": "/en/encrypted-chat.html",
            "nav": "Encrypted chat",
            "title": "End-to-end encrypted chat: how Central protects your messages",
            "desc": "What end-to-end encryption means and how Central uses it: X25519, AES-256-GCM, keys on the phone and open source code. With its limits stated openly.",
            "eyebrow": "Private chat",
            "h1": "End-to-end encrypted chat: <em>what it really protects</em>",
            "lead": "A chat is private when only the sender and the recipients can open the messages. Here we explain what end-to-end encryption means, how Central implements it and, just as clearly, what it does not cover.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Central end-to-end encrypted chat with messages, photos and voice notes",
        },
    },
    {
        "key": "famiglia",
        "aggiornato": "2026-12-18",
        "it": {
            "path": "/sicurezza-famiglia.html",
            "nav": "Sicurezza della famiglia",
            "title": "App di localizzazione familiare senza tracciamento continuo | Central",
            "desc": "App di sicurezza familiare con posizione solo quando serve: Viaggia sicuro, zone sicure, check-in e SOS, senza mappa sempre accesa. L'alternativa privata a Life360.",
            "eyebrow": "Famiglia e posizione",
            "h1": "Localizzazione familiare <em>senza tracciamento continuo</em>",
            "lead": "Molte app per la famiglia mostrano a tutti dove si trovano tutti, sempre. Central parte da un'idea diversa: la posizione si condivide quando c'è un motivo, con persone scelte, e chi è seguito lo sa e può dire di no.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Viaggia sicuro di Central: tragitto sulla mappa e orario di arrivo previsto",
        },
        "en": {
            "path": "/en/family-safety.html",
            "nav": "Family safety",
            "title": "Family locator app without constant tracking | Central",
            "desc": "A family safety app that shares location only when it matters: Safe Trip, safe zones, check-in and SOS, with no always-on map. The private Life360 alternative.",
            "eyebrow": "Family and location",
            "h1": "Family location sharing <em>without constant tracking</em>",
            "lead": "Many family apps show everyone where everyone is, all the time. Central starts from a different idea: location is shared when there is a reason, with people you choose, and the person being followed knows it and can say no.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Central Safe Trip: route on the map and expected arrival time",
        },
    },
    {
        "key": "zone",
        "aggiornato": "2026-12-18", "faq": True,
        "it": {
            "path": "/zone-sicure.html",
            "nav": "Zone sicure",
            "title": "Zone sicure: notifiche di entrata e uscita da casa e scuola | Central",
            "desc": "Perimetri di sicurezza concordati: una notifica quando un familiare esce o rientra da casa, scuola o lavoro, senza tracciamento continuo. Per iPhone e Android.",
            "eyebrow": "Zone sicure · perimetri",
            "h1": "Zone sicure: <em>un avviso quando esce e quando rientra</em>",
            "lead": "Casa, scuola, lavoro: con un perimetro concordato sai quando una persona cara esce o arriva, senza vedere i suoi spostamenti per il resto della giornata. Ecco come funzionano le zone sicure di Central, cosa serve e cosa vede chi segue.",
            "img": "/assets/funzioni/perimetri.webp",
            "img_alt": "Zona sicura di Central: perimetro sulla mappa con avvisi di uscita e rientro",
        },
        "en": {
            "path": "/en/safe-zones.html",
            "nav": "Safe zones",
            "title": "Safe zones: leave and arrive alerts for home and school | Central",
            "desc": "Agreed geofences: get a notification when a family member leaves or arrives at home, school or work, without constant tracking. Uses iPhone and Android geofencing.",
            "eyebrow": "Safe zones · geofences",
            "h1": "Safe zones: <em>an alert when they leave and when they're back</em>",
            "lead": "Home, school, work: with an agreed zone you know when someone you care about leaves or arrives, without seeing their movements for the rest of the day. Here is how Central's safe zones work, what they need and what your follower sees.",
            "img": "/assets/funzioni/perimetri.webp",
            "img_alt": "Central safe zone: an area on the map with leave and return alerts",
        },
    },
    {
        "key": "city",
        "aggiornato": "2026-12-24", "faq": True, "css": "/assets/city-beta.css?v=1",
        "it": {
            "path": "/central-city.html",
            "nav": "Central City",
            "title": "Central City: gioca gratis online dal browser, senza registrarti",
            "desc": "Gioca subito a Central City, gioco gratuito di città isometrica: arredi casa, fai lavoretti e minigiochi, coltivi l'orto. Dal browser senza registrarti o nell'app.",
            "eyebrow": "Central City · il gioco",
            "h1": "Central City, <em>il gioco della città dei tuoi amici</em>",
            "lead": "Un gioco rilassante dove ognuno dei tuoi amici ha la sua casa. Arredi la tua, fai lavoretti e minigiochi per guadagnare monete e incontri le persone con cui chatti su Central. Gratis su iPhone, Android e dal browser.",
            "img": "/assets/funzioni/city.webp",
            "img_alt": "Central City: la città isometrica con le case degli amici e il joystick",
        },
        "en": {
            "path": "/en/central-city.html",
            "nav": "Central City",
            "title": "Central City: free cozy town game, play online with no sign-up",
            "desc": "Play Central City now, a free isometric cozy town game: furnish your home, do odd jobs and minigames, grow a garden. In your browser with no sign-up, or in the app.",
            "eyebrow": "Central City · the game",
            "h1": "Central City, <em>the game of your friends' town</em>",
            "lead": "A cozy game where each of your friends has a home. Furnish yours, do odd jobs and minigames to earn coins and meet the people you chat with on Central. Free on iPhone, Android and in your browser.",
            "img": "/assets/funzioni/city.webp",
            "img_alt": "Central City: the isometric town with friends' homes and the joystick",
        },
    },
    {
        "key": "faq",
        "aggiornato": "2026-11-29",
        "it": {
            "path": "/domande-frequenti.html",
            "nav": "Domande frequenti",
            "title": "Domande frequenti su Central: prezzi, iPhone, crittografia, SOS e dati",
            "desc": "Risposte verificate su Central: è gratis? Funziona su iPhone e Android? Come funzionano crittografia, SOS e posizione? Dove sono i dati?",
            "eyebrow": "Domande frequenti",
            "h1": "Domande frequenti su <em>Central</em>",
            "lead": "Risposte brevi e verificate sulla versione attuale dell'app. Se qualcosa non è chiaro, scrivici a info@getcentral.net.",
            "img": "/assets/funzioni/privacy.webp",
            "img_alt": "Privacy di Central: niente pubblicità, cifratura e server in Europa",
        },
        "en": {
            "path": "/en/faq.html",
            "nav": "FAQ",
            "title": "Central FAQ: pricing, iPhone, encryption, SOS and data",
            "desc": "Verified answers about Central: is it free? Does it work on iPhone and Android? How do encryption, SOS and location work? Where is the data stored?",
            "eyebrow": "FAQ",
            "h1": "Frequently asked questions about <em>Central</em>",
            "lead": "Short, verified answers based on the current version of the app. If something is unclear, write to info@getcentral.net.",
            "img": "/assets/funzioni/privacy.webp",
            "img_alt": "Central privacy: no ads, encryption and servers in Europe",
        },
    },
]

# Confronti con altre app di messaggistica. "parent" mette la pagina indice
# nelle briciole di pane; "footer": False la tiene fuori dall'elenco a fondo
# pagina (li' compare solo l'indice dei confronti); "faq": True aggiunge al
# JSON-LD le domande dei <details>.
CONFRONTI_PARENT = {"it": ("Confronti", "/confronti.html"), "en": ("Comparisons", "/en/compare.html")}
PAGES += [
    {
        "key": "confronti",
        "aggiornato": "2026-11-29",
        "it": {
            "path": "/confronti.html",
            "nav": "Confronti",
            "title": "Alternative a WhatsApp, Telegram, Signal e Life360 | Central",
            "desc": "Central confrontata con WhatsApp, Telegram e Signal: chat cifrata, pubblicità, numero di telefono, SOS, Viaggia sicuro e zone sicure. Dove vince e dove no.",
            "eyebrow": "Confronti",
            "h1": "Central, WhatsApp, Telegram, Signal e Life360: <em>il confronto voce per voce</em>",
            "lead": "Tre app di messaggistica famose e una che aggiunge la sicurezza delle persone. Ecco cosa fa ciascuna, voce per voce, con i punti in cui Central vince e quelli in cui resta indietro. In più, il confronto con Life360 per la sicurezza della famiglia.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Chat cifrata end-to-end di Central",
        },
        "en": {
            "path": "/en/compare.html",
            "nav": "Comparisons",
            "title": "WhatsApp, Telegram, Signal and Life360 alternatives | Central",
            "desc": "Central compared with WhatsApp, Telegram and Signal: encrypted chat, ads, phone number, SOS, Safe Trip and safe zones. Where it wins and where it doesn't.",
            "eyebrow": "Comparisons",
            "h1": "Central, WhatsApp, Telegram, Signal and Life360: <em>compared point by point</em>",
            "lead": "Three well-known messaging apps and one that adds people's safety. Here is what each one does, point by point, with where Central wins and where it falls short. Plus a comparison with Life360 for family safety.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Central end-to-end encrypted chat",
        },
    },
    {
        "key": "vs-whatsapp",
        "aggiornato": "2026-12-20", "parent": CONFRONTI_PARENT, "footer": False, "faq": True,
        "it": {
            "path": "/alternativa-whatsapp.html",
            "nav": "Alternativa a WhatsApp",
            "title": "Alternativa a WhatsApp senza pubblicità e senza numero | Central",
            "desc": "Un'alternativa a WhatsApp per famiglia e amici: Central è gratis su iPhone e Android, con chat cifrata, niente pubblicità né numero di telefono, più SOS.",
            "eyebrow": "Central e WhatsApp",
            "h1": "Un'alternativa a WhatsApp <em>senza pubblicità</em> e con l'SOS",
            "lead": "WhatsApp è comodo perché lo usano tutti. Se però per la famiglia e gli amici stretti vuoi una chat cifrata senza annunci e senza dare il numero di telefono, che sappia anche avvisare qualcuno quando hai bisogno, ecco come si confronta Central.",
            "img": "/assets/funzioni/sos.webp",
            "img_alt": "Schermata SOS di Central con il pulsante di emergenza e i contatti",
        },
        "en": {
            "path": "/en/whatsapp-alternative.html",
            "nav": "WhatsApp alternative",
            "title": "WhatsApp alternative with no ads and no phone number | Central",
            "desc": "Looking for a WhatsApp alternative for family and friends? Central is free on iPhone and Android: encrypted chat, no ads, no phone number, plus SOS. Full comparison.",
            "eyebrow": "Central vs WhatsApp",
            "h1": "A WhatsApp alternative <em>with no ads</em> and a real SOS",
            "lead": "WhatsApp is convenient because everyone uses it. But if, for family and close friends, you want an encrypted chat with no ads and no phone number, one that can also alert someone when you need help, here is how Central compares.",
            "img": "/assets/funzioni/sos.webp",
            "img_alt": "Central SOS screen with the emergency button and contacts",
        },
    },
    {
        "key": "vs-telegram",
        "aggiornato": "2026-11-29", "parent": CONFRONTI_PARENT, "footer": False, "faq": True,
        "it": {
            "path": "/alternativa-telegram.html",
            "nav": "Alternativa a Telegram",
            "title": "Alternativa a Telegram con tutte le chat cifrate | Central",
            "desc": "Cerchi un'alternativa a Telegram più privata? In Central tutte le chat e i gruppi sono cifrati end-to-end, senza pubblicità e senza numero di telefono.",
            "eyebrow": "Central e Telegram",
            "h1": "Un'alternativa a Telegram con <em>tutte le chat cifrate</em>",
            "lead": "Su Telegram la cifratura end-to-end va attivata a mano e non c'è nei gruppi. In Central è sempre attiva, ovunque. Ecco il confronto completo, compresi i punti in cui Telegram è più avanti.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Chat cifrata end-to-end di Central con messaggi, foto e vocali",
        },
        "en": {
            "path": "/en/telegram-alternative.html",
            "nav": "Telegram alternative",
            "title": "A Telegram alternative where every chat is encrypted | Central",
            "desc": "Looking for a more private Telegram alternative? In Central every chat and group is end-to-end encrypted, with no ads and no phone number.",
            "eyebrow": "Central vs Telegram",
            "h1": "A Telegram alternative where <em>every chat is encrypted</em>",
            "lead": "On Telegram end-to-end encryption has to be switched on by hand and doesn't exist in groups. In Central it is always on, everywhere. Here is the full comparison, including where Telegram is ahead.",
            "img": "/assets/funzioni/chat.webp",
            "img_alt": "Central end-to-end encrypted chat with messages, photos and voice notes",
        },
    },
    {
        "key": "vs-signal",
        "aggiornato": "2026-12-20", "parent": CONFRONTI_PARENT, "footer": False, "faq": True,
        "it": {
            "path": "/alternativa-signal.html",
            "nav": "Alternativa a Signal",
            "title": "Alternativa a Signal con SOS e senza numero di telefono | Central",
            "desc": "Central e Signal a confronto: entrambe cifrate e senza pubblicità. Central aggiunge SOS e Viaggia sicuro e non chiede il numero. Gratis su iPhone e Android.",
            "eyebrow": "Central e Signal",
            "h1": "Un'alternativa a Signal che <em>pensa anche alla tua sicurezza</em>",
            "lead": "Signal è il riferimento per la privacy dei messaggi. Central parte da una chat cifrata e aggiunge gli strumenti per chiedere aiuto e sapere che chi ami è arrivato. Ecco dove ciascuna è più forte.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Viaggia sicuro di Central: tragitto sulla mappa e orario di arrivo previsto",
        },
        "en": {
            "path": "/en/signal-alternative.html",
            "nav": "Signal alternative",
            "title": "Signal alternative with SOS and no phone number needed | Central",
            "desc": "Central and Signal compared: both encrypted, both ad-free. Central adds SOS and Safe Trip and needs no phone number. Free on iPhone and Android.",
            "eyebrow": "Central vs Signal",
            "h1": "A Signal alternative that <em>also keeps you safe</em>",
            "lead": "Signal is the benchmark for message privacy. Central starts from an encrypted chat and adds the tools to ask for help and to know your loved ones got home. Here is where each one is stronger.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Central Safe Trip: route on the map and expected arrival time",
        },
    },
    {
        "key": "vs-life360",
        "aggiornato": "2026-12-18", "parent": CONFRONTI_PARENT, "footer": False, "faq": True,
        "it": {
            "path": "/central-vs-life360.html",
            "nav": "Central e Life360",
            "title": "Central vs Life360: alternativa a Life360 più attenta alla privacy",
            "desc": "Central e Life360 a confronto: posizione solo quando serve invece della mappa continua, niente pubblicità, chat cifrata, SOS e zone sicure. Dove vince ciascuna.",
            "eyebrow": "Central e Life360",
            "h1": "Central vs Life360: <em>l'alternativa senza mappa sempre accesa</em>",
            "lead": "Life360 mostra a tutta la famiglia dove sono tutti, sempre. Central avvisa solo quando conta: un arrivo, un'uscita da una zona, una richiesta di aiuto. Ecco il confronto voce per voce, con i punti in cui Life360 resta più avanti.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Viaggia sicuro di Central: tragitto sulla mappa e orario di arrivo previsto",
        },
        "en": {
            "path": "/en/central-vs-life360.html",
            "nav": "Central vs Life360",
            "title": "Central vs Life360: a privacy-first Life360 alternative",
            "desc": "Central and Life360 compared: location only when it matters instead of a constant map, no ads, encrypted chat, SOS and safe zones. Where each one wins.",
            "eyebrow": "Central vs Life360",
            "h1": "Central vs Life360: <em>the alternative without an always-on map</em>",
            "lead": "Life360 shows the whole family where everyone is, all the time. Central only alerts you when it matters: an arrival, leaving a zone, a call for help. Here is the point-by-point comparison, including where Life360 is still ahead.",
            "img": "/assets/funzioni/viaggio.webp",
            "img_alt": "Central Safe Trip: route on the map and expected arrival time",
        },
    },
]

# Guide (articoli). Metadati in articoli.json, corpo in contenuti/<lang>/<key>.html.
# Una guida con "it" ed "en" ha hreflang reciproci; con una sola lingua, niente hreflang.
ARTICOLI: list[dict] = []
_articoli = pathlib.Path(__file__).resolve().parent / "articoli.json"
if _articoli.exists():
    ARTICOLI = json.loads(_articoli.read_text(encoding="utf-8"))

T = {
    "it": {
        "home": "/", "skip": "Vai al contenuto", "brand_label": "Central, pagina iniziale",
        "nav": [("Funzioni", "/funzionalita.html"), ("SOS", "/app-sos-emergenza.html"),
                ("Chat cifrata", "/chat-crittografata.html"), ("Famiglia", "/sicurezza-famiglia.html"), ("Zone sicure", "/zone-sicure.html"), ("Central City", "/central-city.html"),
                ("Domande", "/domande-frequenti.html"), ("Aziende", "/aziende.html")],
        "report": ("Segnala", "/segnala.html"), "login": ("Dashboard Login", "Registrati<br>Login", "Registrati / Login"),
        "download": "Scarica", "dl_ios": "Scarica per iPhone", "dl_android": "Scarica per Android",
        "updated": "Aggiornato il", "crumb_home": "Home", "guides": "Guide", "guides_path": "/guide/",
        "cta_h": "Scarica Central, è gratis",
        "cta_p": "Su App Store per iPhone e su Google Play per Android. Le funzioni di sicurezza essenziali sono gratuite.",
        "store_a": "Scarica su App Store", "store_g": "Scarica su Google Play",
        "footer_nav": "Piè di pagina", "privacy": ("Privacy", "/privacy.html"), "press": ("Stampa", "/stampa.html"),
        "biz": ("Aziende", "/aziende.html"), "locale": "it_IT", "lang_tag": "it-IT", "months": None,
    },
    "en": {
        "home": "/en/", "skip": "Skip to content", "brand_label": "Central, home page",
        "nav": [("Features", "/en/features.html"), ("SOS", "/en/sos-emergency-app.html"),
                ("Encrypted chat", "/en/encrypted-chat.html"), ("Family", "/en/family-safety.html"), ("Safe zones", "/en/safe-zones.html"), ("Central City", "/en/central-city.html"),
                ("FAQ", "/en/faq.html"), ("Business", "/en/aziende.html")],
        "report": ("Report", "/en/segnala.html"), "login": ("Dashboard Login", "Sign up<br>Login", "Sign up / Login"),
        "download": "Download", "dl_ios": "Download for iPhone", "dl_android": "Download for Android",
        "updated": "Updated on", "crumb_home": "Home", "guides": "Guides", "guides_path": "/en/guides/",
        "cta_h": "Get Central, it's free",
        "cta_p": "On the App Store for iPhone and on Google Play for Android. The essential safety features are free.",
        "store_a": "Download on the App Store", "store_g": "Get it on Google Play",
        "footer_nav": "Footer", "privacy": ("Privacy", "/en/privacy.html"), "press": ("Press (IT)", "/stampa.html"),
        "biz": ("Business", "/en/aziende.html"), "locale": "en_GB", "lang_tag": "en", "months": None,
    },
}


# Pulsanti degli store e QR code (solo al computer, nascosto dal CSS sul
# telefono). Il QR apre /app/, che rimanda allo store del telefono e conta la
# scansione come click allo store. Usati anche, copiati, nelle home a mano.
STORE_T = {
    "it": {"a_small": "Scarica su", "g_small": "Disponibile su",
           "qr_h": "Sei al computer?", "qr_p": "Inquadra il codice con la fotocamera del telefono: si apre lo store giusto.",
           "qr_alt": "QR code per scaricare Central su iPhone o Android",
           "free": "Gratis su iPhone e Android, senza numero di telefono.",
           "related": "Continua a leggere", "more": "Leggi"},
    "en": {"a_small": "Download on the", "g_small": "Get it on",
           "qr_h": "On a computer?", "qr_p": "Scan the code with your phone camera to open the right store.",
           "qr_alt": "QR code to download Central on iPhone or Android",
           "free": "Free on iPhone and Android, no phone number needed.",
           "related": "Keep reading", "more": "Read"},
    "fr": {"a_small": "Télécharger dans l’", "g_small": "Disponible sur",
           "qr_h": "Sur ordinateur ?", "qr_p": "Scannez le code avec l’appareil photo du téléphone : le bon store s’ouvre.",
           "qr_alt": "QR code pour télécharger Central sur iPhone ou Android",
           "free": "Gratuit sur iPhone et Android, sans numéro de téléphone.",
           "related": "Continuer la lecture", "more": "Lire"},
}


def store_row(lang: str, extra: str = "", qr: bool = True) -> str:
    """Pulsanti App Store / Google Play (+ QR al computer)."""
    st = STORE_T[lang]
    qr_html = (
        f'\n        <div class="store-qr"><img src="/assets/qr-app.svg" width="92" height="92" alt="{st["qr_alt"]}" loading="lazy">'
        f'<p><strong>{st["qr_h"]}</strong>{st["qr_p"]}</p></div>'
    ) if qr else ""
    return (
        '<div class="store-row">\n'
        '        <div class="store-badges">\n'
        f'          <a class="store-badge store-ios" href="{APP_STORE}" target="_blank" rel="noopener"><small>{st["a_small"]}</small><strong>App Store</strong></a>\n'
        f'          <a class="store-badge store-android" href="{PLAY}" target="_blank" rel="noopener"><small>{st["g_small"]}</small><strong>Google Play</strong></a>{extra}\n'
        f'        </div>{qr_html}\n'
        '      </div>'
    )


# Pagine collegate in fondo a ogni pagina ("Continua a leggere"): portano chi
# legge verso le pagine vicine per argomento. Chiavi di PAGES e articoli.json;
# quelle che non esistono in una lingua si saltano.
RELATED = {
    "funzionalita": ["sos", "zone", "famiglia", "vs-life360"],
    "sos": ["zone", "rientro-sera", "contatti-emergenza", "cosa-dire-112"],
    "chat": ["vs-whatsapp", "vs-signal", "chat-domande", "funzionalita"],
    "famiglia": ["zone", "rientro-sera", "vs-life360", "anziano-solo"],
    "zone": ["vs-life360", "famiglia", "posizione-sicura", "sos"],
    "city": ["funzionalita", "famiglia", "mappa-condivisa", "chat"],
    "faq": ["funzionalita", "sos", "zone", "vs-life360"],
    "confronti": ["vs-life360", "vs-whatsapp", "vs-signal", "vs-telegram"],
    "vs-whatsapp": ["vs-telegram", "vs-signal", "chat", "vs-life360"],
    "vs-telegram": ["vs-whatsapp", "vs-signal", "chat", "zone"],
    "vs-signal": ["vs-whatsapp", "vs-telegram", "chat", "sos"],
    "vs-life360": ["zone", "famiglia", "alternativa-life360", "sos"],
    "guide-indice": ["sos", "zone", "vs-life360", "famiglia"],
    "contatti-emergenza": ["sos", "cosa-dire-112", "famiglia", "zone"],
    "cosa-dire-112": ["sos", "contatti-emergenza", "allerte-telefono", "famiglia"],
    "anziano-solo": ["famiglia", "sos", "zone", "contatti-emergenza"],
    "rientro-sera": ["sos", "posizione-sicura", "famiglia", "zone"],
    "chat-domande": ["chat", "vs-signal", "vs-whatsapp", "vs-telegram"],
    "posizione-sicura": ["zone", "vs-life360", "rientro-sera", "famiglia"],
    "lavoro-da-soli": ["sos", "rientro-sera", "zone", "contatti-emergenza"],
    "alternativa-life360": ["vs-life360", "zone", "famiglia", "sos"],
    "allerte-telefono": ["sos", "cosa-dire-112", "famiglia", "zone"],
    "mappa-condivisa": ["posizione-sicura", "city", "funzionalita", "zone"],
}


def related_html(page: dict, lang: str) -> str:
    per_chiave = {pg["key"]: pg for pg in PAGES + ARTICOLI}
    st = STORE_T[lang]
    carte = []
    for k in RELATED.get(page["key"], []):
        pg = per_chiave.get(k)
        if not pg or lang not in pg or k == page["key"]:
            continue
        q = pg[lang]
        carte.append(
            f'      <a class="related-card" href="{q["path"]}"><strong>{html.escape(q["nav"])}</strong>'
            f'<span>{html.escape(q["desc"])}</span><em>{st["more"]} →</em></a>'
        )
    if not carte:
        return ""
    return (
        '<section class="related" aria-labelledby="related-h">\n  <div class="wrap">\n'
        f'    <h2 id="related-h">{st["related"]}</h2>\n    <div class="related-grid">\n'
        + "\n".join(carte) + "\n    </div>\n  </div>\n</section>\n\n"
    )

MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
           "agosto", "settembre", "ottobre", "novembre", "dicembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]


def data_leggibile(lang: str, iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    if lang == "it":
        return f"{d} {MESI_IT[m - 1]} {y}"
    return f"{d} {MONTHS_EN[m - 1]} {y}"


def strip_tags(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s)


def faq_items(body: str) -> list[tuple[str, str]]:
    """Estrae domande e risposte dai <details> della pagina FAQ, per il JSON-LD.

    Il JSON-LD deve dire esattamente quello che la pagina mostra: per questo
    si legge dal corpo invece di tenere una seconda copia del testo.
    """
    import re
    out = []
    for m in re.finditer(r"<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", body, re.S):
        q = " ".join(strip_tags(m.group(1)).split())
        a = " ".join(strip_tags(m.group(2)).split())
        out.append((html.unescape(q), html.unescape(a)))
    return out


def jsonld(page: dict, lang: str, body: str) -> str:
    p = page[lang]
    url = SITE + p["path"]
    t = T[lang]
    graph: list[dict] = [
        {
            "@type": ("Article" if page.get("kind") == "article"
                      else ["WebPage", "FAQPage"] if page["key"] == "faq" else "WebPage"),
            "@id": url + "#webpage",
            "url": url,
            "name": strip_tags(p["h1"]),
            "headline": p["title"],
            "description": p["desc"],
            "inLanguage": t["lang_tag"],
            "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": SITE + "/#app"},
            "publisher": {"@id": SITE + "/#org"},
            "primaryImageOfPage": SITE + p["img"],
            "dateModified": page.get("aggiornato", AGGIORNATO),
            "breadcrumb": {"@id": url + "#breadcrumb"},
        },
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": t["crumb_home"], "item": SITE + t["home"]},
                *([{"@type": "ListItem", "position": 2, "name": t["guides"], "item": SITE + t["guides_path"]}]
                  if page.get("kind") == "article" else []),
                *([{"@type": "ListItem", "position": 2, "name": page["parent"][lang][0], "item": SITE + page["parent"][lang][1]}]
                  if page.get("parent") else []),
                {"@type": "ListItem", "position": 3 if (page.get("kind") == "article" or page.get("parent")) else 2,
                 "name": p["nav"], "item": url},
            ],
        },
        # Organization e app ripetute in forma breve: ogni pagina deve essere
        # comprensibile da sola, anche da chi non legge la home.
        {
            "@type": "Organization",
            "@id": SITE + "/#org",
            "name": "Central",
            "url": SITE + "/",
            "logo": SITE + "/assets/favicon-512.png",
            "email": "info@getcentral.net",
        },
        {
            "@type": "MobileApplication",
            "@id": SITE + "/#app",
            "name": "Central: chat e sicurezza",
            "alternateName": "Central",
            "operatingSystem": "iOS, Android",
            "applicationCategory": "CommunicationApplication",
            "description": APP_DESC[lang],
            "featureList": APP_FEATURES[lang],
            "sameAs": [APP_STORE, PLAY, CRYPTO_REPO],
            "url": SITE + "/",
            "downloadUrl": [APP_STORE, PLAY],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
            "publisher": {"@id": SITE + "/#org"},
        },
    ]
    if page.get("kind") == "article":
        # Article: autore e data di pubblicazione richiesti da Google per i
        # dati strutturati degli articoli. L'autore e' l'organizzazione: non
        # inventiamo firme di persone.
        graph[0].update({
            "headline": p["title"][:110],
            "datePublished": page["pubblicato"],
            "author": {"@id": SITE + "/#org"},
            "image": SITE + p["img"],
            "mainEntityOfPage": url,
        })
        graph[0].pop("primaryImageOfPage", None)
    domande = [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in faq_items(body)
    ]
    if page.get("faq") and page.get("kind") == "article":
        # Un articolo resta Article: le domande in fondo vanno in un nodo
        # FAQPage a parte, collegato alla stessa pagina.
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "url": url,
                      "inLanguage": t["lang_tag"], "isPartOf": {"@id": url + "#webpage"},
                      "mainEntity": domande})
    elif page["key"] == "faq" or page.get("faq"):
        graph[0]["@type"] = ["WebPage", "FAQPage"]
        graph[0]["mainEntity"] = domande
    if page["key"] == "city":
        # Il gioco come entita' a se': chi cerca "Central City" deve capire
        # che e' un gioco, gratuito, giocabile dal browser e dentro l'app.
        graph.append({
            "@type": "VideoGame",
            "@id": SITE + "/central-city.html#game",
            "name": "Central City",
            "url": url,
            "description": p["desc"],
            "genre": ["Casual", "Simulation"],
            "gamePlatform": ["Web browser", "iOS", "Android"],
            "inLanguage": ["it", "en", "es", "de", "fr", "sq"],
            "image": SITE + p["img"],
            "sameAs": ["https://online.getcentral.net/citta"],
            "isPartOf": {"@id": SITE + "/#app"},
            "publisher": {"@id": SITE + "/#org"},
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        })
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def render(page: dict, lang: str) -> str:
    p = page[lang]
    other = "en" if lang == "it" else "it"
    bilingue = "it" in page and "en" in page
    t = T[lang]
    url = SITE + p["path"]
    body = (CONTENUTI / lang / f"{page['key']}.html").read_text(encoding="utf-8")
    # Blocco facoltativo in cima alla pagina, prima del titolo (contenuti/<lingua>/<key>.sopra.html).
    f_sopra = CONTENUTI / lang / f"{page['key']}.sopra.html"
    sopra = f_sopra.read_text(encoding="utf-8") if f_sopra.exists() else ""
    css_extra = f'<link rel="stylesheet" href="{page["css"]}">\n' if page.get("css") else ""
    e = html.escape
    nav = "\n".join(
        f'      <a href="{href}"{" aria-current=\"page\"" if href == p["path"] else ""}>{label}</a>'
        for label, href in t["nav"]
    )
    guide_links = " · ".join(
        f'<a href="{pg[lang]["path"]}">{pg[lang]["nav"]}</a>' for pg in PAGES if lang in pg and pg.get("footer", True)
    )
    guide_links += f' · <a href="{t["guides_path"]}">{t["guides"]}</a>'
    it_path = page["it"]["path"] if "it" in page else "/"
    en_path = page["en"]["path"] if "en" in page else "/en/"
    hreflang = (
        f'<link rel="alternate" hreflang="it" href="{SITE}{it_path}">\n'
        f'<link rel="alternate" hreflang="en" href="{SITE}{en_path}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{SITE}{it_path}">'
    ) if bilingue else ""
    alt_locale = f'<meta property="og:locale:alternate" content="{T[other]["locale"]}">' if bilingue else ""
    crumbs_mid = (f'<a href="{t["guides_path"]}">{t["guides"]}</a> <span aria-hidden="true">›</span> '
                  if page.get("kind") == "article" else
                  f'<a href="{page["parent"][lang][1]}">{page["parent"][lang][0]}</a> <span aria-hidden="true">›</span> '
                  if page.get("parent") else "")
    lang_switch = (
        f'<a href="{it_path}" hreflang="it" lang="it"{" aria-current=\"true\"" if lang == "it" else ""}>IT</a>'
        f'<a href="{en_path}" hreflang="en" lang="en"{" aria-current=\"true\"" if lang == "en" else ""}>EN</a>'
    )
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net/npm/@emailjs/; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self' https://api.getcentral.net https://api.emailjs.com; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#EA5B2E">
<meta name="apple-itunes-app" content="app-id=6826663138">
{hreflang}

<meta property="og:type" content="article">
<meta property="og:site_name" content="Central">
<meta property="og:locale" content="{t["locale"]}">
{alt_locale}
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:image" content="{SITE}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(p["img_alt"])}">
<meta property="article:modified_time" content="{page.get("aggiornato", AGGIORNATO)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(p["title"])}">
<meta name="twitter:description" content="{e(p["desc"])}">
<meta name="twitter:image" content="{SITE}/assets/og-image.jpg">

<link rel="preload" href="/assets/fonts/fredoka-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/lang.css">
{css_extra}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<script src="/assets/store.js"></script>
<script type="application/ld+json">
{jsonld(page, lang, body)}
</script>
</head>
<body>
<a class="skip" href="#contenuto">{t["skip"]}</a>

<header class="site-nav site-nav-wide">
  <div class="wrap">
    <a class="brand" href="{t["home"]}" aria-label="{t["brand_label"]}"><img src="/assets/central-logo.png" alt="" width="34" height="34" class="mark-img"><span class="brand-font">Central</span></a>
    <nav class="nav-links" aria-label="{t["guides"]}">
{nav}
    </nav>
    <div class="nav-actions">
      <div class="lang-switch" role="navigation" aria-label="Lingua · Language">{lang_switch}</div>
      <a class="nav-report" href="{t["report"][1]}">{t["report"][0]}</a>
      <a class="nav-cta-alt nav-login" aria-label="{t["login"][2]}" href="{DASHBOARD}"><span class="desktop-label">{t["login"][0]}</span><span class="mobile-label">{t["login"][1]}</span></a>
      <a class="nav-cta" href="#scarica">{t["download"]}</a>
    </div>
  </div>
</header>

<main id="contenuto">
{sopra}<section class="hero guide-hero">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{t["home"]}">{t["crumb_home"]}</a> <span aria-hidden="true">›</span> {crumbs_mid}<span aria-current="page">{p["nav"]}</span></nav>
      <div class="eyebrow">{p["eyebrow"]}</div>
      <h1>{p["h1"]}</h1>
      <p class="lead">{p["lead"]}</p>
      <div style="margin-top:24px">
      {store_row(lang)}
      </div>
      <p class="store-free">{STORE_T[lang]["free"]}</p>
      <p class="updated">{t["updated"]} <time datetime="{page.get("aggiornato", AGGIORNATO)}">{data_leggibile(lang, page.get("aggiornato", AGGIORNATO))}</time></p>
    </div>
    <div class="hero-visual">
      <img src="{p["img"]}" width="480" height="960" alt="{e(p["img_alt"])}" fetchpriority="high">
    </div>
  </div>
</section>

<section class="guide">
  <div class="wrap prose">
{body.rstrip()}
  </div>
</section>

{related_html(page, lang)}<section id="scarica" style="padding-top:20px">
  <div class="wrap">
    <div class="cta-band">
      <div>
        <h2>{t["cta_h"]}</h2>
        <p>{t["cta_p"]}</p>
      </div>
      {store_row(lang)}
    </div>
  </div>
</section>
</main>

<footer>
  <div class="wrap">
    <a class="brand" href="{t["home"]}"><img src="/assets/central-logo.png" alt="" width="26" height="26" class="mark-img mark-img-sm"><span class="brand-font">Central</span></a>
    <div class="tag-line">You are Central. · <a href="mailto:info@getcentral.net">info@getcentral.net</a></div>
    <nav class="links" aria-label="{t["footer_nav"]}">
      <a href="{t["biz"][1]}">{t["biz"][0]}</a>
      <a href="{DASHBOARD}">Dashboard</a>
      <a href="{t["press"][1]}">{t["press"][0]}</a>
      <a href="{t["privacy"][1]}">{t["privacy"][0]}</a>
      <a href="{APP_STORE}" target="_blank" rel="noopener">App Store</a>
      <a href="{PLAY}" target="_blank" rel="noopener">Google Play</a>
    </nav>
    <p class="guide-links">{t["guides"]}: {guide_links}</p>
  </div>
</footer>
<script>
/* Contatore visite di Central: niente cookie, nessun servizio esterno. */
(function(){{try{{if(navigator.doNotTrack==="1"||window.doNotTrack==="1")return;var b="https://api.getcentral.net/site/";function s(u,o){{var d=JSON.stringify(o);if(navigator.sendBeacon){{navigator.sendBeacon(b+u,new Blob([d],{{type:"text/plain"}}));}}else{{fetch(b+u,{{method:"POST",body:d,keepalive:true,mode:"no-cors"}});}}}}var q=new URLSearchParams(location.search);s("hit",{{path:location.pathname,referrer:document.referrer,utm_source:q.get("utm_source"),utm_campaign:q.get("utm_campaign")}});document.addEventListener("click",function(e){{var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;if(!a)return;var h=a.href,k=h.indexOf("apps.apple.com/")>=0&&h.indexOf("id6826663138")>=0?"ios":h.indexOf("play.google.com/")>=0&&h.indexOf("net.getcentral.central")>=0?"android":"";if(k)s("event",{{event:"store",store:k,path:location.pathname}});}},true);}}catch(e){{}}}})();
</script>
<script src="/assets/menu.js?v=4" defer></script>
</body>
</html>
"""


def main() -> None:
    for page in PAGES + ARTICOLI:
        for lang in ("it", "en"):
            if lang not in page:
                continue
            rel = page[lang]["path"].lstrip("/")
            out = ROOT / (rel + "index.html" if rel.endswith("/") or not rel else rel)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render(page, lang), encoding="utf-8")
            print("scritto", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
