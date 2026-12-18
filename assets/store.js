/* Segna il sistema del visitatore su <html data-os>: sul telefono il
   pulsante del proprio store viene per primo e il QR code (utile solo al
   computer) non compare. Nessun dato esce dal browser. */
(function () {
  try {
    var ua = navigator.userAgent || '';
    var os = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'ios'
      : /Android/i.test(ua) ? 'android' : 'desktop';
    document.documentElement.setAttribute('data-os', os);
  } catch (e) {}
})();
