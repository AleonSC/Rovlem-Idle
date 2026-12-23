// node shot.js <temp folder made by window.py>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1700, height: 1000 } });
  await p.goto('file://' + require('path').resolve(process.argv[2], 'index.html'));
  await p.locator('body').screenshot({ path: __dirname + '/8-gear-window.png' });
  await b.close();
})();
