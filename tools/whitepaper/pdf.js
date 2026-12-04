// Stampa in PDF le pagine della whitepaper. Lo lancia build_whitepaper.py --pdf.
const { chromium } = require('playwright');

(async () => {
  const lavori = JSON.parse(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  // Niente contatore visite durante la generazione.
  await page.route('https://api.getcentral.net/**', r => r.abort());
  for (const l of lavori) {
    await page.goto(l.url, { waitUntil: 'networkidle' });
    await page.emulateMedia({ media: 'print' });
    await page.pdf({
      path: l.out, format: 'A4', printBackground: true, displayHeaderFooter: true,
      headerTemplate: '<span></span>',
      footerTemplate: `<div style="font-size:8px;width:100%;padding:0 15mm;color:#8A776A;display:flex;justify-content:space-between"><span>${l.piede}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
      margin: { top: '16mm', bottom: '18mm', left: '15mm', right: '15mm' },
    });
    console.log('scritto', l.out);
  }
  await browser.close();
})();
