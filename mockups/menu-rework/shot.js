// node shot.js: the pictures in README.md, today above or beside new
const { chromium } = require('playwright');
const SHEETS = {
  '1-menu': { cols: 1, w: 1600, shots: [['Today', { today: 1 }], ['New', {}]] },
  '2-loading': { cols: 1, w: 1600, shots: [['Today', { today: 1, load: 2 }], ['New', { load: 2, t: 3 }]] },
  '3-phone': { cols: 4, w: 480, shots: [['Today', { today: 1, phone: 1 }], ['New', { phone: 1 }], ['Today', { today: 1, phone: 1, load: 2 }], ['New', { phone: 1, load: 2, t: 3 }]] },
  '5-loading-hours': { cols: 2, w: 1000, shots: [['Night', { load: 2, t: 3, look: 0 }], ['Dawn', { load: 2, t: 3, look: 1 }], ['Day', { load: 2, t: 3, look: 2 }], ['Dusk', { load: 2, t: 3, look: 3 }]] },
  '4-more': { cols: 2, w: 1000, shots: [['Another adventurer, at night', { sel: 1, look: 0 }], ['Day', { sel: 2, look: 2 }], ['Dawn', { look: 1 }], ['Deleting', { del: 1 }]] },
};
(async () => {
  const b = await chromium.launch();
  const one = async o => {
    const p = await b.newPage({ viewport: { width: o.phone ? 480 : 1600, height: o.phone ? 1040 : 900 }, deviceScaleFactor: 1 });
    p.on('pageerror', e => console.log(e.message)); await p.goto('file://' + __dirname + '/stills.html'); await p.evaluate('ready');
    await p.evaluate(o => { window.M = Menu(document.getElementById('r'), o); if (o.sel) M.pick(o.sel); if (o.load) M.holdLoad(o.load); if (o.del) { M.S.del = true; M.build(); } for (let i = 0; i < 8; i++) M.tick((o.t || 4.4) + i * .02); }, o);
    await p.evaluate('document.fonts.ready'); await p.waitForTimeout(150); const s = await p.screenshot(); await p.close(); return 'data:image/png;base64,' + s.toString('base64');
  };
  await Promise.all(Object.entries(SHEETS).filter(e => !process.argv[2] || e[0].includes(process.argv[2])).map(async ([name, s]) => {
    const im = await Promise.all(s.shots.map(x => one(x[1]))), W = s.cols * s.w + (s.cols + 1) * 16;
    const p = await b.newPage({ viewport: { width: W, height: 400 } });
    await p.setContent(`<body style="margin:0;padding:16px;background:#060504;display:grid;grid-template-columns:repeat(${s.cols},${s.w}px);gap:16px;font:700 20px Inter;color:#f3cd75">${im.map((d, i) => `<div><div style="padding:2px 0 10px">${s.shots[i][0]}</div><img src="${d}" style="width:${s.w}px;display:block"></div>`).join('')}</body>`);
    await p.waitForTimeout(200); await p.screenshot({ path: `${__dirname}/${name}.png`, fullPage: true }); await p.close();
  }));
  await b.close();
})();
