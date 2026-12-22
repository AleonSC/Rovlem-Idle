// The page sketches: node mockups/hall-post-living/shot.js
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  await Promise.all([['hall-60', '3-hall-page'], ['post-day-60', '4-post-page-day'], ['post-night-60', '5-post-page-night']].map(async ([h, f]) => {
    const p = await b.newPage({viewport: {width: 1440, height: 900}, deviceScaleFactor: +process.argv[2] || 1});
    p.on('pageerror', e => console.log('ERR', h, e.message));
    await p.goto('file://' + __dirname + '/page.html#' + h);
    await p.waitForTimeout(700);
    await p.screenshot({path: __dirname + '/' + f + '.png'});
  }));
  await b.close();
})();
