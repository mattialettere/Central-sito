"""Genera le pagine della Security Whitepaper di Central (IT/EN/FR) e i PDF.

Il testo sta in tools/whitepaper/contenuti/{it,en,fr}.html. Intestazione,
menu e piè di pagina vengono presi dalla pagina Sicurezza della stessa lingua,
cosi' restano uguali al resto del sito.

Uso:
    python3 tools/whitepaper/build_whitepaper.py          # pagine HTML
    python3 tools/whitepaper/build_whitepaper.py --pdf    # pagine + PDF (serve Node con Playwright)

QUANDO AGGIORNI IL DOCUMENTO: cambia VERSIONE e DATA qui sotto, aggiungi una
riga alla cronologia in fondo a ogni contenuto e rigenera anche i PDF. Il nome
del PDF contiene la versione, quindi aggiorna i link se lo cambi.
Dopo: python3 tools/sicurezza_pagine.py --check
"""
import functools
import http.server
import pathlib
import re
import sys
import threading

RADICE = pathlib.Path(__file__).resolve().parents[2]
CONTENUTI = pathlib.Path(__file__).resolve().parent / "contenuti"

VERSIONE = "1.1"
DATA = "2026-12-05"

PAGINE = {
    "it": "whitepaper-sicurezza.html",
    "en": "en/security-whitepaper.html",
    "fr": "fr/livre-blanc-securite.html",
}
SICUREZZA = {
    "it": "sicurezza-tecnica.html",
    "en": "en/security.html",
    "fr": "fr/securite.html",
}


def pdf_di(lingua: str) -> str:
    return f"assets/docs/central-security-whitepaper-{VERSIONE}-{lingua}.pdf"


TESTI = {
    "it": {
        "locale": "it_IT", "in_language": "it-IT",
        "title": f"Central Security Whitepaper {VERSIONE}: crittografia, minacce e limiti",
        "description": "Architettura crittografica, modello delle minacce, protezioni implementate, limiti conosciuti e programma di miglioramento di Central, app di chat e sicurezza personale.",
        "home": "/", "crumb_home": "Home", "crumb_sec": "Sicurezza", "crumb": "Security Whitepaper",
        "eyebrow": f"Security Whitepaper · versione {VERSIONE}",
        "h1": "Come Central protegge <em>messaggi, posizioni e account</em>",
        "lead": "Il documento tecnico per partner, produttori di dispositivi, investitori e utenti attenti alla privacy: cosa è cifrato e come, da chi ci difendiamo, cosa non abbiamo ancora e cosa faremo.",
        "btn_pdf": "Scarica il PDF", "btn_sec": "Politica di segnalazione",
        "updated": "Versione {v} · pubblicata il <time datetime=\"{d}\">4 dicembre 2026</time>",
        "see_also": "Vedi anche",
        "img_alt": "Impostazioni privacy di Central",
    },
    "en": {
        "locale": "en_GB", "in_language": "en",
        "title": f"Central Security Whitepaper {VERSIONE}: cryptography, threats and limits",
        "description": "Cryptographic architecture, threat model, implemented protections, known limitations and improvement plan of Central, the chat and personal-safety app.",
        "home": "/en/", "crumb_home": "Home", "crumb_sec": "Security", "crumb": "Security Whitepaper",
        "eyebrow": f"Security Whitepaper · version {VERSIONE}",
        "h1": "How Central protects <em>messages, locations and accounts</em>",
        "lead": "The technical document for partners, device makers, investors and privacy-minded users: what is encrypted and how, who we defend against, what we don't have yet and what comes next.",
        "btn_pdf": "Download the PDF", "btn_sec": "Disclosure policy",
        "updated": "Version {v} · published <time datetime=\"{d}\">4 December 2026</time>",
        "see_also": "See also",
        "img_alt": "Central privacy settings",
    },
    "fr": {
        "locale": "fr_FR", "in_language": "fr-FR",
        "title": f"Central Security Whitepaper {VERSIONE} : cryptographie, menaces et limites",
        "description": "Architecture cryptographique, modèle de menaces, protections en place, limites connues et programme d’amélioration de Central, app de messagerie et de sécurité.",
        "home": "/fr/", "crumb_home": "Accueil", "crumb_sec": "Sécurité", "crumb": "Livre blanc sécurité",
        "eyebrow": f"Livre blanc sécurité · version {VERSIONE}",
        "h1": "Comment Central protège <em>messages, positions et comptes</em>",
        "lead": "Le document technique pour partenaires, fabricants d’appareils, investisseurs et utilisateurs soucieux de leur vie privée : ce qui est chiffré et comment, contre qui nous nous défendons, ce qui manque encore et la suite.",
        "btn_pdf": "Télécharger le PDF", "btn_sec": "Politique de signalement",
        "updated": "Version {v} · publiée le <time datetime=\"{d}\">4 décembre 2026</time>",
        "see_also": "Voir aussi",
        "img_alt": "Réglages de confidentialité de Central",
    },
}

STAMPA = """<style>
.wp-meta td,.wp-meta th{font-size:15px}
@media print{
  @page{size:A4;margin:16mm 15mm 18mm}
  body{background:#fff!important;font-size:11pt}
  .skip,.site-nav,footer,#scarica,.hero-visual,.hero .actions,.see-also{display:none!important}
  .hero{padding:0!important;background:none!important}
  .hero .wrap{display:block!important}
  .guide-hero h1{font-size:26pt!important}
  .prose>*{max-width:none!important}
  .prose p,.prose li{font-size:10.5pt!important;color:#2A1F16!important}
  .prose h2{font-size:17pt!important;margin-top:22pt!important;break-after:avoid}
  .prose h3{break-after:avoid}
  .table-wrap{overflow:visible!important;break-inside:auto}
  .prose table{min-width:0!important;font-size:9.5pt!important}
  .prose tr{break-inside:avoid}
  .prose a{color:#2A1F16!important}
  .answer,.prose ol{break-inside:avoid}
}
</style>"""


def url(percorso: str) -> str:
    return "https://getcentral.net/" + percorso


def parti_modello(lingua: str) -> tuple[str, str, str]:
    """(apertura del body fino a <main>, banda Scarica, chiusura dal </main>)."""
    html = (RADICE / SICUREZZA[lingua]).read_text(encoding="utf-8")
    inizio = html.index("<body>")
    main = html.index('<main id="contenuto">')
    fine_main = html.index("</main>")
    scarica = html.index('<section id="scarica"')
    testa = html[inizio:main]
    # Selettore lingua: punta alle whitepaper, non alle pagine Sicurezza.
    for l2, pag in SICUREZZA.items():
        testa = testa.replace(f'href="/{pag}"', f'href="/{PAGINE[l2]}"')
    return testa, html[scarica:fine_main], html[fine_main:]


def csp_meta() -> str:
    pagina = (RADICE / SICUREZZA["it"]).read_text(encoding="utf-8")
    return re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', pagina).group(0)


def head(lingua: str) -> str:
    t = TESTI[lingua]
    pag = PAGINE[lingua]
    alt = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{url(p)}">' for l, p in PAGINE.items()
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{url(PAGINE["it"])}">'
    altri_locale = "\n".join(
        f'<meta property="og:locale:alternate" content="{TESTI[l]["locale"]}">' for l in PAGINE if l != lingua
    )
    ld = f"""{{
 "@context": "https://schema.org",
 "@graph": [
  {{
   "@type": "TechArticle",
   "@id": "{url(pag)}#article",
   "url": "{url(pag)}",
   "headline": "{t['title']}",
   "description": "{t['description']}",
   "inLanguage": "{t['in_language']}",
   "version": "{VERSIONE}",
   "datePublished": "{DATA}",
   "dateModified": "{DATA}",
   "author": {{"@id": "https://getcentral.net/#org"}},
   "publisher": {{"@id": "https://getcentral.net/#org"}},
   "about": {{"@id": "https://getcentral.net/#app"}},
   "encoding": {{"@type": "MediaObject", "contentUrl": "{url(pdf_di(lingua))}", "encodingFormat": "application/pdf"}}
  }},
  {{
   "@type": "BreadcrumbList",
   "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "{t['crumb_home']}", "item": "{url(t['home'].lstrip('/'))}"}},
    {{"@type": "ListItem", "position": 2, "name": "{t['crumb_sec']}", "item": "{url(SICUREZZA[lingua])}"}},
    {{"@type": "ListItem", "position": 3, "name": "{t['crumb']}", "item": "{url(pag)}"}}
   ]
  }},
  {{
   "@type": "Organization",
   "@id": "https://getcentral.net/#org",
   "name": "Central",
   "url": "https://getcentral.net/",
   "logo": "https://getcentral.net/assets/favicon-512.png",
   "email": "info@getcentral.net"
  }}
 ]
}}"""
    return f"""<!doctype html>
<html lang="{lingua}">
<head>
<meta charset="utf-8">
{csp_meta()}
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{t['description']}">
<link rel="canonical" href="{url(pag)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#EA5B2E">
{alt}

<meta property="og:type" content="article">
<meta property="og:site_name" content="Central">
<meta property="og:locale" content="{t['locale']}">
{altri_locale}
<meta property="og:url" content="{url(pag)}">
<meta property="og:title" content="{t['title']}">
<meta property="og:description" content="{t['description']}">
<meta property="og:image" content="https://getcentral.net/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="article:published_time" content="{DATA}">
<meta property="article:modified_time" content="{DATA}">
<meta name="twitter:card" content="summary_large_image">

<link rel="preload" href="/assets/fonts/fredoka-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/lang.css">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/pdf" href="/{pdf_di(lingua)}">
{STAMPA}
<script type="application/ld+json">
{ld}
</script>
</head>
"""


def pagina(lingua: str) -> str:
    t = TESTI[lingua]
    testa, scarica, coda = parti_modello(lingua)
    corpo = (CONTENUTI / f"{lingua}.html").read_text(encoding="utf-8").strip()
    corpo = corpo.replace('<div class="table-wrap">\n<table>\n  <tbody>', '<div class="table-wrap wp-meta">\n<table>\n  <tbody>', 1)
    corpo = "\n".join("    " + r if r else r for r in corpo.splitlines())
    hero = f"""<main id="contenuto">
<section class="hero guide-hero">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{t['home']}">{t['crumb_home']}</a> <span aria-hidden="true">›</span> <a href="/{SICUREZZA[lingua]}">{t['crumb_sec']}</a> <span aria-hidden="true">›</span> <span aria-current="page">{t['crumb']}</span></nav>
      <div class="eyebrow">{t['eyebrow']}</div>
      <h1>{t['h1']}</h1>
      <p class="lead">{t['lead']}</p>
      <div class="actions" style="margin-top:24px">
        <a class="btn-primary" href="/{pdf_di(lingua)}" download>{t['btn_pdf']}</a>
        <a class="btn-ghost" href="/{SICUREZZA[lingua]}">{t['btn_sec']}</a>
      </div>
      <p class="updated">{t['updated'].format(v=VERSIONE, d=DATA)}</p>
    </div>
    <div class="hero-visual">
      <img src="/assets/funzioni/privacy.webp" width="480" height="960" alt="{t['img_alt']}" fetchpriority="high">
    </div>
  </div>
</section>

<section class="guide">
  <div class="wrap prose">
{corpo}
  </div>
</section>

"""
    return head(lingua) + testa + hero + scarica + coda


def genera_pagine() -> None:
    for lingua, percorso in PAGINE.items():
        dest = RADICE / percorso
        dest.write_text(pagina(lingua), encoding="utf-8")
        print("scritta", percorso)


def genera_pdf() -> None:
    """Stampa le pagine in PDF con Chromium (Playwright per Node, script pdf.js)."""
    import json
    import subprocess

    gestore = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RADICE))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), gestore)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    porta = server.server_address[1]
    (RADICE / "assets/docs").mkdir(parents=True, exist_ok=True)
    lavori = [
        {"url": f"http://127.0.0.1:{porta}/{percorso}", "out": str(RADICE / pdf_di(lingua)),
         "piede": f"Central Security Whitepaper {VERSIONE} · {DATA} · getcentral.net"}
        for lingua, percorso in PAGINE.items()
    ]
    try:
        subprocess.run(["node", str(pathlib.Path(__file__).parent / "pdf.js"), json.dumps(lavori)], check=True)
    finally:
        server.shutdown()


if __name__ == "__main__":
    genera_pagine()
    if "--pdf" in sys.argv:
        genera_pdf()
