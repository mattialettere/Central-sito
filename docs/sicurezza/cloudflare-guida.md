# Cloudflare gratuito davanti a getcentral.net: guida passo passo

Obiettivo: aggiungere le intestazioni HTTP di sicurezza che GitHub Pages non
permette di impostare (HSTS, protezione dal framing, CSP come intestazione,
Referrer-Policy, Permissions-Policy) senza rompere il sito, le email e i
sottodomini sul server Railway.

Tempo: circa 45 minuti, più l'attesa del cambio dei nameserver (di solito
meno di un'ora, al massimo 24-48 ore). Costo: 0 € (piano Free).

Il sito resta su GitHub Pages, il repository non cambia: Cloudflare si mette
solo "davanti" e aggiunge le intestazioni.

---

## 0. Prima di iniziare: fai una foto dei record DNS attuali

1. Apri il pannello del registrar dove hai comprato getcentral.net (quello
   dove oggi gestisci i DNS).
2. Fai uno screenshot o esporta TUTTI i record DNS. Ti serviranno per il
   controllo al punto 2. In particolare devono esserci:
   - **A** di `getcentral.net` verso GitHub Pages: `185.199.108.153`,
     `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (ed eventuali
     **AAAA** `2606:50c0:8000::153` ... `8003::153`).
   - **CNAME** `www` verso `mattialettere.github.io`.
   - **CNAME** `api` e `online` (e ogni altro sottodominio) verso Railway
     (`...up.railway.app`), più gli eventuali **TXT** di verifica di Railway.
   - **Email**: i record **MX** (se ricevi posta su info@ / legal@), il **TXT**
     SPF (`v=spf1 ...`), il **TXT** `_dmarc`, e i record di **Resend**
     (di solito `resend._domainkey` TXT, e `send` MX + TXT).
   - Eventuali **TXT** di verifica (Google Search Console, GitHub Pages
     `_github-pages-challenge-mattialettere`, ecc.).

## 1. Crea l'account e aggiungi il dominio

1. Vai su https://dash.cloudflare.com/sign-up e crea un account gratuito.
2. **Add a domain** → scrivi `getcentral.net` → scegli
   **Quick scan for DNS records** → piano **Free**.
3. Se durante la procedura Cloudflare propone di **bloccare i crawler AI**
   o di **gestire il robots.txt**, rispondi **No / Do not block**: il nostro
   robots.txt consente apposta i bot AI (scelta del 25/11/2026).

## 2. Controlla i record DNS importati (il passo più importante)

Nella pagina **DNS → Records** confronta riga per riga con lo screenshot del
punto 0. Aggiungi a mano quelli che mancano. Poi imposta la "nuvola":

| Record | Proxy (nuvola) |
|---|---|
| A / AAAA `getcentral.net` (GitHub Pages) | **arancione** (Proxied) |
| CNAME `www` | **arancione** (Proxied) |
| CNAME `api`, `online` e ogni altro sottodominio Railway | **grigia** (DNS only) |
| MX, TXT (SPF, DMARC, DKIM di Resend, verifiche) | grigia (non si possono proxare) |

Perché grigia per Railway: Railway gestisce già da sé il certificato e
gli header di sicurezza del backend (vedi `_IntestazioniSicurezza` in
central-backend/main.py). Con la nuvola arancione la verifica del dominio
su Railway e i WebSocket delle app potrebbero avere problemi. Con la grigia
le app installate su Android e iPhone non vedono nessuna differenza.

Controlla con attenzione che il valore del TXT DKIM di Resend sia identico
all'originale (è lungo e a volte viene troncato).

## 3. Cambia i nameserver

1. Cloudflare ti mostra due nameserver (es. `xxx.ns.cloudflare.com`).
2. Nel pannello del registrar sostituisci i nameserver attuali con quei due.
3. Se il registrar ha **DNSSEC** attivo, **disattivalo prima** del cambio
   (lo riattivi dopo da Cloudflare, punto 7). Altrimenti il dominio smette di
   risolvere.
4. Aspetta l'email di Cloudflare "getcentral.net is now active".

## 4. SSL/TLS (per non creare un loop di redirect)

**SSL/TLS → Overview**: modalità **Full** (NON "Flexible", che con GitHub
Pages crea un loop di redirect; NON "Full (strict)": vedi nota sotto).

**SSL/TLS → Edge Certificates**:
- **Always Use HTTPS**: On
- **Minimum TLS Version**: TLS 1.2
- **Automatic HTTPS Rewrites**: On
- **TLS 1.3**: On

Nota: dietro la nuvola arancione GitHub Pages non riesce più a rinnovare il
proprio certificato Let's Encrypt. Con la modalità **Full** Cloudflare accetta
comunque il certificato di GitHub anche scaduto, quindi il sito continua a
funzionare. In GitHub (Settings → Pages) l'opzione "Enforce HTTPS" può
risultare grigia: è normale, lo fa Cloudflare.

## 5. Disattiva le funzioni che modificano le pagine

Queste opzioni riscrivono l'HTML o gli script e possono scontrarsi con la
Content-Security-Policy:

- **Scrape Shield → Email Address Obfuscation**: Off (altrimenti
  info@getcentral.net diventa illeggibile per i motori AI e viene aggiunto
  uno script).
- **Speed → Optimization → Rocket Loader**: Off.
- **Security → Bots → Bot Fight Mode**: Off (bloccherebbe anche crawler che
  vogliamo, e il sito non ha nulla da proteggere da quei bot).

## 6. Le intestazioni di sicurezza (Transform Rule)

**Rules → Overview → Create rule → Response Header Transform Rule**
(nel piano Free sono incluse).

- Nome: `Intestazioni sicurezza sito`
- **If incoming requests match**: Custom filter expression →
  `Hostname` `is in` `getcentral.net` `www.getcentral.net`
  (oppure con l'editor: `(http.host in {"getcentral.net" "www.getcentral.net"})`).
  Importante: NON applicarla a `api.` o `online.`.
- **Then**: aggiungi queste righe, ognuna con **Set static**:

| Header name | Value |
|---|---|
| `X-Frame-Options` | `SAMEORIGIN` |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` |
| `Cross-Origin-Opener-Policy` | `same-origin-allow-popups` |
| `Content-Security-Policy` | vedi sotto |

Valore della `Content-Security-Policy` (una riga sola; è la stessa delle
pagine, più `frame-ancestors 'self'` che funziona solo come intestazione):

```
default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net/npm/@emailjs/; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self' https://api.getcentral.net https://api.emailjs.com; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests
```

Se in futuro aggiungi al sito una risorsa esterna, va aggiunta in DUE posti:
`tools/sicurezza_pagine.py` (poi rilanci lo script) e questa regola.

Salva con **Deploy**.

## 7. HSTS (per ultimo, quando tutto funziona)

HSTS dice ai browser "per questo dominio usa solo HTTPS". È difficile da
annullare in fretta, quindi si attiva per ultimo e in due tempi.

**SSL/TLS → Edge Certificates → HTTP Strict Transport Security (HSTS)
→ Enable HSTS**:

- Prima settimana: **Max Age** `1 month`, **Apply HSTS policy to
  subdomains**: Off, **Preload**: Off, **No-Sniff header**: On.
- Se dopo una settimana sito, app, dashboard ed email vanno tutti bene:
  **Max Age** `6 months` (o 12), e **Include subdomains**: On (api e online
  sono già solo HTTPS su Railway).
- **Preload**: lascialo Off per ora. Iscriversi alla lista preload dei
  browser è quasi irreversibile; se ne parla più avanti.

Facoltativo: **DNS → Settings → DNSSEC → Enable**, poi copia il record DS
nel pannello del registrar.

## 8. Verifiche finali (10 minuti)

1. Apri https://getcentral.net, https://www.getcentral.net,
   https://getcentral.net/en/ e https://getcentral.net/fr/: si aprono, niente
   errori di certificato.
2. Il video in home parte; il menu ☰ su telefono si apre.
3. https://getcentral.net/aziende.html → "Scrivi per informazioni": invia una
   richiesta di prova e verifica che arrivi l'email.
4. https://getcentral.net/segnala.html: invia una segnalazione di prova.
5. https://getcentral.net/.well-known/security.txt si apre come testo.
6. Dashboard "Visite sito": nelle ore successive le visite continuano ad
   arrivare.
7. Dall'app (Android e iPhone): login, chat, chiamata, notifiche: devono
   andare come prima (passano da api., che resta con la nuvola grigia).
8. Email: manda una mail da Resend (es. recupero password) e scrivi a
   info@getcentral.net da un altro account: entrambe arrivano.
9. Controllo intestazioni: https://securityheaders.com/?q=getcentral.net
   e https://observatory.mozilla.org/ (getcentral.net).

## Se qualcosa va storto

- **Sito irraggiungibile o "too many redirects"**: SSL/TLS deve essere
  **Full**, non Flexible.
- **Una parte del sito non funziona** (modulo, video): disattiva la Transform
  Rule (interruttore accanto alla regola), il sito torna come prima. Le
  pagine hanno comunque la CSP nei meta tag, quindi il problema è quasi
  sempre una risorsa nuova non elencata nella CSP.
- **App o dashboard con errori**: controlla che `api` e `online` siano con la
  nuvola **grigia**.
- **Emergenza totale**: nel menu del dominio su Cloudflare → **Pause
  Cloudflare on Site**: il traffico va direttamente a GitHub Pages / Railway
  senza passare da Cloudflare (i DNS restano su Cloudflare).
