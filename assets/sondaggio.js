/* Sondaggio su Central City 3D: manda le risposte a api.getcentral.net/site/survey.
   Niente cookie: nel browser resta solo il segno "ha gia' risposto". */
(function () {
  var box = document.getElementById('sondaggio');
  if (!box) return;
  var form = box.querySelector('form'), out = box.querySelector('.esito'), btn = form.querySelector('button');
  var CHIAVE = 'centralSondaggioCity3d', inizio = Date.now(), d = box.dataset;
  function grazie(testo) {
    var p = document.createElement('p');
    p.className = 'grazie'; p.tabIndex = -1; p.setAttribute('role', 'status'); p.textContent = testo;
    form.replaceWith(p);
    return p;
  }
  try { if (localStorage.getItem(CHIAVE)) grazie(d.gia); } catch (e) {}
  box.hidden = false;
  form.addEventListener('change', function () { out.textContent = ''; });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var f = new FormData(form), dati = { survey: 'city3d', lang: document.documentElement.lang, elapsed_ms: Date.now() - inizio };
    ['likes', 'prefers', 'tried', 'suggestion', 'website'].forEach(function (k) { dati[k] = f.get(k) || ''; });
    var manca = ['likes', 'prefers', 'tried'].filter(function (k) { return !dati[k]; })[0];
    if (manca) { out.textContent = d.manca; form.querySelector('[name="' + manca + '"]').focus(); return; }
    btn.disabled = true; out.textContent = '';
    fetch('https://api.getcentral.net/site/survey', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'omit', body: JSON.stringify(dati)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (r.ok && j.ok) {
          try { localStorage.setItem(CHIAVE, '1'); } catch (e) {}
          grazie(j.message || d.grazie).focus({ preventScroll: true });
          return;
        }
        var m = j.detail && j.detail.message;
        btn.disabled = false; out.textContent = m || (r.status === 429 ? d.troppe : d.errore);
      });
    }).catch(function () { btn.disabled = false; out.textContent = d.errore; });
  });
})();
