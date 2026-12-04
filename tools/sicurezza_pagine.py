"""Aggiunge (o aggiorna) Content-Security-Policy e Referrer-Policy in tutte le
pagine pubblicate di getcentral.net, come meta tag subito dopo <meta charset>.

GitHub Pages non permette di impostare intestazioni HTTP, quindi qui si usano i
meta tag: il browser applica la policy allo stesso modo. Due limiti dei meta
tag: frame-ancestors (protezione dal framing) e HSTS funzionano solo come
intestazioni HTTP, quindi arrivano con Cloudflare (vedi docs/sicurezza/).

Uso:   python3 tools/sicurezza_pagine.py           (modifica le pagine)
       python3 tools/sicurezza_pagine.py --check   (solo controllo, esce con 1
                                                    se una pagina non e' a posto)

QUANDO AGGIUNGI UNA RISORSA ESTERNA (script, iframe, chiamata fetch verso un
altro dominio) aggiungila qui sotto in CSP e rilancia lo script, altrimenti il
browser la blocca. Gli script inline sono permessi ('unsafe-inline').
"""
import pathlib
import re
import sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
# Cartelle escluse da _config.yml (non pubblicate).
ESCLUSE = {"docs", "tools", "reports", ".git"}

CSP = "; ".join([
    "default-src 'self'",
    # Script inline (contatore visite, moduli) + EmailJS per il modulo Segnala.
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net/npm/@emailjs/",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self'",
    "media-src 'self'",
    # Backend (contatore visite, modulo aziende, riscatto codici) + EmailJS.
    "connect-src 'self' https://api.getcentral.net https://api.emailjs.com",
    # Video di presentazione in home (IT/EN/FR).
    "frame-src https://www.youtube-nocookie.com",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "upgrade-insecure-requests",
])
REFERRER = "strict-origin-when-cross-origin"

RE_CHARSET = re.compile(r'<meta charset="utf-8"\s*/?>', re.I)
RE_CSP = re.compile(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', re.I)
RE_REF = re.compile(r'<meta name="referrer"[^>]*>', re.I)


def pagine():
    for p in sorted(RADICE.rglob("*.html")):
        rel = p.relative_to(RADICE)
        if rel.parts[0] in ESCLUSE:
            continue
        yield p


def sistema(testo: str) -> str:
    meta_csp = f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n'
    testo = RE_CSP.sub("", testo)
    m = RE_CHARSET.search(testo)
    if not m:
        raise ValueError("manca <meta charset=\"utf-8\">")
    fine = m.end()
    if testo[fine:fine + 1] == "\n":
        fine += 1
    aggiunta = meta_csp
    # Le pagine con una policy piu' stretta (riscatta/redeem: no-referrer) la tengono.
    if not RE_REF.search(testo):
        aggiunta += f'<meta name="referrer" content="{REFERRER}">\n'
    return testo[:fine] + aggiunta + testo[fine:]


def main():
    solo_controllo = "--check" in sys.argv
    errori, cambiate = [], 0
    for p in pagine():
        vecchio = p.read_text(encoding="utf-8")
        try:
            nuovo = sistema(vecchio)
        except ValueError as e:
            errori.append(f"{p.relative_to(RADICE)}: {e}")
            continue
        if nuovo != vecchio:
            cambiate += 1
            if solo_controllo:
                errori.append(f"{p.relative_to(RADICE)}: CSP/Referrer-Policy mancanti o vecchie")
            else:
                p.write_text(nuovo, encoding="utf-8")
    for e in errori:
        print(e)
    print(f"pagine da aggiornare: {cambiate}" if solo_controllo else f"pagine aggiornate: {cambiate}")
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
