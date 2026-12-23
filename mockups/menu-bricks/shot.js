// node shot.js [name]: the pictures in README.md
const { chromium } = require('playwright');
const SHEETS = {
  '1-today-vs-new': { cols: 1, w: 1600, shots: [['Today', { wall: 'today' }], ['A: Bricks', { wall: 'a', look: 'day' }], ['B: Keep hall', { wall: 'b', look: 'day' }]] },
  '2-hours': { cols: 2, w: 1000, shots: ['dawn', 'dusk', 'night'].flatMap(l => ['a', 'b'].map(w => [`${w.toUpperCase()}, ${l}`, { wall: w, look: l }])) },
  '3-phone': { cols: 3, w: 480, shots: [['Today', { wall: 'today', phone: 1 }], ['A: Bricks', { wall: 'a', look: 'day', phone: 1 }], ['B: Keep hall', { wall: 'b', look: 'day', phone: 1 }]] },
};
(async () => {
  const b = await chromium.launch();
  const one = async o => {
    const p = await b.newPage({ viewport: { width: o.phone ? 480 : 1600, height: o.phone ? 1040 : 900 }, deviceScaleFactor: o.phone ? 2 : 1.2 }); // 1.2: 1080p
    p.on('pageerror', e => console.log(e.message)); await p.goto('file://' + __dirname + '/index.html');
    await p.evaluate(async o => { document.body.innerHTML = '<div id="q"></div>'; document.body.style.display = 'block'; (await Title(document.getElementById('q'), o)).tick(2.6); }, o);
    await p.waitForTimeout(200); const s = await p.screenshot(); await p.close(); return 'data:image/png;base64,' + s.toString('base64');
  };
  await Promise.all(Object.entries(SHEETS).filter(e => !process.argv[2] || e[0].includes(process.argv[2])).map(async ([name, s]) => {
    const im = await Promise.all(s.shots.map(x => one(x[1]))), W = s.cols * s.w + (s.cols + 1) * 16;
    const p = await b.newPage({ viewport: { width: W, height: 400 }, deviceScaleFactor: s.w == 1600 ? 1.2 : s.w == 480 ? 2 : 1 });
    await p.setContent(`<body style="margin:0;padding:16px;background:#060504;display:grid;grid-template-columns:repeat(${s.cols},${s.w}px);gap:16px;font:700 20px Inter;color:#f3cd75">${im.map((d, i) => `<div><div style="padding:2px 0 10px">${s.shots[i][0]}</div><img src="${d}" style="width:${s.w}px;display:block"></div>`).join('')}</body>`);
    await p.waitForTimeout(200); await p.screenshot({ path: `${__dirname}/${name}.png`, fullPage: true }); await p.close();
  }));
  await b.close();
})();
